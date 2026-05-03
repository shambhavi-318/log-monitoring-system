FROM python:3.11-slim
 
WORKDIR /app
 
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
 
COPY alert_service.py .
 
# Expose port 5000 so Grafana can query our API
EXPOSE 5000
 
CMD ["python", "alert_service.py"]
