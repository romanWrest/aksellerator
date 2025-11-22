from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class SensorDataBase(BaseModel):
    temperature: float = Field(..., ge=-10, le=50, description="Температура воды в °C")
    ph: float = Field(..., ge=0, le=14, description="pH уровень")
    dissolved_oxygen: float = Field(..., ge=0, le=20, description="Растворенный кислород в мг/л")
    ammonia: float = Field(..., ge=0, le=10, description="Аммиак в мг/л")


class SensorDataCreate(SensorDataBase):
    user_id: Optional[str] = None
    timestamp: Optional[datetime] = None


class SensorData(SensorDataBase):
    id: str = Field(alias="_id")
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


class SensorDataResponse(SensorDataBase):
    id: str
    user_id: str
    timestamp: datetime

    class Config:
        from_attributes = True
