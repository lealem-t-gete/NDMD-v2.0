# Network Device Monitoring Dashboard (NDMD v2.0)

A modern, containerized, real-time LAN Network Device Monitoring Dashboard built for university computer laboratories.

## Tech Stack
- **Frontend:** React 19 + Vite + TypeScript + Tailwind CSS v4 + Recharts + React Flow (`@xyflow/react`)
- **Backend API:** FastAPI (Python 3.12+) + SQLAlchemy Async + WebSockets + JWT/Argon2 RBAC
- **Monitoring Worker:** Async Python (`asyncio` + `icmplib` + TCP/HTTP/SNMP checks) + Redis Pub/Sub
- **Database:** PostgreSQL 17 + TimescaleDB (hypertables for latency & uptime history)
- **Deployment:** Docker Compose + Caddy Reverse Proxy + GitHub Actions CI

## Quick Start
```bash
cp .env.example .env
docker compose up --build
```

- **Dashboard UI:** http://localhost:5173
- **API Docs (Swagger):** http://localhost:8000/docs
- **Default Admin Login:** `admin` / `admin123` (seeded automatically on API startup if missing)

## Team Structure & GitHub Tasks
See `GITHUB_PROJECTS_TASKS.md` for the 5-person task breakdown, branch strategy, and `scripts/create_github_issues.sh` to auto-create all GitHub issues and labels for your GitHub Project board.
