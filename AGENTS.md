# AGENTS.md — RivalWatch Agent Guide

This is the single source of truth for AI coding agents working on **RivalWatch** (Claude Code, Cursor, Codex, GitHub Copilot, Antigravity, Windsurf, etc.).

## Project Overview

RivalWatch is an open-source, **no-Docker-required** competitor intelligence platform. It monitors competitor websites on a schedule, detects normalized content changes (with AI summaries or a free diff-based fallback), stores snapshots and alerts in SQLite, sends Email/Slack/Discord notifications, and exposes a Next.js dashboard plus a FastAPI REST API.

- **Repository**: https://github.com/ImaduddeenKhan/RivalWatch
- **License**: MIT
- **Local philosophy**: Keep setup zero-friction with only **Python 3.11+** and **Node.js 20+** (no required Docker, Redis, or external database server).

## Architecture & Directory Layout

```text
RivalWatch/
├── start.bat / start.sh        # One-command OS wrappers for scripts/run.py
├── scripts/run.py              # Pure-stdlib cross-platform setup + launcher
├── .env.example                # Environment template (AI key is OPTIONAL)
├── backend/                    # FastAPI + SQLAlchemy (async) + Crawl4AI + LiteLLM
│   ├── app/
│   │   ├── main.py             # App entrypoint & lifespan (DB init + scheduler)
│   │   ├── config.py           # Pydantic Settings (loads root .env; resolves SQLite path)
│   │   ├── database.py         # Async SQLAlchemy engine & session factory
│   │   ├── models/             # Competitor, Snapshot, Alert, Analysis ORM models
│   │   ├── schemas/            # Pydantic request/response schemas & URL validation
│   │   ├── api/                # REST endpoints (mounted under /api)
│   │   │   ├── router.py       # Route registration
│   │   │   ├── competitors.py  # CRUD, background scan, scan-status, HTML report
│   │   │   ├── snapshots.py    # Snapshot history & unified diff endpoint
│   │   │   ├── alerts.py       # Alert feed, mark read, delete, stats
│   │   │   ├── analytics.py    # Overview, timeline, comparison matrix
│   │   │   ├── chat.py         # Multi-turn AI chat scoped to all or one competitor
│   │   │   └── system.py       # Safe diagnostics (/status) & test notifications
│   │   ├── services/           # scraper, change_detector, ai_engine, notifier, scheduler, report_generator
│   │   └── utils/helpers.py    # Hashing, normalization, unified diff, SSRF URL validator
│   ├── tests/
│   │   ├── conftest.py         # Isolated temp SQLite fixture (disables auto_scan_on_create)
│   │   └── test_api.py         # API + unit tests
│   └── pyproject.toml          # Ruff, pytest, and mypy config
├── dashboard/                  # Next.js 16 + React 19 + TypeScript + Tailwind v4
│   ├── src/app/                # App Router pages: /, /competitors, /competitors/[id], /alerts, /analytics, /chat, /settings
│   ├── src/components/layout/  # Sidebar navigation + live API health indicator
│   ├── src/lib/api.ts          # Typed HTTP client for FastAPI
│   ├── src/lib/utils.ts        # Formatting, safe URL parsing, badge helpers
│   └── src/types/index.ts      # Shared TypeScript interfaces
└── docs/                       # Extended architecture, deployment, and guides
```

## Quick Start for Agents (Setting Up Locally)

When a user asks you to set up RivalWatch on their machine:

1. **Check prerequisites**: Python 3.11+ (`python --version`) and Node.js 20+ (`node --version`).
2. **Run the one-command launcher**:
   - Windows: `start.bat` or `python scripts/run.py`
   - macOS/Linux: `./start.sh` or `python3 scripts/run.py`
   - Headless / CI / no auto-open browser: `python scripts/run.py --no-browser`
   - Skip reinstall when already set up: `python scripts/run.py --skip-install`
3. **Verify health**:
   - Backend health: `GET http://127.0.0.1:8000/health`
   - Safe diagnostics: `GET http://127.0.0.1:8000/api/system/status`
   - API docs: `http://localhost:8000/docs`
   - Dashboard: `http://localhost:3000`
4. **Never ask users for secrets in chat or commit `.env`**: RivalWatch works immediately in `diff_fallback` mode with no API key. If the user wants AI summaries/chat or alerts, tell them to edit `.env` locally.

## Exact Verification Commands

Run all relevant checks before finishing any code change:

### Backend (from `backend/`)
```bash
# Windows: .venv\Scripts\python.exe -m ...   |   macOS/Linux: .venv/bin/python -m ...
python -m ruff check .
python -m mypy app/
python -m pytest -v --tb=short
```

### Dashboard (from `dashboard/`)
```bash
npx tsc --noEmit
npx eslint . --max-warnings=0
npm run build
```

## Core Engineering Rules

1. **Keep tests isolated**: Always use the `client` fixture in `backend/tests/conftest.py`. Never let tests read/write `backend/data/rivalwatch.db`.
2. **Security & SSRF**: Validate all user-supplied URLs with `validate_http_url()` in `app/utils/helpers.py` (blocks localhost, link-local, and private IPs). Escape HTML via `html.escape()` in email templates (`notifier.py`). Never expose API keys or passwords in API responses or logs.
3. **AI & fallback parity**: Every feature that invokes `ai_engine` must check `ai_engine.is_configured()` and fail gracefully (or fall back to diff-based logic) when no API key is configured. Pass `api_key` explicitly through LiteLLM rather than assuming `pydantic-settings` populates `os.environ`.
4. **Safe frontend URLs & errors**: Use `safeHostname()` and `safePathname()` from `dashboard/src/lib/utils.ts` instead of raw `new URL(...)`. Surface API errors to users in visible UI banners — never swallow them silently.
5. **No hidden build errors**: Keep `typescript.ignoreBuildErrors` out of `dashboard/next.config.ts`.
6. **Follow Next.js 16 conventions**: See `dashboard/AGENTS.md` before changing Next.js routing or React hooks. Avoid calling `setState` synchronously inside `useEffect` (`react-hooks/set-state-in-effect`).
7. **Relative DB paths**: Always resolve SQLite paths via `settings.resolved_database_url` (anchored to `BACKEND_ROOT`) so CWD never splits databases.
8. **Minimal, focused changes**: Don't add Docker/Redis/external services as requirements for core local workflows. Update docs whenever changing endpoints, env vars, or commands.

## Adding a New Feature / Data Source

1. Add or update SQLAlchemy model in `backend/app/models/` and Pydantic schema in `backend/app/schemas/`.
2. Add scraping/extraction logic in `backend/app/services/scraper.py` (reuse crawler, validate URLs, add retries).
3. Add AI prompt (with non-AI fallback if possible) in `backend/app/services/ai_engine.py`.
4. Register endpoints in `backend/app/api/` and mount in `router.py`.
5. Add TypeScript types in `dashboard/src/types/index.ts`, API helpers in `dashboard/src/lib/api.ts`, and UI in `dashboard/src/app/`.
6. Add tests in `backend/tests/` and run all verification commands above.
