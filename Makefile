.PHONY: help setup dev test lint docker-up docker-down clean

# ══════════════════════════════════════════════════════════════
# RivalWatch — Development Commands
# ══════════════════════════════════════════════════════════════

help: ## Show this help message
	@echo ""
	@echo "  RivalWatch — Development Commands"
	@echo "  ══════════════════════════════════"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""

# ──────────────────────────────────────────────────────────────
# Setup
# ──────────────────────────────────────────────────────────────

setup: ## First-time setup (backend + dashboard)
	@echo "📦 Setting up backend..."
	cd backend && python -m venv .venv
	cd backend && .venv/bin/pip install -r requirements.txt
	cd backend && playwright install chromium
	@echo "📦 Setting up dashboard..."
	cd dashboard && npm install
	@echo "📋 Creating .env from template..."
	@test -f .env || cp .env.example .env
	@echo ""
	@echo "✅ Setup complete! Edit .env with your API keys, then run: make dev"

setup-win: ## First-time setup for Windows
	@echo "📦 Setting up backend..."
	cd backend && python -m venv .venv
	cd backend && .venv\Scripts\pip install -r requirements.txt
	cd backend && playwright install chromium
	@echo "📦 Setting up dashboard..."
	cd dashboard && npm install
	@echo "📋 Creating .env from template..."
	@if not exist .env copy .env.example .env
	@echo ""
	@echo "✅ Setup complete! Edit .env with your API keys, then run: make dev"

# ──────────────────────────────────────────────────────────────
# Development
# ──────────────────────────────────────────────────────────────

dev: ## Start both backend and dashboard in dev mode
	@echo "🚀 Starting RivalWatch..."
	@echo "   Backend:   http://localhost:8000"
	@echo "   Dashboard: http://localhost:3000"
	@echo "   API Docs:  http://localhost:8000/docs"
	@echo ""
	$(MAKE) -j2 dev-backend dev-dashboard

dev-backend: ## Start backend only
	cd backend && .venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-dashboard: ## Start dashboard only
	cd dashboard && npm run dev

dev-backend-win: ## Start backend only (Windows)
	cd backend && .venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ──────────────────────────────────────────────────────────────
# Testing
# ──────────────────────────────────────────────────────────────

test: ## Run all tests
	cd backend && .venv/bin/pytest -v
	cd dashboard && npm test

test-backend: ## Run backend tests only
	cd backend && .venv/bin/pytest -v

test-dashboard: ## Run dashboard tests only
	cd dashboard && npm test

# ──────────────────────────────────────────────────────────────
# Linting & Formatting
# ──────────────────────────────────────────────────────────────

lint: ## Run linters
	cd backend && .venv/bin/ruff check .
	cd dashboard && npx eslint .

format: ## Auto-format code
	cd backend && .venv/bin/ruff format .
	cd dashboard && npx prettier --write .

# ──────────────────────────────────────────────────────────────
# Docker
# ──────────────────────────────────────────────────────────────

docker-up: ## Start with Docker Compose
	docker compose up -d --build
	@echo ""
	@echo "✅ RivalWatch is running!"
	@echo "   Dashboard: http://localhost:3000"
	@echo "   API:       http://localhost:8000"
	@echo "   API Docs:  http://localhost:8000/docs"

docker-down: ## Stop Docker Compose
	docker compose down

docker-logs: ## View Docker logs
	docker compose logs -f

# ──────────────────────────────────────────────────────────────
# Database
# ──────────────────────────────────────────────────────────────

db-migrate: ## Create a new migration
	cd backend && .venv/bin/alembic revision --autogenerate -m "$(msg)"

db-upgrade: ## Apply migrations
	cd backend && .venv/bin/alembic upgrade head

# ──────────────────────────────────────────────────────────────
# Cleanup
# ──────────────────────────────────────────────────────────────

clean: ## Remove generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/.venv dashboard/.next
	@echo "🧹 Cleaned!"
