import numpy as np
import joblib
from datetime import datetime, timedelta
from database import get_database
from websocket import broadcast_to_user
import os

# Глобальные переменные для модели и scaler
_model = None
_scaler = None
_last_prediction_time = {}


def load_model(model_path="ml/model_rf.pkl", scaler_path="ml/scaler.pkl"):
    """Загрузка обученной модели и scaler"""
    global _model, _scaler

    if not os.path.exists(model_path):
        print(f"Модель не найдена: {model_path}")
        return False

    if not os.path.exists(scaler_path):
        print(f"Scaler не найден: {scaler_path}")
        return False

    try:
        _model = joblib.load(model_path)
        _scaler = joblib.load(scaler_path)
        print("Модель и scaler успешно загружены")
        return True
    except Exception as e:
        print(f"Ошибка загрузки модели: {e}")
        return False


async def get_recent_data(user_id: str, limit=10):
    """Получение последних данных пользователя"""
    db = get_database()
    sensor_data_collection = db["sensor_data"]

    cursor = sensor_data_collection.find({
        "user_id": user_id
    }).sort("timestamp", -1).limit(limit)

    data = []
    async for doc in cursor:
        data.append({
            'temperature': doc['temperature'],
            'ph': doc['ph'],
            'dissolved_oxygen': doc['dissolved_oxygen'],
            'ammonia': doc['ammonia'],
            'timestamp': doc['timestamp']
        })

    return data


async def make_prediction(user_id: str):
    """Выполнение прогноза"""
    global _model, _scaler

    # Проверка, что модель загружена
    if _model is None or _scaler is None:
        if not load_model():
            print("Не удалось загрузить модель для прогноза")
            return None

    # Получаем последние данные
    recent_data = await get_recent_data(user_id, limit=1)

    if len(recent_data) == 0:
        print(f"Нет данных для прогноза")
        return None

    # Подготовка данных
    latest_data = recent_data[0]
    features = ['temperature', 'ph', 'dissolved_oxygen', 'ammonia']
    X = np.array([[latest_data[f] for f in features]])

    # Нормализация
    X_scaled = _scaler.transform(X)

    # Прогноз
    prediction = _model.predict(X_scaled)[0]
    prediction_proba = _model.predict_proba(X_scaled)[0]

    has_anomaly = bool(prediction == 1)
    confidence = float(prediction_proba[1]) if has_anomaly else float(prediction_proba[0])

    # Определение типа аномалии
    anomaly_type = None
    predicted_values = {
        'temperature': latest_data['temperature'],
        'ph': latest_data['ph'],
        'dissolved_oxygen': latest_data['dissolved_oxygen'],
        'ammonia': latest_data['ammonia']
    }

    if has_anomaly:
        # Определяем, какой параметр вышел за норму
        if latest_data['temperature'] < 20 or latest_data['temperature'] > 28:
            anomaly_type = "temperature"
        elif latest_data['ph'] < 6.5 or latest_data['ph'] > 8.5:
            anomaly_type = "ph"
        elif latest_data['dissolved_oxygen'] < 5:
            anomaly_type = "dissolved_oxygen"
        elif latest_data['ammonia'] > 0.5:
            anomaly_type = "ammonia"
        else:
            anomaly_type = "unknown"

    # Сохранение прогноза в БД
    db = get_database()
    predictions_collection = db["predictions"]

    prediction_time = datetime.utcnow()
    prediction_for = prediction_time + timedelta(hours=1)

    prediction_doc = {
        "user_id": user_id,
        "timestamp": prediction_time,
        "prediction_for": prediction_for,
        "has_anomaly": has_anomaly,
        "anomaly_type": anomaly_type,
        "predicted_values": predicted_values,
        "confidence": confidence
    }

    result = await predictions_collection.insert_one(prediction_doc)
    prediction_doc["_id"] = str(result.inserted_id)

    # Если обнаружена аномалия, создаём алерт
    if has_anomaly:
        await create_alert(user_id, anomaly_type, predicted_values, confidence)

    # Отправляем через WebSocket
    try:
        await broadcast_to_user(user_id, "new_prediction", {
            "id": str(result.inserted_id),
            "has_anomaly": has_anomaly,
            "anomaly_type": anomaly_type,
            "confidence": confidence,
            "timestamp": prediction_time.isoformat()
        })
    except Exception as e:
        print(f"Ошибка отправки WebSocket: {e}")

    return prediction_doc


async def create_alert(user_id: str, anomaly_type: str, values: dict, confidence: float):
    """Создание алерта при обнаружении аномалии"""
    db = get_database()
    alerts_collection = db["alerts"]

    severity = "high" if confidence > 0.8 else "medium"

    messages = {
        "temperature": f"Аномальная температура: {values['temperature']:.1f}°C",
        "ph": f"Аномальный уровень pH: {values['ph']:.1f}",
        "dissolved_oxygen": f"Низкий уровень кислорода: {values['dissolved_oxygen']:.1f} мг/л",
        "ammonia": f"Высокий уровень аммиака: {values['ammonia']:.2f} мг/л",
        "unknown": "Обнаружена аномалия в параметрах воды"
    }

    message = messages.get(anomaly_type, messages["unknown"])

    alert_doc = {
        "user_id": user_id,
        "timestamp": datetime.utcnow(),
        "alert_type": "anomaly_detected",
        "severity": severity,
        "message": message,
        "details": {
            "anomaly_type": anomaly_type,
            "values": values,
            "confidence": confidence
        },
        "is_read": False
    }

    result = await alerts_collection.insert_one(alert_doc)

    # Отправляем через WebSocket
    try:
        await broadcast_to_user(user_id, "new_alert", {
            "id": str(result.inserted_id),
            "message": message,
            "severity": severity,
            "timestamp": alert_doc["timestamp"].isoformat()
        })
    except Exception as e:
        print(f"Ошибка отправки WebSocket для алерта: {e}")

    print(f"Создан алерт для пользователя {user_id}: {message}")


async def trigger_prediction(user_id: str):
    """Триггер для запуска прогноза (вызывается при новых данных)"""
    global _last_prediction_time

    # Ограничение: не чаще раза в 5 минут
    now = datetime.utcnow()
    last_time = _last_prediction_time.get(user_id)

    if last_time and (now - last_time).total_seconds() < 300:
        print(f"Прогноз для {user_id} уже выполнялся недавно, пропуск")
        return

    _last_prediction_time[user_id] = now

    # Выполняем прогноз
    try:
        await make_prediction(user_id)
    except Exception as e:
        print(f"Ошибка при выполнении прогноза: {e}")
