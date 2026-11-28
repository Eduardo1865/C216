
POETRY := poetry -C backend

ifeq ($(OS),Windows_NT)
    NULL_DEVICE := NUL
else
    NULL_DEVICE := /dev/null
endif

backend-install:
	$(POETRY) install

backend-run:
	$(POETRY) run uvicorn app.main:app --reload

frontend-install:
	npm --prefix frontend ci

frontend-run:
	npm run dev --prefix frontend

db-run:
	docker compose up -d db

create-tables:
	poetry -C backend run alembic revision --autogenerate -m "create all tables"

migrate:
	poetry -C backend run alembic upgrade head

db-upgrade:
	docker-compose exec backend poetry run alembic upgrade head

ps:
	docker-compose ps

view-tables:
	docker compose exec db psql -U admin -d c216-projeto-final -c "\dt"

build:
	docker-compose build

up:
	docker-compose up -d

up-build:
	docker-compose up -d --build

down:
	docker-compose down

logs:
	docker-compose logs -f backend

clean-db:
	docker compose exec db psql -U admin -d c216-projeto-final -c "TRUNCATE TABLE produto RESTART IDENTITY;"

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

test-backend:
	$(POETRY) run pytest

lint-backend:
	$(POETRY) run ruff check .
	$(POETRY) run ruff format --check .

lint-frontend:
	npm --prefix frontend run lint
	npm --prefix frontend run format:check

test-frontend:
	npm --prefix frontend test

test-e2e: up-build
	curl -fsS --retry 60 --retry-all-errors --retry-delay 2 --max-time 5 -o $(NULL_DEVICE) http://localhost:8000/openapi.json
	curl -fsS --retry 60 --retry-all-errors --retry-delay 2 --max-time 5 -o $(NULL_DEVICE) http://localhost:5173/
	npm --prefix frontend run test:e2e

help:
	@echo "APLICACAO COM DOCKER"
	@echo "  up-build           Constroi as imagens e sobe frontend, API e banco"
	@echo "  build              Constroi as imagens sem iniciar os containers"
	@echo "  up                 Sobe os servicos com as imagens disponiveis"
	@echo "  down               Para os servicos e preserva os dados do banco"
	@echo "  ps                 Mostra o estado dos containers"
	@echo "  logs               Acompanha os logs do backend"
	@echo ""
	@echo "DESENVOLVIMENTO LOCAL"
	@echo "  backend-install    Instala as dependencias Python com Poetry"
	@echo "  backend-run        Inicia a API local com recarga automatica"
	@echo "  frontend-install   Instala as dependencias do frontend com npm"
	@echo "  frontend-run       Inicia o servidor de desenvolvimento do Vite"
	@echo ""
	@echo "BANCO DE DADOS E MIGRACOES"
	@echo "  db-run             Sobe apenas o PostgreSQL pelo Docker"
	@echo "  create-tables      Gera uma nova migracao a partir dos models"
	@echo "  migrate            Aplica as migracoes usando o Poetry local"
	@echo "  db-upgrade         Aplica as migracoes pelo container do backend"
	@echo "  view-tables        Lista as tabelas do PostgreSQL"
	@echo ""
	@echo "QUALIDADE E TESTES"
	@echo "  lint-backend       Verifica lint e formatacao com Ruff"
	@echo "  lint-frontend      Verifica lint e formatacao com Biome"
	@echo "  test-backend       Executa os testes do backend com Pytest"
	@echo "  test-frontend      Executa os testes do frontend com Vitest"
	@echo "  test-e2e           Sobe a aplicacao e testa o CRUD com Playwright"
	@echo ""
	@echo "LIMPEZA"
	@echo "  clean-db           Apaga os produtos e seus vinculos, preservando as tags"
	@echo "  clean              Remove os containers, APAGA o volume do banco e limpa caches Python"
	@echo ""
	@echo "AJUDA"
	@echo "  help               Mostra esta lista de comandos"