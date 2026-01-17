.PHONY: help install dev-install test test-cov format lint run docker-build docker-up docker-down docker-logs docker-test docker-shell clean reset

help:
	@echo "Trading Floor Agent - Makefile Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          Install production dependencies"
	@echo "  make dev-install      Install with dev dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make run              Run Streamlit app locally"
	@echo "  make test             Run tests"
	@echo "  make test-cov         Run tests with coverage"
	@echo "  make format           Format code with black"
	@echo "  make lint             Lint code with ruff"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build     Build Docker image"
	@echo "  make docker-up        Start container"
	@echo "  make docker-down      Stop container"
	@echo "  make docker-logs      View container logs"
	@echo "  make docker-test     Run tests in container"
	@echo "  make docker-shell    Open shell in container"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            Clean temporary files"
	@echo "  make reset            Reset database and memory"

install:
	uv pip install -e .

dev-install:
	uv pip install -e ".[dev]"

run:
	streamlit run src/trading_floor_agent/app.py

test:
	pytest

test-cov:
	pytest --cov=src/trading_floor_agent --cov-report=term-missing --cov-report=html

format:
	black src tests

lint:
	ruff check src tests

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-test:
	docker-compose exec trading-floor-agent pytest

docker-shell:
	docker-compose exec trading-floor-agent /bin/bash

clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov .pytest_cache .ruff_cache

reset:
	rm -f accounts.db accounts.db-shm accounts.db-wal
	rm -rf memory/*.db memory/*.db-shm memory/*.db-wal
	rm -rf output/*
