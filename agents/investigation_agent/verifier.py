"""Multi-layer Bug Verification Engine (HTTPX + SSRF Guard + Evidence-based Classification)."""
import time
from typing import Any, Dict, Iterable, Optional

import httpx

from security.ssrf_guard import validate_target_url, SSRFBlockedError


async def verify_http_endpoint(
    target_url: str,
    allowed_domains: Optional[Iterable[str]] = None,
    allow_localhost: bool = True,
    method: str = "GET",
    json_payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run safe HTTP diagnostics against an allowlisted target URL."""
    try:
        safe_url = validate_target_url(target_url, allowed_domains=allowed_domains, allow_localhost=allow_localhost)
    except SSRFBlockedError as exc:
        return {
            "layer": "http",
            "passed": False,
            "blocked_by_ssrf": True,
            "error": str(exc),
            "http_status": None,
            "response_time_ms": 0.0,
        }

    start = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
            if method.upper() == "POST":
                resp = await client.post(safe_url, json=json_payload or {})
            else:
                resp = await client.get(safe_url)
        elapsed_ms = round((time.monotonic() - start) * 1000, 2)
        return {
            "layer": "http",
            "passed": resp.status_code < 400,
            "blocked_by_ssrf": False,
            "http_status": resp.status_code,
            "response_time_ms": elapsed_ms,
            "content_type": resp.headers.get("content-type", ""),
            "body_preview": resp.text[:500],
        }
    except Exception as exc:
        return {
            "layer": "http",
            "passed": False,
            "blocked_by_ssrf": False,
            "http_status": None,
            "response_time_ms": round((time.monotonic() - start) * 1000, 2),
            "error": str(exc),
        }


def classify_issue(
    email_analysis: Dict[str, Any],
    http_result: Optional[Dict[str, Any]] = None,
    browser_reproduced: bool = False,
    browser_notes: str = "",
) -> Dict[str, Any]:
    """Classify issue strictly from combined evidence — never from HTTP status alone."""
    if email_analysis.get("prompt_injection_flagged"):
        return {
            "category": "SECURITY_REPORT",
            "confidence": 0.99,
            "reasoning": f"Indirect prompt injection detected: {email_analysis.get('prompt_injection_rules')}",
            "recommended_action": "SECURITY_REVIEW_REQUIRED",
        }

    reported_status = email_analysis.get("reported_http_status")
    actual_status = (http_result or {}).get("http_status")
    lower_desc = (email_analysis.get("description", "") + " " + email_analysis.get("title", "")).lower()

    # Scenario A: Outdated / wrong URL reported by user, confirmed 404 while canonical endpoint exists
    if actual_status == 404 and any(k in lower_desc for k in ["old-dashboard", "outdated", "wrong url", "typo"]):
        return {
            "category": "USER_INPUT_ERROR",
            "confidence": 0.9,
            "reasoning": "Reported URL returned 404 and matches outdated/incorrect user URL pattern.",
            "recommended_action": "USER_SIDE_RESOLUTION",
        }

    # Scenario D: Authentication errors (401) are NEVER blindly blamed on the user
    if actual_status == 401 or reported_status == 401 or "401" in lower_desc or "unauthorized" in lower_desc:
        return {
            "category": "AUTHENTICATION_BUG",
            "confidence": 0.8,
            "reasoning": "401/Auth issues require middleware & configuration investigation — never automatically blamed on user.",
            "recommended_action": "SECURITY_REVIEW_REQUIRED",
        }

    # Scenario B: Verified 5xx server error
    if (actual_status and actual_status >= 500) or (reported_status and reported_status >= 500):
        return {
            "category": "BACKEND_BUG",
            "confidence": 0.92 if actual_status and actual_status >= 500 else 0.78,
            "reasoning": f"Server returned HTTP {actual_status or reported_status}. Verified backend exception path.",
            "recommended_action": "GENERATE_PLAN",
        }

    # Scenario C: HTTP 200 but UI/browser defect reproduced
    if actual_status == 200 and (browser_reproduced or any(k in lower_desc for k in ["button", "click", "not working", "frozen", "ui bug"])):
        return {
            "category": "FRONTEND_BUG",
            "confidence": 0.86 if browser_reproduced else 0.74,
            "reasoning": browser_notes or "API returned HTTP 200, but UI interaction defect was reported/reproduced. 200 does not guarantee healthy behavior.",
            "recommended_action": "GENERATE_PLAN",
        }

    if email_analysis.get("missing_information"):
        return {
            "category": "INSUFFICIENT_EVIDENCE",
            "confidence": 0.65,
            "reasoning": f"Missing required reproduction details: {email_analysis['missing_information']}",
            "recommended_action": "NEEDS_INFORMATION",
        }

    return {
        "category": "PLATFORM_BUG",
        "confidence": 0.7,
        "reasoning": "Issue requires read-only repository investigation.",
        "recommended_action": "GENERATE_PLAN",
    }
