# Настройка Docker для AquaGuard

## Установка Docker

### Windows

#### Вариант 1: Docker Desktop (Рекомендуется)

1. **Скачать Docker Desktop**
   - Перейдите: https://www.docker.com/products/docker-desktop/
   - Скачайте версию для Windows

2. **Установить**
   - Запустите установщик
   - Следуйте инструкциям
   - Выберите WSL 2 backend (рекомендуется)

3. **Запустить Docker Desktop**
   - Найдите Docker Desktop в меню Пуск
   - Дождитесь запуска (индикатор станет зеленым)

4. **Проверить установку**
```cmd
docker --version
docker-compose --version
```

#### Вариант 2: Docker без Docker Desktop (для Windows Server)

```powershell
# В PowerShell от администратора
Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/microsoft/Windows-Containers/Main/helpful_tools/Install-DockerCE/install-docker-ce.ps1" -o install-docker-ce.ps1
.\install-docker-ce.ps1
```

### macOS

```bash
# Скачать с официального сайта
# https://www.docker.com/products/docker-desktop/

# Или через Homebrew
brew install --cask docker
```

Запустите Docker Desktop из Applications.

### Linux (Ubuntu/Debian)

```bash
# Удалить старые версии
sudo apt-get remove docker docker-engine docker.io containerd runc

# Установить зависимости
sudo apt-get update
sudo apt-get install ca-certificates curl gnupg lsb-release

# Добавить ключ GPG
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавить репозиторий
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установить Docker
sudo apt-get update
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Добавить пользователя в группу docker
sudo usermod -aG docker $USER

# Перелогиниться или выполнить
newgrp docker

# Проверить
docker --version
docker compose version
```

## Запуск AquaGuard с Docker

### Способ 1: С использованием Makefile (Рекомендуется)

```bash
cd aqua-guard

# Посмотреть все команды
make help

# Собрать и запустить
make build
make up

# Или одной командой
make build && make up
```

### Способ 2: Docker Compose напрямую

```bash
cd aqua-guard

# Собрать образы
docker-compose build

# Запустить все сервисы
docker-compose up -d

# Посмотреть логи
docker-compose logs -f
```

### Способ 3: Пошагово

```bash
# 1. Собрать backend образ
docker-compose build backend

# 2. Запустить MongoDB
docker-compose up -d mongodb

# 3. Дождаться готовности MongoDB
docker-compose logs -f mongodb
# Ctrl+C когда увидите "Waiting for connections"

# 4. Запустить backend
docker-compose up -d backend

# 5. Запустить Mongo Express (опционально)
docker-compose up -d mongo-express
```

## После запуска

### Проверка статуса

```bash
# Статус всех контейнеров
docker-compose ps

# Должно быть примерно так:
# NAME                    STATUS
# aquaguard-backend       Up (healthy)
# aquaguard-mongodb       Up (healthy)
# aquaguard-mongo-express Up
```

### Доступ к сервисам

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Mongo Express**: http://localhost:8081 (admin/admin123)

### Просмотр логов

```bash
# Все сервисы
docker-compose logs -f

# Только backend
docker-compose logs -f backend

# Последние 100 строк
docker-compose logs --tail=100 backend
```

## Первый запуск

При первом запуске backend автоматически:

1. Ждет подключения MongoDB (~5-10 сек)
2. Проверяет наличие ML модели
3. Если модели нет - генерирует данные (~10 сек)
4. Обучает модель (~20-30 сек)
5. Запускает API сервер

**Общее время**: ~40-60 секунд

Следите за прогрессом:
```bash
docker-compose logs -f backend
```

Вы увидите:
```
backend  | ==========================================
backend  | AquaGuard Backend - Инициализация
backend  | ==========================================
backend  | Ожидание подключения к MongoDB...
backend  | ✅ MongoDB подключен
backend  | Проверка ML модели...
backend  | ⚠️  ML модель не найдена. Начинаю обучение...
backend  | Сгенерировано 10000 записей...
backend  | Модель обучена с точностью 100%
backend  | ✅ ML модель готова
backend  | Запуск AquaGuard Backend...
backend  | INFO:     Started server process
```

## Тестирование

```bash
# Способ 1: Через Makefile
make test

# Способ 2: Прямо в контейнере
docker-compose exec backend python test_api.py

# Способ 3: Локально через curl
curl http://localhost:8000/health
```

## Остановка и очистка

```bash
# Остановить сервисы (данные сохранятся)
docker-compose down

# Или
make down

# Остановить и удалить volumes (БД будет очищена!)
docker-compose down -v

# Или
make clean

# Удалить всё (включая образы)
docker-compose down -v --rmi all

# Или
make clean-all
```

## Troubleshooting

### Docker Desktop не запускается

**Windows:**
1. Включите WSL 2:
```powershell
wsl --install
wsl --set-default-version 2
```
2. Включите виртуализацию в BIOS
3. Перезагрузите компьютер
4. Запустите Docker Desktop

**macOS:**
- Проверьте, что Docker Desktop в Applications
- Дайте разрешения в System Preferences

### "Cannot connect to Docker daemon"

```bash
# Linux - запустить службу
sudo systemctl start docker

# Windows/macOS - запустить Docker Desktop
```

### Порты заняты

Если порт 8000 или 27017 уже используется:

1. Найдите процесс:
```bash
# Windows
netstat -ano | findstr :8000

# macOS/Linux
lsof -i :8000
```

2. Измените порт в `docker-compose.yml`:
```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Изменить локальный порт на 8001
```

### Контейнер не стартует

```bash
# Посмотреть логи
docker-compose logs backend

# Пересоздать контейнер
docker-compose up -d --force-recreate backend

# Пересобрать образ
docker-compose build --no-cache backend
docker-compose up -d backend
```

### Backend зависает на "Ожидание MongoDB"

```bash
# Проверить статус MongoDB
docker-compose ps mongodb

# Посмотреть логи MongoDB
docker-compose logs mongodb

# Перезапустить MongoDB
docker-compose restart mongodb
```

### Модель не обучается

```bash
# Зайти в контейнер
docker-compose exec backend bash

# Обучить вручную
python ml/trainer_simple.py

# Проверить файлы
ls -la ml/

# Выйти
exit
```

## Обновление приложения

```bash
# 1. Остановить
docker-compose down

# 2. Обновить код (например, git pull)
git pull

# 3. Пересобрать
docker-compose build

# 4. Запустить
docker-compose up -d
```

## Полезные команды

```bash
# Статистика использования ресурсов
docker stats

# Информация о контейнерах
docker-compose ps

# Shell в backend контейнере
docker-compose exec backend bash

# MongoDB shell
docker-compose exec mongodb mongosh aquaguard

# Перезапуск конкретного сервиса
docker-compose restart backend

# Просмотр образов
docker images

# Удаление неиспользуемых образов
docker image prune -a

# Очистка всей системы Docker
docker system prune -a --volumes
```

## Следующие шаги

После успешного запуска:

1. ✅ Проверьте API Docs: http://localhost:8000/docs
2. ✅ Запустите тесты: `make test`
3. ✅ Посмотрите данные в Mongo Express: http://localhost:8081
4. ✅ Прочитайте DOCKER.md для продвинутых настроек
5. ✅ Интегрируйте мобильное приложение

## Альтернатива

Если Docker не работает, используйте локальный запуск:
- См. `START_WITHOUT_DOCKER.md`

---

**Нужна помощь?** См. полную документацию в `DOCKER.md`
