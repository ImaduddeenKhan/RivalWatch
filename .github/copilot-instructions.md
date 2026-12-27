# GitHub Copilot Instructions — RivalWatch

Follow [`AGENTS.md`](../AGENTS.md) at the repository root as the single source of truth for:

- Repository layout & no-Docker local workflow (`python scripts/run.py`)
- Backend verification (`ruff check .`, `mypy app/`, `pytest -v --tb=short`)
- Dashboard verification (`npx tsc --noEmit`, `npx eslint . --max-warnings=0`, `npm run build`)
- Security rules (SSRF URL validation, HTML escaping in emails, never leak secrets)
- AI provider handling & mandatory diff-fallback compatibility

For Next.js 16 / React 19 details inside `dashboard/`, also reference [`dashboard/AGENTS.md`](../dashboard/AGENTS.md).
