# 🚀 AquaGuard - Запуск одной командой

## ✅ Готово к запуску!

### Команда для запуска:

```bash
docker-compose up
```

**Это всё!** Одна команда запускает всё приложение с MongoDB.

---

## 📋 Пошагово:

### 1. Убедитесь что Docker Desktop запущен
   - Иконка Docker в трее должна быть зеленой
   - Или откройте Docker Desktop и проверьте "Engine running"

### 2. Откройте командную строку (cmd) в папке проекта:
```
cd C:\Users\Roman\Desktop\aks\aqua-guard
```

### 3. Выполните команду:
```bash
docker-compose up
```

### 4. Подождите 2-5 минут (первый запуск)
   - Docker скачает образы
   - Соберет backend
   - Запустит MongoDB
   - Обучит ML модель
   - Запустит API сервер

### 5. Откройте в браузере:
   - API Docs: http://localhost:8000/docs
   - Mongo Express: http://localhost:8081

---

## 🎯 Что делает эта команда:

```
docker-compose up
```

1. Читает `docker-compose.yml`
2. Скачивает MongoDB 7.0 (если нет)
3. Собирает backend из Dockerfile
4. Запускает MongoDB контейнер
5. Ждет готовности MongoDB
6. Запускает backend контейнер
7. Backend автоматически:
   - Подключается к MongoDB
   - Загружает ML модель
   - Запускает API на порту 8000
8. Запускает Mongo Express на порту 8081

---

## 🔧 Варианты запуска:

### Вариант 1: В фоне (detached mode)
```bash
docker-compose up -d
```
Контейнеры работают в фоне, терминал свободен.

### Вариант 2: С просмотром логов
```bash
docker-compose up
```
Логи выводятся в терминал в реальном времени.

### Вариант 3: С пересборкой
```bash
docker-compose up --build
```
Пересобирает образы перед запуском.

### Вариант 4: Упрощенная версия (быстрее!)
```bash
docker-compose -f docker-compose.simple.yml up
```
Не требует сборки Dockerfile, использует готовый образ Python.

---

## 🛑 Остановка:

### Если запущено в терминале:
```
Ctrl+C
```

### Если запущено в фоне:
```bash
docker-compose down
```

---

## 📊 Проверка статуса:

```bash
docker-compose ps
```

Должно быть:
```
NAME                      STATUS
aquaguard-backend         Up (healthy)
aquaguard-mongodb         Up (healthy)
aquaguard-mongo-express   Up
```

---

## 📋 Просмотр логов:

### Все сервисы:
```bash
docker-compose logs -f
```

### Только backend:
```bash
docker-compose logs -f backend
```

### Последние 50 строк:
```bash
docker-compose logs --tail=50 backend
```

---

## 🔄 Перезапуск:

```bash
docker-compose restart
```

Или для конкретного сервиса:
```bash
docker-compose restart backend
```

---

## 🧹 Очистка:

### Остановить и удалить контейнеры:
```bash
docker-compose down
```

### Удалить контейнеры и volumes (БД будет очищена!):
```bash
docker-compose down -v
```

### Удалить всё (включая образы):
```bash
docker-compose down -v --rmi all
```

---

## 🌐 После успешного запуска:

Откройте в браузере:

1. **API Документация**: http://localhost:8000/docs
   - Интерактивная документация Swagger
   - Можно тестировать все эндпоинты

2. **Health Check**: http://localhost:8000/health
   - Проверка статуса сервера

3. **Mongo Express**: http://localhost:8081
   - Логин: `admin`
   - Пароль: `admin123`
   - Web интерфейс для MongoDB

---

## ✅ Тестирование:

1. Откройте http://localhost:8000/docs
2. Найдите `POST /sensor-data/ingest`
3. Нажмите "Try it out"
4. Введите:
```json
{
  "temperature": 35,
  "ph": 10,
  "dissolved_oxygen": 2,
  "ammonia": 3
}
```
5. Нажмите "Execute"
6. ML модель определит аномалию!

---

## 🐛 Troubleshooting:

### "Cannot connect to the Docker daemon"
**Решение:** Запустите Docker Desktop и дождитесь зеленого индикатора.

### "port is already allocated"
**Решение:** Порт 8000 занят. Остановите процесс на порту 8000:
```bash
netstat -ano | findstr :8000
```

### Контейнер не стартует
**Решение:** Посмотрите логи:
```bash
docker-compose logs backend
```

Пересоберите:
```bash
docker-compose down
docker-compose up --build
```

---

## 💡 Советы:

1. **Первый запуск займет ~2-5 минут** (скачивание образов и установка пакетов)
2. **Последующие запуски ~30 секунд**
3. **Используйте `-d` для фонового режима**: `docker-compose up -d`
4. **Данные сохраняются** между перезапусками (MongoDB volumes)
5. **Для быстрого запуска** используйте `docker-compose.simple.yml`

---

**Одна команда - всё работает!** 🎉

```bash
docker-compose up
```

---

## 📚 Дополнительно:

- Полная документация: `DOCKER.md`
- Установка Docker: `DOCKER_SETUP.md`
- Быстрый старт: `QUICK_START.txt`
