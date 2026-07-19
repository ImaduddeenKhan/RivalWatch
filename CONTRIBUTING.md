# Contributing to RivalWatch

First off, **thank you for considering contributing to RivalWatch!** 🎉

Every contribution matters — whether it's fixing a typo, reporting a bug, suggesting a feature, or writing code. This document will guide you through the process.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Adding a New Data Source](#adding-a-new-data-source)
- [Coding Standards](#coding-standards)
- [Pull Request Process](#pull-request-process)
- [Issue Labels](#issue-labels)

## Code of Conduct

This project adheres to the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to the maintainers.

## How Can I Contribute?

### 🐛 Report Bugs
Found a bug? [Open a Bug Report](../../issues/new?template=bug_report.md) with:
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)

### ✨ Suggest Features
Have an idea? [Open a Feature Request](../../issues/new?template=feature_request.md) with:
- The use case
- Your proposed solution
- Alternatives you've considered

### 📚 Improve Documentation
- Fix typos or clarify confusing sections
- Add examples or tutorials
- Translate documentation

### 💻 Submit Code
Look for issues tagged with:
- `good first issue` — Great for newcomers
- `help wanted` — We'd love your help
- `enhancement` — Feature implementations

## Development Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 20+**
- **Git**

### Backend Setup

```bash
# Clone the repo
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Create Python virtual environment
cd backend
python -m venv .venv

# Activate it
# Linux/Mac:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium

# Go back to root and set up env
cd ..
cp .env.example .env
# Edit .env with your API keys

# Start the backend
cd backend
uvicorn app.main:app --reload --port 8000
```

### Dashboard Setup

```bash
cd dashboard
npm install
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
pytest -v

# Dashboard (when tests are added)
cd dashboard
npm test
```

## Project Structure

```
RivalWatch/
├── backend/           # Python FastAPI backend
│   ├── app/
│   │   ├── api/       # API endpoints
│   │   ├── models/    # SQLAlchemy database models
│   │   ├── schemas/   # Pydantic validation schemas
│   │   ├── services/  # Business logic (scraper, AI, notifications)
│   │   └── utils/     # Helper functions
│   └── tests/         # Backend tests
├── dashboard/         # Next.js TypeScript frontend
│   └── src/
│       ├── app/       # Pages (App Router)
│       ├── components/# React components
│       ├── lib/       # API client, utilities
│       └── types/     # TypeScript types
└── docs/              # Extended documentation
```

## Adding a New Data Source

RivalWatch is designed to be extensible. To add a new data source:

1. **Create a new scraping method** in `backend/app/services/scraper.py`
2. **Add analysis prompts** in `backend/app/services/ai_engine.py`
3. **Create an alert type** in `backend/app/models/alert.py` (add to `AlertType` enum)
4. **Add API endpoints** if needed in `backend/app/api/`
5. **Add dashboard UI** for the new data in `dashboard/src/`
6. **Write tests** for your new functionality
7. **Update documentation**

## Coding Standards

### Python (Backend)
- We use **Ruff** for linting and formatting
- Follow **PEP 8** conventions
- Use **type hints** for function signatures
- Write **docstrings** for public functions/classes
- Run `ruff check .` and `ruff format .` before committing

### TypeScript (Dashboard)
- We use **ESLint** for linting
- Follow the existing component patterns
- Use **TypeScript** types (no `any` unless absolutely necessary)
- Run `npx eslint .` before committing

### General
- Write meaningful commit messages
- Keep PRs focused — one feature/fix per PR
- Add tests for new functionality

## Pull Request Process

1. **Fork** the repository
2. **Create a branch** from `main`: `git checkout -b feature/my-feature`
3. **Make your changes** following the coding standards above
4. **Run tests** and linting to make sure everything passes
5. **Commit** with a clear message: `git commit -m "feat: add social media monitoring"`
6. **Push** to your fork: `git push origin feature/my-feature`
7. **Open a Pull Request** against `main`
8. **Fill out the PR template** completely
9. Wait for review — we'll respond within 48 hours

### Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Slack notification support
fix: resolve pricing extraction for dynamic pages
docs: update API reference with new endpoints
refactor: simplify change detection logic
test: add tests for competitor CRUD
chore: update dependencies
```

## Issue Labels

| Label | Description |
|-------|-------------|
| `good first issue` | Great for newcomers to the project |
| `help wanted` | We'd love community help on this |
| `bug` | Something isn't working correctly |
| `enhancement` | New feature or improvement |
| `documentation` | Documentation improvements |
| `needs-triage` | Needs review by maintainers |

---

Thank you for helping make RivalWatch better! 🔭
