# FixPilot AI — System Architecture

## Control Plane vs Execution Plane

FixPilot AI separates its **control plane** (event-driven webhook handling, ticket persistence, approval verification, job queuing, notifications) from its **execution plane** (isolated ephemeral Linux runners executing bug verification, coding agents, regression tests, and security scans).

```mermaid
flowchart TD
    A[Incoming Customer Email] --> B[Email Integration Gateway]
    B --> C[Normalization & Idempotency]
    C --> D[Spam & Prompt Injection Filter]
    D --> E[AI Email & Attachment Analysis]
    E --> F[Ticket Created]
    F --> G[Bug Verification Engine]
    G --> H[HTTPX Diagnostics + SSRF Guard]
    G --> I[Application Logs / Sentry]
    G --> J[Browser Reproduction / Playwright]
    H --> K[Evidence-Based Classification]
    I --> K
    J --> K
    K -->|User Side| L[Automatic Solution Email]
    K -->|Insufficient Evidence| M[Request More Details]
    K -->|Security Report| N[Security Review Workflow]
    K -->|Platform Bug| O[Read-Only Root Cause Analysis]
    O --> P[Implementation Plan JSON + Markdown]
    P --> Q[Admin Approval Email]
    Q -->|Authenticated POST + Single-Use Token| R[Durable Job Queue]
    R --> S[GitHub Actions Ephemeral Runner]
    S --> T[Coding Agent Provider Router]
    T --> U[Regression Test First + Security Checks]
    U -->|Pass| V[Pull Request & Preview Verify]
    U -->|Fail <= 3| T
    V --> W[Policy-Controlled Merge & Deploy]
    W --> X[Production Health Monitoring]
    X -->|Healthy| Y[Customer Resolution Email]
    X -->|Unhealthy| Z[Automatic Rollback]
```

## Durable State Machine

All tickets transition atomically through validated states defined in `orchestration/state_machine.py`. Every transition records `previous_state`, `new_state`, `trigger_event`, `actor`, `metadata`, and `timestamp` in `ticket_events` so the system recovers cleanly from server restarts.

## Billing & Provider Safety

All AI requests route through `providers/ai/router.py`, which enforces `BILLING_MODE=FREE_ONLY` and `ALLOW_PAID_PROVIDERS=false` by default.
