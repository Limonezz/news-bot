from flask import Flask
import os
import subprocess
from threading import Thread
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

def run_bot():
    try:
        logger.info("🤖 Запускаем бота для команд...")
        os.system('python bot.py')
    except Exception as e:
        logger.error(f"❌ Ошибка бота: {e}")

# Запускаем бота при старте
bot_thread = Thread(target=run_bot, daemon=True)
bot_thread.start()

@app.route('/')
def home():
    logger.info("📞 Получен запрос на главную страницу")
    return "🤖 News Bot is alive and running!"

@app.route('/cron')
def cron_handler():
    """Эндпоинт для вызова по расписанию"""
    try:
        logger.info("⏰ Запуск рассылки по cron")
        result = subprocess.run(['python', 'scheduler.py'], 
                              capture_output=True, text=True, timeout=300)
        logger.info(f"✅ Рассылка завершена: {result.stdout}")
        return f"Cron job executed: {result.stdout}"
    except Exception as e:
        logger.error(f"❌ Ошибка при запуске рассылки: {e}")
        return f"Error: {str(e)}"

if __name__ == '__main__':
    logger.info("🚀 Запуск Flask приложения")
    app.run(host='0.0.0.0', port=os.environ.get('PORT', 5000))