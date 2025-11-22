from fastapi import APIRouter, HTTPException, status, Depends
from models import SensorDataCreate, SensorDataResponse
from auth import get_current_user
from database import get_database
from datetime import datetime, timedelta
from typing import List
from bson import ObjectId

router = APIRouter(prefix="/sensor-data", tags=["sensor_data"])


@router.post("/ingest", response_model=SensorDataResponse, status_code=status.HTTP_201_CREATED)
async def ingest_data(data: SensorDataCreate, current_user_id: str = Depends(get_current_user)):
    """Добавление данных от сенсоров"""
    db = get_database()
    sensor_data_collection = db["sensor_data"]

    sensor_dict = {
        "user_id": current_user_id,
        "temperature": data.temperature,
        "ph": data.ph,
        "dissolved_oxygen": data.dissolved_oxygen,
        "ammonia": data.ammonia,
        "timestamp": data.timestamp if data.timestamp else datetime.utcnow()
    }

    result = await sensor_data_collection.insert_one(sensor_dict)

    # Триггер для ML прогноза (будет реализован позже)
    from ml.predictor import trigger_prediction
    await trigger_prediction(current_user_id)

    return SensorDataResponse(
        id=str(result.inserted_id),
        user_id=current_user_id,
        temperature=sensor_dict["temperature"],
        ph=sensor_dict["ph"],
        dissolved_oxygen=sensor_dict["dissolved_oxygen"],
        ammonia=sensor_dict["ammonia"],
        timestamp=sensor_dict["timestamp"]
    )


@router.get("/", response_model=List[SensorDataResponse])
async def get_sensor_data(
    hours: int = 24,
    limit: int = 1000,
    current_user_id: str = Depends(get_current_user)
):
    """Получение данных сенсоров за последние N часов"""
    db = get_database()
    sensor_data_collection = db["sensor_data"]

    time_threshold = datetime.utcnow() - timedelta(hours=hours)

    cursor = sensor_data_collection.find({
        "user_id": current_user_id,
        "timestamp": {"$gte": time_threshold}
    }).sort("timestamp", -1).limit(limit)

    data_list = []
    async for doc in cursor:
        data_list.append(SensorDataResponse(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            temperature=doc["temperature"],
            ph=doc["ph"],
            dissolved_oxygen=doc["dissolved_oxygen"],
            ammonia=doc["ammonia"],
            timestamp=doc["timestamp"]
        ))

    return data_list


@router.get("/latest", response_model=SensorDataResponse)
async def get_latest_data(current_user_id: str = Depends(get_current_user)):
    """Получение последних данных"""
    db = get_database()
    sensor_data_collection = db["sensor_data"]

    doc = await sensor_data_collection.find_one(
        {"user_id": current_user_id},
        sort=[("timestamp", -1)]
    )

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Данные не найдены"
        )

    return SensorDataResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        temperature=doc["temperature"],
        ph=doc["ph"],
        dissolved_oxygen=doc["dissolved_oxygen"],
        ammonia=doc["ammonia"],
        timestamp=doc["timestamp"]
    )
