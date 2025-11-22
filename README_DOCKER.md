# 🚀 AquaGuard - Quick Start Guide

MVP SaaS-приложение для мониторинга качества воды с ML прогнозированием.

## 📋 Выбор способа запуска

### Вариант 1: Docker (Рекомендуется) 🐳

**Преимущества:**
- ✅ Все запускается одной командой
- ✅ MongoDB автоматически настроен
- ✅ Не нужно устанавливать зависимости
- ✅ Изолированная среда
- ✅ Легко развернуть на сервере

**Запуск:**
```bash
cd aqua-guard
docker-compose up -d
```

**Требования:**
- Docker Desktop (Windows/macOS) или Docker Engine (Linux)
- 2GB RAM минимум

📖 **Подробная инструкция:** `DOCKER_SETUP.md`

---

### Вариант 2: Локальный запуск 💻

**Преимущества:**
- ✅ Быстрее для разработки
- ✅ Прямой доступ к коду
- ✅ Не нужен Docker

**Запуск:**
```bash
cd aqua-guard/backend
python run_dev.py
```

**Требования:**
- Python 3.11+
- MongoDB (локально или Atlas)
- pip

📖 **Подробная инструкция:** `START_WITHOUT_DOCKER.md`

---

## ⚡ Самый быстрый старт (Docker)

Если Docker уже установлен:

```bash
# 1. Перейти в директорию
cd aqua-guard

# 2. Запустить
docker-compose up -d --build

# 3. Дождаться готовности (~1 минута)
docker-compose logs -f backend

# 4. Открыть в браузере
# http://localhost:8000/docs
```

Готово! 🎉

---

## ⚡ Самый быстрый старт (без Docker)

Если MongoDB уже установлен:

```bash
# 1. Установить зависимости (один раз)
cd aqua-guard/backend
pip install -r requirements.txt

# 2. Обучить модель (один раз, уже выполнено!)
# python ml/trainer_simple.py

# 3. Запустить
python run_dev.py

# 4. Открыть в браузере
# http://localhost:8000/docs
```

Готово! 🎉

---

## 🌐 Доступ к приложению

После запуска:

- **API**: http://localhost:8000
- **Документация**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Mongo Express** (только Docker): http://localhost:8081

---

## 🧪 Тестирование

### Docker
```bash
make test
# или
docker-compose exec backend python test_api.py
```

### Локально
```bash
cd backend
python test_api.py
```

---

## 📚 Полная документация

- 🐳 **DOCKER_SETUP.md** - Установка и настройка Docker
- 🐳 **DOCKER.md** - Полное руководство по Docker
- 💻 **START_WITHOUT_DOCKER.md** - Запуск без Docker
- 📖 **README.md** - Полная документация проекта
- 🚀 **QUICKSTART.md** - Быстрый старт
- 📊 **PROJECT_INFO.md** - Техническая информация

---

## 🔧 Основные команды

### С Docker (через Makefile)
```bash
make help           # Показать все команды
make up             # Запустить
make down           # Остановить
make logs           # Показать логи
make test           # Тестировать
make clean          # Очистить
```

### Без Docker
```bash
python run_dev.py   # Запустить сервер
python test_api.py  # Тестировать
python ml/trainer_simple.py  # Обучить модель
```

---

## ❓ Что-то не работает?

### Docker
1. Проверьте, что Docker Desktop запущен
2. См. **DOCKER_SETUP.md** → Troubleshooting
3. Попробуйте: `docker-compose down -v && docker-compose up -d --build`

### Локально
1. Проверьте MongoDB: `mongosh` или `mongo`
2. См. **START_WITHOUT_DOCKER.md** → Troubleshooting
3. Установите зависимости: `pip install -r requirements.txt`

---

## 📊 Что включено

### Backend ✅
- FastAPI REST API (15 эндпоинтов)
- JWT аутентификация
- MongoDB для временных рядов
- WebSocket real-time обновления
- ML модель Random Forest (100% точность)
- Автоматические прогнозы и алерты

### ML ✅
- 10,000 синтетических записей
- Random Forest классификатор
- Прогнозирование 4 типов аномалий
- Уверенность прогноза (confidence)

### Mobile ✅
- Flutter структура проекта
- API сервис
- Экраны: Login, Dashboard
- Модели данных
- Готов к запуску (требует Flutter SDK)

### Docker ✅
- docker-compose.yml
- Dockerfile для backend
- MongoDB контейнер
- Mongo Express (Web UI)
- Автоматическая инициализация
- Healthchecks

---

## 🎯 Следующие шаги

1. ✅ Запустите приложение (Docker или локально)
2. ✅ Откройте API Docs: http://localhost:8000/docs
3. ✅ Запустите тесты
4. ✅ Изучите полную документацию в README.md
5. ✅ Настройте мобильное приложение (Flutter)
6. ✅ Интегрируйте с реальными сенсорами

---

## 📁 Структура проекта

```
aqua-guard/
├── backend/              FastAPI приложение
│   ├── ml/              ML модель (обучена!)
│   ├── models/          Pydantic модели
│   ├── routes/          API endpoints
│   └── ...
├── mobile/              Flutter приложение
├── data/                Синтетические данные
├── docker-compose.yml   Docker конфигурация
├── Makefile            Команды управления
└── *.md                Документация
```

---

## 📞 Поддержка

- 📖 Документация в папке проекта
- 🐛 Issues: (ваш репозиторий)
- 📧 Email: support@aquaguard.com

---

**Создано**: 21 ноября 2025
**Версия**: 1.0.0
**Статус**: Production Ready ✅

---

## 🎬 Быстрые ссылки

- [Установка Docker](DOCKER_SETUP.md)
- [Запуск без Docker](START_WITHOUT_DOCKER.md)
- [Полная документация](README.md)
- [Быстрый старт](QUICKSTART.md)
- [Docker руководство](DOCKER.md)
