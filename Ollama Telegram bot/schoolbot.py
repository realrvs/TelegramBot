import ollama
import time
import json
from datetime import datetime
import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

class SchoolAssistantBot:
    def __init__(self, model_name='qwen2.5:0.5b'):
        self.model_name = model_name
        self.conversation_history = []
        self.subjects = {
            'математика': ['алгебра', 'геометрия', 'теория вероятностей'],
            'физика': ['механика', 'оптика', 'электричество', 'термодинамика'],
            'химия': ['органическая', 'неорганическая', 'химические реакции'],
            'биология': ['ботаника', 'зоология', 'анатомия', 'генетика'],
            'история': ['древний мир', 'средневековье', 'новая история', 'россия'],
            'русский язык': ['грамматика', 'орфография', 'пунктуация', 'синтаксис'],
            'литература': ['анализ произведений', 'биографии писателей'],
            'география': ['физическая география', 'экономическая география'],
            'обществознание': ['право', 'экономика', 'политика']
        }
        
    def ensure_model_loaded(self):
        """Проверяет и загружает модель если нужно"""
        try:
            models = ollama.list()
            return True
        except Exception as e:
            print(f"❌ Ошибка загрузки модели: {e}")
            return False

    def create_system_prompt(self, subject=None):
        """Создает системный промпт для модели"""
        base_prompt = """Ты - добрый и терпеливый помощник для школьников 8-10 классов. 
        Объясняй материал просто и понятно, используя примеры из жизни. 
        Будь внимателен к вопросам и отвечай подробно, но без сложных терминов.
        Помогай готовиться к контрольным работам и объясняй сложные темы.
        Используй формулы, правила и примеры для лучшего понимания."""
        
        if subject and subject in self.subjects:
            base_prompt += f"\n\nСейчас ученик спрашивает про {subject}. Основные темы: {', '.join(self.subjects[subject])}"
        
        return base_prompt

    def get_subject_from_question(self, question):
        """Определяет предмет по вопросу"""
        question_lower = question.lower()
        for subject, topics in self.subjects.items():
            if subject in question_lower:
                return subject
            for topic in topics:
                if topic in question_lower:
                    return subject
        return None

    def format_response(self, response, subject):
        """Форматирует ответ для лучшей читаемости"""
        emoji_map = {
            'математика': '📐',
            'физика': '⚡',
            'химия': '🧪',
            'биология': '🔬',
            'история': '📚',
            'русский язык': '📝',
            'литература': '📖',
            'география': '🌍',
            'обществознание': '🏛️'
        }
        
        emoji = emoji_map.get(subject, '🎓')
        return f"{emoji} {response}"

    def ask_question(self, question):
        """Основной метод для вопросов"""
        try:
            # Определяем предмет
            subject = self.get_subject_from_question(question)
            
            # Создаем системный промпт
            system_prompt = self.create_system_prompt(subject)
            
            # Формируем сообщения
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question}
            ]
            
            # Добавляем историю общения (последние 3 сообщения)
            if self.conversation_history:
                messages.extend(self.conversation_history[-3:])
            
            print(f"🤔 Обрабатываю вопрос: {question[:50]}...")
            start_time = time.time()
            
            # Получаем ответ от модели
            response = ollama.chat(
                model=self.model_name,
                messages=messages,
                options={
                    'temperature': 0.3,
                    'num_predict': 500,
                    'top_k': 20,
                    'top_p': 0.8
                }
            )
            
            processing_time = time.time() - start_time
            answer = response['message']['content']
            
            # Сохраняем в историю
            self.conversation_history.append({'role': 'user', 'content': question})
            self.conversation_history.append({'role': 'assistant', 'content': answer})
            
            # Ограничиваем историю
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            formatted_answer = self.format_response(answer, subject)
            
            print(f"✅ Ответ готов (время: {processing_time:.1f}с)")
            return formatted_answer
            
        except Exception as e:
            return f"❌ Произошла ошибка: {str(e)}"

    def get_study_tips(self, subject):
        """Дает советы по подготовке к контрольной"""
        tips = {
            'математика': "📐 Решай много практических задач, повторяй формулы и теоремы",
            'физика': "⚡ Учи формулы, решай задачи, понимай физический смысл явлений",
            'химия': "🧪 Повтори таблицу Менделеева, учи свойства элементов и реакции",
            'биология': "🔬 Составляй схемы и таблицы, учи термины и процессы",
            'история': "📚 Составляй хронологические таблицы, учи даты и события",
            'русский язык': "📝 Пиши диктанты, повторяй правила и исключения"
        }
        return tips.get(subject, "🎓 Составляй конспекты, решай практические задания и повторяй теорию")

