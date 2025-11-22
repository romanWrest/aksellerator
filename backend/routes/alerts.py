from fastapi import APIRouter, HTTPException, status, Depends
from models import AlertResponse
from auth import get_current_user
from database import get_database
from datetime import datetime, timedelta
from typing import List
from bson import ObjectId

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    hours: int = 24,
    limit: int = 100,
    unread_only: bool = False,
    current_user_id: str = Depends(get_current_user)
):
    """Получение алертов за последние N часов"""
    db = get_database()
    alerts_collection = db["alerts"]

    time_threshold = datetime.utcnow() - timedelta(hours=hours)

    query = {
        "user_id": current_user_id,
        "timestamp": {"$gte": time_threshold}
    }

    if unread_only:
        query["is_read"] = False

    cursor = alerts_collection.find(query).sort("timestamp", -1).limit(limit)

    alerts_list = []
    async for doc in cursor:
        alerts_list.append(AlertResponse(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            timestamp=doc["timestamp"],
            alert_type=doc["alert_type"],
            severity=doc["severity"],
            message=doc["message"],
            details=doc["details"],
            is_read=doc.get("is_read", False)
        ))

    return alerts_list


@router.patch("/{alert_id}/read", response_model=AlertResponse)
async def mark_alert_as_read(
    alert_id: str,
    current_user_id: str = Depends(get_current_user)
):
    """Пометить алерт как прочитанный"""
    db = get_database()
    alerts_collection = db["alerts"]

    result = await alerts_collection.update_one(
        {"_id": ObjectId(alert_id), "user_id": current_user_id},
        {"$set": {"is_read": True}}
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Алерт не найден"
        )

    doc = await alerts_collection.find_one({"_id": ObjectId(alert_id)})

    return AlertResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        timestamp=doc["timestamp"],
        alert_type=doc["alert_type"],
        severity=doc["severity"],
        message=doc["message"],
        details=doc["details"],
        is_read=doc.get("is_read", False)
    )


@router.delete("/{alert_id}")
async def delete_alert(
    alert_id: str,
    current_user_id: str = Depends(get_current_user)
):
    """Удаление алерта"""
    db = get_database()
    alerts_collection = db["alerts"]

    result = await alerts_collection.delete_one(
        {"_id": ObjectId(alert_id), "user_id": current_user_id}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Алерт не найден"
        )

    return {"message": "Алерт удален"}
