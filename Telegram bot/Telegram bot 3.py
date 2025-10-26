from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import datetime

BOT_TOKEN = "7561317041:AAHtRtvJOE1OFHtZ3gvjadU43JECJUgJuCg"

# Хранилище пользователей (временное)
users = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_name = update.message.from_user.first_name
    
    # Сохраняем пользователя
    users[user_id] = {
        'name': user_name,
        'first_seen': datetime.datetime.now(),
        'message_count': 0
    }
    
    welcome_text = f"""
👋 Привет, {user_name}!

Я простой чат-бот с базовыми функциями.

Что я умею:
• Отвечать на простые сообщения
• Показывать время и дату
• Считать твои сообщения
• И немного болтать

Напиши /help для списка команд!
"""
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
📋 Доступные команды:

/start - начать работу
/help - эта справка
/time - текущее время
/date - текущая дата  
/stats - твоя статистика
/joke - случайная шутка

Или просто напиши мне сообщение!
"""
    await update.message.reply_text(help_text)

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    await update.message.reply_text(f"🕐 Сейчас: {current_time}")

async def date_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current_date = datetime.datetime.now().strftime("%d.%m.%Y")
    await update.message.reply_text(f"📅 Сегодня: {current_date}")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_name = update.message.from_user.first_name
    
    if user_id in users:
        user_data = users[user_id]
        stats_text = f"""
📊 Статистика для {user_name}:

• Первый раз здесь: {user_data['first_seen'].strftime('%d.%m.%Y')}
• Отправлено сообщений: {user_data['message_count']}
"""
    else:
        stats_text = "Напиши /start чтобы начать!"
    
    await update.message.reply_text(stats_text)

async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
    response = generate_advanced_response(user_message, user_name, users[user_id]['message_count'])
    await update.message.reply_text(response)

def generate_advanced_response(message: str, user_name: str, message_count: int) -> str:
    message_lower = message.lower()
    
    responses = {
        'привет': f"Снова привет, {user_name}! 👋",
        'как дела': "Всё отлично! Рад общению с тобой! 😊",
        'что делаешь': "Отвечаю на твои сообщения! Это сообщение №{} 📝".format(message_count),
        'пока': f"До свидания, {user_name}! Возвращайся скорее! 👋",
        'спасибо': "Всегда пожалуйста! 😊",
        'бот': "Да, я бот! Но я стараюсь быть полезным 🤖",
        'python': "Python - отличный язык! 🐍",
        'погода': "К сожалению, я не могу проверить погоду ☁️",
        'время': "Время можно узнать командой /time ⏰",
        'дата': "Дату можно узнать командой /date 📅"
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

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Команды
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CommandHandler("date", date_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("joke", joke_command))
    
    # Сообщения
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 Бот запущен и готов к работе!")
    app.run_polling()

if __name__ == "__main__":
    main()