# Запуск AquaGuard без Docker

## Если Docker недоступен

### Windows

#### 1. Установка MongoDB

**Вариант A: MongoDB Community Edition (локально)**

1. Скачайте: https://www.mongodb.com/try/download/community
2. Установите MongoDB
3. Запустите службу:
```cmd
net start MongoDB
```

**Вариант B: MongoDB Atlas (облако, бесплатно)**

1. Зарегистрируйтесь: https://www.mongodb.com/cloud/atlas
2. Создайте бесплатный кластер
3. Получите connection string
4. Обновите `.env`:
```env
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
```

#### 2. Запуск Backend

```cmd
cd aqua-guard\backend

REM Установка зависимостей (один раз)
python -m pip install pandas numpy scikit-learn joblib
python -m pip install fastapi uvicorn motor pydantic python-jose passlib websockets python-dotenv python-multipart pydantic-settings requests pymongo

REM Обучение модели (один раз)
python ml\trainer_simple.py

REM Запуск сервера
python run_dev.py
```

Backend запустится на: http://localhost:8000

#### 3. Тестирование

В новом терминале:
```cmd
cd aqua-guard\backend
python test_api.py
```

### macOS/Linux

#### 1. Установка MongoDB

**macOS:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Linux (Ubuntu):**
```bash
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

#### 2. Запуск Backend

```bash
cd aqua-guard/backend

# Установка зависимостей
pip install pandas numpy scikit-learn joblib
pip install fastapi uvicorn motor pydantic python-jose passlib websockets python-dotenv python-multipart pydantic-settings requests pymongo

# Обучение модели
python ml/trainer_simple.py

# Запуск
python run_dev.py
```

#### 3. Тестирование

```bash
cd aqua-guard/backend
python test_api.py
```

## Быстрый старт (уже обученная модель)

Модель уже обучена, просто запустите:

```bash
# Windows
cd aqua-guard\backend
python run_dev.py

# macOS/Linux
cd aqua-guard/backend
python run_dev.py
```

## Проверка работы

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. API Docs
Откройте: http://localhost:8000/docs

### 3. Тестовый скрипт
```bash
python test_api.py
```

## Если нужно переобучить модель

```bash
cd backend
python ml/trainer_simple.py
```

## Troubleshooting

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Connection refused" (MongoDB)
Убедитесь что MongoDB запущен:
```bash
# Windows
net start MongoDB

# macOS
brew services start mongodb-community

# Linux
sudo systemctl start mongod
```

### Порт 8000 занят
Измените порт в `run_dev.py`:
```python
uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

## Переменные окружения

Файл `.env` уже настроен для локального запуска:
```env
MONGO_URI=mongodb://localhost:27017
DATABASE_NAME=aquaguard
JWT_SECRET=supersecretkey12345678901234567890123456789012
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

## Следующие шаги

После успешного запуска:
1. Изучите API документацию: http://localhost:8000/docs
2. Запустите тестовый скрипт: `python test_api.py`
3. Попробуйте мобильное приложение (требует Flutter)
4. Интегрируйте с реальными сенсорами

---

**Для запуска с Docker** используйте `DOCKER.md`
