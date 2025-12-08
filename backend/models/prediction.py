from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, Any, Optional


class Prediction(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    prediction_for: datetime  # Для какого времени прогноз
    has_anomaly: bool
    anomaly_type: str = None  # "temperature", "ph", "dissolved_oxygen", "ammonia"
    predicted_values: Dict[str, float]  # Прогнозируемые значения
    confidence: float  # Уверенность модели
    severity_level: Optional[str] = None  # "normal", "warning", "critical"
    threshold_violations: Optional[Dict[str, str]] = None  # Параметр -> уровень нарушения

    class Config:
        populate_by_name = True


class PredictionResponse(BaseModel):
    id: str
    user_id: str
    timestamp: datetime
    prediction_for: datetime
    has_anomaly: bool
    anomaly_type: str = None
    predicted_values: Dict[str, float]
    confidence: float
    severity_level: Optional[str] = None
    threshold_violations: Optional[Dict[str, str]] = None

    class Config:
        from_attributes = True
