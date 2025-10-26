from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import datetime
import logging

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен бота (ЗАМЕНИТЕ НА СВОЙ!)
BOT_TOKEN = "7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg"

# Хранилище пользователей
users = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.message.from_user.id
    user_name = update.message.from_user.first_name
    
    users[user_id] = {
        'name': user_name,
        'first_seen': datetime.datetime.now(),
        'message_count': 0
    }
    
    welcome_text = f"""👋 Привет, {user_name}!

Я простой чат-бот. Вот что я умею:

/start - начать работу
/help - справка
/time - текущее время
/date - текущая дата
/joke - случайная шутка

Просто напиши мне сообщение!"""
    
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """📋 Доступные команды:

/start - начать работу
/help - эта справка
/time - текущее время
/date - текущая дата  
/joke - случайная шутка

Или просто напиши мне сообщение!"""
    
    await update.message.reply_text(help_text)

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /time"""
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    await update.message.reply_text(f"🕐 Сейчас: {current_time}")

async def date_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /date"""
    current_date = datetime.datetime.now().strftime("%d.%m.%Y")
    await update.message.reply_text(f"📅 Сегодня: {current_date}")

async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /joke"""
    jokes = [
        "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 == Dec 25!",
        "Какой у программиста любимый напиток? Java!",
        "Почему Python стал таким популярным? Потому что у него есть змеиное обаяние!",
        "Сколько программистов нужно, чтобы вкрутить лампочку? Ни одного, это hardware проблема!"
    ]
    import random
    joke = random.choice(jokes)
    await update.message.reply_text(f"🎭 {joke}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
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
    
    # Простые ответы
    message_lower = user_message.lower()
    
    if "привет" in message_lower:
        response = f"Привет, {user_name}! 👋"
    elif "как дела" in message_lower:
        response = "Всё отлично! А у тебя? 😊"
    elif "пока" in message_lower:
        response = f"Пока, {user_name}! Возвращайся! 👋"
    elif "спасибо" in message_lower:
        response = "Пожалуйста! 😊"
    elif "?" in message_lower:
        response = "Интересный вопрос! Пока я умею отвечать только на простые вопросы."
    else:
        response = f"Получил: '{user_message}' 👍"
    
    await update.message.reply_text(response)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка: {context.error}")

def main():
    """Основная функция"""
    # Проверяем токен
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ ОШИБКА: Токен бота не установлен!")
        print("1. Напишите @BotFather в Telegram")
        print("2. Используйте команду /newbot")
        print("3. Скопируйте токен и вставьте в переменную BOT_TOKEN")
        return
    
    try:
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Добавляем обработчики
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("time", time_command))
        application.add_handler(CommandHandler("date", date_command))
        application.add_handler(CommandHandler("joke", joke_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        application.add_error_handler(error_handler)
        
        # Запускаем бота
        print("🤖 Бот запускается...")
        print("⏹️  Для остановки нажмите Ctrl+C")
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        print("Проверьте:")
        print("1. Правильность токена")
        print("2. Подключение к интернету")
        print("3. Установлены ли все библиотеки: pip install python-telegram-bot")

if __name__ == "__main__":
    main()