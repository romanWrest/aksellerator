.PHONY: help build up down restart logs clean train-model test

help: ## Показать справку
	@echo "AquaGuard - Команды управления"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Собрать Docker образы
	docker-compose build

up: ## Запустить все сервисы
	docker-compose up -d
	@echo ""
	@echo "✅ Сервисы запущены!"
	@echo "Backend API:      http://localhost:8000"
	@echo "API Docs:         http://localhost:8000/docs"
	@echo "MongoDB:          mongodb://localhost:27017"
	@echo "Mongo Express:    http://localhost:8081 (admin/admin123)"

down: ## Остановить все сервисы
	docker-compose down

restart: ## Перезапустить все сервисы
	docker-compose restart

logs: ## Показать логи всех сервисов
	docker-compose logs -f

logs-backend: ## Показать логи backend
	docker-compose logs -f backend

logs-mongodb: ## Показать логи MongoDB
	docker-compose logs -f mongodb

ps: ## Показать статус сервисов
	docker-compose ps

clean: ## Удалить контейнеры и volumes
	docker-compose down -v
	@echo "✅ Контейнеры и volumes удалены"

clean-all: ## Удалить всё (контейнеры, volumes, images)
	docker-compose down -v --rmi all
	@echo "✅ Всё удалено"

train-model: ## Обучить ML модель вручную
	docker-compose exec backend python ml/trainer_simple.py

test: ## Запустить тесты API
	docker-compose exec backend python test_api.py

shell-backend: ## Открыть shell в backend контейнере
	docker-compose exec backend bash

shell-mongodb: ## Открыть mongosh
	docker-compose exec mongodb mongosh aquaguard

stats: ## Показать использование ресурсов
	docker stats --no-stream

dev: ## Запуск в режиме разработки с live reload
	docker-compose up

prod: ## Запуск в production режиме
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
