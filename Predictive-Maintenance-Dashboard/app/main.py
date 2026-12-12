import os
import logging
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
import requests
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.model import load_or_train, predict_failure
from app.schemas import SensorReading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("maintenance")
THRESHOLD = float(os.getenv("FAILURE_THRESHOLD", "0.70"))
WEBHOOK_URL = os.getenv("ALERT_WEBHOOK_URL", "").strip()
MODEL = load_or_train()
HISTORY = deque(maxlen=500)
ALERTS = deque(maxlen=100)
app = FastAPI(title="Predictive Maintenance API", version="1.0.0")
app.mount("/static", StaticFiles(directory="dashboard"), name="static")

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return Path("dashboard/index.html").read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": MODEL is not None}

def evaluate(reading: SensorReading):
    data = reading.model_dump(mode="json")
    probability = predict_failure(MODEL, data)
    alert = probability >= THRESHOLD
    result = {**data, "failure_probability": round(probability, 4),
              "threshold": THRESHOLD, "alert": alert,
              "received_at": datetime.now(timezone.utc).isoformat()}
    HISTORY.appendleft(result)
    if alert:
        ALERTS.appendleft(result)
        logger.warning("PREDICTIVE MAINTENANCE ALERT %s probability=%.3f",
                       reading.machine_id, probability)
        if WEBHOOK_URL:
            try:
                response = requests.post(WEBHOOK_URL, json=result, timeout=4)
                response.raise_for_status()
            except requests.RequestException as exc:
                logger.error("Webhook delivery failed: %s", exc)
    return result

@app.post("/api/ingest")
def ingest(reading: SensorReading):
    return evaluate(reading)

@app.get("/api/latest")
def latest():
    return HISTORY[0] if HISTORY else {"message": "Waiting for first sensor reading"}

@app.get("/api/history")
def history(limit: int = 100):
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 500")
    return list(HISTORY)[:limit]

@app.get("/api/summary")
def summary():
    latest_reading = HISTORY[0] if HISTORY else None
    return {"readings": len(HISTORY), "alerts": len(ALERTS),
            "threshold": THRESHOLD, "latest": latest_reading,
            "status": "ALERT" if latest_reading and latest_reading["alert"] else "NORMAL"}

