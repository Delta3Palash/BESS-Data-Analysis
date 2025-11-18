.PHONY: help install dev up down logs test clean build

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)BESS Data Analysis - Development Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

install: ## Install dependencies for local development
	@echo "$(BLUE)Installing backend dependencies...$(NC)"
	cd backend && pip install -r requirements.txt
	@echo "$(BLUE)Installing frontend dependencies...$(NC)"
	cd frontend && npm install
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

setup: ## Initial setup - copy env files and install dependencies
	@echo "$(BLUE)Setting up project...$(NC)"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(GREEN)✓ Created .env file$(NC)"; \
	fi
	@if [ ! -f backend/.env ]; then \
		cp backend/.env.example backend/.env; \
		echo "$(GREEN)✓ Created backend/.env file$(NC)"; \
	fi
	@if [ ! -f frontend/.env ]; then \
		cp frontend/.env.example frontend/.env; \
		echo "$(GREEN)✓ Created frontend/.env file$(NC)"; \
	fi
	@make install
	@echo "$(GREEN)✓ Setup complete!$(NC)"

dev: ## Start all services in development mode with hot-reload
	@echo "$(BLUE)Starting development environment...$(NC)"
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build

up: ## Start all services in production mode
	@echo "$(BLUE)Starting production environment...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)✓ Services started$(NC)"
	@echo ""
	@echo "$(YELLOW)Access the application:$(NC)"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend API: http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"
	@echo "  Metrics: http://localhost:8000/metrics"

down: ## Stop all services
	@echo "$(BLUE)Stopping services...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

restart: ## Restart all services
	@make down
	@make up

logs: ## View logs from all services
	docker-compose logs -f

logs-backend: ## View backend logs
	docker-compose logs -f backend

logs-frontend: ## View frontend logs
	docker-compose logs -f frontend

logs-db: ## View database logs
	docker-compose logs -f postgres

ps: ## Show running services
	docker-compose ps

build: ## Build all Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	docker-compose build
	@echo "$(GREEN)✓ Images built$(NC)"

clean: ## Clean up containers, volumes, and build artifacts
	@echo "$(YELLOW)Cleaning up...$(NC)"
	docker-compose down -v
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

# Testing commands
test: ## Run all tests
	@make test-backend
	@make test-frontend

test-backend: ## Run backend tests
	@echo "$(BLUE)Running backend tests...$(NC)"
	cd backend && pytest -v --cov=app --cov-report=term-missing

test-frontend: ## Run frontend tests
	@echo "$(BLUE)Running frontend tests...$(NC)"
	cd frontend && npm test

test-watch: ## Run frontend tests in watch mode
	cd frontend && npm test -- --watch

coverage: ## Generate coverage reports
	@echo "$(BLUE)Generating coverage reports...$(NC)"
	cd backend && pytest --cov=app --cov-report=html --cov-report=term
	cd frontend && npm test -- --coverage
	@echo "$(GREEN)✓ Coverage reports generated$(NC)"
	@echo "  Backend: backend/htmlcov/index.html"
	@echo "  Frontend: frontend/coverage/index.html"

# Database commands
db-migrate: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	docker-compose exec backend alembic upgrade head

db-reset: ## Reset database (CAUTION: deletes all data)
	@echo "$(RED)⚠ This will delete all data!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v postgres; \
		docker-compose up -d postgres; \
		echo "$(GREEN)✓ Database reset$(NC)"; \
	fi

db-shell: ## Open PostgreSQL shell
	docker-compose exec postgres psql -U bess_user -d bess_db

# Development utilities
shell-backend: ## Open backend container shell
	docker-compose exec backend sh

shell-frontend: ## Open frontend container shell
	docker-compose exec frontend sh

lint: ## Run linters
	@echo "$(BLUE)Running backend linter...$(NC)"
	cd backend && python -m pylint app/
	@echo "$(BLUE)Running frontend linter...$(NC)"
	cd frontend && npm run lint

format: ## Format code
	@echo "$(BLUE)Formatting backend code...$(NC)"
	cd backend && black app/ tests/
	@echo "$(BLUE)Formatting frontend code...$(NC)"
	cd frontend && npm run format

health: ## Check health of all services
	@echo "$(BLUE)Checking service health...$(NC)"
	@curl -s http://localhost:8000/api/v1/health/detailed | python -m json.tool

# Quick start command
quick-start: setup up ## Complete setup and start (first-time users)
	@echo ""
	@echo "$(GREEN)✓✓✓ BESS Data Analysis is running! ✓✓✓$(NC)"
	@echo ""
	@echo "$(YELLOW)Next steps:$(NC)"
	@echo "  1. Open http://localhost:3000 in your browser"
	@echo "  2. Check API docs at http://localhost:8000/docs"
	@echo "  3. View logs with: make logs"
	@echo ""
