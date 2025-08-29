import asyncio
import sqlite3
import os
from datetime import datetime
import pytz
from telethon import TelegramClient, events
import logging
import os
from dotenv import load_dotenv

# ===== ЗАГРУЖАЕМ СЕКРЕТЫ ИЗ ФАЙЛА .env =====
load_dotenv()
API_ID = os.getenv('24826804')
API_HASH = os.getenv('048e59c243cce6ff788a7da214bf8119')
BOT_TOKEN = os.getenv('7597923417:AAEyZvTyyrPFQDz1o1qURDeCEoBFc0fMWaY')

CHANNELS = [
    'gubernator_46', 'kursk_info46', 'Alekhin_Telega', 'rian_ru',
    'kursk_ak46', 'zhest_kursk_146', 'novosti_efir', 'kursk_tipich',
    'seymkursk', 'kursk_smi', 'kursk_russia', 'belgorod01', 'kurskadm',
    'Avtokadr46', 'kurskbomond', 'prigranichie_radar1', 'grohot_pgr',
    'kursk_nasv', 'mchs_46', 'patriot046', 'kursk_now', 'Hinshtein',
    'incidentkursk', 'zhest_belgorod', 'Pogoda_Kursk', 'pb_032',
    'tipicl32', 'bryansk_smi'
]

SUBSCRIBERS_FILE = 'subscribers.txt'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_subscribers():
    try:
        with open(SUBSCRIBERS_FILE, 'r') as f:
            return [int(line.strip()) for line in f if line.strip()]
    except FileNotFoundError:
        return []

def save_subscribers(subscribers):
    with open(SUBSCRIBERS_FILE, 'w') as f:
        for user_id in subscribers:
            f.write(f"{user_id}\n")

def add_subscriber(user_id):
    subscribers = load_subscribers()
    if user_id not in subscribers:
        subscribers.append(user_id)
        save_subscribers(subscribers)
        logger.info(f"✅ Новый подписчик: {user_id}")
    return subscribers

def remove_subscriber(user_id):
    subscribers = load_subscribers()
    if user_id in subscribers:
        subscribers.remove(user_id)
        save_subscribers(subscribers)
        logger.info(f"❌ Отписался: {user_id}")
    return subscribers

async def main():
    client = TelegramClient('news_bot_session', API_ID, API_HASH)
    
    @client.on(events.NewMessage(pattern='/start'))
    async def start_handler(event):
        user_id = event.chat_id
        add_subscriber(user_id)
        await event.reply("🎉 Вы подписались на новости!")
    
    @client.on(events.NewMessage(pattern='/stop'))
    async def stop_handler(event):
        user_id = event.chat_id
        remove_subscriber(user_id)
        await event.reply("❌ Вы отписались от новостей")
    
    @client.on(events.NewMessage(pattern='/stats'))
    async def stats_handler(event):
        subscribers = load_subscribers()
        await event.reply(f"📊 Подписчиков: {len(subscribers)}")
    
    try:
        await client.start(bot_token=BOT_TOKEN)
        logger.info("✅ Бот запущен")
        await client.run_until_disconnected()
    except Exception as e:
        logger.error(f"💥 Ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())