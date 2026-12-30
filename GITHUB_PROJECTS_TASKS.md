# NDMD v2.0 — 5-Person GitHub Projects Task Breakdown

Assign each team member one role below and track all tasks on a GitHub Project Kanban board (`Backlog` → `In Progress` → `In Review` → `Done`).

## Member 1 — Tech Lead & Backend API (`feat/backend-api`)
- [ ] **BE-01:** Harden JWT auth with HTTP-only refresh cookies & user management CRUD (`backend/app/api/auth.py`, `core/security.py`)
- [ ] **BE-02:** Complete Device CRUD validation, parent-device cycle checks, and pagination (`backend/app/api/devices.py`)
- [ ] **BE-03:** Optimize TimescaleDB continuous aggregates for 7d/30d uptime & SLA reports (`backend/app/api/history.py`)
- [ ] **BE-04:** Add Audit Log viewer endpoint and API rate limiting via Redis

## Member 2 — Monitoring & Alerting Engineer (`feat/async-worker`)
- [ ] **MON-01:** Tune async ICMP, TCP, and HTTP polling thresholds and retry classification (`backend/app/worker/monitor.py`)
- [ ] **MON-02:** Add optional SNMP polling (`pysnmp`) for switch/router CPU, RAM, and uptime
- [ ] **MON-03:** Complete Telegram Bot, SMTP Email, and Discord/Slack Webhook alert dispatchers with cooldowns (`backend/app/worker/notifier.py`)
- [ ] **MON-04:** Upgrade CIDR subnet discovery with ARP/MAC resolution and bulk-import support

## Member 3 — Frontend & UX Engineer (`feat/frontend-ui`)
- [ ] **FE-01:** Build Device Management page (Add/Edit/Delete modal + Subnet Discovery scanner UI)
- [ ] **FE-02:** Enhance Live Dashboard with real-time WebSocket latency sparklines & search/status filters (`frontend/src/pages/Dashboard.tsx`)
- [ ] **FE-03:** Build interactive Topology Map with parent/child linking and outage highlighting (`frontend/src/pages/Topology.tsx`)
- [ ] **FE-04:** Build Alerts Center, Settings page (polling intervals), and CSV SLA Report download view

## Member 4 — QA & DevOps Engineer (`feat/qa-devops`)
- [ ] **OPS-01:** Expand Pytest integration test suite covering all 19 acceptance tests (`backend/tests/`)
- [ ] **OPS-02:** Add Playwright end-to-end UI tests for login, device CRUD, and live dashboard updates
- [ ] **OPS-03:** Configure production Docker Compose + Caddy HTTPS reverse proxy (`proxy/Caddyfile`) & automated PostgreSQL backup cron
- [ ] **OPS-04:** Maintain GitHub Actions CI pipeline and execute Week 9–10 load/performance tests (< 2s SLA)

## Member 5 — Project Manager & Business Analyst (`docs/pm-uat`)
- [ ] **PM-01:** Set up GitHub Project board, milestones (Sprint 1–4), and enforce PR review rules
- [ ] **PM-02:** Validate OpenAPI/Swagger contracts against SRS requirements & maintain RTM
- [ ] **PM-03:** Coordinate UAT sessions with university lab administrators on 6+ authorized test devices
- [ ] **PM-04:** Finalize Administrator User Guide, Operational Handover Checklist, and Project Closure Report
