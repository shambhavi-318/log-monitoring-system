import logging
import time
import random
import os

log_dir = '/var/log/services'
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] db-service: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(f'{log_dir}/db-service.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

tables = ['users', 'orders', 'products', 'sessions']
operations = ['SELECT', 'INSERT', 'UPDATE', 'DELETE']

def generate_log():
    table = random.choice(tables)
    op = random.choice(operations)
    query_time = random.randint(1, 5000)

    if query_time > 3000:
        logger.error(f'Query timeout | table={table} op={op} time={query_time}ms')
    elif query_time > 1000:
        logger.warning(f'Slow query | table={table} op={op} time={query_time}ms')
    else:
        logger.info(f'Query OK | table={table} op={op} time={query_time}ms')

if __name__ == '__main__':
    logger.info('DB Service started | pool_size=100')
    count = 0
    while True:
        generate_log()
        count += 1
        if count % 40 == 0:
            logger.error('CRITICAL: Primary database node down')
        time.sleep(random.uniform(0.3, 1.5))