class TelegramBot:
    def __init__(self, token: str, school_bot: SchoolAssistantBot):
        self.token = token
        self.school_bot = school_bot
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
        
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("subjects", self.subjects_command))
        self.application.add_handler(CommandHandler("tips", self.tips_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        welcome_text = """
🎓 *Добро пожаловать в Школьного помощника!*

Я помогу тебе подготовиться к контрольным работам по школьным предметам.

*Доступные команды:*
/start - начать работу
/help - помощь и инструкции
/subjects - показать все предметы
/tips [предмет] - советы по подготовке

*Просто напиши вопрос по любому предмету*, и я постараюсь помочь!
        """
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
        
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """
📚 *Как пользоваться ботом:*

1. *Задавай вопросы* по школьным предметам
   Например: "Объясни теорему Пифагора"

2. *Проси помочь с задачами*
   Например: "Как решить квадратное уравнение?"

3. *Готовься к контрольным*
   Используй команду /tips для советов по подготовке

4. *Доступные предметы:*
   Математика, Физика, Химия, Биология, История, Русский язык, Литература, География, Обществознание

*Примеры вопросов:*
• "Что такое фотосинтез?"
• "Объясни правило правописания -тся и -ться"
• "Расскажи о Великой Отечественной войне"
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
        
    async def subjects_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /subjects"""
        subjects_text = "📚 *Доступные предметы для подготовки:*\n\n"
        for subject, topics in self.school_bot.subjects.items():
            subjects_text += f"• *{subject.capitalize()}*: {', '.join(topics)}\n"
        
        await update.message.reply_text(subjects_text, parse_mode='Markdown')
        
    async def tips_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /tips"""
        if context.args:
            subject = context.args[0].lower()
            tips = self.school_bot.get_study_tips(subject)
            response = f"💡 *Советы по подготовке к {subject}:*\n\n{tips}"
        else:
            response = "❌ *Укажите предмет:*\nПример: `/tips математика` или `/tips физика`"
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_message = update.message.text
        
        # Показываем, что бот печатает
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Получаем ответ от школьного бота
        response = self.school_bot.ask_question(user_message)
        
        # Разбиваем длинные сообщения на части (Telegram ограничение 4096 символов)
        if len(response) > 4000:
            parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
            for part in parts:
                await update.message.reply_text(part)
        else:
            await update.message.reply_text(response)
            
    def run(self):
        """Запуск бота"""
        print("🤖 Запускаю Telegram бота...")
        self.application.run_polling()

def main():
    # Конфигурация
    TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"  # Замените на ваш токен
    
    # Создаем школьного бота
    school_bot = SchoolAssistantBot()
    
    print("=" * 60)
    print("🎓 Школьный помощник для подготовки к контрольным")
    print("🤖 Инициализация Telegram бота...")
    print("=" * 60)
    
    # Проверяем модель Ollama
    if not school_bot.ensure_model_loaded():
        print("❌ Не удалось загрузить модель. Завершаем работу.")
        return
    
    # Создаем и запускаем Telegram бота
    try:
        telegram_bot = TelegramBot('7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg', school_bot)
        telegram_bot.run()
    except Exception as e:
        print(f"❌ Ошибка запуска Telegram бота: {e}")

if __name__ == "__main__":
    main()