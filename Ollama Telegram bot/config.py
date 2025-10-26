# config.py
import os

class Config:
    # Токен бота Telegram (получите у @BotFather)
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_TELEGRAM_BOT_TOKEN_HERE')
    
    # Настройки Ollama
    OLLAMA_MODEL = 'qwen2.5:0.5b'
    OLLAMA_HOST = 'http://localhost:11434'
    
    # Настройки бота
    MAX_MESSAGE_LENGTH = 4000
    CONVERSATION_HISTORY_SIZE = 10

# requirements.txt
"""
python-telegram-bot==20.7
ollama==0.1.7
python-dotenv==1.0.0
"""