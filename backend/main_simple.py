"""
Упрощенная версия для быстрого запуска БЕЗ MongoDB
Использует in-memory хранилище для демонстрации
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from typing import List, Dict
import joblib
import numpy as np
import os

app = FastAPI(
    title="AquaGuard API (Demo)",
    description="Упрощенная версия для быстрого запуска",
    version="1.0.0-demo"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory хранилище
users_db: Dict[str, dict] = {}
sensor_data_db: List[dict] = []
predictions_db: List[dict] = []
alerts_db: List[dict] = []

# Загрузка ML модели
model = None
scaler = None

try:
    model = joblib.load('ml/model_rf.pkl')
    scaler = joblib.load('ml/scaler.pkl')
    print("[OK] ML model loaded")
except:
    print("[WARNING] ML model not found. Run: python ml/trainer_simple.py")

# Модели Pydantic
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class SensorDataCreate(BaseModel):
    temperature: float
    ph: float
    dissolved_oxygen: float
    ammonia: float

# Эндпоинты
@app.get("/")
async def root():
    return {
        "message": "AquaGuard API (Demo версия)",
        "version": "1.0.0-demo",
        "status": "running",
        "note": "Использует in-memory storage"
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "AquaGuard Demo",
        "database": "in-memory",
        "ml_model": "loaded" if model else "not loaded"
    }

@app.post("/auth/register")
async def register(user: UserCreate):
    if user.email in users_db:
        raise HTTPException(400, "Пользователь уже существует")

    user_id = f"user_{len(users_db) + 1}"
    users_db[user.email] = {
        "id": user_id,
        "email": user.email,
        "full_name": user.full_name,
        "password": user.password,  # В реальности нужно хешировать!
        "created_at": datetime.utcnow()
    }

    return {
        "id": user_id,
        "email": user.email,
        "full_name": user.full_name,
        "message": "Пользователь создан"
    }

@app.post("/auth/login")
async def login(credentials: UserLogin):
    user = users_db.get(credentials.email)
    if not user or user["password"] != credentials.password:
        raise HTTPException(401, "Неверный email или пароль")

    # Простой токен (в реальности используйте JWT)
    token = f"demo_token_{user['id']}"

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"]
        }
    }

@app.post("/sensor-data/ingest")
async def ingest_data(data: SensorDataCreate):
    data_dict = {
        "id": f"data_{len(sensor_data_db) + 1}",
        "temperature": data.temperature,
        "ph": data.ph,
        "dissolved_oxygen": data.dissolved_oxygen,
        "ammonia": data.ammonia,
        "timestamp": datetime.utcnow()
    }

    sensor_data_db.append(data_dict)

    # ML прогноз
    if model and scaler:
        try:
            X = np.array([[data.temperature, data.ph, data.dissolved_oxygen, data.ammonia]])
            X_scaled = scaler.transform(X)
            prediction = model.predict(X_scaled)[0]
            prediction_proba = model.predict_proba(X_scaled)[0]

            has_anomaly = bool(prediction == 1)
            confidence = float(prediction_proba[1]) if has_anomaly else float(prediction_proba[0])

            # Определение типа аномалии
            anomaly_type = None
            if has_anomaly:
                if data.temperature < 20 or data.temperature > 28:
                    anomaly_type = "temperature"
                elif data.ph < 6.5 or data.ph > 8.5:
                    anomaly_type = "ph"
                elif data.dissolved_oxygen < 5:
                    anomaly_type = "dissolved_oxygen"
                elif data.ammonia > 0.5:
                    anomaly_type = "ammonia"

            prediction_dict = {
                "id": f"pred_{len(predictions_db) + 1}",
                "timestamp": datetime.utcnow(),
                "has_anomaly": has_anomaly,
                "anomaly_type": anomaly_type,
                "confidence": confidence,
                "values": data_dict
            }
            predictions_db.append(prediction_dict)

            # Создание алерта при аномалии
            if has_anomaly:
                alert_messages = {
                    "temperature": f"Аномальная температура: {data.temperature:.1f}°C",
                    "ph": f"Аномальный pH: {data.ph:.1f}",
                    "dissolved_oxygen": f"Низкий кислород: {data.dissolved_oxygen:.1f} мг/л",
                    "ammonia": f"Высокий аммиак: {data.ammonia:.2f} мг/л"
                }

                alert = {
                    "id": f"alert_{len(alerts_db) + 1}",
                    "timestamp": datetime.utcnow(),
                    "severity": "high" if confidence > 0.8 else "medium",
                    "message": alert_messages.get(anomaly_type, "Обнаружена аномалия"),
                    "confidence": confidence
                }
                alerts_db.append(alert)
        except Exception as e:
            print(f"Ошибка ML прогноза: {e}")

    return {
        **data_dict,
        "message": "Данные сохранены и проанализированы"
    }

@app.get("/sensor-data/latest")
async def get_latest():
    if not sensor_data_db:
        raise HTTPException(404, "Данных пока нет")
    return sensor_data_db[-1]

@app.get("/sensor-data/")
async def get_sensor_data(limit: int = 100):
    return sensor_data_db[-limit:]

@app.get("/predictions/latest")
async def get_latest_prediction():
    if not predictions_db:
        raise HTTPException(404, "Прогнозов пока нет")
    return predictions_db[-1]

@app.get("/predictions/")
async def get_predictions(limit: int = 100):
    return predictions_db[-limit:]

@app.get("/predictions/anomalies")
async def get_anomalies(limit: int = 100):
    anomalies = [p for p in predictions_db if p["has_anomaly"]]
    return anomalies[-limit:]

@app.get("/alerts/")
async def get_alerts(limit: int = 100):
    return alerts_db[-limit:]

@app.get("/stats")
async def get_stats():
    total_data = len(sensor_data_db)
    total_predictions = len(predictions_db)
    total_anomalies = sum(1 for p in predictions_db if p["has_anomaly"])
    total_alerts = len(alerts_db)

    return {
        "total_records": total_data,
        "total_predictions": total_predictions,
        "total_anomalies": total_anomalies,
        "total_alerts": total_alerts,
        "anomaly_rate": f"{(total_anomalies/total_predictions*100):.1f}%" if total_predictions > 0 else "0%"
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("AquaGuard Demo Server")
    print("="*60)
    print("\nЗапуск сервера на http://localhost:8000")
    print("API Документация: http://localhost:8000/docs")
    print("\nДля остановки нажмите Ctrl+C")
    print("="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8000)
