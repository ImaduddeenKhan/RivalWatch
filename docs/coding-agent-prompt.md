# RivalWatch — Coding Agent Prompt

Use this prompt when working with AI coding agents (Claude Code, Cursor, Windsurf, GitHub Copilot Workspace, etc.) to make changes to RivalWatch.

---

## Prompt

```
You are working on RivalWatch, an open-source real-time competitor intelligence platform.

## Tech Stack
- Backend: Python 3.11+ / FastAPI / SQLAlchemy (async) / SQLite
- Scraping: Crawl4AI + Playwright
- AI: LiteLLM (multi-provider: OpenAI, Claude, Gemini, Ollama)
- Scheduler: APScheduler
- Frontend: Next.js 15 / TypeScript / Tailwind CSS / shadcn/ui
- Notifications: Email (SMTP) / Slack / Discord webhooks

## Project Structure
- `/backend/app/` — FastAPI application
  - `config.py` — Pydantic Settings (loads .env)
  - `database.py` — Async SQLAlchemy setup
  - `models/` — SQLAlchemy ORM models
  - `schemas/` — Pydantic request/response schemas
  - `api/` — API route handlers
  - `services/` — Business logic (scraper, AI engine, scheduler, notifier)
  - `utils/` — Helpers
- `/dashboard/src/` — Next.js frontend
  - `app/` — App Router pages
  - `components/` — React components
  - `lib/` — API client, utilities
  - `types/` — TypeScript type definitions
- `/docs/` — Extended documentation

## Key Patterns
- All database operations are async (aiosqlite)
- Services are singleton instances (import and use directly)
- AI calls go through LiteLLM for provider-agnostic support
- Change detection is two-phase: content hash (fast) then AI analysis (if changed)
- The scheduler runs scanning pipelines: scrape → detect → analyze → alert → notify

## Important Notes
- The .env file must be created manually by copying .env.example
- API keys (OpenAI, Anthropic, Gemini) must be obtained by the user
- Slack/Discord webhooks must be created manually in those platforms
- Gmail SMTP requires an App Password (not regular password)
- The SQLite database auto-creates on first startup
```

---

## Tips for Coding Agents

1. **Backend changes**: Always update both the model (SQLAlchemy) and schema (Pydantic) when adding new fields
2. **New API endpoints**: Add to the appropriate file in `backend/app/api/` and register in `router.py`
3. **New data sources**: Follow the pattern in `scraper.py` — add a method, then add AI prompts in `ai_engine.py`
4. **Dashboard components**: Use shadcn/ui components and follow the dark theme design system
5. **Environment variables**: Add new ones to both `config.py` (Settings class) and `.env.example`
