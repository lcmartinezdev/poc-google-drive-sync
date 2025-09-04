.PHONY: help install test run clean lint format

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	uv sync --extra dev

test:  ## Run tests with pytest
	uv run python -m pytest tests/ -v

test-quiet:  ## Run tests in quiet mode
	uv run python -m pytest tests/ -q

test-coverage:  ## Run tests with coverage report
	uv run python -m pytest tests/ --cov=src --cov-report=html

run:  ## Run the Flask development server
	uv run python main.py

run-prod:  ## Run with Gunicorn (production)
	uv run gunicorn --bind 0.0.0.0:8080 --workers 1 --threads 8 --timeout 0 main:app

clean:  ## Clean up cache and temporary files
	rm -rf __pycache__ .pytest_cache .coverage htmlcov *.pyc

lint:  ## Run linting (if tools are available)
	@command -v ruff >/dev/null 2>&1 && uv run ruff check . || echo "Ruff not installed"

format:  ## Format code (if tools are available)
	@command -v ruff >/dev/null 2>&1 && uv run ruff format . || echo "Ruff not installed"

docker-build:  ## Build Docker image
	docker build -t google-drive-sync-webhook .

docker-run:  ## Run Docker container
	docker run -p 8080:8080 --env-file .env google-drive-sync-webhook

deploy-gcp:  ## Deploy to Google Cloud Run (requires gcloud setup)
	gcloud builds submit --tag gcr.io/$(PROJECT_ID)/google-drive-sync-webhook
	gcloud run deploy google-drive-sync-webhook \
		--image gcr.io/$(PROJECT_ID)/google-drive-sync-webhook \
		--platform managed \
		--region us-central1 \
		--allow-unauthenticated
