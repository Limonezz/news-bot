import os
import pytz
from datetime import datetime, time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def should_run_now():
    moscow_tz = pytz.timezone('Europe/Moscow')
    current_time = datetime.now(moscow_tz)
    
    target_times = [time(9, 0), time(13, 0), time(19, 0)]
    current_time_only = current_time.time()
    
    for target_time in target_times:
        if (current_time_only.hour == target_time.hour and 
            current_time_only.minute == target_time.minute):
            return True
    
    return False

if __name__ == '__main__':
    if should_run_now():
        logger.info("🚀 Запускаем рассылку по расписанию")
        os.system('python scheduler.py')
    else:
        logger.info("⏰ Не время для рассылки")