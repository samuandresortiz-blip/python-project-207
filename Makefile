PORT ?= 8000

setup: install build-css

install:
	uv sync
	npm ci

build: install build-css

build-css:
	npm run build:css

dev:
	uv run flask --debug --app page_analyzer:app run

start:
	uv run gunicorn -w 5 -b 0.0.0.0:$(PORT) page_analyzer:app

init-db:
	psql -d "$(DATABASE_URL)" -tAc "SELECT to_regclass('url_checks')" | grep -q url_checks || psql -a -d "$(DATABASE_URL)" -f database.sql

render-start: init-db
	uv run gunicorn -w 1 -b 0.0.0.0:$(PORT) page_analyzer:app

lint:
	uv run ruff check .
