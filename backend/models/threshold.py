from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ThresholdScale(BaseModel):
    """Шкала порогов для одного параметра"""
    min_normal: float = Field(..., description="Минимальное нормальное значение")
    max_normal: float = Field(..., description="Максимальное нормальное значение")
    min_warning: float = Field(..., description="Минимальное предупреждающее значение")
    max_warning: float = Field(..., description="Максимальное предупреждающее значение")
    min_critical: float = Field(..., description="Минимальное критическое значение")
    max_critical: float = Field(..., description="Максимальное критическое значение")


class UserThresholdsBase(BaseModel):
    """Базовая модель пользовательских порогов"""
    temperature: ThresholdScale = Field(
        default=ThresholdScale(
            min_normal=20.0, max_normal=28.0,
            min_warning=15.0, max_warning=32.0,
            min_critical=10.0, max_critical=40.0
        ),
        description="Пороги для температуры (°C)"
    )
    ph: ThresholdScale = Field(
        default=ThresholdScale(
            min_normal=6.5, max_normal=8.5,
            min_warning=6.0, max_warning=9.0,
            min_critical=5.5, max_critical=9.5
        ),
        description="Пороги для pH"
    )
    dissolved_oxygen: ThresholdScale = Field(
        default=ThresholdScale(
            min_normal=5.0, max_normal=20.0,
            min_warning=3.0, max_warning=20.0,
            min_critical=2.0, max_critical=20.0
        ),
        description="Пороги для растворенного кислорода (мг/л)"
    )
    ammonia: ThresholdScale = Field(
        default=ThresholdScale(
            min_normal=0.0, max_normal=0.5,
            min_warning=0.0, max_warning=1.0,
            min_critical=0.0, max_critical=2.0
        ),
        description="Пороги для аммиака (мг/л)"
    )


class UserThresholdsCreate(UserThresholdsBase):
    """Модель для создания порогов"""
    user_id: Optional[str] = None


class UserThresholdsUpdate(BaseModel):
    """Модель для обновления порогов (все поля опциональны)"""
    temperature: Optional[ThresholdScale] = None
    ph: Optional[ThresholdScale] = None
    dissolved_oxygen: Optional[ThresholdScale] = None
    ammonia: Optional[ThresholdScale] = None


class UserThresholds(UserThresholdsBase):
    """Полная модель порогов пользователя"""
    id: str = Field(alias="_id")
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


class UserThresholdsResponse(UserThresholdsBase):
    """Ответ с порогами пользователя"""
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
