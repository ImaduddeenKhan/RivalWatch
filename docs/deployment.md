# RivalWatch — Deployment Guide

## Recommended: Local Setup (No Docker Required)

For personal laptops, small teams, and contributors, run RivalWatch directly with Python 3.11+ and Node.js 20+:

```bash
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# Windows:
start.bat
# macOS / Linux:
./start.sh
# Any OS:
python scripts/run.py
```

Optional demo data for exploring charts, diffs, pricing, and SWOT immediately:

```bash
backend/.venv/bin/python scripts/seed_demo.py            # macOS/Linux
backend\.venv\Scripts\python.exe scripts/seed_demo.py    # Windows
```

---

## VPS Deployment (Without Docker)

### Backend
```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium --with-deps
alembic upgrade head
```

Run with systemd binding to `127.0.0.1:8000` behind a reverse proxy (HTTPS + authentication recommended when exposing publicly).

### Dashboard
```bash
cd dashboard
npm ci
NEXT_PUBLIC_API_URL=https://your-domain.com npm run build
npm start
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name rivalwatch.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

> **Security note**: RivalWatch has no built-in user authentication yet. If hosting on a public server, protect it with HTTP Basic Auth, Tailscale, Cloudflare Access, or VPN.

---

## Optional Docker Setup

Docker files are tucked away in [`docs/docker/`](docker/README.md) as an optional alternative:

```bash
cp .env.example .env
docker compose -f docs/docker/docker-compose.yml up -d --build
```

---

## Database Migrations

```bash
cd backend
alembic upgrade head
```

To migrate to PostgreSQL, install `asyncpg`, update `DATABASE_URL` in `.env`, and run `alembic upgrade head`.
