import logging
import asyncio
import ollama
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from concurrent.futures import ThreadPoolExecutor

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Пул потоков для выполнения блокирующих операций
thread_pool = ThreadPoolExecutor(max_workers=3)

class EducationalBot:
    def __init__(self):
        self.model = "mistral"
        
    def generate_response_sync(self, user_message):
        """Синхронная генерация ответа"""
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{'role': 'user', 'content': user_message}],
                options={
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'num_predict': 200,  # Ограничиваем длину ответа
                }
            )
            return response['message']['content']
        except Exception as e:
            logger.error(f"Ошибка генерации ответа: {e}")
            return "Извините, произошла ошибка при генерации ответа."

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений с таймаутом"""
    user_message = update.message.text
    
    # Показываем что бот печатает
    await update.message.chat.send_action(action="typing")
    
    try:
        # Используем asyncio для выполнения с таймаутом
        loop = asyncio.get_event_loop()
        
        # Запускаем в отдельном потоке с таймаутом
        response = await asyncio.wait_for(
            loop.run_in_executor(thread_pool, edu_bot.generate_response_sync, user_message),
            timeout=25.0  # 25 секунд максимум
        )
        
        await update.message.reply_text(response)
        
    except asyncio.TimeoutError:
        await update.message.reply_text("⏰ Извините, генерация ответа заняла слишком много времени. Попробуйте задать вопрос короче.")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text("❌ Произошла ошибка. Попробуйте еще раз.")

# Создаем экземпляр бота
edu_bot = EducationalBot()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎓 Бот для подготовки к контрольным работам запущен!")

async def quick_help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Быстрая помощь без использования AI"""
    help_text = """
📚 **Быстрые команды:**
/math_7 - задачи по математике 7 класс
/math_8 - задачи по математике 8 класс  
/physics - задачи по физике
/help - помощь

💡 **Совет:** Задавайте конкретные вопросы для быстрого ответа!
"""
    await update.message.reply_text(help_text)

# Предварительно сгенерированные быстрые ответы
QUICK_RESPONSES = {
    'math_7': """
📝 **Задача по математике 7 класс:**
Тема: Дроби

Задача: В классе 28 учеников. 3/7 из них занимаются спортом. Сколько учеников занимаются спортом?

**Решение:**
1) 28 × 3/7 = 12 учеников

**Ответ:** 12 учеников занимаются спортом.
""",
    'math_8': """
📝 **Задача по математике 8 класс:**
Тема: Квадратные уравнения

Задача: Решите уравнение: x² - 5x + 6 = 0

**Решение:**
1) Находим дискриминант: D = (-5)² - 4×1×6 = 25 - 24 = 1
2) x = (5 ± 1) / 2
3) x₁ = 3, x₂ = 2

**Ответ:** x₁ = 3, x₂ = 2
"""
}

async def quick_math_7(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(QUICK_RESPONSES['math_7'])

async def quick_math_8(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(QUICK_RESPONSES['math_8'])

def main():
    BOT_TOKEN = "7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg"
    
    # Создаем приложение с увеличенными таймаутами
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", quick_help_command))
    application.add_handler(CommandHandler("math_7", quick_math_7))
    application.add_handler(CommandHandler("math_8", quick_math_8))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Бот запущен с оптимизацией таймаутов...")
    application.run_polling(
        poll_interval=1.0,
        timeout=30
)

if __name__ == "__main__":
    main()