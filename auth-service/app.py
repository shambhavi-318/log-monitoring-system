import logging
import time
import random
import os

log_dir = '/var/log/services'
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] auth-service: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(f'{log_dir}/auth-service.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

users = ['alice', 'bob', 'charlie', 'diana', 'eve']
ips = ['192.168.1.10', '10.0.0.5', '10.0.0.254']

def generate_log():
    user = random.choice(users)
    ip = random.choice(ips)
    event = random.choices(
        ['login_success', 'login_fail', 'logout'],
        weights=[60, 20, 20]
    )[0]

    if event == 'login_success':
        logger.info(f'Login successful | user={user} ip={ip}')
    elif event == 'login_fail':
        count = random.randint(1, 8)
        if count >= 5:
            logger.error(f'Brute force detected | user={user} ip={ip} attempts={count}')
        else:
            logger.warning(f'Login failed | user={user} ip={ip} attempts={count}')
    else:
        logger.info(f'User logged out | user={user} ip={ip}')

if __name__ == '__main__':
    logger.info('Auth Service started')
    count = 0
    while True:
        generate_log()
        count += 1
        if count % 25 == 0:
            logger.error('CRITICAL: Auth database unreachable')
        time.sleep(random.uniform(1.0, 3.0))