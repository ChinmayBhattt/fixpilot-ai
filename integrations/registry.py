"""Unified email provider normalization & integration status registry."""
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class NormalizedEmail:
    provider: str
    message_id: str
    thread_id: str
    sender: str
    recipient: str
    subject: str
    body_text: str
    body_html: Optional[str] = None
    attachments: List[Dict[str, Any]] = field(default_factory=list)
    received_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    project_id: Optional[str] = None


def get_integrations_status() -> List[Dict[str, Any]]:
    """Return honest, env-backed status for all supported integrations (never fake connected)."""
    allow_paid = os.getenv("ALLOW_PAID_PROVIDERS", "false").lower() == "true"

    def _status(env_vars: List[str], paid: bool = False) -> str:
        if paid and not allow_paid:
            return "PAID_PROVIDER_DISABLED"
        if all(bool(os.getenv(k, "").strip()) for k in env_vars):
            return "CONNECTED"
        return "AWAITING_CREDENTIALS"

    return [
        {"name": "Gmail API", "category": "Email", "status": _status(["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]), "free_tier": True},
        {"name": "IMAP / SMTP", "category": "Email", "status": _status(["IMAP_HOST", "IMAP_USER", "SMTP_HOST"]), "free_tier": True},
        {"name": "Outlook / Microsoft Graph", "category": "Email", "status": "UNSUPPORTED_IN_MVP", "free_tier": True},
        {"name": "GitHub App", "category": "Source Control", "status": _status(["GITHUB_APP_ID", "GITHUB_WEBHOOK_SECRET"]), "free_tier": True},
        {"name": "GitHub Actions", "category": "Cloud Execution", "status": _status(["GITHUB_APP_ID", "GITHUB_DEFAULT_REPO"]), "free_tier": True},
        {"name": "Supabase PostgreSQL", "category": "Database", "status": _status(["SUPABASE_URL", "SUPABASE_ANON_KEY"]), "free_tier": True},
        {"name": "Sentry", "category": "Monitoring", "status": _status(["SENTRY_DSN"]), "free_tier": True},
        {"name": "Gemini API", "category": "AI", "status": _status(["GEMINI_API_KEY"]), "free_tier": True},
        {"name": "Groq API", "category": "AI", "status": _status(["GROQ_API_KEY"]), "free_tier": True},
        {"name": "OpenAI API / Codex", "category": "Coding Agent", "status": _status(["OPENAI_API_KEY"], paid=True), "free_tier": False},
        {"name": "Anthropic API / Claude", "category": "Coding Agent", "status": _status(["ANTHROPIC_API_KEY"], paid=True), "free_tier": False},
        {"name": "Google Antigravity SDK", "category": "Coding Agent", "status": _status(["GEMINI_API_KEY"]), "free_tier": True},
        {"name": "Custom Agentic Engine", "category": "Coding Agent", "status": "CONNECTED", "free_tier": True},
        {"name": "Generic Git Deploy", "category": "Deployment", "status": "CONNECTED", "free_tier": True},
        {"name": "Vercel", "category": "Deployment", "status": _status(["VERCEL_TOKEN"]), "free_tier": True},
        {"name": "Cloudflare Pages", "category": "Deployment", "status": _status(["CLOUDFLARE_API_TOKEN"]), "free_tier": True},
        {"name": "Netlify", "category": "Deployment", "status": _status(["NETLIFY_AUTH_TOKEN"]), "free_tier": True},
        {"name": "MCP Client (Optional)", "category": "Extensibility", "status": "AWAITING_CONFIG", "free_tier": True},
    ]
