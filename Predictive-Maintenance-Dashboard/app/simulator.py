import os
import random
import time
from datetime import datetime, timezone
import requests

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
INTERVAL = max(1, float(os.getenv("SIMULATOR_INTERVAL_SECONDS", "2")))

def generate():
    # Occasional degradation episodes make the dashboard demonstrate alert transitions.
    degraded = random.random() < 0.18
    return {
        "machine_id": "PRESS-01",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature_c": round(random.uniform(94, 112) if degraded else random.uniform(60, 88), 2),
        "vibration_mm_s": round(random.uniform(7, 11) if degraded else random.uniform(1, 5.5), 2),
        "pressure_bar": round(random.uniform(3.5, 5.2) if degraded else random.uniform(5.5, 8), 2),
        "motor_current_a": round(random.uniform(15, 19) if degraded else random.uniform(7, 14), 2),
        "rpm": round(random.uniform(900, 1250) if degraded else random.uniform(1350, 1750), 2)
    }

if __name__ == "__main__":
    while True:
        try:
            response = requests.post(API_URL + "/api/ingest", json=generate(), timeout=5)
            response.raise_for_status()
            print(response.json(), flush=True)
        except requests.RequestException as exc:
            print(f"Simulator could not reach API: {exc}", flush=True)
        time.sleep(INTERVAL)
