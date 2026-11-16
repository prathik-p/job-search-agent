.PHONY: up down logs ps build agent-shell test lint eval prod

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose up -d --build

logs:
	docker compose logs -f --tail=100

ps:
	docker compose ps

agent-shell:
	docker compose exec agent bash

test:
	docker compose exec agent pytest

lint:
	docker compose exec agent ruff check .

# TODO: wire these to your eval scripts
eval:
	docker compose exec agent python -m evals.run_retrieval_eval

prod:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
