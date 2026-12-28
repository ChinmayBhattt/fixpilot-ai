# Free-Tier Guide & Provider Capability Matrix

FixPilot AI defaults to `BILLING_MODE=FREE_ONLY`. Paid services are never activated automatically.

| Component | Provider | Status in Repo | Cost / Plan Notes |
|---|---|---|---|
| Frontend | Next.js (Cloudflare Pages / local) | Implemented | Free tier available |
| Backend API | FastAPI (Docker / free runtime) | Implemented | Runs locally or on any container host |
| Database | Supabase PostgreSQL (SQLite local dev) | Schema + Local DB ready | Supabase Free tier (500 MB DB) |
| Queue | PostgreSQL-backed persistent queue | Implemented | Zero cost (no Redis required) |
| AI Classification | Gemini API (Flash-class) | Adapter implemented | Free tier quota; check data-handling terms before sending private code |
| AI Classification | Groq API | Adapter implemented | Free tier rate limits |
| AI Paid Models | OpenAI / Anthropic API | Adapter implemented (disabled by default) | Disabled under `FREE_ONLY` |
| Coding Agent | Custom Python Agentic Engine | Implemented | Runs with configured free AI or deterministic patcher |
| Coding Agent | Open-source (Aider/OpenHands/OpenCode) | Adapter implemented | Framework free; requires model API |
| Coding Agent | Google Antigravity SDK | Adapter stubbed (awaiting credentials/env) | Official SDK `google-antigravity` requires API key |
| Coding Agent | OpenAI Codex CLI (`codex exec`) | Adapter implemented (disabled by default) | Requires API credits; ChatGPT Plus != API credits |
| Coding Agent | Claude Code CLI (`claude -p`) | Adapter implemented (disabled by default) | Requires Anthropic API billing |
| Email | Gmail API + Pub/Sub | Adapter implemented (awaiting OAuth creds) | Free quota via Google Cloud |
| Email | IMAP + SMTP | Adapter implemented (awaiting creds) | Works with cPanel, Zoho, MilesWeb, Gmail App Password |
| Email | Outlook / Microsoft Graph | Interface stubbed | Requires Azure App registration |
| Git & CI | GitHub App + GitHub Actions | Adapter + Workflows implemented | Free allowance (~2,000 mins/mo private, unlimited public) |
| Deployment | Generic Git pipeline | Implemented | Free with Git revert rollback |
| Deployment | Vercel / Cloudflare / Netlify | Extensible adapters (awaiting tokens) | Check commercial terms on free tiers |
| Monitoring | Sentry | Adapter implemented (awaiting DSN) | Free developer tier |
| MCP | Optional MCP client abstraction | Implemented | Disabled until explicitly enabled |

## Official Documentation References

- [Gemini API Pricing](https://aistudio.google.com/docs/pricing)
- [Gmail Push Notifications](https://developers.google.com/workspace/gmail/api/guides/push)
- [GitHub Actions Billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [OpenAI Codex Non-Interactive Mode](https://developers.openai.com/codex/noninteractive)
- [Claude Code Headless Mode](https://code.claude.com/docs/en/headless)
- [Google Antigravity SDK](https://antigravity.google/docs/sdk/overview/)
- [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
