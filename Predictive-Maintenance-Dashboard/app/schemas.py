from datetime import datetime, timezone
from pydantic import BaseModel, Field

class SensorReading(BaseModel):
    machine_id: str = Field(default="PRESS-01", min_length=1, max_length=64)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    temperature_c: float = Field(ge=-40, le=250)
    vibration_mm_s: float = Field(ge=0, le=100)
    pressure_bar: float = Field(ge=0, le=50)
    motor_current_a: float = Field(ge=0, le=200)
    rpm: float = Field(ge=0, le=10000)
