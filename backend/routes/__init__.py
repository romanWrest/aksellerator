from .auth import router as auth_router
from .sensor_data import router as sensor_data_router
from .predictions import router as predictions_router
from .alerts import router as alerts_router
from .thresholds import router as thresholds_router

__all__ = ["auth_router", "sensor_data_router", "predictions_router", "alerts_router", "thresholds_router"]
