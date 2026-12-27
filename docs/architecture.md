# RivalWatch — Architecture

RivalWatch is an open-source, **local-first (no Docker required)** competitor intelligence platform organized around four clean layers:

1. **Data Acquisition** — Crawl4AI + Playwright renders JavaScript pages using a shared browser with retries and SSRF URL validation.
2. **Change Detection & Intelligence** — Normalized SHA-256 hashing filters whitespace noise, then sends compact unified diffs to LiteLLM (OpenAI, Claude, Gemini, Ollama) — or runs a zero-key heuristic fallback (`diff_fallback` mode).
3. **Orchestration** — In-process APScheduler manages per-competitor monitoring intervals (rebuilt from SQLite on startup) with non-blocking background manual scans and immediate initial scans on competitor creation.
4. **Delivery** — Next.js 16 dashboard, REST API, HTML reports, digest rollups, and HTML-escaped Email/Slack/Discord alerts.

## Data Flow

```mermaid
flowchart TD
    Add["User adds competitor via Dashboard / API"] --> Val["SSRF URL validation (validate_http_url)"]
    Val --> DB[("SQLite (anchored to BACKEND_ROOT)")]
    Val --> Job["APScheduler interval job + immediate background scan"]
    Job --> Scrape["Crawl4AI + Playwright (shared browser + retries)"]
    Scrape --> Hash["Normalized SHA-256 comparison"]
    Hash -->|Unchanged| Snap["Save Snapshot (has_changes=false)"]
    Hash -->|Changed| CheckAI{"AI key configured?"}
    CheckAI -->|Yes| LLM["LiteLLM unified diff analysis"]
    CheckAI -->|No / Error| Fallback["Heuristic diff + keyword priority"]
    LLM --> Alert["Create Snapshot + Alert"]
    Fallback --> Alert
    Alert --> Notify["Email / Slack / Discord notifier"]
```

## Database Schema (Managed with Alembic)

| Table | Purpose |
|---|---|
| `competitors` | Monitored companies, URLs, cadence, and status |
| `snapshots` | Point-in-time markdown captures and content hashes |
| `alerts` | Detected changes with priority, type, and read state |
| `analyses` | Saved pricing extractions and SWOT analyses (AI or heuristic fallback) |

Initial baseline migration lives at `backend/alembic/versions/0001_initial_schema.py`.

## Key API Endpoints

All endpoints are mounted under `/api` (full Swagger UI at `http://localhost:8000/docs`):

| Route | Purpose |
|---|---|
| `GET /health` | Service health check |
| `GET /api/system/status` | Safe diagnostics (AI mode, channels, scheduler, DB counts) |
| `POST /api/system/test-notification` | Test Email, Slack, or Discord delivery |
| `GET/POST /api/competitors` | List / create competitors |
| `GET/PUT/DELETE /api/competitors/{id}` | Manage a competitor |
| `POST /api/competitors/{id}/scan?wait=false` | Non-blocking background scan |
| `GET /api/competitors/{id}/scan-status` | Live scan state & latest result |
| `GET /api/competitors/{id}/report` | HTML intelligence report |
| `GET /api/competitors/{id}/analyses` | List saved pricing & SWOT analyses |
| `POST /api/competitors/{id}/analyze/pricing` | Extract pricing plans |
| `POST /api/competitors/{id}/analyze/swot` | Generate SWOT analysis |
| `GET /api/snapshots/{id}/diff?compare_with={old_id}` | Unified diff between snapshots |
| `GET /api/alerts` · `DELETE /api/alerts/{id}` · `/stats` | Alert feed & stats |
| `GET /api/analytics/overview` · `/comparison` | Dashboard stats & matrix |
| `GET /api/analytics/digest` · `POST /api/analytics/digest/send` | Preview / dispatch digest rollup |
| `POST /api/chat` | Multi-turn AI chat (global or competitor-scoped) |
