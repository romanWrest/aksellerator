# AquaGuard - Docker Deployment

## Быстрый старт с Docker

### Требования
- Docker Desktop или Docker Engine
- Docker Compose v2.0+

### Запуск за 3 команды

```bash
# 1. Перейти в директорию проекта
cd aqua-guard

# 2. Собрать образы
docker-compose build

# 3. Запустить все сервисы
docker-compose up -d
```

Готово! Приложение доступно на:
- **Backend API**: http://localhost:8000
- **API Документация**: http://localhost:8000/docs
- **Mongo Express** (Web UI для MongoDB): http://localhost:8081
  - Логин: `admin`
  - Пароль: `admin123`

## Архитектура

```
┌─────────────────┐
│   Frontend      │
│  (Flutter App)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│   Backend       │────▶│    MongoDB      │
│   (FastAPI)     │     │   (Database)    │
│   Port: 8000    │     │   Port: 27017   │
└─────────────────┘     └─────────────────┘
         │
         │
┌─────────────────┐
│  Mongo Express  │
│   (Admin UI)    │
│   Port: 8081    │
└─────────────────┘
```

## Сервисы

### 1. MongoDB
- **Образ**: `mongo:7.0`
- **Порт**: 27017
- **База данных**: aquaguard
- **Volumes**: Данные персистентны (сохраняются при перезапуске)

### 2. Backend (FastAPI)
- **Образ**: Собирается из `backend/Dockerfile`
- **Порт**: 8000
- **Auto-reload**: Включен в режиме разработки
- **Healthcheck**: Автоматическая проверка каждые 30 сек

### 3. Mongo Express (опционально)
- **Образ**: `mongo-express:latest`
- **Порт**: 8081
- **Назначение**: Web интерфейс для управления MongoDB

## Команды управления

### С использованием Makefile (рекомендуется)

```bash
# Показать все доступные команды
make help

# Собрать образы
make build

# Запустить сервисы
make up

# Остановить сервисы
make down

# Перезапустить
make restart

# Показать логи
make logs

# Логи только backend
make logs-backend

# Тестировать API
make test

# Обучить модель вручную
make train-model

# Shell в backend контейнере
make shell-backend

# MongoDB shell
make shell-mongodb

# Удалить всё
make clean
```

### Прямые Docker Compose команды

```bash
# Запуск
docker-compose up -d

# Остановка
docker-compose down

# Логи
docker-compose logs -f

# Логи конкретного сервиса
docker-compose logs -f backend

# Перезапуск
docker-compose restart

# Статус
docker-compose ps

# Остановка с удалением volumes
docker-compose down -v
```

## Переменные окружения

Настройки в `docker-compose.yml`:

```yaml
environment:
  - MONGO_URI=mongodb://mongodb:27017
  - DATABASE_NAME=aquaguard
  - JWT_SECRET=your-secret-key
  - JWT_ALGORITHM=HS256
  - ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

Для продакшена создайте `.env` файл:

```env
MONGO_URI=mongodb://mongodb:27017
DATABASE_NAME=aquaguard
JWT_SECRET=change-this-to-strong-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

## Volumes (Персистентное хранилище)

```yaml
volumes:
  mongodb_data:       # Данные MongoDB
  mongodb_config:     # Конфигурация MongoDB
```

Данные сохраняются между перезапусками контейнеров.

## Healthchecks

### Backend
- Проверяет `/health` endpoint каждые 30 сек
- Timeout: 10 сек
- Retries: 3

### MongoDB
- Использует `mongosh` для проверки
- Проверка каждые 10 сек

## Первый запуск

При первом запуске backend автоматически:

1. ✅ Ждет подключения MongoDB
2. ✅ Проверяет наличие ML модели
3. ✅ Если модели нет - генерирует 10,000 записей данных
4. ✅ Обучает Random Forest модель
5. ✅ Запускает FastAPI сервер

Это занимает ~30-60 секунд.

Следите за прогрессом:
```bash
docker-compose logs -f backend
```

## Тестирование

После запуска контейнеров:

```bash
# Способ 1: Через Makefile
make test

# Способ 2: Напрямую
docker-compose exec backend python test_api.py

# Способ 3: Локально через curl
curl http://localhost:8000/health
```

## Проверка работы

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Ответ:
```json
{
  "status": "healthy",
  "service": "AquaGuard",
  "database": "connected"
}
```

### 2. API Документация
Откройте браузер: http://localhost:8000/docs

