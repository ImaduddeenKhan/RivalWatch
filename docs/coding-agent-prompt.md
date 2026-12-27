# RivalWatch — Coding Agent Prompt

RivalWatch is **agent-ready out of the box**. All primary rules, architecture details, and exact test commands live in [`AGENTS.md`](../AGENTS.md) at the repository root.

## Copy-Paste Setup Prompt

```text
Read AGENTS.md and llms.txt in this repository.
1. Set up RivalWatch locally using `python scripts/run.py --no-browser` (no Docker).
2. Verify `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/api/system/status` return 200.
3. Tell me the local Dashboard and API Docs URLs and whether AI is running in `ai` or `diff_fallback` mode.
4. Do not ask me to paste API keys into chat — remind me where to add them locally in `.env`.
```

## Copy-Paste Feature Development Prompt

```text
Read AGENTS.md (and dashboard/AGENTS.md if touching frontend code).
Implement: <describe feature here>.

Requirements:
- Keep RivalWatch runnable locally without Docker.
- Preserve diff-fallback behavior when no AI key is configured.
- Validate any external URLs with validate_http_url().
- Run and pass:
  - backend: `ruff check .`, `mypy app/`, `pytest -v --tb=short`
  - dashboard: `npx tsc --noEmit`, `npx eslint . --max-warnings=0`, `npm run build`
```

## Tool Integration Files

- [`AGENTS.md`](../AGENTS.md) — Universal single source of truth
- [`CLAUDE.md`](../CLAUDE.md) — Claude Code pointer (`@AGENTS.md`)
- [`.cursor/rules/rivalwatch.mdc`](../.cursor/rules/rivalwatch.mdc) — Cursor rules
- [`.github/copilot-instructions.md`](../.github/copilot-instructions.md) — GitHub Copilot instructions
- [`llms.txt`](../llms.txt) — Compact LLM/agent documentation index
