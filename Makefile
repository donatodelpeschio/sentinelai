.PHONY: help build up down logs clean test

help:
	@echo "SentinelAI - Available commands:"
	@echo "  make build    - Build Docker images"
	@echo "  make up       - Start all services"
	@echo "  make down     - Stop all services"
	@echo "  make logs     - View logs"
	@echo "  make clean    - Remove all containers and volumes"
	@echo "  make test     - Run tests"
	@echo "  make pull-model MODEL=llama3.2 - Pull an Ollama model"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "✅ SentinelAI is running!"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend API: http://localhost:8000"
	@echo "   API Docs: http://localhost:8000/docs"

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	@echo "🧹 Cleaned up all containers and volumes"

test:
	@echo "Running tests..."
	cd backend && python -m pytest tests/

pull-model:
	docker exec -it sentinelai-ollama ollama pull $(MODEL)

restart:
	docker-compose restart

status:
	docker-compose ps
