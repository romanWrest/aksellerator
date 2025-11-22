from fastapi import WebSocket
from typing import Dict, List
import json


class ConnectionManager:
    def __init__(self):
        # user_id -> список WebSocket подключений
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        """Подключение клиента"""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        print(f"Пользователь {user_id} подключен. Всего подключений: {len(self.active_connections[user_id])}")

    def disconnect(self, websocket: WebSocket, user_id: str):
        """Отключение клиента"""
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        print(f"Пользователь {user_id} отключен")

    async def send_personal_message(self, message: dict, user_id: str):
        """Отправка сообщения конкретному пользователю"""
        if user_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Ошибка отправки сообщения: {e}")
                    disconnected.append(connection)

            # Удаление разорванных подключений
            for conn in disconnected:
                self.disconnect(conn, user_id)

    async def broadcast(self, message: dict):
        """Отправка сообщения всем подключенным клиентам"""
        for user_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, user_id)


# Глобальный экземпляр менеджера
manager = ConnectionManager()


async def broadcast_to_user(user_id: str, event_type: str, data: dict):
    """Удобная функция для отправки событий пользователю"""
    message = {
        "event": event_type,
        "data": data,
        "timestamp": data.get("timestamp", None)
    }
    await manager.send_personal_message(message, user_id)
