# RivalWatch Dashboard

Frontend for [RivalWatch](../README.md) built with **Next.js 16**, **React 19**, **TypeScript**, **Tailwind CSS v4**, and **Recharts**.

## Running Locally

From the repository root, use the one-command launcher (recommended):

```bash
python scripts/run.py
```

Or run the dashboard standalone (expects the FastAPI backend on `http://localhost:8000`):

```bash
npm install
npm run dev
```

## Verification

```bash
npx tsc --noEmit
npx eslint . --max-warnings=0
npm run build
```

See [`../AGENTS.md`](../AGENTS.md) and [`AGENTS.md`](AGENTS.md) for conventions.
