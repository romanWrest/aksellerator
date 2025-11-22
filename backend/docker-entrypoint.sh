#!/bin/bash
set -e

echo "=========================================="
echo "AquaGuard Backend - Инициализация"
echo "=========================================="

# Проверка подключения к MongoDB
echo "Ожидание подключения к MongoDB..."
until python -c "from pymongo import MongoClient; client = MongoClient('${MONGO_URI}', serverSelectionTimeoutMS=2000); client.server_info()" 2>/dev/null; do
    echo "MongoDB недоступен - ожидание..."
    sleep 2
done
echo "✅ MongoDB подключен"

# Инициализация ML модели
echo ""
echo "Проверка ML модели..."
python init_ml.py

if [ $? -eq 0 ]; then
    echo "✅ ML модель готова"
else
    echo "❌ Ошибка инициализации ML модели"
    exit 1
fi

echo ""
echo "=========================================="
echo "Запуск AquaGuard Backend..."
echo "=========================================="
echo ""

# Запуск приложения с переданными аргументами
exec "$@"
