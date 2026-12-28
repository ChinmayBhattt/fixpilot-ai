"""Email understanding & deterministic extraction agent (free-first, token-efficient)."""
import re
from typing import Any, Dict, List, Optional

from security.prompt_guard import inspect_untrusted_text
from security.secret_redactor import redact_secrets


HTTP_STATUS_RE = re.compile(r"\b(400|401|403|404|408|409|422|429|500|502|503|504)\b")
URL_RE = re.compile(r"(https?://[^\s<>\"']+|/[a-zA-Z0-9_/-]{2,})")

STATUS_MEANINGS = {
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    408: "Request Timeout",
    409: "Conflict",
    422: "Validation Error",
    429: "Too Many Requests",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}


def analyze_email(subject: str, body_text: str, attachments: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Extract structured bug information deterministically while defending against prompt injection."""
    combined_raw = f"{subject}\n{body_text}"
    guard = inspect_untrusted_text(combined_raw)
    redacted_body = redact_secrets(guard.sanitized_text)

    status_match = HTTP_STATUS_RE.search(combined_raw)
    reported_status = int(status_match.group(1)) if status_match else None

    url_match = URL_RE.search(body_text or "")
    affected_url = url_match.group(1) if url_match else None

    lower = combined_raw.lower()
    if any(k in lower for k in ["auth", "login", "401", "unauthorized", "jwt", "token expired", "password"]):
        security_sensitive = True
    elif guard.flagged:
        security_sensitive = True
    else:
        security_sensitive = False

    if reported_status and reported_status >= 500:
        severity = "HIGH"
    elif "crash" in lower or "internal server error" in lower or "outage" in lower:
        severity = "HIGH"
    elif security_sensitive:
        severity = "HIGH"
    elif "button" in lower or "submit" in lower or "broken" in lower:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    missing: List[str] = []
    if not affected_url:
        missing.append("affected_url")
    if len((body_text or "").strip()) < 20:
        missing.append("steps_to_reproduce")

    return {
        "issue_type": "SECURITY_REPORT" if guard.flagged else "BUG_REPORT",
        "title": (subject or "Untitled Bug Report").strip()[:160],
        "description": redacted_body[:4000],
        "affected_url": affected_url,
        "reported_http_status": reported_status,
        "reported_status_meaning": STATUS_MEANINGS.get(reported_status) if reported_status else None,
        "expected_behavior": "Feature works as documented without errors",
        "actual_behavior": STATUS_MEANINGS.get(reported_status, "Reported unexpected behavior"),
        "severity": severity,
        "confidence": 0.9 if (affected_url and reported_status) else 0.72,
        "requires_investigation": not guard.flagged,
        "missing_information": missing,
        "security_sensitive": security_sensitive,
        "prompt_injection_flagged": guard.flagged,
        "prompt_injection_rules": guard.matched_rules,
        "attachment_count": len(attachments or []),
    }
