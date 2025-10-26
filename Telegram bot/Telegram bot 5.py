from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import datetime
import logging
import traceback
import asyncio
import signal
import sys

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

class BotManager:
    """Менеджер для управления ботом"""
    
    def __init__(self):
        self.application = None
        self.is_running = False
    
    async def initialize_bot(self):
        """Инициализация бота"""
        try:
            if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
                raise ValueError("Токен бота не установлен! Замените BOT_TOKEN на ваш токен от @BotFather")
            
            # Создаем приложение
            self.application = (
                Application.builder()
                .token(BOT_TOKEN)
                .read_timeout(30)
                .write_timeout(30)
                .connect_timeout(30)
                .pool_timeout(30)
                .build()
            )
            
            # Настраиваем обработчики
            await self.setup_handlers()
            
            logger.info("✅ Бот успешно инициализирован")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации бота: {e}")
            return False
    
    async def setup_handlers(self):
        """Настройка обработчиков команд и сообщений"""
        try:
            # Обработчики команд
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("time", self.time_command))
            self.application.add_handler(CommandHandler("date", self.date_command))
            self.application.add_handler(CommandHandler("stats", self.stats_command))
            self.application.add_handler(CommandHandler("joke", self.joke_command))
            
            # Обработчик текстовых сообщений
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Обработчик ошибок
            self.application.add_error_handler(self.handle_error)
            
            logger.info("✅ Обработчики успешно настроены")
            
        except Exception as e:
            logger.error(f"❌ Ошибка настройки обработчиков: {e}")
            raise
    
    async def handle_error(self, update: object, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик ошибок"""
        try:
            logger.error(f"Ошибка: {context.error}", exc_info=True)
            
            # Пытаемся отправить сообщение пользователю
            if update and isinstance(update, Update) and update.message:
                await update.message.reply_text("⚠️ Произошла ошибка. Пожалуйста, попробуйте позже.")
                    
        except Exception as e:
            logger.error(f"Не удалось обработать ошибку: {e}")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start"""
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
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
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
    
    async def time_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /time"""
        try:
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            await update.message.reply_text(f"🕐 Сейчас: {current_time}")
            
        except Exception as e:
            logger.error(f"Error in time_command: {e}")
            await update.message.reply_text("❌ Ошибка при получении времени.")
    
    async def date_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /date"""
        try:
            current_date = datetime.datetime.now().strftime("%d.%m.%Y")
            await update.message.reply_text(f"📅 Сегодня: {current_date}")
            
        except Exception as e:
            logger.error(f"Error in date_command: {e}")
            await update.message.reply_text("❌ Ошибка при получении даты.")
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /stats"""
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
    
    async def joke_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /joke"""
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
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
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
            response = self.generate_response(user_message, user_name, users[user_id]['message_count'])
            await update.message.reply_text(response)
            
        except Exception as e:
            logger.error(f"Error in handle_message: {e}")
            await update.message.reply_text("❌ Ошибка при обработке сообщения.")
    
    def generate_response(self, message: str, user_name: str, message_count: int) -> str:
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
    
    async def start_bot(self):
        """Запуск бота"""
        try:
            if not await self.initialize_bot():
                return False
            
            self.is_running = True
            logger.info("🚀 Запускаем бота...")
            
            # Запускаем polling
            await self.application.run_polling(
                poll_interval=1.0,
                timeout=30,
                drop_pending_updates=True,
                allowed_updates=Update.ALL_TYPES
            )
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка при запуске бота: {e}")
            return False
    
    async def stop_bot(self):
        """Корректная остановка бота"""
        try:
            if self.application and self.is_running:
                logger.info("⏹️ Останавливаем бота...")
                await self.application.stop()
                await self.application.shutdown()
                self.is_running = False
                logger.info("✅ Бот успешно остановлен")
        except Exception as e:
            logger.error(f"❌ Ошибка при остановке бота: {e}")

# Глобальный экземпляр менеджера бота
bot_manager = BotManager()

async def main():
    """Основная асинхронная функция"""
    try:
        # Запускаем бота
        success = await bot_manager.start_bot()
        if not success:
            logger.error("❌ Не удалось запустить бота")
            return 1
            
        return 0
        
    except KeyboardInterrupt:
        logger.info("⏹️ Бот остановлен пользователем (Ctrl+C)")
        return 0
    except Exception as e:
        logger.critical(f"💥 Критическая ошибка: {e}")
        logger.critical(f"Traceback:\n{traceback.format_exc()}")
        return 1
    finally:
        # Корректно останавливаем бота
        await bot_manager.stop_bot()
        logger.info("👋 Работа бота завершена")

def signal_handler(signum, frame):
    """Обработчик сигналов для корректного завершения"""
    logger.info(f"📞 Получен сигнал {signum}, завершаем работу...")
    asyncio.create_task(bot_manager.stop_bot())

if __name__ == "__main__":
    # Регистрируем обработчики сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Запускаем асинхронную main функцию
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except Exception as e:
        logger.critical(f"💥 Фатальная ошибка: {e}")
        sys.exit(1)