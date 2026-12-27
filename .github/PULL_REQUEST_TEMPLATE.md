## Description

<!-- Provide a brief description of your changes -->

## Type of Change

- [ ] 🐛 Bug fix (non-breaking change that fixes an issue)
- [ ] ✨ New feature (non-breaking change that adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] 📚 Documentation / agent guide update
- [ ] 🔧 Refactor (no functional changes)
- [ ] 🧪 Tests (adding or updating tests)

## Related Issue

<!-- Link any related issues: Fixes #123, Closes #456 -->

## Verification

- [ ] Backend lint: `ruff check .` (0 errors)
- [ ] Backend types: `mypy app/` (0 errors)
- [ ] Backend tests: `pytest -v --tb=short` (passing, isolated temp DB)
- [ ] Dashboard types: `npx tsc --noEmit` (0 errors)
- [ ] Dashboard lint: `npx eslint . --max-warnings=0` (0 errors, 0 warnings)
- [ ] Dashboard build: `npm run build` (passing)
- [ ] Manual local test via `python scripts/run.py` (or `start.bat` / `./start.sh`)

## Screenshots / Demo (if applicable)

<!-- Add before/after screenshots or a short clip for UI changes -->

## Checklist

- [ ] I followed [`AGENTS.md`](../AGENTS.md) coding, security, and fallback rules
- [ ] No secrets or `.env` files are committed
- [ ] I added or updated tests where applicable
- [ ] I updated docs (`README.md`, `AGENTS.md`, `llms.txt`) if behavior or commands changed
