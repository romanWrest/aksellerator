from fastapi import APIRouter, HTTPException, status, Depends
from models import PredictionResponse
from auth import get_current_user
from database import get_database
from datetime import datetime, timedelta
from typing import List
from bson import ObjectId

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/", response_model=List[PredictionResponse])
async def get_predictions(
    hours: int = 24,
    limit: int = 100,
    current_user_id: str = Depends(get_current_user)
):
    """Получение прогнозов за последние N часов"""
    db = get_database()
    predictions_collection = db["predictions"]

    time_threshold = datetime.utcnow() - timedelta(hours=hours)

    cursor = predictions_collection.find({
        "user_id": current_user_id,
        "timestamp": {"$gte": time_threshold}
    }).sort("timestamp", -1).limit(limit)

    predictions_list = []
    async for doc in cursor:
        predictions_list.append(PredictionResponse(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            timestamp=doc["timestamp"],
            prediction_for=doc["prediction_for"],
            has_anomaly=doc["has_anomaly"],
            anomaly_type=doc.get("anomaly_type"),
            predicted_values=doc["predicted_values"],
            confidence=doc["confidence"]
        ))

    return predictions_list


@router.get("/latest", response_model=PredictionResponse)
async def get_latest_prediction(current_user_id: str = Depends(get_current_user)):
    """Получение последнего прогноза"""
    db = get_database()
    predictions_collection = db["predictions"]

    doc = await predictions_collection.find_one(
        {"user_id": current_user_id},
        sort=[("timestamp", -1)]
    )

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Прогнозы не найдены"
        )

    return PredictionResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        timestamp=doc["timestamp"],
        prediction_for=doc["prediction_for"],
        has_anomaly=doc["has_anomaly"],
        anomaly_type=doc.get("anomaly_type"),
        predicted_values=doc["predicted_values"],
        confidence=doc["confidence"]
    )


@router.get("/anomalies", response_model=List[PredictionResponse])
async def get_anomalies(
    hours: int = 24,
    limit: int = 100,
    current_user_id: str = Depends(get_current_user)
):
    """Получение только аномальных прогнозов"""
    db = get_database()
    predictions_collection = db["predictions"]

    time_threshold = datetime.utcnow() - timedelta(hours=hours)

    cursor = predictions_collection.find({
        "user_id": current_user_id,
        "timestamp": {"$gte": time_threshold},
        "has_anomaly": True
    }).sort("timestamp", -1).limit(limit)

    anomalies_list = []
    async for doc in cursor:
        anomalies_list.append(PredictionResponse(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            timestamp=doc["timestamp"],
            prediction_for=doc["prediction_for"],
            has_anomaly=doc["has_anomaly"],
            anomaly_type=doc.get("anomaly_type"),
            predicted_values=doc["predicted_values"],
            confidence=doc["confidence"]
        ))

    return anomalies_list
