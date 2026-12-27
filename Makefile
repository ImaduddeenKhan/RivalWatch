.PHONY: help setup setup-win start dev test test-backend lint format clean

# ══════════════════════════════════════════════════════════════
# RivalWatch — Development Commands (No Docker Required)
# ══════════════════════════════════════════════════════════════

help: ## Show this help message
	@echo ""
	@echo "  RivalWatch — Development Commands"
	@echo "  ══════════════════════════════════"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""

# ──────────────────────────────────────────────────────────────
# One-Command Local Start (Recommended)
# ──────────────────────────────────────────────────────────────

start: ## Setup (if needed) and start backend + dashboard locally
	python scripts/run.py

# ──────────────────────────────────────────────────────────────
# Setup
# ──────────────────────────────────────────────────────────────

setup: ## First-time setup (backend + dashboard)
	@echo "Setting up backend..."
	cd backend && python3 -m venv .venv
	cd backend && .venv/bin/pip install -r requirements.txt
	cd backend && .venv/bin/playwright install chromium
	@echo "Setting up dashboard..."
	cd dashboard && npm install
	@echo "Creating .env from template..."
	@test -f .env || cp .env.example .env
	@echo "Setup complete! Run: python3 scripts/run.py"

setup-win: ## First-time setup for Windows
	@echo Setting up backend...
	cd backend && python -m venv .venv
	cd backend && .venv\Scripts\pip install -r requirements.txt
	cd backend && .venv\Scripts\playwright install chromium
	@echo Setting up dashboard...
	cd dashboard && npm install
	@echo Creating .env from template...
	@if not exist .env copy .env.example .env
	@echo Setup complete! Run: start.bat

# ──────────────────────────────────────────────────────────────
# Development
# ──────────────────────────────────────────────────────────────

dev: ## Start both backend and dashboard locally
	python scripts/run.py

dev-backend: ## Start backend only
	cd backend && .venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

dev-dashboard: ## Start dashboard only
	cd dashboard && npm run dev

dev-backend-win: ## Start backend only (Windows)
	cd backend && .venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# ──────────────────────────────────────────────────────────────
# Testing & Quality
# ──────────────────────────────────────────────────────────────

test: ## Run all checks (backend tests + dashboard lint & typecheck)
	cd backend && .venv/bin/pytest -v
	cd dashboard && npx tsc --noEmit && npx eslint . --max-warnings=0

test-backend: ## Run backend tests only
	cd backend && .venv/bin/pytest -v

lint: ## Run linters
	cd backend && .venv/bin/ruff check .
	cd dashboard && npx eslint . --max-warnings=0

format: ## Auto-format code
	cd backend && .venv/bin/ruff format .
	cd dashboard && npx prettier --write .

# ──────────────────────────────────────────────────────────────
# Cleanup
# ──────────────────────────────────────────────────────────────

clean: ## Remove generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/.venv dashboard/.next
	@echo "Cleaned!"
