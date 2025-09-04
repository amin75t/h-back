.PHONY: help build up down restart logs shell migrate makemigrations superuser test clean

help:
	@echo "Available commands:"
	@echo "  build        - Build Docker images"
	@echo "  up           - Start all services"
	@echo "  down         - Stop all services"
	@echo "  restart      - Restart all services"
	@echo "  logs         - Show logs from all services"
	@echo "  shell        - Open shell in web container"
	@echo "  migrate      - Run database migrations"
	@echo "  makemigrations - Create new migrations"
	@echo "  superuser    - Create Django superuser"
	@echo "  test         - Run tests"
	@echo "  clean        - Remove containers, images, and volumes"
	@echo "  setup        - Initial setup (build, up)"

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

restart:
	docker compose restart

logs:
	docker compose logs -f

shell:
	docker compose exec web python manage.py shell

migrate:
	docker compose exec web python manage.py migrate

makemigrations:
	docker compose exec web python manage.py makemigrations

superuser:
	docker compose exec web python manage.py createsuperuser

test:
	docker compose exec web python manage.py test

clean:
	docker compose down -v --rmi all --remove-orphans

setup: build up
	@echo "Services starting up..."
	@echo "Admin user: admin@admin.com / admin123"
	@echo "Visit http://localhost:8001"

db-shell:
	docker compose exec db psql -U postgres -d jobportal_dev

db-backup:
	docker compose exec db pg_dump -U postgres jobportal_dev > backup_$$(date +%Y%m%d_%H%M%S).sql

db-restore:
	docker compose exec -T db psql -U postgres -d jobportal_dev < $(file)

collectstatic:
	docker compose exec web python manage.py collectstatic --noinput

load-fixtures:
	docker compose exec web python manage.py loaddata fixtures/*.json

dump-fixtures:
	docker compose exec web python manage.py dumpdata > fixtures/dump_$$(date +%Y%m%d_%H%M%S).json

status:
	docker compose ps

env:
	docker compose exec web env | grep -E "(DEBUG|SECRET_KEY|DB_|EMAIL_)"

format:
	docker compose exec web black .
	docker compose exec web isort .

lint:
	docker compose exec web flake8 .
	docker compose exec web black --check .
	docker compose exec web isort --check-only . 