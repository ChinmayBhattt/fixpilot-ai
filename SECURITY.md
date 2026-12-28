# Security Policy — FixPilot AI

FixPilot AI processes untrusted external emails and dispatches controlled AI coding workflows. Security is enforced deterministically in backend code — never solely via LLM instructions.

## Threat Mitigations

1. **Indirect Prompt Injection (`security/prompt_guard.py`)**: All email bodies, headers, and attachments are scanned for instruction-override patterns, secret-exfiltration attempts, and tool-abuse directives. Suspicious inputs are flagged (`SECURITY_REVIEW_REQUIRED`), wrapped in untrusted data delimiters, and never executed as commands.
2. **SSRF Protection (`security/ssrf_guard.py`)**: Outbound HTTP diagnostics and browser reproduction block private RFC1918 ranges, loopback (unless explicitly allowlisted in dev), link-local cloud metadata (`169.254.169.254`), and unsafe URL schemes.
3. **Secret Redaction (`security/secret_redactor.py`)**: API keys, Bearer tokens, passwords, AWS/GitHub/OpenAI/Gemini key patterns, and emails are redacted before sending text to external AI providers or storing logs.
4. **Cryptographic Single-Use Approvals (`orchestration/approvals.py`)**: Approval tokens are HMAC-SHA256 signed and bound to `organization_id`, `project_id`, `ticket_id`, `admin_id`, `plan_version`, `plan_hash`, `base_commit_sha`, and `expires_at`. Opening an email link (`GET`) never triggers execution; an authenticated `POST` is required. Replays and expired tokens are rejected and audited.
5. **Workspace Sandbox & Path Guard (`security/path_guard.py`)**: Coding agents can only read/write inside approved directories within the isolated workspace. Attempts to access `.env`, `.git/config`, production secrets, or path traversal (`../`) are blocked.
6. **Admin Kill Switch**: Setting `KILL_SWITCH_ENABLED=true` or toggling the kill switch in the API immediately blocks new agent executions and deployments.
7. **Tenant Isolation**: PostgreSQL Row Level Security (RLS) policies in `database/migrations/001_initial_schema.sql` isolate every table by `organization_id`.
8. **Separation of Concerns**: Untrusted coding environments receive no production deployment credentials, database passwords, or organization-wide GitHub tokens.
