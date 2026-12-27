# Optional Docker Setup

RivalWatch is **local-first and does not require Docker** — the recommended way to run it is `start.bat` (Windows), `./start.sh` (macOS/Linux), or `python scripts/run.py`.

These files are kept here as an **optional, community-maintained** alternative if you prefer running containers on a server.

## Usage (from repository root)

```bash
# Ensure .env exists first (copy from .env.example if needed)
cp .env.example .env

# Build and start
docker compose -f docs/docker/docker-compose.yml up -d --build
```

> Note: Next.js bakes `NEXT_PUBLIC_API_URL` at build time, so if hosting on a remote domain pass `--build-arg NEXT_PUBLIC_API_URL=https://api.yourdomain.com` or configure a reverse proxy (see [`../deployment.md`](../deployment.md)).
