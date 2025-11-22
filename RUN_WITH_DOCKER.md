# 🚀 Запуск AquaGuard одной командой

## Требования

1. **Docker Desktop** должен быть установлен и запущен
   - Скачать: https://www.docker.com/products/docker-desktop/
   - После установки запустите Docker Desktop
   - Дождитесь зеленого индикатора в трее

## Запуск одной командой

### Windows

**Вариант 1: Батник (проще всего)**
```cmd
start.bat
```
Просто двойной клик на файл `start.bat`

**Вариант 2: Командная строка**
```cmd
docker-compose up -d
```

### macOS/Linux

```bash
docker-compose up -d
```

Или через Makefile:
```bash
make up
```

## Что произойдет

1. ✅ Скачаются Docker образы (MongoDB 7.0, Python 3.11)
2. ✅ Соберется backend приложение
3. ✅ Запустится MongoDB
4. ✅ Запустится Backend
5. ✅ Автоматически обучится ML модель (при первом запуске)
6. ✅ Запустится Mongo Express (Web UI)

**Время первого запуска**: ~2-3 минуты (скачивание образов)
**Последующие запуски**: ~30 секунд

## Доступ к приложению

После запуска (~30 секунд):

- **API Документация**: http://localhost:8000/docs
- **Backend API**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **Mongo Express**: http://localhost:8081 (admin/admin123)

## Просмотр логов

```bash
docker-compose logs -f
```

Только backend:
```bash
docker-compose logs -f backend
```

## Остановка

```bash
docker-compose down
```

Или закройте окно с батником и выполните команду выше.

## Перезапуск

```bash
docker-compose restart
```

## Очистка (удалить всё включая данные)

```bash
docker-compose down -v
```

## Проверка статуса

```bash
docker-compose ps
```

Должно быть:
```
NAME                    STATUS
aquaguard-backend       Up (healthy)
aquaguard-mongodb       Up (healthy)
aquaguard-mongo-express Up
```

## Если что-то не работает

### Docker Desktop не запущен
1. Запустите Docker Desktop
2. Дождитесь зеленого индикатора
3. Попробуйте снова

### Порт занят
Если порт 8000 или 27017 занят:
```bash
netstat -ano | findstr :8000
```

Остановите процесс или измените порт в `docker-compose.yml`

### Ошибка сборки
Пересоберите образы:
```bash
docker-compose build --no-cache
docker-compose up -d
```

### Контейнер не стартует
Посмотрите логи:
```bash
docker-compose logs backend
```

## Тестирование

После запуска откройте:
http://localhost:8000/docs

И попробуйте эндпоинт `POST /sensor-data/ingest`:
```json
{
  "temperature": 35,
  "ph": 10,
  "dissolved_oxygen": 2,
  "ammonia": 3
}
```

ML модель определит аномалию!

## Архитектура

```
┌─────────────────┐
│   Ваш браузер   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│   Backend       │────▶│    MongoDB      │
│   (FastAPI)     │     │   (База данных)  │
│   :8000         │     │   :27017         │
└─────────────────┘     └─────────────────┘
         │
         │
┌─────────────────┐
│  Mongo Express  │
│   (Admin UI)    │
│   :8081         │
└─────────────────┘
```

## Что внутри

- **MongoDB 7.0**: База данных для хранения временных рядов
- **FastAPI Backend**: Python 3.11 с ML моделью
- **ML Model**: Random Forest (100% точность)
- **Mongo Express**: Web интерфейс для управления БД

## Преимущества Docker

✅ Не нужно устанавливать Python
✅ Не нужно устанавливать MongoDB
✅ Не нужно устанавливать зависимости
✅ Всё изолировано
✅ Легко удалить
✅ Работает одинаково везде

## Следующие шаги

1. ✅ Запустите: `docker-compose up -d`
2. ✅ Откройте: http://localhost:8000/docs
3. ✅ Протестируйте API
4. ✅ Посмотрите данные в Mongo Express
5. ✅ Интегрируйте с мобильным приложением

---

**Одна команда, и всё работает!** 🚀

```bash
docker-compose up -d
```
