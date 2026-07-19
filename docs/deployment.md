# RivalWatch — Deployment Guide

## Docker Compose (Recommended)

The easiest way to deploy RivalWatch in production.

### Prerequisites
- Docker and Docker Compose installed
- A server with at least 2GB RAM

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/ImaduddeenKhan/RivalWatch.git
cd RivalWatch

# 2. Configure environment
cp .env.example .env
nano .env  # Edit with your API keys

# 3. Build and start
docker compose up -d --build

# 4. Check status
docker compose ps
docker compose logs -f
```

### Access
- **Dashboard**: http://your-server:3000
- **API**: http://your-server:8000
- **API Docs**: http://your-server:8000/docs

### Updating

```bash
git pull
docker compose up -d --build
```

## VPS Deployment (Without Docker)

### Backend

```bash
# Install Python 3.11+
sudo apt install python3.11 python3.11-venv

# Setup
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Run with systemd
sudo tee /etc/systemd/system/rivalwatch-backend.service << EOF
[Unit]
Description=RivalWatch Backend API
After=network.target

[Service]
Type=simple
User=rivalwatch
WorkingDirectory=/opt/RivalWatch/backend
EnvironmentFile=/opt/RivalWatch/.env
ExecStart=/opt/RivalWatch/backend/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable rivalwatch-backend
sudo systemctl start rivalwatch-backend
```

### Dashboard

```bash
cd dashboard
npm install
npm run build

# Run with systemd
sudo tee /etc/systemd/system/rivalwatch-dashboard.service << EOF
[Unit]
Description=RivalWatch Dashboard
After=rivalwatch-backend.service

[Service]
Type=simple
User=rivalwatch
WorkingDirectory=/opt/RivalWatch/dashboard
Environment=NEXT_PUBLIC_API_URL=http://localhost:8000
ExecStart=/usr/bin/npm start
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable rivalwatch-dashboard
sudo systemctl start rivalwatch-dashboard
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name rivalwatch.yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Upgrading to PostgreSQL

If you outgrow SQLite, switch to PostgreSQL:

1. Install PostgreSQL and create a database
2. Update `.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/rivalwatch
   ```
3. Add `asyncpg` to requirements: `pip install asyncpg`
4. Run migrations: `alembic upgrade head`
