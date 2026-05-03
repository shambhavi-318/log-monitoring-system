import logging
import time
import random
import os
from datetime import datetime
 
# Configure logging to write to file AND console
log_dir = '/var/log/services'
os.makedirs(log_dir, exist_ok=True)
 
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] web-service: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        # Write to file (Promtail will read this)
        logging.FileHandler(f'{log_dir}/web-service.log'),
        # Also print to console (visible in docker logs)
        logging.StreamHandler()
    ]
)
 
logger = logging.getLogger(__name__)
 
# Simulate realistic web server events
def generate_web_log():
    endpoints = ['/home', '/about', '/products', '/cart', '/checkout', '/api/users']
    methods = ['GET', 'POST', 'PUT', 'DELETE']
    user_ids = [f'user_{i}' for i in range(1, 50)]
    ips = ['192.168.1.10', '10.0.0.5', '172.16.0.100', '203.0.113.42']
    
    endpoint = random.choice(endpoints)
    method = random.choice(methods)
    user = random.choice(user_ids)
    ip = random.choice(ips)
    response_time = random.randint(50, 2000)  # milliseconds
    
    # Determine log level based on response time
    if response_time > 1500:
        # Slow response = WARNING
        logger.warning(f'Slow response detected | endpoint={endpoint} method={method} '
                      f'response_time={response_time}ms user={user} ip={ip}')
    elif random.random() < 0.08:
        # 8% chance of error
        error_types = ['404 Not Found', '500 Internal Server Error', '503 Service Unavailable']
        error = random.choice(error_types)
        logger.error(f'HTTP Error | {error} | endpoint={endpoint} method={method} '
                    f'user={user} ip={ip} response_time={response_time}ms')
    else:
        # Normal successful request
        status = random.choice([200, 201, 204])
        logger.info(f'Request processed | {status} OK | endpoint={endpoint} '
                   f'method={method} user={user} ip={ip} response_time={response_time}ms')
 
if __name__ == '__main__':
    logger.info('Web Service started successfully | version=1.0.0')
    logger.info('Listening for requests | port=8001')
    
    iteration = 0
    while True:
        generate_web_log()
        iteration += 1
        
        # Every 30 iterations, simulate a burst of errors (for demo purposes)
        if iteration % 30 == 0:
            logger.error('CRITICAL: Database connection pool exhausted | pool_size=10 active=10')
            logger.error('CRITICAL: Response queue overflow | queue_size=1000 dropped=50')
        
        time.sleep(random.uniform(0.5, 2.0))  # Random interval between logs
