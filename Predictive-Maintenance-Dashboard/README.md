# Predictive Maintenance Dashboard with Real-Time Alerts

A runnable educational predictive-maintenance demo. It simulates industrial telemetry, trains a Random Forest binary classifier to estimate failure risk within the next 24 hours, serves predictions through FastAPI, displays live metrics in a browser dashboard, and sends webhook alerts above a configurable threshold.

## Architecture
Sensor simulator (5 metrics) -> FastAPI ingestion -> feature validation -> Random Forest model -> dashboard/API -> webhook alert.
The simulator is used instead of Kafka, which is explicitly allowed by the assignment. Docker Compose runs the API and simulator as separate containers.

## Sensor metrics
- temperature_c
- vibration_mm_s
- pressure_bar
- motor_current_a
- rpm

The demo model is trained on generated, labelled historical examples. Replace the synthetic dataset with validated plant history before real operational use.

## Run with Docker
1. Install Docker Desktop.
2. From this directory run: `docker compose up --build`
3. Open http://localhost:8000 for the dashboard.
4. API docs: http://localhost:8000/docs
5. Health check: http://localhost:8000/health

The simulator posts a new sensor reading every 2 seconds. Set `FAILURE_THRESHOLD` (default 0.70), `ALERT_WEBHOOK_URL` (optional), and `SIMULATOR_INTERVAL_SECONDS` in docker-compose.yml.

## API
- `GET /api/latest` latest sensor reading and prediction
- `GET /api/history?limit=100` recent readings
- `GET /api/summary` current state and alert count
- `POST /api/ingest` ingest a sensor reading and return prediction
- `GET /health` service health

Example POST:
```json
{
  "machine_id": "PRESS-01",
  "timestamp": "2026-12-12T08:00:00Z",
  "temperature_c": 91.2,
  "vibration_mm_s": 8.1,
  "pressure_bar": 5.8,
  "motor_current_a": 14.7,
  "rpm": 1420
}
```

## Model and target
The classifier predicts a binary label: failure within 24 hours (1) or no failure within 24 hours (0). Features are the five sensor metrics. The included training data is synthetic and is generated reproducibly in `app/model.py`; model metrics printed during training are for demonstration only, not evidence of industrial accuracy.

## Alerts
When probability is greater than or equal to `FAILURE_THRESHOLD`, the service logs an alert and POSTs JSON to `ALERT_WEBHOOK_URL` if configured. A webhook endpoint can be a Power Automate flow, n8n, or another alert receiver. No credentials are committed.

## Runbook
See [RUNBOOK.md](RUNBOOK.md) for deployment, configuration, verification, troubleshooting, and safety notes.

## Limitations
This is a demonstration using simulated data, not a validated safety system. Do not connect it to production equipment or use its predictions to trigger automatic shutdowns. Validate on representative, time-ordered, labelled plant data, monitor drift, and obtain engineering approval before operational deployment.
