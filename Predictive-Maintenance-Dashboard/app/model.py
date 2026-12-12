import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

FEATURES = ["temperature_c", "vibration_mm_s", "pressure_bar", "motor_current_a", "rpm"]
MODEL_PATH = os.getenv("MODEL_PATH", "model.joblib")

def synthetic_history(n=12000, seed=42):
    rng = np.random.default_rng(seed)
    temp = rng.normal(75, 12, n).clip(35, 125)
    vibration = rng.normal(4.0, 1.8, n).clip(0.2, 14)
    pressure = rng.normal(6.5, 1.0, n).clip(2, 11)
    current = rng.normal(11, 2.5, n).clip(3, 22)
    rpm = rng.normal(1500, 180, n).clip(700, 2200)
    # Synthetic label rule with noise; replace with actual 24-hour failure labels.
    risk = (temp > 95).astype(float)*0.30 + (vibration > 7).astype(float)*0.35
    risk += (pressure < 4.8).astype(float)*0.18 + (current > 16).astype(float)*0.12
    risk += (rpm < 1150).astype(float)*0.10 + rng.normal(0, 0.12, n)
    y = (risk > 0.38).astype(int)
    X = np.column_stack([temp, vibration, pressure, current, rpm])
    return X, y

def load_or_train():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    X, y = synthetic_history()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=180, max_depth=12, min_samples_leaf=3,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    model.fit(X_train, y_train)
    print("Synthetic holdout report (illustrative only):")
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    joblib.dump(model, MODEL_PATH)
    return model

def predict_failure(model, values):
    row = np.array([[float(values[name]) for name in FEATURES]])
    return float(model.predict_proba(row)[0][1])
