# 🐟 AquaGuard

Облачное ПО для мониторинга и прогнозирования качества воды в рыбоводных хозяйствах

## 🚀 Быстрый старт

### Запуск проекта одной командой:

```bash
cd aqua-guard
docker-compose up -d
```

### Доступ к приложению:

- **Frontend**: http://localhost
- **API Docs**: http://localhost/docs
- **Backend API**: http://localhost/api
- **Health Check**: http://localhost/health

## 📚 Документация

- **[DOCKER_SETUP.md](DOCKER_SETUP.md)** - Подробная инструкция по запуску Docker контейнеров
- **[PRESENTATION.md](PRESENTATION.md)** - Презентация проекта с распределением ролей для 5 человек

## 🏗️ Архитектура

```
┌─────────────────┐
│   Frontend      │  Nginx + HTML/JS
│  (Port 80)      │  Admin Panel
└────────┬────────┘
         │
┌────────▼────────┐
│   Backend       │  FastAPI + Python
│  (Port 8000)    │  REST API + WebSocket
└────────┬────────┘
         │
┌────────▼────────┐
│   MongoDB       │  Database
│  (Port 27017)   │  Time Series Data
└─────────────────┘
```

## 🛠️ Технологии

- **Backend**: FastAPI, Python 3.11, Uvicorn
- **ML**: TensorFlow, scikit-learn, pandas, numpy
- **Frontend**: Vanilla JavaScript, Chart.js
- **Database**: MongoDB 7.0
- **DevOps**: Docker, Docker Compose, Nginx
- **Real-time**: WebSocket

## 📦 Что включено

1. ✅ REST API с JWT аутентификацией
2. ✅ Real-time мониторинг через WebSocket
3. ✅ ML модели для прогнозирования качества воды
4. ✅ Система alerts и уведомлений
5. ✅ Интерактивная админ-панель с графиками
6. ✅ Docker контейнеризация
7. ✅ API документация (Swagger/OpenAPI)

## 📊 Мониторируемые параметры

- 🌡️ **Температура** - влияет на метаболизм рыб
- ⚗️ **pH** - кислотность/щелочность воды
- 💨 **Растворенный кислород (DO)** - критичен для дыхания
- ☠️ **Аммиак (NH3)** - токсичен для рыб
- 🌊 **Мутность (NTU)** - прозрачность воды

## 🎯 Возможности

### Backend API

- `/auth` - Регистрация и авторизация
- `/sensor-data` - Управление данными с датчиков
- `/predictions` - ML прогнозы
- `/alerts` - Система уведомлений
- `/thresholds` - Настройка пороговых значений

### Frontend

- Dashboard с real-time обновлениями
- Интерактивные графики (Chart.js)
- История alerts и уведомлений
- Экспорт данных в CSV
- WebSocket индикатор соединения

### ML модели

- Прогнозирование параметров воды на 24 часа
- Классификация аномалий (normal/warning/critical)
- Рекомендательная система для устранения проблем

## 🔧 Управление

### Просмотр статуса

```bash
docker-compose ps
```

### Просмотр логов

```bash
docker-compose logs -f
```

### Остановка

```bash
docker-compose down
```

### Пересборка

```bash
docker-compose up -d --build
```

## 👥 Команда

- **Team Lead & Backend** - Архитектура, FastAPI, координация
- **ML Engineer** - Машинное обучение, прогнозирование
- **Frontend Developer** - UI/UX, визуализация
- **DevOps Engineer** - Docker, CI/CD, деплой
- **Database Specialist** - MongoDB, WebSocket, интеграция

## 📄 Лицензия

MIT License

## 🤝 Поддержка

Если возникли проблемы:
1. Проверьте логи: `docker-compose logs -f`
2. Убедитесь, что все контейнеры запущены: `docker-compose ps`
3. Проверьте health check: `curl http://localhost/health`
4. Изучите [DOCKER_SETUP.md](DOCKER_SETUP.md)

---

**Made with ❤️ for aquaculture industry**
