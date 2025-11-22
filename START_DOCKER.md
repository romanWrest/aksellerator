# 🐳 Запуск AquaGuard с Docker - Пошаговая инструкция

## Шаг 1: Запустите Docker Desktop

### Windows

1. Найдите **Docker Desktop** в меню Пуск
2. Запустите приложение
3. Дождитесь, пока индикатор в трее станет **зеленым**
4. Это займет ~20-30 секунд

**Как понять что Docker запущен:**
- В трее (правый нижний угол) иконка Docker зеленая
- Или откройте Docker Desktop - там написано "Engine running"

## Шаг 2: Запустите AquaGuard

### Вариант 1: Двойной клик (самый простой)

Просто **дважды кликните** на файл:
```
start.bat
```

Всё! Приложение запустится автоматически.

### Вариант 2: Командная строка

Откройте командную строку (cmd) в папке проекта и выполните:

```cmd
docker-compose up -d
```

## Шаг 3: Подождите инициализацию

**Первый запуск**: ~2-3 минуты (скачивание образов)
**Последующие**: ~30-40 секунд

Вы увидите:
```
[+] Running 3/3
 ✔ Container aquaguard-mongodb       Started
 ✔ Container aquaguard-backend       Started
 ✔ Container aquaguard-mongo-express Started
```

## Шаг 4: Откройте приложение

Через ~30 секунд откройте в браузере:

### 🌐 API Документация (главная страница)
http://localhost:8000/docs

### 📊 Другие страницы:
- **Health Check**: http://localhost:8000/health
- **Mongo Express** (БД): http://localhost:8081
  - Логин: `admin`
  - Пароль: `admin123`

## Готово! 🎉

Теперь можете:
1. Тестировать API через http://localhost:8000/docs
2. Отправлять данные сенсоров
3. Получать ML прогнозы
4. Просматривать данные в Mongo Express

---

## Дополнительно

### Просмотр логов

```cmd
docker-compose logs -f
```

Нажмите `Ctrl+C` чтобы выйти.

### Остановка приложения

```cmd
docker-compose down
```

### Перезапуск

```cmd
docker-compose restart
```

### Проверка статуса

```cmd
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

## Решение проблем

### Docker Desktop не запускается

1. **Перезагрузите компьютер**
2. Попробуйте запустить Docker Desktop снова
3. Если не помогло:
   - Проверьте что виртуализация включена в BIOS
   - Переустановите Docker Desktop

### "Error: Cannot connect to Docker daemon"

Это значит Docker Desktop не запущен.

**Решение:**
1. Запустите Docker Desktop
2. Дождитесь зеленого индикатора в трее
3. Попробуйте команду снова

### Порт 8000 занят

Если видите "port is already allocated":

```cmd
netstat -ano | findstr :8000
```

Остановите процесс или измените порт в `docker-compose.yml`

### Контейнер не запускается

Посмотрите логи:
```cmd
docker-compose logs backend
```

Пересоберите образы:
```cmd
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

## Что делает команда `docker-compose up -d`

1. ✅ Скачивает образ MongoDB 7.0
2. ✅ Собирает backend приложение из Dockerfile
3. ✅ Создает Docker network
4. ✅ Запускает контейнер MongoDB
5. ✅ Ждет готовности MongoDB
6. ✅ Запускает backend контейнер
7. ✅ Backend автоматически:
   - Подключается к MongoDB
   - Проверяет ML модель
   - Генерирует данные (если нужно)
   - Обучает модель (если нужно)
   - Запускает API сервер
8. ✅ Запускает Mongo Express

---

## После успешного запуска

1. Откройте: http://localhost:8000/docs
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

**Всего одна команда и всё работает с MongoDB!** 🚀

```cmd
docker-compose up -d
```

---

## Альтернатива: Без Docker

Если Docker не работает, используйте:
- `START_WITHOUT_DOCKER.md` - локальный запуск
- `main_simple.py` - уже запущен и работает!
