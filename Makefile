.PHONY: help build up down restart logs test migrate

help:
	@echo "Available commands:"
	@echo "  make build     - Build Docker image"
	@echo "  make up        - Start containers"
	@echo "  make down      - Stop containers"
	@echo "  make restart   - Restart containers"
	@echo "  make logs      - View container logs"
	@echo "  make test      - Run tests"
	@echo "  make migrate   - Run database migrations"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

test:
	python3 -m pytest backend/tests/ -v

migrate:
	alembic upgrade head

migrate-create:
	@read -p "Migration message: " msg; \
	alembic revision --autogenerate -m "$$msg"

