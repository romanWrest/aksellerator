import numpy as np
import joblib
from tensorflow import keras
from datetime import datetime, timedelta
from database import get_database
from websocket import broadcast_to_user
import os

# Глобальные переменные для модели и scaler
_model = None
_scaler = None
_last_prediction_time = {}


def load_model(model_path="ml/model_lstm.h5", scaler_path="ml/scaler.pkl"):
    """Загрузка обученной модели и scaler"""
    global _model, _scaler

    if not os.path.exists(model_path):
        print(f"Модель не найдена: {model_path}")
        return False

    if not os.path.exists(scaler_path):
        print(f"Scaler не найден: {scaler_path}")
        return False

    try:
        _model = keras.models.load_model(model_path)
        _scaler = joblib.load(scaler_path)
        print("Модель и scaler успешно загружены")
        return True
    except Exception as e:
        print(f"Ошибка загрузки модели: {e}")
        return False


async def get_recent_data(user_id: str, hours=1):
    """Получение последних данных пользователя"""
    db = get_database()
    sensor_data_collection = db["sensor_data"]

    time_threshold = datetime.utcnow() - timedelta(hours=hours)

    cursor = sensor_data_collection.find({
        "user_id": user_id,
        "timestamp": {"$gte": time_threshold}
    }).sort("timestamp", 1).limit(12)  # 12 записей для LSTM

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


async def get_user_thresholds(user_id: str):
    """Получение порогов пользователя"""
    db = get_database()
    thresholds_collection = db["user_thresholds"]

    thresholds = await thresholds_collection.find_one({"user_id": user_id})

    if not thresholds:
        # Возвращаем пороги по умолчанию
        return {
            "temperature": {
                "min_normal": 20.0, "max_normal": 28.0,
                "min_warning": 15.0, "max_warning": 32.0,
                "min_critical": 10.0, "max_critical": 40.0
            },
            "ph": {
                "min_normal": 6.5, "max_normal": 8.5,
                "min_warning": 6.0, "max_warning": 9.0,
                "min_critical": 5.5, "max_critical": 9.5
            },
            "dissolved_oxygen": {
                "min_normal": 5.0, "max_normal": 20.0,
                "min_warning": 3.0, "max_warning": 20.0,
                "min_critical": 2.0, "max_critical": 20.0
            },
            "ammonia": {
                "min_normal": 0.0, "max_normal": 0.5,
                "min_warning": 0.0, "max_warning": 1.0,
                "min_critical": 0.0, "max_critical": 2.0
            }
        }

    return {
        "temperature": thresholds.get("temperature"),
        "ph": thresholds.get("ph"),
        "dissolved_oxygen": thresholds.get("dissolved_oxygen"),
        "ammonia": thresholds.get("ammonia")
    }


def check_value_against_thresholds(value: float, threshold_scale: dict) -> str:
    """Проверка значения по шкале порогов"""
    # Проверка критических значений
    if value < threshold_scale["min_critical"] or value > threshold_scale["max_critical"]:
        return "critical"
    # Проверка предупреждающих значений
    elif value < threshold_scale["min_warning"] or value > threshold_scale["max_warning"]:
        return "warning"
    # Проверка нормальных значений
    elif value < threshold_scale["min_normal"] or value > threshold_scale["max_normal"]:
        return "warning"
    else:
        return "normal"


