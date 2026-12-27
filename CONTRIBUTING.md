# Contributing to RivalWatch

First off, **thank you for considering contributing to RivalWatch!** 🎉

Every contribution matters — whether it's fixing a typo, reporting a bug, suggesting a feature, improving docs, or writing code.

> **Using an AI coding agent?** (Claude Code, Cursor, Codex, GitHub Copilot, Antigravity, Windsurf)
> Start by pointing it at [`AGENTS.md`](AGENTS.md) — it holds our complete architecture, rules, and exact test commands.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup (No Docker Required)](#development-setup-no-docker-required)
- [Running Checks](#running-checks)
- [Adding a New Data Source](#adding-a-new-data-source)
- [Pull Request Process](#pull-request-process)

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold it.

## How Can I Contribute?

- **Report bugs**: [Open a Bug Report](../../issues/new?template=bug_report.md) with steps to reproduce and `/api/system/status` output.
- **Suggest features**: [Open a Feature Request](../../issues/new?template=feature_request.md).
- **Improve docs**: Clarify setup guides, add examples, or improve agent instructions.
- **Submit code**: Look for issues labeled `good first issue` or `help wanted`.

## Development Setup (No Docker Required)

### Prerequisites
- **Python 3.11+** (CI runs 3.12)
- **Node.js 20+** (CI runs 22)
- **Git**

### Option A: One-Command Local Launcher (Recommended)

```bash
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Windows:
start.bat
# macOS / Linux:
./start.sh
# Any OS:
python scripts/run.py
```

The launcher creates `.env`, sets up `backend/.venv`, installs dependencies + Playwright Chromium, installs dashboard packages, and runs both services together (`http://localhost:3000` and `http://localhost:8000`).

### Option B: Manual Setup

```bash
# Backend
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

# Dashboard (new terminal)
cd dashboard
npm install

# Run separately
# Backend:   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
# Dashboard: npm run dev
```

## Running Checks

Every PR must pass the exact checks run by [CI](.github/workflows/ci.yml):

```bash
# Backend (from backend/)
ruff check .
mypy app/
pytest -v --tb=short

# Dashboard (from dashboard/)
npx tsc --noEmit
npx eslint . --max-warnings=0
npm run build
```

> Tests use an isolated temporary SQLite database via `backend/tests/conftest.py` and never modify `backend/data/rivalwatch.db`.

## Adding a New Data Source

1. Add or update scraping logic in `backend/app/services/scraper.py` (reuse crawler, validate URLs with `validate_http_url()`, include retries).
2. Add analysis prompts in `backend/app/services/ai_engine.py` — keep a clean non-AI fallback when `ai_engine.is_configured()` is `False`.
3. Update `AlertType` in `backend/app/models/alert.py` if adding a new alert category.
4. Expose endpoints in `backend/app/api/` and mount them in `router.py`.
5. Update dashboard types/API client/UI in `dashboard/src/`.
6. Add tests in `backend/tests/` and update `README.md` / `AGENTS.md`.

## Pull Request Process

1. Fork the repository and create a branch from `main` (e.g. `feat/pricing-history`).
2. Make focused changes following [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
3. Run all backend & dashboard checks listed above.
4. Open a Pull Request and complete the PR checklist.

Thank you for helping make RivalWatch better! 🔭
