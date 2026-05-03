# Docker Log Monitoring System

A production-grade containerized log monitoring and alerting system 
built with Docker, Grafana Loki, Promtail, and Python Flask.

## Architecture
- **web-service** — Simulates web server logs
- **auth-service** — Simulates authentication logs  
- **db-service** — Simulates database logs
- **Promtail** — Log collection and shipping
- **Loki** — Log storage and indexing
- **Alert Manager** — Custom Python Flask alert detection
- **Grafana** — Real-time visualization dashboard

## Tech Stack
- Docker & Docker Compose
- Python (Flask)
- Grafana Loki
- Promtail
- Grafana

## How to Run
```bash
docker compose up -d
```

- Grafana: http://localhost:3000 (admin/admin123)
- Alert Manager: http://localhost:5000
- Loki: http://localhost:3100

## B.Tech CS Project — Container Based Application Development