async def make_prediction(user_id: str):
    """Выполнение прогноза с использованием настраиваемых порогов"""
    global _model, _scaler

    # Проверка, что модель загружена
    if _model is None or _scaler is None:
        if not load_model():
            print("Не удалось загрузить модель для прогноза")
            return None

    # Получаем последние 12 записей (1 час при 5-минутных интервалах)
    recent_data = await get_recent_data(user_id, hours=1)

    if len(recent_data) < 12:
        print(f"Недостаточно данных для прогноза: {len(recent_data)}/12")
        return None

    # Получаем пороги пользователя
    user_thresholds = await get_user_thresholds(user_id)

    # Подготовка данных
    features = ['temperature', 'ph', 'dissolved_oxygen', 'ammonia']
    X = np.array([[d[f] for f in features] for d in recent_data])

    # Нормализация
    X_scaled = _scaler.transform(X)

    # Reshape для LSTM
    X_input = X_scaled.reshape(1, 12, 4)

    # Прогноз
    prediction = _model.predict(X_input, verbose=0)[0][0]
    has_anomaly = prediction > 0.5
    confidence = float(prediction) if has_anomaly else float(1 - prediction)

    # Получаем последние значения
    last_values = recent_data[-1]
    predicted_values = {
        'temperature': last_values['temperature'],
        'ph': last_values['ph'],
        'dissolved_oxygen': last_values['dissolved_oxygen'],
        'ammonia': last_values['ammonia']
    }

    # Проверка значений по настраиваемым порогам
    threshold_violations = {}
    severity_levels = []
    anomaly_type = None

    for param in features:
        param_value = predicted_values[param]
        param_threshold = user_thresholds[param]
        severity = check_value_against_thresholds(param_value, param_threshold)

        if severity != "normal":
            threshold_violations[param] = severity
            severity_levels.append(severity)

            # Определяем основной тип аномалии (первый критический или предупреждающий)
            if anomaly_type is None:
                anomaly_type = param

    # Определение общего уровня серьезности
    if "critical" in severity_levels:
        overall_severity = "critical"
        has_anomaly = True
    elif "warning" in severity_levels:
        overall_severity = "warning"
        has_anomaly = True
    else:
        overall_severity = "normal"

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
        "confidence": confidence,
        "severity_level": overall_severity,
        "threshold_violations": threshold_violations if threshold_violations else None
    }

    result = await predictions_collection.insert_one(prediction_doc)
    prediction_doc["_id"] = str(result.inserted_id)

    # Если обнаружена аномалия, создаём алерт
    if has_anomaly:
        await create_alert(user_id, anomaly_type, predicted_values, confidence, overall_severity, threshold_violations)

    # Отправляем через WebSocket
    await broadcast_to_user(user_id, "new_prediction", {
        "id": str(result.inserted_id),
        "has_anomaly": has_anomaly,
        "anomaly_type": anomaly_type,
        "confidence": confidence,
        "severity_level": overall_severity,
        "threshold_violations": threshold_violations,
        "timestamp": prediction_time.isoformat()
    })

    return prediction_doc


async def create_alert(user_id: str, anomaly_type: str, values: dict, confidence: float, overall_severity: str, threshold_violations: dict):
    """Создание алерта при обнаружении аномалии с учетом настраиваемых порогов"""
    db = get_database()
    alerts_collection = db["alerts"]

    # Определение severity для алерта
    severity_map = {
        "critical": "high",
        "warning": "medium",
        "normal": "low"
    }
    severity = severity_map.get(overall_severity, "medium")

    # Формирование сообщения с учетом нарушенных порогов
    violation_messages = []
    severity_icons = {
        "critical": "🚨",
        "warning": "⚠️",
        "normal": "ℹ️"
    }

    for param, param_severity in threshold_violations.items():
        icon = severity_icons.get(param_severity, "⚠️")
        param_names = {
            "temperature": "Температура",
            "ph": "pH",
            "dissolved_oxygen": "Кислород",
            "ammonia": "Аммиак"
        }
        param_units = {
            "temperature": "°C",
            "ph": "",
            "dissolved_oxygen": "мг/л",
            "ammonia": "мг/л"
        }

        param_name = param_names.get(param, param)
        param_unit = param_units.get(param, "")
        param_value = values.get(param, 0)

        violation_messages.append(
            f"{icon} {param_name}: {param_value:.2f}{param_unit} ({param_severity.upper()})"
        )

    if violation_messages:
        message = "Обнаружены нарушения порогов:\n" + "\n".join(violation_messages)
    else:
        message = "⚠️ Обнаружена аномалия в параметрах воды"

    alert_doc = {
        "user_id": user_id,
        "timestamp": datetime.utcnow(),
        "alert_type": "threshold_violation",
        "severity": severity,
        "message": message,
        "details": {
            "anomaly_type": anomaly_type,
            "values": values,
            "confidence": confidence,
            "severity_level": overall_severity,
            "threshold_violations": threshold_violations
        },
        "is_read": False
    }

    result = await alerts_collection.insert_one(alert_doc)

    # Отправляем через WebSocket
    await broadcast_to_user(user_id, "new_alert", {
        "id": str(result.inserted_id),
        "message": message,
        "severity": severity,
        "severity_level": overall_severity,
        "threshold_violations": threshold_violations,
        "timestamp": alert_doc["timestamp"].isoformat()
    })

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
    await make_prediction(user_id)
