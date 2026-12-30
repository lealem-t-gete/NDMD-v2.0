#!/usr/bin/env bash
# Auto-populates GitHub labels and all 20 team tasks as GitHub Issues.
# Prerequisite: Install GitHub CLI (https://cli.github.com/) and run `gh auth login` inside your repo.

set -e

echo "Creating role labels..."
gh label create "role:backend" --color "0E8A16" --force
gh label create "role:monitoring" --color "1D76DB" --force
gh label create "role:frontend" --color "5319E7" --force
gh label create "role:qa-devops" --color "D93F0B" --force
gh label create "role:pm-ba" --color "FBCA04" --force

echo "Creating Backend tasks..."
gh issue create --title "[BE-01] Harden JWT Auth + RBAC User Management" --body "Implement refresh tokens, RBAC guards (admin/support/viewer), and user CRUD in backend/app/api/auth.py." --label "role:backend"
gh issue create --title "[BE-02] Device CRUD Validation & Topology Cycle Checks" --body "Enforce strict IP/MAC validation and prevent circular parent_device_id links." --label "role:backend"
gh issue create --title "[BE-03] TimescaleDB SLA & History Query Optimization" --body "Add continuous aggregates and 24h/7d/30d history endpoints." --label "role:backend"
gh issue create --title "[BE-04] Audit Log API & Redis Rate Limiting" --body "Expose GET /api/audit-logs for admins and protect auth endpoints." --label "role:backend"

echo "Creating Monitoring tasks..."
gh issue create --title "[MON-01] Tune Async ICMP/TCP/HTTP Poller & Classification" --body "Validate >=95% classification accuracy across online/unstable/offline states." --label "role:monitoring"
gh issue create --title "[MON-02] Add SNMP Polling for Routers & Switches" --body "Collect sysUpTime, CPU, and interface metrics via pysnmp." --label "role:monitoring"
gh issue create --title "[MON-03] Multi-Channel Alerting (Telegram, SMTP, Webhooks)" --body "Implement cooldown deduplication and delivery retries in worker/notifier.py." --label "role:monitoring"
gh issue create --title "[MON-04] Subnet CIDR Discovery & Bulk Import" --body "Enhance /api/devices/discover with async scanning and bulk registration." --label "role:monitoring"

echo "Creating Frontend tasks..."
gh issue create --title "[FE-01] Device Management CRUD + Subnet Scanner Modal" --body "Build Devices page with Add/Edit/Delete forms and one-click CIDR discovery." --label "role:frontend"
gh issue create --title "[FE-02] Live Dashboard Filters & Real-Time Latency Charts" --body "Add search, status filter pills, and Recharts historical latency modal." --label "role:frontend"
gh issue create --title "[FE-03] Interactive Network Topology Map (React Flow)" --body "Render router/switch/PC hierarchy with live WebSocket status colors." --label "role:frontend"
gh issue create --title "[FE-04] Alerts Center, Settings & SLA CSV Export Page" --body "Allow admins to acknowledge alerts, change polling intervals, and download CSV reports." --label "role:frontend"

echo "Creating QA & DevOps tasks..."
gh issue create --title "[OPS-01] Pytest Acceptance Test Suite (AT-01 to AT-19)" --body "Write automated backend tests matching Chapter 6 acceptance matrix." --label "role:qa-devops"
gh issue create --title "[OPS-02] Playwright E2E UI Tests" --body "Automate browser checks for login, device registration, and live updates." --label "role:qa-devops"
gh issue create --title "[OPS-03] Production Caddy HTTPS & DB Backup Script" --body "Finalize proxy/Caddyfile and automated pg_dump backup script." --label "role:qa-devops"
gh issue create --title "[OPS-04] CI Pipeline & Performance Benchmarking (<2s SLA)" --body "Verify GitHub Actions CI passes and dashboard responses stay under 2 seconds." --label "role:qa-devops"

echo "Creating PM & BA tasks..."
gh issue create --title "[PM-01] Configure GitHub Project Board & Sprint Milestones" --body "Set up Sprints 1-4 and enforce branch protection on main and develop." --label "role:pm-ba"
gh issue create --title "[PM-02] Requirements Traceability Matrix (RTM) Verification" --body "Verify Swagger API endpoints against all 19 functional/non-functional requirements." --label "role:pm-ba"
gh issue create --title "[PM-03] Lab UAT Execution (6+ Authorized Devices)" --body "Run UAT with university IT staff and log feedback." --label "role:pm-ba"
gh issue create --title "[PM-04] Administrator Guide & Final Closure Package" --body "Complete operational handover checklist and final documentation." --label "role:pm-ba"

echo "Done! All 20 issues created. Link them to your GitHub Project board."