### 3. MongoDB через Mongo Express
Откройте: http://localhost:8081
- Логин: `admin`
- Пароль: `admin123`

### 4. Проверка контейнеров
```bash
docker-compose ps
```

Все сервисы должны быть в статусе `Up` или `healthy`.

## Отладка

### Просмотр логов

```bash
# Все сервисы
docker-compose logs -f

# Только backend
docker-compose logs -f backend

# Только MongoDB
docker-compose logs -f mongodb

# Последние 100 строк
docker-compose logs --tail=100 backend
```

### Вход в контейнер

```bash
# Backend shell
docker-compose exec backend bash

# Внутри контейнера можно:
python -c "import joblib; print(joblib.load('ml/model_rf.pkl'))"
ls -la ml/
cat .env
```

### MongoDB shell

```bash
docker-compose exec mongodb mongosh aquaguard

# Внутри mongosh:
db.users.find()
db.sensor_data.count()
db.predictions.find().limit(5)
```

### Перезапуск сервиса

```bash
# Перезапуск backend
docker-compose restart backend

# Пересборка и перезапуск
docker-compose up -d --build backend
```

## Производительность

### Мониторинг ресурсов

```bash
# Использование CPU/Memory
docker stats

# Через Makefile
make stats
```

### Оптимизация

Для продакшена создайте `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    command: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
    restart: always
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

Запуск:
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Backup и Restore

### Backup MongoDB

```bash
# Создание backup
docker-compose exec mongodb mongodump --out=/data/backup --db=aquaguard

# Копирование backup на host
docker cp aquaguard-mongodb:/data/backup ./mongodb-backup
```

### Restore MongoDB

```bash
# Копирование backup в контейнер
docker cp ./mongodb-backup aquaguard-mongodb:/data/backup

# Восстановление
docker-compose exec mongodb mongorestore /data/backup
```

## Обновление

### Обновление кода

```bash
# 1. Остановить сервисы
docker-compose down

# 2. Обновить код (git pull или изменения)
git pull

# 3. Пересобрать образы
docker-compose build

# 4. Запустить
docker-compose up -d
```

### Обновление ML модели

```bash
# Обучить заново
docker-compose exec backend python ml/trainer_simple.py

# Или через Makefile
make train-model

# Перезапустить backend
docker-compose restart backend
```

## Очистка

### Удалить контейнеры

```bash
docker-compose down
```

### Удалить контейнеры и volumes (БД будет очищена!)

```bash
docker-compose down -v

# Или через Makefile
make clean
```

### Удалить всё (включая образы)

```bash
docker-compose down -v --rmi all

# Или через Makefile
make clean-all
```

### Очистка Docker системы

```bash
# Удалить неиспользуемые образы
docker image prune -a

# Удалить всё неиспользуемое
docker system prune -a --volumes
```

## Troubleshooting

### Порт уже занят

```bash
# Проверить что использует порт
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # macOS/Linux

# Изменить порт в docker-compose.yml
ports:
  - "8001:8000"  # Локальный порт 8001
```

### Контейнер не запускается

```bash
# Смотрим логи
docker-compose logs backend

# Проверяем статус
docker-compose ps

# Пересоздаем
docker-compose up -d --force-recreate backend
```

### MongoDB не подключается

```bash
# Проверить healthcheck
docker-compose ps

# Логи MongoDB
docker-compose logs mongodb

# Перезапустить
docker-compose restart mongodb
```

### Модель не обучается

```bash
# Зайти в контейнер
docker-compose exec backend bash

# Запустить обучение вручную
python ml/trainer_simple.py

# Проверить наличие файлов
ls -la ml/
```

## Production Deployment

Для продакшена рекомендуется:

1. **Использовать внешний MongoDB** (MongoDB Atlas)
2. **Настроить SSL/TLS**
3. **Использовать secrets** вместо environment variables
4. **Настроить reverse proxy** (Nginx)
5. **Включить мониторинг** (Prometheus + Grafana)
6. **Настроить backup** автоматический

Пример продакшен конфигурации в `docker-compose.prod.yml`.

## Полезные ссылки

- Docker Docs: https://docs.docker.com/
- Docker Compose: https://docs.docker.com/compose/
- MongoDB Docker: https://hub.docker.com/_/mongo
- FastAPI в Docker: https://fastapi.tiangolo.com/deployment/docker/

---

**Создано для AquaGuard v1.0.0**
