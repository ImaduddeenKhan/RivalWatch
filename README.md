<div align="center">

# 🔭 RivalWatch

### Open-Source, Local-First Competitor Intelligence Platform

**Monitor competitors. Detect real changes. Get instant alerts. No Docker required.**

[![CI](https://img.shields.io/github/actions/workflow/status/ImaduddeenKhan/RivalWatch/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/ImaduddeenKhan/RivalWatch/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/ImaduddeenKhan/RivalWatch?style=flat-square&logo=github)](https://github.com/ImaduddeenKhan/RivalWatch/stargazers)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](CONTRIBUTING.md)
[![No Docker Required](https://img.shields.io/badge/Docker-Not%20Required-success.svg?style=flat-square)](#quick-start)
[![Agent Ready](https://img.shields.io/badge/AI%20Agents-AGENTS.md-8A2BE2?style=flat-square)](AGENTS.md)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)

<br />

[**Quick Start**](#quick-start) · [**AI Agent Setup**](#set-up-with-your-ai-agent) · [**Architecture**](#architecture) · [**Features**](#features) · [**Configuration**](#configuration) · [**Roadmap**](#roadmap) · [**Contributing**](#contributing)

</div>

---

## Why RivalWatch?

Most competitor trackers are expensive SaaS tools or require painful Docker + Redis + Postgres stacks. **RivalWatch runs right on your laptop in one command** — and even works **without an AI API key** thanks to built-in normalized diff alerts.

- **For solo founders & devs**: Clone → run `start.bat` / `./start.sh` → start monitoring in under 2 minutes.
- **For product & growth teams**: Track pricing, launches, and copy changes with Slack, Discord, or email alerts.
- **For AI-first developers**: Ships with [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.cursor/rules`](.cursor/rules/rivalwatch.mdc), [`.github/copilot-instructions.md`](.github/copilot-instructions.md), and [`llms.txt`](llms.txt) so your coding agent can set up, verify, and extend RivalWatch effortlessly.

---

## Preview & Visual Workflow

![RivalWatch Dashboard Overview](docs/assets/dashboard-preview.png)

> *Annotated dark-mode Next.js 16 dashboard showing live KPIs, prioritized alerts, active APScheduler jobs, and live API health status.*

### How RivalWatch Works (End-to-End Workflow)

![RivalWatch End-to-End Visual Workflow](docs/assets/workflow-overview.png)

### Step-by-Step Annotated Walkthrough

Each screenshot below highlights the exact controls and what they do — click any step to expand.

<details>
<summary><strong>Step 1 — Add, Search, Edit &amp; Scan Competitors</strong></summary>

![Step 1 — Monitored Competitors](docs/assets/02-competitors.png)

Register rivals with multiple URLs (`/pricing`, `/changelog`, `/features`), SSRF-safe validation, debounced search, pause/resume scheduler controls, and one-click manual scans.

</details>

<details>
<summary><strong>Step 2 — Normalized Snapshot History &amp; Unified Diff Viewer</strong></summary>

![Step 2 — Snapshot Diff Viewer](docs/assets/03-snapshot-diff.png)

Compare any snapshot against its baseline to see exact `+/-` pricing and copy changes without noisy whitespace false positives. Download a standalone HTML report anytime.

</details>

<details>
<summary><strong>Step 3 — Structured Pricing Extraction (AI or Free Fallback)</strong></summary>

![Step 3 — Pricing Extraction](docs/assets/04-pricing-extraction.png)

Extract pricing tiers, billing cycles, and feature lists into a balanced grid stored in SQLite — works with LiteLLM or built-in regex fallback when no API key is configured.

</details>

<details>
<summary><strong>Step 4 — Generated Competitive SWOT Analysis</strong></summary>

![Step 4 — SWOT Analysis](docs/assets/05-swot-analysis.png)

Turn collected alerts and page snapshots into persisted Strengths, Weaknesses, Opportunities, and Threats cards for every tracked competitor.

</details>

<details>
<summary><strong>Step 5 — Prioritized Alerts Feed (Email / Slack / Discord)</strong></summary>

![Step 5 — Alerts Feed](docs/assets/06-alerts.png)

Filter by Critical, High, Medium, or Low severity, inspect unread items highlighted with amber borders, jump straight to source pages, and keep sidebar unread counts in sync.

</details>

<details>
<summary><strong>Step 6 — Recharts Analytics, Matrix &amp; 7-Day Digest</strong></summary>

![Step 6 — Analytics & Digest](docs/assets/07-analytics-digest.png)

Track alert vs. snapshot volume across rivals, see top alert categories via Recharts bar charts, and dispatch a rolled-up 7-day digest in one click.

</details>

<details>
<summary><strong>Step 7 — Multi-Turn AI Intelligence Terminal</strong></summary>

![Step 7 — AI Chat](docs/assets/08-ai-chat.png)

Ask natural-language questions scoped to all competitors or one specific rival using OpenAI, Anthropic Claude, Google Gemini, or local Ollama.

</details>

<details>
<summary><strong>Step 8 — Live System Diagnostics &amp; Notification Tests</strong></summary>

![Step 8 — Settings Diagnostics](docs/assets/09-settings-diagnostics.png)

Inspect real backend readiness (AI active vs. `diff_fallback` mode, Email/Slack/Discord configuration, scheduler jobs, and SQLite counts) — zero secrets are ever exposed.

</details>

<!-- Full screen-recording video walkthrough will be added here upon completing the final checklist item. -->

---

## Quick Start

Only **Python 3.11+** and **Node.js 20+** are required — no Docker, no Redis, no database server.

### Option 1: One-Command Launcher (Recommended)

```bash
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch
```

Then run:

| OS | Command |
|---|---|
| **Windows** | `start.bat` |
| **macOS / Linux** | `./start.sh` |
| **Any OS** | `python scripts/run.py` |

The launcher automatically creates `.env`, builds `backend/.venv`, installs dependencies + Playwright Chromium, installs dashboard packages, starts both servers, and opens your browser:

- **Dashboard**: http://localhost:3000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Live Diagnostics**: http://localhost:8000/api/system/status

> **No API key yet?** RivalWatch runs immediately in **`diff_fallback` mode** (normalized content hashing + unified diffs + pricing/feature keyword alerts). Add an AI key to `.env` anytime to unlock AI summaries and chat.

<details>
<summary><strong>Option 2: Manual Setup (Linux / macOS / Windows)</strong></summary>

```bash
# Backend
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

# Dashboard (separate terminal)
cd dashboard
npm install

# Environment
copy .env.example .env    # Windows (use `cp` on macOS/Linux)

# Start Backend (Terminal 1)
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Start Dashboard (Terminal 2)
cd dashboard
npm run dev
```

</details>

---

## Set Up With Your AI Agent

Using **Claude Code**, **Cursor**, **Codex**, **GitHub Copilot**, **Antigravity**, or **Windsurf**? This repo is **agent-ready out of the box**.

| Tool | File Automatically Read |
|---|---|
| Universal / Codex / Antigravity / Windsurf | [`AGENTS.md`](AGENTS.md) |
| Claude Code | [`CLAUDE.md`](CLAUDE.md) → `@AGENTS.md` |
| Cursor | [`.cursor/rules/rivalwatch.mdc`](.cursor/rules/rivalwatch.mdc) |
| GitHub Copilot | [`.github/copilot-instructions.md`](.github/copilot-instructions.md) |
| Web / LLM Ingestion | [`llms.txt`](llms.txt) |

**Copy-paste prompt for any AI agent:**

```text
Read AGENTS.md in this repository. Set up RivalWatch locally using scripts/run.py
(no Docker), verify /health and /api/system/status return 200, and tell me the local
URLs for the dashboard and API docs. Do not ask me to paste API keys into chat.
```

> Full agent extension guide: [`docs/coding-agent-prompt.md`](docs/coding-agent-prompt.md).

---

## Architecture

```mermaid
flowchart LR
    UI["Next.js 16 Dashboard<br/>(localhost:3000)"] -->|REST API| API["FastAPI Backend<br/>(localhost:8000)"]
    API --> DB[("SQLite<br/>(Zero Config)")]
    API --> SCH["APScheduler<br/>(Per-Competitor Jobs)"]
    SCH --> SCR["Crawl4AI + Playwright<br/>(Shared Browser + Retries)"]
    SCR --> DIF["Normalized Hash +<br/>Unified Diff Detector"]
    DIF -->|"No AI Key"| FB["Heuristic Diff Alerts<br/>(Free Fallback)"]
    DIF -->|"AI Key Set"| LLM["LiteLLM<br/>(OpenAI · Claude · Gemini · Ollama)"]
    FB --> NOT["Notifier<br/>(Email · Slack · Discord)"]
    LLM --> NOT
    NOT --> DB
```

---

## Features

| Feature | Status | Details |
|---|---|---|
| 🌐 **Multi-URL Monitoring** | ✅ Ready | Track websites, pricing pages, blogs, and feature pages |
| ⏰ **Per-Competitor Scheduling** | ✅ Ready | Configurable intervals (15m to daily) + immediate initial scan |
| 🔄 **Normalized Diff Engine** | ✅ Ready | Strips noisy whitespace; unified diffs + snapshot diff viewer in UI |
| 🆓 **Zero-Key Fallback Mode** | ✅ Ready | Works immediately without an API key (diff + keyword alerts) |
| 🤖 **Multi-LLM AI Analysis** | ✅ Ready | OpenAI, Anthropic Claude, Google Gemini, or local Ollama |
| 💬 **Multi-Turn AI Chat** | ✅ Ready | Ask questions scoped to all competitors or one specific target |
| 📄 **HTML Report Export** | ✅ Ready | One-click downloadable competitor intelligence report |
| 🚨 **Multi-Channel Alerts** | ✅ Ready | SMTP Email, Slack, and Discord webhooks + in-app **Test** buttons |
| 🩺 **Live System Diagnostics** | ✅ Ready | Real backend/AI/scheduler/channel status on Settings page |
| 🔒 **Built-In Safety** | ✅ Ready | SSRF URL validation, escaped HTML emails, secret-free `/status` |
| 📊 **Pricing Extraction & Charts** | ✅ Ready | Structured plans (AI or regex fallback) + Recharts activity charts |
| 🧬 **SWOT Generator UI** | ✅ Ready | Generate & persist SWOT analyses per competitor |
| 🗄️ **Alembic Migrations** | ✅ Ready | Versioned SQLite/PostgreSQL schema upgrades (`backend/alembic/`) |
| 📬 **Intelligence Digest** | ✅ Ready | 7-day rollup preview & one-click dispatch via Email / Slack / Discord |
| 🧪 **Demo Data Seeder** | ✅ Ready | `python scripts/seed_demo.py` populates sample rivals, diffs & alerts |

---

## Configuration

The launcher auto-creates `.env` from [`.env.example`](.env.example). **Every key is optional** — add only what you want to enable.

<details>
<summary><strong>🤖 AI Providers (OpenAI, Claude, Gemini, Ollama)</strong></summary>

| Provider | Example `AI_MODEL` | Key Variable |
|---|---|---|
| **OpenAI** | `gpt-4o-mini` | `OPENAI_API_KEY` |
| **Anthropic Claude** | `claude-3-5-haiku-20241022` | `ANTHROPIC_API_KEY` |
| **Google Gemini** *(free tier)* | `gemini/gemini-2.5-flash` | `GEMINI_API_KEY` |
| **Ollama** *(100% local & free)* | `ollama/llama3` | `OLLAMA_BASE_URL=http://localhost:11434` |

Restart after editing `.env` and verify at `http://localhost:3000/settings`.

</details>

<details>
<summary><strong>📧 Email Notifications (Gmail / SMTP)</strong></summary>

1. Enable 2FA on Gmail and create an [App Password](https://myaccount.google.com/apppasswords).
2. Add to `.env`:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=you@gmail.com
SMTP_PASSWORD=xxxx-xxxx-xxxx-xxxx
SMTP_FROM=you@gmail.com
ALERT_EMAIL_TO=alerts@yourdomain.com
```
3. Click **Test** next to Email in `http://localhost:3000/settings`.

</details>

<details>
<summary><strong>💬 Slack & 🎮 Discord Webhooks</strong></summary>

- **Slack**: [api.slack.com/apps](https://api.slack.com/apps) → Create App → Incoming Webhooks → set `SLACK_WEBHOOK_URL=...`
- **Discord**: Server Settings → Integrations → Webhooks → New Webhook → set `DISCORD_WEBHOOK_URL=...`
- Verify delivery using the **Test** buttons on the Settings page.

</details>

---

## API Overview

Full interactive Swagger docs live at **`http://localhost:8000/docs`**.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/api/system/status` | Safe runtime diagnostics (AI mode, channels, scheduler, DB counts) |
| `POST` | `/api/system/test-notification` | Test Email, Slack, or Discord delivery |
| `GET/POST` | `/api/competitors` | List or register competitors |
| `GET/PUT/DELETE` | `/api/competitors/{id}` | Manage a competitor |
| `POST` | `/api/competitors/{id}/scan?wait=false` | Trigger non-blocking background scan |
| `GET` | `/api/competitors/{id}/scan-status` | Poll live scan state & last result |
| `GET` | `/api/competitors/{id}/report` | Generate HTML competitive report |
| `GET` | `/api/snapshots/{id}/diff?compare_with={old_id}` | Unified diff between two snapshots |
| `GET` | `/api/alerts` · `/api/alerts/stats` | Alert feed & priority/type statistics |
| `GET` | `/api/analytics/overview` · `/comparison` | Dashboard stats & competitor matrix |
| `POST` | `/api/chat` | Multi-turn AI chat (all or single competitor) |

---

## Roadmap

- [x] One-command cross-platform local launcher (no Docker)
- [x] Zero-key diff fallback + normalized change detection
- [x] Multi-provider AI engine (OpenAI, Claude, Gemini, Ollama)
- [x] Background scanning, snapshot diff viewer & HTML reports
- [x] Live system diagnostics & notification test buttons
- [x] AI-agent-ready repo (`AGENTS.md`, `CLAUDE.md`, Cursor, Copilot, `llms.txt`)
- [x] Structured pricing extraction & Recharts analytics charts
- [x] SWOT generator endpoint & UI tab
- [x] Alembic database migrations baseline
- [x] On-demand digest summary rollup & dispatch
- [x] Sample / demo data seed script (`scripts/seed_demo.py`)
- [x] Optional Docker files tucked away in [`docs/docker/`](docs/docker/README.md)
- [x] Annotated screenshots & 5-step visual workflow in [`docs/assets/`](docs/assets/)
- [ ] Scheduled recurring digest cron & price history trend line
- [ ] Full screen-recording video walkthrough

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=ImaduddeenKhan/RivalWatch&type=Date)](https://star-history.com/#ImaduddeenKhan/RivalWatch&Date)

---

## Contributing & Community

Contributions of all sizes are welcome!

- **Start here**: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Using an AI agent?**: [`AGENTS.md`](AGENTS.md)
- **Need help?**: [`SUPPORT.md`](SUPPORT.md)
- **Report a security issue**: [`SECURITY.md`](SECURITY.md)
- **Code of Conduct**: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
- **Changelog**: [`CHANGELOG.md`](CHANGELOG.md)

---

## License

Released under the [MIT License](LICENSE). Use RivalWatch freely in personal and commercial projects.

<div align="center">

**If RivalWatch saves you hours of competitor tracking, please ⭐ star the repo!**

</div>
