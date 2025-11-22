from pydantic import BaseModel, Field
from datetime import datetime
from typing import Dict, Any


class Alert(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    alert_type: str  # "anomaly_detected", "threshold_exceeded"
    severity: str  # "low", "medium", "high", "critical"
    message: str
    details: Dict[str, Any]
    is_read: bool = False

    class Config:
        populate_by_name = True


class AlertResponse(BaseModel):
    id: str
    user_id: str
    timestamp: datetime
    alert_type: str
    severity: str
    message: str
    details: Dict[str, Any]
    is_read: bool

    class Config:
        from_attributes = True
