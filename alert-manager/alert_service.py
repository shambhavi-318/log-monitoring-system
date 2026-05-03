import requests
import time
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, jsonify
from flask_cors import CORS
import threading
 
app = Flask(__name__)
CORS(app)
 
# Configure logging for this service
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] alert-manager: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)
 
# Configuration
LOKI_URL = 'http://loki:3100'
CHECK_INTERVAL = 30         # Check every 30 seconds
ERROR_THRESHOLD = 5         # Fire alert if more than 5 errors in window
ALERT_WINDOW_MINUTES = 5    # Look at last 5 minutes of logs
 
# In-memory alert state (shown on dashboard)
active_alerts = []
alert_history = []
 
def query_loki_errors(service_name, minutes_back=5):
    """
    Query Loki for error count in a given time window.
    Uses LogQL (Loki Query Language) - similar to PromQL.
    """
    # Calculate time range
    end_time = int(datetime.now().timestamp() * 1e9)  # nanoseconds
    start_time = int((datetime.now() - timedelta(minutes=minutes_back)).timestamp() * 1e9)
    
    # LogQL query: count errors for specific service
    # {service="web-service"} |= "ERROR" means:
    # - Select logs where label service=web-service
    # - Filter lines containing "ERROR"
    query = f'{{service="{service_name}"}} |= "ERROR"'
    
    params = {
        'query': query,
        'start': start_time,
        'end': end_time,
        'limit': 1000
    }
    
    try:
        response = requests.get(
            f'{LOKI_URL}/loki/api/v1/query_range',
            params=params,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            # Count total log lines returned
            total_errors = sum(
                len(stream.get('values', []))
                for stream in data.get('data', {}).get('result', [])
            )
            return total_errors
        else:
            logger.warning(f'Loki query failed | status={response.status_code} service={service_name}')
            return 0
            
    except requests.exceptions.RequestException as e:
        logger.error(f'Cannot reach Loki | error={str(e)}')
        return 0
 
def check_alerts():
    """Main alert checking loop - runs every CHECK_INTERVAL seconds."""
    global active_alerts                      # ← MOVE IT HERE, top of function
    services = ['web-service', 'auth-service', 'db-service']
    while True:
        logger.info(f'Running alert check | window={ALERT_WINDOW_MINUTES}min threshold={ERROR_THRESHOLD}')
        for service in services:
            error_count = query_loki_errors(service, ALERT_WINDOW_MINUTES)
            if error_count >= ERROR_THRESHOLD:
                alert = {
                    'id': f'alert_{service}_{int(time.time())}',
                    'service': service,
                    'severity': 'critical' if error_count > ERROR_THRESHOLD * 2 else 'warning',
                    'message': f'High error rate detected in {service}',
                    'error_count': error_count,
                    'threshold': ERROR_THRESHOLD,
                    'window_minutes': ALERT_WINDOW_MINUTES,
                    'fired_at': datetime.now().isoformat(),
                    'status': 'firing'
                }
                active_alerts.append(alert)
                alert_history.append(alert)
                logger.error(f'ALERT FIRED | service={service} errors={error_count} '
                             f'threshold={ERROR_THRESHOLD} severity={alert["severity"]}')
            else:
                active_alerts = [a for a in active_alerts if a['service'] != service]
                if error_count > 0:
                    logger.info(f'Alert check OK | service={service} errors={error_count} '
                                f'(below threshold of {ERROR_THRESHOLD})')
                else:
                    logger.info(f'Alert check OK | service={service} errors=0')
        time.sleep(CHECK_INTERVAL)
 
# Flask API endpoints for Grafana to query
 
@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'alert-manager'})
 
@app.route('/alerts/active')
def get_active_alerts():
    """Returns currently firing alerts."""
    return jsonify({'alerts': active_alerts, 'count': len(active_alerts)})
 
@app.route('/alerts/history')
def get_alert_history():
    """Returns last 100 alerts."""
    return jsonify({'alerts': alert_history[-100:], 'count': len(alert_history)})
 
@app.route('/metrics')
def get_metrics():
    """Returns current system metrics."""
    return jsonify({
        'active_alert_count': len(active_alerts),
        'total_alerts_fired': len(alert_history),
        'services_monitored': ['web-service', 'auth-service', 'db-service'],
        'check_interval_seconds': CHECK_INTERVAL,
        'error_threshold': ERROR_THRESHOLD
    })
 
if __name__ == '__main__':
    logger.info('Alert Manager Service starting...')
    logger.info(f'Config: check_interval={CHECK_INTERVAL}s threshold={ERROR_THRESHOLD} '
               f'window={ALERT_WINDOW_MINUTES}min')
    
    # Start alert checking in a background thread
    alert_thread = threading.Thread(target=check_alerts, daemon=True)
    alert_thread.start()
    logger.info('Alert checker thread started')
    
    # Start Flask API server
    app.run(host='0.0.0.0', port=5000, debug=False)
