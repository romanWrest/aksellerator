# Быстрый старт AquaGuard

## За 5 минут до запуска

### 1. Запуск MongoDB (если не запущен)

**Windows:**
```bash
net start MongoDB
```

**macOS/Linux:**
```bash
brew services start mongodb-community
# или
mongod --dbpath /path/to/data
```

### 2. Backend

```bash
cd aqua-guard/backend

# Установка зависимостей (только первый раз)
python -m pip install pandas numpy scikit-learn joblib fastapi uvicorn motor pydantic python-jose passlib websockets python-dotenv python-multipart pydantic-settings

# Обучение ML модели (только первый раз)
python ml/trainer_simple.py

# Запуск сервера
python run_dev.py
```

Сервер запустится на http://localhost:8000

### 3. Тестирование API

В новом терминале:

```bash
cd aqua-guard/backend
python test_api.py
```

Скрипт автоматически:
- Проверит health endpoint
- Создаст тестового пользователя
- Отправит нормальные и аномальные данные
- Получит прогнозы и алерты

### 4. Просмотр документации API

Откройте браузер: http://localhost:8000/docs

Здесь вы можете:
- Увидеть все эндпоинты
- Попробовать их прямо в браузере
- Посмотреть схемы данных

### 5. Мобильное приложение (опционально)

**Требуется Flutter SDK**

```bash
cd aqua-guard/mobile

# Установка зависимостей (только первый раз)
flutter pub get

# Запуск на эмуляторе/устройстве
flutter run
```

## Ручное тестирование через curl

### Регистрация:
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass123", "full_name": "Иван"}'
```

### Вход:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass123"}'
```

Скопируйте полученный `access_token`.

### Отправка данных:
```bash
TOKEN="ваш_токен_здесь"

# Нормальные данные
curl -X POST http://localhost:8000/sensor-data/ingest \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"temperature": 24, "ph": 7.2, "dissolved_oxygen": 7, "ammonia": 0.2}'

# Аномалия (высокая температура)
curl -X POST http://localhost:8000/sensor-data/ingest \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"temperature": 35, "ph": 7.2, "dissolved_oxygen": 7, "ammonia": 0.2}'
```

### Получение прогнозов:
```bash
# Последний прогноз
curl http://localhost:8000/predictions/latest \
  -H "Authorization: Bearer $TOKEN"

# Аномалии
curl http://localhost:8000/predictions/anomalies \
  -H "Authorization: Bearer $TOKEN"
```

### Получение алертов:
```bash
curl http://localhost:8000/alerts?unread_only=true \
  -H "Authorization: Bearer $TOKEN"
```

## WebSocket тест

Создайте файл `test_websocket.html`:

```html
<!DOCTYPE html>
<html>
<head>
    <title>WebSocket Test</title>
</head>
<body>
    <h1>AquaGuard WebSocket</h1>
    <div id="messages"></div>

    <script>
        const token = prompt("Введите ваш токен:");
        const ws = new WebSocket(`ws://localhost:8000/ws?token=${token}`);

        ws.onopen = () => {
            console.log('Connected');
            document.getElementById('messages').innerHTML += '<p>✅ Подключено</p>';

            // Keepalive
            setInterval(() => ws.send('ping'), 30000);
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log('Message:', data);

            const msg = document.createElement('p');
            msg.textContent = `📨 ${data.event}: ${JSON.stringify(data.data)}`;
            document.getElementById('messages').appendChild(msg);
        };

        ws.onerror = (error) => {
            console.error('Error:', error);
            document.getElementById('messages').innerHTML += '<p>❌ Ошибка подключения</p>';
        };

        ws.onclose = () => {
            console.log('Disconnected');
            document.getElementById('messages').innerHTML += '<p>⛔ Отключено</p>';
        };
    </script>
</body>
</html>
```

Откройте файл в браузере и введите токен.

## Проверка работы

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Должно вернуть:
```json
{
  "status": "healthy",
  "service": "AquaGuard",
  "database": "connected"
}
```

### 2. Проверка модели
```bash
cd backend
python -c "import joblib; model = joblib.load('ml/model_rf.pkl'); print('Модель загружена:', model)"
```

### 3. Проверка данных
```bash
ls -la data/synthetic_data.csv
```

Файл должен существовать и иметь размер ~1MB.

## Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
pip install -r backend/requirements.txt
```

### "Connection refused" при подключении к MongoDB
```bash
# Проверьте, что MongoDB запущен
mongosh  # или mongo

# Если не работает, запустите MongoDB:
# Windows: net start MongoDB
# macOS: brew services start mongodb-community
```

### "No module named 'pandas'"
```bash
python -m pip install pandas numpy scikit-learn joblib
```

### Backend не запускается
```bash
# Проверьте порт
netstat -an | grep 8000

# Если порт занят, измените порт в run_dev.py
```

## Что дальше?

1. Изучите документацию API: http://localhost:8000/docs
2. Прочитайте полный README.md
3. Настройте мобильное приложение
4. Интегрируйте с реальными сенсорами
5. Добавьте push-уведомления через Firebase

## Полезные команды

```bash
# Просмотр логов MongoDB
tail -f /usr/local/var/log/mongodb/mongo.log

# Проверка Python версии
python --version

# Список установленных пакетов
pip list

# Проверка портов
netstat -tuln | grep 8000
```

Удачи! 🚀
