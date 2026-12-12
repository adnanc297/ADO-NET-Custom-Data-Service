# Deployment Runbook

## Prerequisites
- Docker Desktop with Docker Compose
- Available local port 8000
- Optional HTTPS webhook receiver for notifications

## Deploy
1. Clone the repository and enter `Predictive-Maintenance-Dashboard`.
2. Review `docker-compose.yml`; set `FAILURE_THRESHOLD` (0.0-1.0), `SIMULATOR_INTERVAL_SECONDS`, and optional `ALERT_WEBHOOK_URL`.
3. Run `docker compose up --build -d`.
4. Confirm `http://localhost:8000/health` returns `{"status":"ok"}`.
5. Open `http://localhost:8000` and confirm live readings change.
6. Inspect logs with `docker compose logs -f api simulator`.

## Operate
- View latest prediction at `/api/latest`.
- Review recent data at `/api/history`.
- Check alert count at `/api/summary`.
- A reading whose probability meets/exceeds the configured threshold creates a logged alert and sends a webhook request when configured.

## Stop / update
- Stop: `docker compose down`
- Rebuild after code/config changes: `docker compose up --build -d`
- Logs: `docker compose logs --tail=200 api`

## Troubleshooting
- Port conflict: change host mapping from `8000:8000`.
- No readings: check simulator logs and API health.
- Webhook failures: verify URL, network access, and receiver response; prediction ingestion remains available.
- Model startup failure: check Python package installation and scikit-learn compatibility.

## Production hardening checklist
- Replace synthetic training data with approved, time-ordered historical labels.
- Evaluate precision, recall, F1, ROC-AUC, PR-AUC, calibration, and false-negative cost on a held-out time period.
- Add authentication, TLS, secrets management, durable storage, retries/queueing, observability, access control, and rate limiting.
- Establish drift monitoring, retraining approval, model versioning, alert deduplication, and a human maintenance review process.
- Never use this demo as a safety interlock or automatic shutdown controller.
