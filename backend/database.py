from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "aquaguard")

client = None
database = None


async def connect_to_mongo():
    """Подключение к MongoDB"""
    global client, database
    client = AsyncIOMotorClient(MONGO_URI)
    database = client[DATABASE_NAME]
    print(f"Подключено к MongoDB: {DATABASE_NAME}")


async def close_mongo_connection():
    """Закрытие подключения к MongoDB"""
    global client
    if client:
        client.close()
        print("Отключено от MongoDB")


def get_database():
    """Получение экземпляра базы данных"""
    return database
