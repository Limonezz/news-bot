import asyncio
import os
import sys
import pytz
from datetime import datetime, time
import logging
import sqlite3
from telethon import TelegramClient

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from dotenv import load_dotenv
load_dotenv()

API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
BOT_TOKEN = os.getenv('BOT_TOKEN')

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

def init_db():
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS parsed_posts (post_id TEXT PRIMARY KEY, channel TEXT, text TEXT)')
    return conn

def is_post_sent(conn, post_id):
    cursor = conn.cursor()
    cursor.execute("SELECT post_id FROM parsed_posts WHERE post_id = ?", (post_id,))
    return cursor.fetchone() is not None

def mark_post_as_sent(conn, post_id, channel, text):
    cursor = conn.cursor()
    cursor.execute("INSERT INTO parsed_posts (post_id, channel, text) VALUES (?, ?, ?)", (post_id, channel, text))
    conn.commit()

def generate_post_id(channel_name, message_id):
    return f"{channel_name}_{message_id}"

def load_subscribers():
    try:
        with open(SUBSCRIBERS_FILE, 'r') as f:
            return [int(line.strip()) for line in f if line.strip()]
    except FileNotFoundError:
        return []

async def parse_channel(client, channel_name, conn):
    try:
        logger.info(f"🔍 Парсим канал: {channel_name}")
        messages = await client.get_messages(channel_name, limit=5)
        new_posts = []
        
        for message in messages:
            if not message.text:
                continue
            
            post_id = generate_post_id(channel_name, message.id)
            
            if not is_post_sent(conn, post_id):
                post_text = message.text.strip()[:1000]
                formatted_post = f"📢 {channel_name}\n\n{post_text}"
                
                new_posts.append({
                    'text': formatted_post,
                    'post_id': post_id,
                    'channel': channel_name
                })
                
                mark_post_as_sent(conn, post_id, channel_name, message.text)
                
                if len(new_posts) >= 2:
                    break
        
        return new_posts
        
    except Exception as e:
        logger.error(f"❌ Ошибка парсинга {channel_name}: {e}")
        return []

async def send_news_to_user(client, user_id, posts):
    if not posts:
        return
    
    for post in posts:
        try:
            await client.send_message(user_id, post['text'])
            await asyncio.sleep(1)
        except Exception as e:
            logger.error(f"❌ Ошибка отправки: {e}")

async def send_news_to_all_subscribers(client):
    subscribers = load_subscribers()
    if not subscribers:
        return
    
    db_conn = init_db()
    all_news = []
    
    for channel in CHANNELS:
        try:
            channel_news = await parse_channel(client, channel, db_conn)
            all_news.extend(channel_news)
            await asyncio.sleep(1)
        except Exception as e:
            logger.error(f"❌ Ошибка канала {channel}: {e}")
    
    for user_id in subscribers:
        try:
            await send_news_to_user(client, user_id, all_news)
        except Exception as e:
            logger.error(f"❌ Ошибка пользователю {user_id}: {e}")

async def run_news_task():
    logger.info("🕒 Запускаем рассылку")
    client = TelegramClient('news_scheduler_session', API_ID, API_HASH)
    
    try:
        await client.start(bot_token=BOT_TOKEN)
        await send_news_to_all_subscribers(client)
    except Exception as e:
        logger.error(f"💥 Ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(run_news_task())