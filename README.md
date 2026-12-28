# FixPilot AI

**AI-Powered Autonomous Bug Resolution & Deployment Platform** (Configurable branding — built free-first & cloud-ready).

FixPilot AI connects customer support emails, evidence-based bug verification, AI root cause analysis, **single-click administrator plan approval**, cloud-hosted coding agents, automated regression testing, GitHub Pull Requests, preview verification, production deployment with automatic rollback, and customer resolution emails into one durable autonomous workflow.

> **Core Workflow:**
> `Email → AI Understanding → Bug Verification → Root Cause Analysis → Implementation Plan → Single Admin Approval → Cloud Coding Agent → Automated Testing → Pull Request → Preview Verification → Production Deploy → Health Monitoring → Customer Notification`

## Key Guarantees

- **Free-First Guardrails:** Defaults to `BILLING_MODE=FREE_ONLY`, `ALLOW_PAID_PROVIDERS=false`, `AUTO_ENABLE_BILLING=false`. Never silently switches to paid models.
- **Zero Laptop Dependency:** Designed for event-driven cloud execution using Supabase Free + GitHub Actions ephemeral Linux runners + Cloudflare Pages/Workers.
- **Single Human Approval:** Opening an approval email link (`GET`) **never** triggers execution. Approval requires an authenticated `POST` with a single-use token bound to organization, project, ticket, admin ID, plan version, plan content hash, base commit SHA, and expiration.
- **Prompt Injection Defense:** Incoming customer emails and attachments are treated strictly as untrusted data. Indirect prompt injection patterns are detected, flagged, and sanitized before reaching AI providers.
- **Zero Fake Integrations:** Every provider and integration card truthfully reports its real status (`CONNECTED`, `AWAITING_CREDENTIALS`, `PAID_PROVIDER_DISABLED`, `UNSUPPORTED`, `ERROR`).

## Architecture Overview

```text
fixpilot-ai/
├── apps/
│   ├── api/                 # FastAPI control-plane backend + durable state machine
│   └── web/                 # Next.js + TypeScript + Tailwind SaaS dashboard
├── agents/                  # Email, Triage, Investigation, Planning, Coding, Review, Comms
├── providers/
│   ├── ai/                  # Gemini, Groq (free-first), OpenAI/Anthropic (disabled by default)
│   ├── coding/              # Custom engine, Open-source, Antigravity, Codex, Claude adapters
│   └── deployment/          # Generic Git (active), Vercel, Cloudflare, Netlify adapters
├── integrations/            # Gmail, IMAP, SMTP, Outlook, GitHub App, Sentry, MCP client
├── orchestration/           # State machine (33 states), PostgreSQL-compatible job queue, approvals
├── security/                # SSRF guard, prompt injection filter, secret redactor, path guard
├── database/                # Supabase PostgreSQL migrations (RLS) + seeds
├── examples/demo-target-app/# Intentionally buggy target app (Scenarios A, B, C, D)
├── infrastructure/          # Dockerfiles, Cloudflare Worker config, GitHub Actions helpers
├── .github/workflows/       # CI + ephemeral cloud coding execution workflow
├── tests/                   # Automated tests covering Scenarios A–J
└── docs/                    # Architecture, security, free-tier, API, implementation status
```

## Quick Start (Local Development)

### 1. Backend API (FastAPI)

```bash
cd apps/api
uv venv .venv && source .venv/bin/activate
uv pip install -r requirements.txt
cp ../../.env.example ../../.env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 2. Demo Target Application

```bash
cd examples/demo-target-app
uvicorn main:app --reload --port 8081
```

Demo app: http://localhost:8081

### 3. Frontend Dashboard (Next.js)

```bash
cd apps/web
npm install
npm run dev
```

Dashboard: http://localhost:3000

### 4. Run Automated Tests (Scenarios A–J)

```bash
pytest tests/ -v
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Free-Tier & Provider Capability Matrix](docs/FREE_TIER_GUIDE.md)
- [Implementation Status](docs/IMPLEMENTATION_STATUS.md)
- [Security Policy](SECURITY.md)
