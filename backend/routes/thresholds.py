from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from datetime import datetime

from models import (
    UserThresholds,
    UserThresholdsCreate,
    UserThresholdsUpdate,
    UserThresholdsResponse
)
from auth.jwt_handler import get_current_user
from database import get_database

router = APIRouter(prefix="/thresholds", tags=["thresholds"])


@router.get("/", response_model=UserThresholdsResponse)
async def get_user_thresholds(
    current_user: dict = Depends(get_current_user),
    db=Depends(get_database)
):
    """
    Получить пороги текущего пользователя.
    Если порогов нет, создаются значения по умолчанию.
    """
    user_id = current_user["_id"]

    # Поиск существующих порогов
    thresholds = await db.user_thresholds.find_one({"user_id": user_id})

    if not thresholds:
        # Создание порогов по умолчанию
        default_thresholds = UserThresholdsCreate(user_id=user_id)
        threshold_dict = default_thresholds.model_dump()
        threshold_dict["user_id"] = user_id
        threshold_dict["created_at"] = datetime.utcnow()
        threshold_dict["updated_at"] = datetime.utcnow()

        result = await db.user_thresholds.insert_one(threshold_dict)
        threshold_dict["_id"] = str(result.inserted_id)
        thresholds = threshold_dict
    else:
        thresholds["_id"] = str(thresholds["_id"])

    return UserThresholdsResponse(
        id=thresholds["_id"],
        user_id=thresholds["user_id"],
        temperature=thresholds.get("temperature"),
        ph=thresholds.get("ph"),
        dissolved_oxygen=thresholds.get("dissolved_oxygen"),
        ammonia=thresholds.get("ammonia"),
        created_at=thresholds["created_at"],
        updated_at=thresholds["updated_at"]
    )


@router.put("/", response_model=UserThresholdsResponse)
async def update_user_thresholds(
    thresholds_update: UserThresholdsUpdate,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_database)
):
    """
    Обновить пороги пользователя.
    Можно обновлять как все параметры, так и отдельные.
    """
    user_id = current_user["_id"]

    # Получение текущих порогов
    existing_thresholds = await db.user_thresholds.find_one({"user_id": user_id})

    # Подготовка данных для обновления
    update_data = thresholds_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()

    if not existing_thresholds:
        # Создание новых порогов с обновлениями
        default_thresholds = UserThresholdsCreate(user_id=user_id)
        threshold_dict = default_thresholds.model_dump()
        threshold_dict.update(update_data)
        threshold_dict["user_id"] = user_id
        threshold_dict["created_at"] = datetime.utcnow()

        result = await db.user_thresholds.insert_one(threshold_dict)
        threshold_dict["_id"] = str(result.inserted_id)
        thresholds = threshold_dict
    else:
        # Обновление существующих порогов
        await db.user_thresholds.update_one(
            {"user_id": user_id},
            {"$set": update_data}
        )

        thresholds = await db.user_thresholds.find_one({"user_id": user_id})
        thresholds["_id"] = str(thresholds["_id"])

    return UserThresholdsResponse(
        id=thresholds["_id"],
        user_id=thresholds["user_id"],
        temperature=thresholds.get("temperature"),
        ph=thresholds.get("ph"),
        dissolved_oxygen=thresholds.get("dissolved_oxygen"),
        ammonia=thresholds.get("ammonia"),
        created_at=thresholds["created_at"],
        updated_at=thresholds["updated_at"]
    )


@router.post("/reset", response_model=UserThresholdsResponse)
async def reset_user_thresholds(
    current_user: dict = Depends(get_current_user),
    db=Depends(get_database)
):
    """
    Сбросить пороги пользователя на значения по умолчанию.
    """
    user_id = current_user["_id"]

    # Создание порогов по умолчанию
    default_thresholds = UserThresholdsCreate(user_id=user_id)
    threshold_dict = default_thresholds.model_dump()
    threshold_dict["user_id"] = user_id
    threshold_dict["created_at"] = datetime.utcnow()
    threshold_dict["updated_at"] = datetime.utcnow()

    # Удаление старых и создание новых
    await db.user_thresholds.delete_one({"user_id": user_id})
    result = await db.user_thresholds.insert_one(threshold_dict)
    threshold_dict["_id"] = str(result.inserted_id)

    return UserThresholdsResponse(
        id=threshold_dict["_id"],
        user_id=threshold_dict["user_id"],
        temperature=threshold_dict.get("temperature"),
        ph=threshold_dict.get("ph"),
        dissolved_oxygen=threshold_dict.get("dissolved_oxygen"),
        ammonia=threshold_dict.get("ammonia"),
        created_at=threshold_dict["created_at"],
        updated_at=threshold_dict["updated_at"]
    )
