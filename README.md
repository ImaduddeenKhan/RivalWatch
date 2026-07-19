<div align="center">

# 🔭 RivalWatch

### Real-Time Competitor Intelligence Platform

**Monitor competitors. Detect changes. Get AI insights. Stay ahead.**

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB.svg)](https://python.org)
[![Next.js 15](https://img.shields.io/badge/Next.js-15-000000.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)

[Features](#-features) · [Quick Start](#-quick-start) · [Installation](#-installation) · [Configuration](#-configuration) · [Contributing](#-contributing)

</div>

---

## What is RivalWatch?

RivalWatch is an **open-source** competitor analysis agent that automatically monitors your competitors' websites, pricing pages, product launches, and more. It uses **AI-powered analysis** to detect meaningful changes and sends you real-time alerts via email, Slack, or Discord — so you never miss a competitor move.

**Built for everyone** — whether you're a solo founder, a product team, or an enterprise. No technical background needed to get started.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🌐 **Multi-Source Monitoring** | Track websites, pricing pages, product pages, blogs, and news |
| 🤖 **AI-Powered Analysis** | LLM analyzes changes and generates actionable insights |
| 🔄 **Self-Healing Scraping** | Crawl4AI uses AI to understand pages — doesn't break when sites redesign |
| ⏰ **Configurable Frequency** | Set monitoring intervals per competitor (15min to daily) |
| 🚨 **Smart Alerts** | Prioritized notifications (Critical/High/Medium/Low) |
| 📧 **Multi-Channel Notifications** | Email, Slack, and Discord |
| 📊 **Beautiful Dashboard** | Dark-themed Next.js dashboard with charts and timelines |
| 💬 **AI Chat Assistant** | Ask questions about competitors in natural language |
| 📈 **Competitor Comparison** | Side-by-side analytics and trend tracking |
| 🔌 **Multi-LLM Support** | OpenAI, Claude, Gemini, or Ollama (local/free) |
| 🐳 **One-Command Docker Setup** | `docker compose up` and you're running |
| 📦 **Zero-Config Database** | SQLite — no database server needed |

---

## 🖥️ Dashboard Preview

![RivalWatch Dashboard Overview](docs/assets/dashboard-preview.png)

*Dark-mode enterprise dashboard featuring competitor activity tracking, live monitors, priority alert badges, and multi-channel notification status.*

---

## 🚀 Quick Start

### Using Docker (Recommended — Works on Linux, Mac, Windows)

```bash
# 1. Clone the repository
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# 2. Set up your environment
cp .env.example .env

# 3. Edit .env — add at least one AI API key (see Configuration section below)
# Linux/Mac: nano .env
# Windows: notepad .env

# 4. Start everything with one command
docker compose up -d --build

# 5. Open your browser
# Dashboard: http://localhost:3000
# API Docs:  http://localhost:8000/docs
```

That's it! 🎉 Open `http://localhost:3000` and add your first competitor.

---

## 📦 Installation

### Prerequisites

| Requirement | Version | Check |
|-------------|---------|-------|
| **Docker** (recommended) | 20+ | `docker --version` |
| **Python** (manual setup) | 3.11+ | `python --version` |
| **Node.js** (manual setup) | 20+ | `node --version` |
| **Git** | Any | `git --version` |

### Option A: Docker Compose (Recommended)

Easiest method — works on any OS. Handles all dependencies automatically.

```bash
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch
cp .env.example .env
# Edit .env with your API keys
docker compose up -d --build
```

### Option B: Manual Setup

For developers who want to run without Docker.

<details>
<summary><strong>🐧 Linux</strong></summary>

```bash
# Clone
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium --with-deps

# Dashboard
cd ../dashboard
npm install

# Configure
cd ..
cp .env.example .env
nano .env  # Add your API keys

# Start backend (Terminal 1)
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Start dashboard (Terminal 2)
cd dashboard
npm run dev
```
</details>

<details>
<summary><strong>🍎 macOS</strong></summary>

```bash
# Install prerequisites (if needed)
brew install python@3.11 node@20

# Clone
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Dashboard
cd ../dashboard
npm install

# Configure
cd ..
cp .env.example .env
open -e .env  # Opens in TextEdit — add your API keys

# Start backend (Terminal 1)
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Start dashboard (Terminal 2)
cd dashboard && npm run dev
```
</details>

<details>
<summary><strong>🪟 Windows</strong></summary>

```powershell
# Clone
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

# Dashboard
cd ..\dashboard
npm install

# Configure
cd ..
copy .env.example .env
notepad .env  # Add your API keys

# Start backend (Terminal 1)
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000

# Start dashboard (Terminal 2)
cd dashboard
npm run dev
```
</details>

---

## 🔑 Configuration

RivalWatch is configured via a `.env` file. Copy the template and fill in your values:

```bash
cp .env.example .env
```

### Required: AI Provider (pick at least one)

You need **one** AI API key. The cheapest option is Google Gemini (has a free tier) or Ollama (completely free, runs locally).

| Provider | How to Get Your Key | Set in `.env` |
|----------|-------------------|---------------|
| **OpenAI** | 1. Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys)<br>2. Click "Create new secret key"<br>3. Copy the key (starts with `sk-`) | `OPENAI_API_KEY=sk-...`<br>`AI_MODEL=gpt-5.5` |
| **Anthropic Claude** | 1. Go to [console.anthropic.com](https://console.anthropic.com/settings/keys)<br>2. Click "Create Key"<br>3. Copy the key (starts with `sk-ant-`) | `ANTHROPIC_API_KEY=sk-ant-...`<br>`AI_MODEL=claude-sonnet-5` |
| **Google Gemini** ⭐ Free tier | 1. Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey)<br>2. Click "Create API key"<br>3. Copy the key | `GEMINI_API_KEY=AI...`<br>`AI_MODEL=gemini/gemini-3.5-flash` |
| **Ollama** 🆓 Local | 1. Install from [ollama.ai](https://ollama.ai/download)<br>2. Run `ollama pull llama3`<br>3. Ollama runs at localhost:11434 | `OLLAMA_BASE_URL=http://localhost:11434`<br>`AI_MODEL=ollama/llama3` |

### Optional: Notifications

<details>
<summary><strong>📧 Email (Gmail SMTP)</strong></summary>

1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. You need **2-Factor Authentication** enabled first
3. Select "Mail" → "Other (Custom name)" → Enter "RivalWatch"
4. Copy the 16-character App Password
5. Set in `.env`:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx-xxxx-xxxx-xxxx    # App Password, NOT your Gmail password
SMTP_FROM=your-email@gmail.com
ALERT_EMAIL_TO=where-to-send@email.com
```
</details>

<details>
<summary><strong>💬 Slack Webhook</strong></summary>

1. Go to [api.slack.com/apps](https://api.slack.com/apps) → "Create New App" → "From Scratch"
2. Name it "RivalWatch", select your workspace
3. Go to **Incoming Webhooks** → Toggle **On**
4. Click **"Add New Webhook to Workspace"**
5. Select a channel (e.g., #competitor-alerts)
6. Copy the Webhook URL
7. Set in `.env`:
```
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T.../B.../xxxxx
```
</details>

<details>
<summary><strong>🎮 Discord Webhook</strong></summary>

1. Open Discord → Go to your server
2. **Server Settings** → **Integrations** → **Webhooks**
3. Click **"New Webhook"**
4. Name it "RivalWatch", select a channel
5. Click **"Copy Webhook URL"**
6. Set in `.env`:
```
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/1234567890/xxxxxxxxx
```
</details>

### Optional: Security

Generate a secure secret key:

```bash
# Linux/Mac
openssl rand -hex 32

# Windows PowerShell
python -c "import secrets; print(secrets.token_hex(32))"
```

Set it in `.env`:
```
SECRET_KEY=your-generated-secret-key-here
```

### All Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `AI_MODEL` | ✅ | `gpt-5.5` | LLM model name |
| `OPENAI_API_KEY` | If using OpenAI | — | OpenAI API key |
| `ANTHROPIC_API_KEY` | If using Claude | — | Anthropic API key |
| `GEMINI_API_KEY` | If using Gemini | — | Google Gemini API key |
| `OLLAMA_BASE_URL` | If using Ollama | `http://localhost:11434` | Ollama server URL |
| `SMTP_HOST` | No | `smtp.gmail.com` | SMTP server |
| `SMTP_PORT` | No | `587` | SMTP port |
| `SMTP_USER` | No | — | SMTP username |
| `SMTP_PASSWORD` | No | — | SMTP password / App Password |
| `SMTP_FROM` | No | — | Sender email address |
| `ALERT_EMAIL_TO` | No | — | Recipient email address |
| `SLACK_WEBHOOK_URL` | No | — | Slack webhook URL |
| `DISCORD_WEBHOOK_URL` | No | — | Discord webhook URL |
| `SECRET_KEY` | No | `change-me...` | Session signing key |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./data/rivalwatch.db` | Database connection |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `DASHBOARD_URL` | No | `http://localhost:3000` | Dashboard URL (for CORS) |

---

## 🤖 Using with AI Coding Agents

If you want to extend RivalWatch using **Claude Code**, **Cursor**, **Windsurf**, or any AI coding agent, use this prompt:

See [`docs/coding-agent-prompt.md`](docs/coding-agent-prompt.md) for the full prompt.

> **Important**: AI coding agents **cannot** set up your `.env` credentials. You must manually:
> 1. Copy `.env.example` to `.env`
> 2. Add your API keys (see [Configuration](#-configuration) above)
> 3. Then let the coding agent handle the rest

---

## 📚 API Documentation

Once running, interactive API docs are available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/competitors` | List all competitors |
| `POST` | `/api/competitors` | Add a competitor |
| `POST` | `/api/competitors/{id}/scan` | Trigger manual scan |
| `GET` | `/api/alerts` | Get alert feed |
| `GET` | `/api/analytics/overview` | Dashboard stats |
| `POST` | `/api/chat` | AI chat |

---

## 🗺️ Roadmap

- [x] Core competitor monitoring
- [x] AI-powered change detection
- [x] Multi-channel notifications
- [x] Dashboard with timeline
- [x] AI Chat Assistant
- [ ] Competitive SWOT Generator
- [ ] Price History Charts
- [ ] Sentiment Analysis (G2, Trustpilot)
- [ ] Social Media Monitoring
- [ ] Job Posting Intelligence
- [ ] App Store Tracker
- [ ] SEC Filing Monitor
- [ ] PDF Report Generation
- [ ] Competitor Tech Stack Detection
- [ ] Market Positioning Map
- [ ] Webhook API for custom integrations

---

## 🤝 Contributing

We welcome contributions from everyone! Whether you're fixing a typo or building a major feature, your help is valued.

See [**CONTRIBUTING.md**](CONTRIBUTING.md) for:
- Development setup
- Coding standards
- How to add new data sources
- Pull request process

**Good first issues** are labeled [`good first issue`](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) — perfect for your first contribution!

---

## 📄 License

[MIT License](LICENSE) — use RivalWatch freely in personal and commercial projects.

---

<div align="center">

**⭐ Star this repo if you find it useful!**

Built with ❤️ by the open source community

</div>
