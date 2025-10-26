from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import datetime
import logging
import traceback
import asyncio

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot_errors.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Токен бота (ЗАМЕНИТЕ НА СВОЙ)
BOT_TOKEN = "7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg"

# Хранилище пользователей
users = {}

def initialize_bot():
    """Инициализация бота с правильной конфигурацией"""
    try:
        # Создаем application builder
        builder = Application.builder()
        
        # Устанавливаем токен
        builder.token(BOT_TOKEN)
        
        # Дополнительные настройки (опционально)
        builder.read_timeout(30)
        builder.write_timeout(30)
        builder.connect_timeout(30)
        builder.pool_timeout(30)
        
        # Собираем приложение
        application = builder.build()
        
        logger.info("✅ Бот успешно инициализирован")
        return application
        
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации бота: {e}")
        raise

class BotErrorHandler:
    """Класс для обработки ошибок бота"""
    
    @staticmethod
    async def handle_error(update: object, context: ContextTypes.DEFAULT_TYPE):
        """Основной обработчик ошибок"""
        try:
            error_msg = f"Ошибка: {context.error}"
            logger.error(error_msg, exc_info=True)
            
            # Записываем полный traceback
            logger.error(f"Full traceback:\n{traceback.format_exc()}")
            
            # Пытаемся отправить сообщение пользователю
            if update and isinstance(update, Update):
                try:
                    if update.message:
                        await update.message.reply_text(
                            "⚠️ Произошла ошибка. Пожалуйста, попробуйте позже."
                        )
                    elif update.callback_query:
                        await update.callback_query.message.reply_text(
                            "⚠️ Произошла ошибка. Пожалуйста, попробуйте позже."
                        )
                except Exception as e:
                    logger.error(f"Не удалось отправить сообщение об ошибке: {e}")
                    
        except Exception as e:
            logger.critical(f"Критическая ошибка в обработчике ошибок: {e}")

# Команда /start
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.message.from_user.id
        user_name = update.message.from_user.first_name
        
        users[user_id] = {
            'name': user_name,
            'first_seen': datetime.datetime.now(),
            'message_count': 0
        }
        
        welcome_text = f"""👋 Привет, {user_name}!

Я простой чат-бот с базовыми функциями.

Что я умею:
• Отвечать на простые сообщения
• Показывать время и дату
• Считать твои сообщения

Напиши /help для списка команд!"""
        
        await update.message.reply_text(welcome_text)
        
    except Exception as e:
        logger.error(f"Error in start_command: {e}")
        await update.message.reply_text("❌ Ошибка при выполнении команды.")

# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        help_text = """📋 Доступные команды:

/start - начать работу
/help - эта справка
/time - текущее время
/date - текущая дата  
/stats - твоя статистика
/joke - случайная шутка

Или просто напиши мне сообщение!"""
        
        await update.message.reply_text(help_text)
        
    except Exception as e:
        logger.error(f"Error in help_command: {e}")
        await update.message.reply_text("❌ Ошибка при выполнении команды.")

# Команда /time
async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        await update.message.reply_text(f"🕐 Сейчас: {current_time}")
        
    except Exception as e:
        logger.error(f"Error in time_command: {e}")
        await update.message.reply_text("❌ Ошибка при получении времени.")

# Команда /date
async def date_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        current_date = datetime.datetime.now().strftime("%d.%m.%Y")
        await update.message.reply_text(f"📅 Сегодня: {current_date}")
        
    except Exception as e:
        logger.error(f"Error in date_command: {e}")
        await update.message.reply_text("❌ Ошибка при получении даты.")

# Команда /stats
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.message.from_user.id
        user_name = update.message.from_user.first_name
        
        if user_id in users:
            user_data = users[user_id]
            stats_text = f"""📊 Статистика для {user_name}:

