# 🐋 Инструкция по запуску AquaGuard с Docker

## 📋 Содержание
1. [Предварительные требования](#предварительные-требования)
2. [Быстрый старт](#быстрый-старт)
3. [Подробная инструкция](#подробная-инструкция)
4. [Управление контейнерами](#управление-контейнерами)
5. [Решение проблем](#решение-проблем)
6. [Доступ к сервисам](#доступ-к-сервисам)

---

## Предварительные требования

Перед началом работы убедитесь, что на вашем компьютере установлены:

### Windows
- **Docker Desktop** (версия 4.0 или выше)
  - Скачать: https://www.docker.com/products/docker-desktop
- **WSL 2** (для Windows 10/11)
- **Git** (опционально, для клонирования репозитория)

### Linux
```bash
# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Установка Docker Compose
sudo apt-get update
sudo apt-get install docker-compose-plugin
```

### macOS
- **Docker Desktop for Mac**
  - Скачать: https://www.docker.com/products/docker-desktop

---

## Быстрый старт

### 1. Клонирование репозитория (если еще не сделано)
```bash
git clone <your-repository-url>
cd aqua-guard
```

### 2. Запуск всех сервисов одной командой
```bash
cd aqua-guard
docker-compose up -d
```

### 3. Проверка статуса
```bash
docker-compose ps
```

### 4. Открыть приложение
Откройте браузер и перейдите по адресу:
- **Frontend (Admin Panel)**: http://localhost
- **Backend API**: http://localhost/api
- **API Documentation**: http://localhost/docs

---

## Подробная инструкция

### Шаг 1: Подготовка проекта

#### Windows (PowerShell/CMD)
```cmd
cd C:\Users\<YourUsername>\path\to\aqua-guard
dir
```

#### Linux/macOS
```bash
cd /path/to/aqua-guard
ls -la
```

Убедитесь, что присутствуют следующие файлы:
- `docker-compose.yml`
- `nginx.conf`
- `admin-panel.html`
- `backend/` (директория)

### Шаг 2: Проверка конфигурации

Проверьте файл `.env` в директории `backend/`:
```bash
# Windows
type backend\.env

# Linux/macOS
cat backend/.env
```

Должен содержать:
```env
MONGO_URI=mongodb://mongodb:27017
DATABASE_NAME=aquaguard
JWT_SECRET=supersecretkey12345678901234567890123456789012
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### Шаг 3: Запуск контейнеров

#### Запуск в фоновом режиме (рекомендуется)
```bash
docker-compose up -d
```

#### Запуск с отображением логов
```bash
docker-compose up
```

### Шаг 4: Ожидание инициализации

Первый запуск может занять 2-5 минут, так как происходит:
1. Загрузка Docker образов (MongoDB, Nginx)
2. Сборка backend контейнера
3. Установка Python зависимостей
4. Инициализация ML моделей
5. Подключение к базе данных

Следите за логами:
```bash
docker-compose logs -f
```

Дождитесь сообщений:
- `aquaguard-mongodb | ... [initandlisten] waiting for connections`
- `aquaguard-backend | INFO: Application startup complete`
- `aquaguard-frontend | ... start worker processes`

### Шаг 5: Проверка работоспособности

#### Проверка через Health Check
```bash
# Windows (PowerShell)
curl http://localhost/health

# Windows (CMD)
curl http://localhost/health

# Linux/macOS
curl http://localhost/health
```

Ожидаемый ответ:
```json
{
  "status": "healthy",
  "service": "AquaGuard",
  "database": "connected"
}
```

#### Проверка всех контейнеров
```bash
docker-compose ps
```

Все сервисы должны быть в статусе `Up (healthy)`:
```
NAME                    STATUS
aquaguard-backend       Up (healthy)
aquaguard-frontend      Up (healthy)
aquaguard-mongodb       Up (healthy)
```

---

## Управление контейнерами

### Просмотр логов

#### Все сервисы
```bash
docker-compose logs -f
```

#### Конкретный сервис
```bash
# Backend
docker-compose logs -f backend

# MongoDB
docker-compose logs -f mongodb

# Frontend
docker-compose logs -f frontend
```

#### Последние N строк
```bash
docker-compose logs --tail=50 backend
```

### Перезапуск сервисов

#### Перезапуск всех сервисов
```bash
docker-compose restart
```

#### Перезапуск конкретного сервиса
```bash
docker-compose restart backend
```

### Остановка контейнеров

#### Остановка без удаления
```bash
docker-compose stop
```

#### Остановка с удалением контейнеров
```bash
docker-compose down
```

#### Остановка с удалением всех данных (ОСТОРОЖНО!)
```bash
docker-compose down -v
```

### Пересборка образов

Если изменили код, пересоберите образы:
```bash
# Пересборка и перезапуск
docker-compose up -d --build

# Только backend
docker-compose up -d --build backend
```

### Очистка системы

#### Удаление неиспользуемых образов
```bash
docker system prune
```

#### Полная очистка (ОСТОРОЖНО!)
```bash
docker system prune -a --volumes
```

---

## Доступ к сервисам

### Frontend (Веб-интерфейс)
- **URL**: http://localhost
- **Порт**: 80
- **Описание**: Админ-панель для мониторинга качества воды

### Backend API
- **URL**: http://localhost/api
- **Прямой доступ**: http://localhost:8000 (если пробросить порт)
- **Порт**: 8000 (внутри контейнера)
- **Описание**: RESTful API для работы с данными

### API Documentation
- **Swagger UI**: http://localhost/docs
- **ReDoc**: http://localhost/redoc
- **OpenAPI Schema**: http://localhost/openapi.json

### MongoDB
- **Host**: localhost
- **Порт**: 27017
- **База данных**: aquaguard
- **Подключение**: `mongodb://localhost:27017/aquaguard`

Подключение через MongoDB Compass:
```
mongodb://localhost:27017
```

### WebSocket
- **URL**: ws://localhost/ws
- **Требуется**: JWT токен в query параметре
- **Пример**: `ws://localhost/ws?token=<your-jwt-token>`

---

## Решение проблем

### Проблема: Порт уже занят

**Ошибка**: `Error: Bind for 0.0.0.0:80 failed: port is already allocated`

**Решение**:
1. Найдите процесс, использующий порт:
   ```bash
   # Windows
   netstat -ano | findstr :80

   # Linux/macOS
   lsof -i :80
   ```

2. Измените порт в `docker-compose.yml`:
   ```yaml
   frontend:
     ports:
       - "8080:80"  # Вместо 80:80
   ```

3. Доступ будет по адресу: http://localhost:8080

### Проблема: Backend не стартует

**Ошибка**: Backend контейнер постоянно перезапускается

**Решение**:
1. Проверьте логи:
   ```bash
   docker-compose logs backend
   ```

2. Проверьте подключение к MongoDB:
   ```bash
   docker-compose exec backend python -c "from database import connect_to_mongo; import asyncio; asyncio.run(connect_to_mongo())"
   ```

3. Пересоберите образ:
   ```bash
   docker-compose build --no-cache backend
   docker-compose up -d backend
   ```

### Проблема: MongoDB не инициализируется

**Ошибка**: `aquaguard-backend | ERROR: could not connect to server`

**Решение**:
1. Убедитесь, что MongoDB запущен:
   ```bash
   docker-compose ps mongodb
   ```

2. Проверьте healthcheck:
   ```bash
   docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"
   ```

3. Удалите volumes и пересоздайте:
   ```bash
   docker-compose down -v
   docker-compose up -d
   ```

### Проблема: Не работает WebSocket

**Симптомы**: В браузере статус WebSocket показывает "отключен"

**Решение**:
1. Проверьте конфигурацию Nginx:
   ```bash
   docker-compose exec frontend cat /etc/nginx/conf.d/default.conf | grep -A 10 "location /ws"
   ```

2. Проверьте логи frontend:
   ```bash
   docker-compose logs frontend
   ```

3. Убедитесь, что используете правильный URL:
   - Правильно: `ws://localhost/ws?token=...`
   - Неправильно: `ws://localhost:8000/ws?token=...`

### Проблема: Недостаточно памяти

**Ошибка**: `Exit code 137` (Out of Memory)

**Решение**:
1. Увеличьте лимит памяти в Docker Desktop (Settings → Resources → Memory)
2. Установите минимум 4GB RAM

### Проблема: Медленная работа на Windows

**Решение**:
1. Убедитесь, что WSL 2 включен
2. Переместите проект в WSL файловую систему:
   ```bash
   # В WSL терминале
   cd ~
   git clone <repo-url>
   cd aqua-guard
   docker-compose up -d
   ```

### Проблема: Ошибки прав доступа (Linux)

**Ошибка**: `Permission denied`

**Решение**:
```bash
# Добавьте пользователя в группу docker
sudo usermod -aG docker $USER

# Перелогиньтесь или выполните
newgrp docker

# Запустите без sudo
docker-compose up -d
```

---

## Дополнительные команды

### Выполнение команд внутри контейнеров

#### Bash в backend контейнере
```bash
docker-compose exec backend bash
```

#### Python в backend
```bash
docker-compose exec backend python
```

#### MongoDB shell
```bash
docker-compose exec mongodb mongosh aquaguard
```

### Резервное копирование данных

#### Экспорт базы данных
```bash
docker-compose exec mongodb mongodump --db aquaguard --out /data/backup
docker cp aquaguard-mongodb:/data/backup ./mongodb-backup
```

#### Импорт базы данных
```bash
docker cp ./mongodb-backup aquaguard-mongodb:/data/restore
docker-compose exec mongodb mongorestore --db aquaguard /data/restore/aquaguard
```

### Мониторинг ресурсов

```bash
# Использование CPU/Memory
docker stats

# Только для проекта
docker stats aquaguard-backend aquaguard-mongodb aquaguard-frontend
```

---

## Переменные окружения

Вы можете изменить настройки, отредактировав `backend/.env`:

```env
# MongoDB
MONGO_URI=mongodb://mongodb:27017
DATABASE_NAME=aquaguard

# Security
JWT_SECRET=your-very-secure-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 дней

# Optional
DEBUG=false
LOG_LEVEL=info
```

После изменения перезапустите:
```bash
docker-compose restart backend
```

---

## Production Deployment

### Для продакшена измените:

1. **JWT Secret** в `.env`:
   ```env
   JWT_SECRET=используйте_криптографически_безопасный_ключ_длиной_минимум_32_символа
   ```

2. **CORS** в `backend/main.py` (ограничьте домены):
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

3. **HTTPS** (добавьте SSL сертификаты в nginx.conf)

4. **Мониторинг и логирование**:
   ```bash
   docker-compose logs -f > app.log
   ```

---

## Поддержка

Если возникли проблемы:
1. Проверьте логи: `docker-compose logs -f`
2. Убедитесь, что все контейнеры запущены: `docker-compose ps`
3. Проверьте health check: `curl http://localhost/health`
4. Попробуйте пересобрать: `docker-compose up -d --build`

---

**Успешного запуска! 🚀**
