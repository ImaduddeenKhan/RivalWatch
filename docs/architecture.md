# RivalWatch — Architecture

## System Overview

RivalWatch is a real-time competitor intelligence platform built with a clean separation between:

1. **Data Acquisition** — Crawl4AI scrapes competitor websites
2. **Intelligence** — LLMs analyze changes and generate insights
3. **Orchestration** — APScheduler manages monitoring jobs
4. **Delivery** — Multi-channel notifications and a dashboard

## Data Flow

```
User adds competitor via Dashboard
        │
        ▼
  FastAPI creates DB record
  + registers APScheduler job
        │
        ▼
  Scheduler triggers scan
  (configurable interval)
        │
        ▼
  Crawl4AI scrapes URLs
  (Playwright renders JS)
        │
        ▼
  Content hash comparison
  (fast, no AI cost)
        │
        ├── No changes → Log & skip
        │
        ▼
  AI Change Analysis
  (LiteLLM → any provider)
        │
        ▼
  Create Alert + Snapshot
  in SQLite database
        │
        ▼
  Send Notifications
  (Email / Slack / Discord)
        │
        ▼
  Dashboard shows alert
  in real-time feed
```

## Technology Choices

### Why Crawl4AI?
- LLM-based content extraction is "self-healing"
- When competitors redesign their website, the scraper doesn't break
- Clean markdown output is perfect for LLM analysis
- Built-in Playwright browser rendering for JavaScript-heavy sites

### Why LiteLLM?
- One `completion()` API for 100+ LLM providers
- Users just set the model name in `.env`
- No separate integration code per provider

### Why APScheduler?
- In-process scheduler, no Redis/RabbitMQ needed
- Persistent jobs survive restarts
- Per-competitor cron-like scheduling
- Perfect for single-node deployment

### Why SQLite?
- Zero configuration
- No separate database server
- Portable — entire database is one file
- Perfect for small-to-medium team usage
- Easy to upgrade to PostgreSQL later if needed

## Database Schema

| Table | Purpose |
|-------|---------|
| `competitors` | Monitored companies with their config |
| `snapshots` | Point-in-time page captures for history |
| `alerts` | Detected changes with priority/type |
| `analyses` | AI-generated insights (SWOT, pricing, etc.) |

## API Architecture

All endpoints are under `/api/` prefix:

| Route | Purpose |
|-------|---------|
| `GET/POST /api/competitors` | List/create competitors |
| `GET/PUT/DELETE /api/competitors/{id}` | CRUD operations |
| `POST /api/competitors/{id}/scan` | Trigger immediate scan |
| `GET /api/snapshots/competitor/{id}` | Snapshot history |
| `GET /api/alerts` | Alert feed with filters |
| `GET /api/analytics/overview` | Dashboard stats |
| `POST /api/chat` | AI chat interface |