• Первый раз здесь: {user_data['first_seen'].strftime('%d.%m.%Y')}
• Отправлено сообщений: {user_data['message_count']}"""
        else:
            stats_text = "Напиши /start чтобы начать!"
        
        await update.message.reply_text(stats_text)
        
    except Exception as e:
        logger.error(f"Error in stats_command: {e}")
        await update.message.reply_text("❌ Ошибка при получении статистики.")

# Команда /joke
async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        jokes = [
            "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 == Dec 25!",
            "Какой у программиста любимый напиток? Java!",
            "Почему Python стал таким популярным? Потому что у него есть змеиное обаяние!",
            "Сколько программистов нужно, чтобы вкрутить лампочку? Ни одного, это hardware проблема!"
        ]
        import random
        joke = random.choice(jokes)
        await update.message.reply_text(f"🎭 {joke}")
        
    except Exception as e:
        logger.error(f"Error in joke_command: {e}")
        await update.message.reply_text("❌ Ошибка при получении шутки.")

# Обработка текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.message.from_user.id
        user_message = update.message.text
        user_name = update.message.from_user.first_name
        
        # Обновляем статистику
        if user_id in users:
            users[user_id]['message_count'] += 1
        else:
            users[user_id] = {
                'name': user_name,
                'first_seen': datetime.datetime.now(),
                'message_count': 1
            }
        
        # Генерируем ответ
        response = generate_response(user_message, user_name, users[user_id]['message_count'])
        await update.message.reply_text(response)
        
    except Exception as e:
        logger.error(f"Error in handle_message: {e}")
        await update.message.reply_text("❌ Ошибка при обработке сообщения.")

def generate_response(message: str, user_name: str, message_count: int) -> str:
    """Генерация ответов на сообщения"""
    try:
        message_lower = message.lower()
        
        responses = {
            'привет': f"Снова привет, {user_name}! 👋",
            'как дела': "Всё отлично! Рад общению с тобой! 😊",
            'что делаешь': f"Отвечаю на твои сообщения! Это сообщение №{message_count} 📝",
            'пока': f"До свидания, {user_name}! Возвращайся скорее! 👋",
            'спасибо': "Всегда пожалуйста! 😊",
            'бот': "Да, я бот! Но я стараюсь быть полезным 🤖",
            'python': "Python - отличный язык! 🐍"
        }
        
        # Ищем подходящий ответ
        for key in responses:
            if key in message_lower:
                return responses[key]
        
        # Если нет подходящего ответа
        if "?" in message:
            return "Интересный вопрос! Пока я умею отвечать только на простые вопросы."
        else:
            return f"Получил твое сообщение: '{message}' (сообщение №{message_count})"
            
    except Exception as e:
        logger.error(f"Error in generate_response: {e}")
        return "Привет! Я получил твое сообщение. 😊"

def setup_handlers(application: Application):
    """Настройка обработчиков команд и сообщений"""
    try:
        # Обработчики команд
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("time", time_command))
        application.add_handler(CommandHandler("date", date_command))
        application.add_handler(CommandHandler("stats", stats_command))
        application.add_handler(CommandHandler("joke", joke_command))
        
        # Обработчик текстовых сообщений
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        # Обработчик ошибок
        application.add_error_handler(BotErrorHandler.handle_error)
        
        logger.info("✅ Обработчики успешно настроены")
        
    except Exception as e:
        logger.error(f"❌ Ошибка настройки обработчиков: {e}")
        raise

def main():
    """Основная функция запуска бота"""
    application = None
    
    try:
        # Проверяем токен
        if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
            logger.error("❌ Токен бота не установлен! Замените BOT_TOKEN на ваш токен от @BotFather")
            return
        
        # Инициализируем бота
        application = initialize_bot()
        
        # Настраиваем обработчики
        setup_handlers(application)
        
        # Запускаем бота
        logger.info("🚀 Запускаем бота...")
        application.run_polling(
            poll_interval=1.0,
            timeout=30,
            drop_pending_updates=True,
            allowed_updates=Update.ALL_TYPES
        )
        
    except KeyboardInterrupt:
        logger.info("⏹️ Бот остановлен пользователем (Ctrl+C)")
    except Exception as e:
        logger.critical(f"💥 Критическая ошибка при запуске бота: {e}")
        logger.critical(f"Traceback:\n{traceback.format_exc()}")
    finally:
        if application:
            try:
                application.stop()
                application.shutdown()
            except Exception as e:
                logger.error(f"Ошибка при остановке бота: {e}")
        logger.info("👋 Работа бота завершена")

if __name__ == "__main__":
    main()