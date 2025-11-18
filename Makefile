.PHONY: help setup dev up down logs test test-backend test-frontend clean build

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)BESS Data Analysis - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

setup: ## Initial setup - copy env files and install dependencies
	@echo "$(BLUE)Setting up project...$(NC)"
	@if [ ! -f .env ]; then cp .env.example .env && echo "$(GREEN)Created .env file$(NC)"; fi
	@if [ ! -f backend/.env ]; then cp backend/.env.example backend/.env && echo "$(GREEN)Created backend/.env file$(NC)"; fi
	@if [ ! -f frontend/.env ]; then cp frontend/.env.example frontend/.env && echo "$(GREEN)Created frontend/.env file$(NC)"; fi
	@echo "$(YELLOW)Please update the .env files with your configuration$(NC)"

dev: setup ## Start all services in development mode
	@echo "$(BLUE)Starting all services...$(NC)"
	docker-compose up --build

up: ## Start all services in background
	@echo "$(BLUE)Starting all services in background...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)Services started!$(NC)"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

down: ## Stop all services
	@echo "$(BLUE)Stopping all services...$(NC)"
	docker-compose down
	@echo "$(GREEN)Services stopped!$(NC)"

logs: ## Show logs from all services
	docker-compose logs -f

logs-backend: ## Show backend logs
	docker-compose logs -f backend

logs-frontend: ## Show frontend logs
	docker-compose logs -f frontend

test: test-backend test-frontend ## Run all tests

test-backend: ## Run backend tests
	@echo "$(BLUE)Running backend tests...$(NC)"
	cd backend && python -m pytest

test-frontend: ## Run frontend tests
	@echo "$(BLUE)Running frontend tests...$(NC)"
	cd frontend && npm test

test-backend-cov: ## Run backend tests with coverage
	@echo "$(BLUE)Running backend tests with coverage...$(NC)"
	cd backend && python -m pytest --cov=app --cov-report=html

test-frontend-cov: ## Run frontend tests with coverage
	@echo "$(BLUE)Running frontend tests with coverage...$(NC)"
	cd frontend && npm run test:coverage

clean: down ## Clean up containers, volumes, and build artifacts
	@echo "$(BLUE)Cleaning up...$(NC)"
	docker-compose down -v
	@echo "$(GREEN)Cleanup complete!$(NC)"

build: ## Build all Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	docker-compose build
	@echo "$(GREEN)Build complete!$(NC)"

restart: down up ## Restart all services

status: ## Show status of all services
	docker-compose ps

shell-backend: ## Open a shell in the backend container
	docker-compose exec backend /bin/bash

shell-frontend: ## Open a shell in the frontend container
	docker-compose exec frontend /bin/sh

shell-postgres: ## Open PostgreSQL CLI
	docker-compose exec postgres psql -U postgres -d bess_db

shell-redis: ## Open Redis CLI
	docker-compose exec redis redis-cli

install-backend: ## Install backend dependencies locally
	cd backend && pip install -r requirements.txt

install-frontend: ## Install frontend dependencies locally
	cd frontend && npm install

health: ## Check health of all services
	@echo "$(BLUE)Checking service health...$(NC)"
	@curl -s http://localhost:8000/api/v1/health | python -m json.tool || echo "$(YELLOW)Backend not responding$(NC)"

migrate: ## Run database migrations (when implemented)
	@echo "$(YELLOW)Database migrations not yet implemented$(NC)"

seed: ## Seed database with sample data (when implemented)
	@echo "$(YELLOW)Database seeding not yet implemented$(NC)"
