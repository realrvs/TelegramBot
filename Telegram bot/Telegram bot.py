import logging
import ollama
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class EducationalBot:
    def __init__(self):
        self.model = "mistral"  # Используемая модель
        
    def generate_response(self, user_message, user_context=None):
        """Генерация ответа с помощью Mistral"""
        try:
            messages = []
            
            # Добавляем контекст предыдущего общения
            if user_context:
                messages.extend(user_context)
            
            # Добавляем текущее сообщение пользователя
            messages.append({'role': 'user', 'content': user_message})
            
            # Генерируем ответ
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={
                    'temperature': 0.7,
                    'top_p': 0.9,
                }
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Ошибка генерации ответа: {e}")
            return "Извините, произошла ошибка. Попробуйте позже."

    def generate_math_task(self, topic, grade):
        """Генерация математической задачи"""
        prompt = f"""
        Сгенерируй задачу по теме "{topic}" для {grade} класса.
        Формат:
        1. Условие задачи
        2. Пошаговое решение
        3. Ответ
        
        Задача должна быть понятной и соответствовать уровню {grade} класса.
        """
        
        return self.generate_response(prompt)

# Создаем экземпляр бота
edu_bot = EducationalBot()

# Хранилище контекста пользователей (в продакшене используйте БД)
user_contexts = {}

# Команды бота
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.message.from_user.id
    user_contexts[user_id] = []
    
    welcome_text = """
    🎓 Привет! Я бот для подготовки к контрольным работам!
    
    Доступные команды:
    /start - начать работу
    /math_task - получить задачу по математике
    /help - помощь
    
    Просто напиши мне вопрос по учебным предметам!
    """
    
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
    📚 Я помогу тебе подготовиться к контрольным работам!
    
    Что я умею:
    • Объяснять учебные темы
    • Генерировать задачи по математике, физике и другим предметам
    • Проверять решения
    • Давать подсказки
    
    Просто напиши:
    - "Задача по алгебре 8 класс"
    - "Объясни теорему Пифагора"
    - "Помоги с физикой"
    """
    
    await update.message.reply_text(help_text)

async def math_task_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /math_task"""
    user_id = update.message.from_user.id
    
    # Можно добавить интерактивность для выбора темы и класса
    task = edu_bot.generate_math_task("дроби", "7 класс")
    
    await update.message.reply_text(f"📝 **Задача по математике:**\n\n{task}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    user_id = update.message.from_user.id
    user_message = update.message.text
    
    # Инициализируем контекст пользователя если нужно
    if user_id not in user_contexts:
        user_contexts[user_id] = []
    
    # Ограничиваем историю сообщений (последние 10 сообщений)
    if len(user_contexts[user_id]) > 10:
        user_contexts[user_id] = user_contexts[user_id][-10:]
    
    # Показываем что бот печатает
    await update.message.chat.send_action(action="typing")
    
    # Генерируем ответ
    response = edu_bot.generate_response(user_message, user_contexts[user_id])
    
    # Сохраняем контекст
    user_contexts[user_id].append({'role': 'user', 'content': user_message})
    user_contexts[user_id].append({'role': 'assistant', 'content': response})
    
    # Отправляем ответ (разбиваем если слишком длинный)
    if len(response) > 4096:
        for i in range(0, len(response), 4096):
            await update.message.reply_text(response[i:i+4096])
    else:
        await update.message.reply_text(response)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка: {context.error}")
    if update and update.message:
        await update.message.reply_text("Произошла ошибка. Попробуйте еще раз.")

def main():
    """Основная функция"""
    # Токен бота (получите у @BotFather)
    BOT_TOKEN = "7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg"
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("math_task", math_task_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    print("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()