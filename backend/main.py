from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import connect_to_mongo, close_mongo_connection
from routes import auth_router, sensor_data_router, predictions_router, alerts_router, thresholds_router
from websocket import manager
from ml import load_model
from auth import decode_token


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    load_model()
    yield
    await close_mongo_connection()


app = FastAPI(
    title="AquaGuard API",
    description="Облачное ПО для мониторинга и прогнозирования качества воды в рыбоводных хозяйствах",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(auth_router)
app.include_router(sensor_data_router)
app.include_router(predictions_router)
app.include_router(alerts_router)
app.include_router(thresholds_router)


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Добро пожаловать в AquaGuard API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check эндпоинт"""
    try:
        from database import get_database
        db = get_database()
        if db is not None:
            await db.command('ping')
            db_status = "connected"
        else:
            db_status = "not connected"
    except:
        db_status = "error"

    return {
        "status": "healthy",
        "service": "AquaGuard",
        "database": db_status
    }


@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    """WebSocket эндпоинт для real-time обновлений"""
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")

        if not user_id:
            await websocket.close(code=1008, reason="Invalid token")
            return

        await manager.connect(websocket, user_id)

        try:
            while True:
                data = await websocket.receive_text()

                if data == "ping":
                    await websocket.send_json({"type": "pong"})

        except WebSocketDisconnect:
            manager.disconnect(websocket, user_id)
            print(f"WebSocket отключен для пользователя {user_id}")

    except Exception as e:
        print(f"Ошибка WebSocket: {e}")
        await websocket.close(code=1011, reason="Internal error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
