"""Implementation Plan Generator (JSON + Markdown + HTML Admin Approval Email)."""
from typing import Any, Dict, List

from orchestration.approvals import compute_plan_hash


def build_implementation_plan(
    ticket_code: str,
    project_name: str,
    title: str,
    root_cause: str,
    proposed_solution: str,
    expected_files: List[str],
    allowed_directories: List[str],
    base_commit_sha: str,
    severity: str = "MEDIUM",
    risk_level: str = "LOW",
    selected_agent: str = "custom",
    max_retries: int = 3,
    branch_name: str | None = None,
) -> Dict[str, Any]:
    """Generate structured JSON, Markdown, HTML email, and deterministic content hash."""
    branch = branch_name or f"fixpilot/{ticket_code}"
    plan_json: Dict[str, Any] = {
        "ticket_code": ticket_code,
        "project_name": project_name,
        "title": title,
        "severity": severity,
        "root_cause": root_cause,
        "proposed_solution": proposed_solution,
        "expected_files": expected_files,
        "allowed_directories": allowed_directories,
        "risk_level": risk_level,
        "base_commit_sha": base_commit_sha,
        "branch_name": branch,
        "selected_agent": selected_agent,
        "max_retries": max_retries,
        "testing_strategy": {
            "regression_test_first": True,
            "run_existing_suite": True,
            "security_checks": ["gitleaks", "semgrep"],
            "build_validation": True,
        },
        "deployment_strategy": {
            "branch": branch,
            "preview_verification": True,
            "auto_rollback": True,
        },
    }

    files_md = "\n".join(f"- `{f}`" for f in expected_files) if expected_files else "- To be confirmed in workspace"
    plan_markdown = f"""# Implementation Plan — {ticket_code}

**Project:** {project_name}
**Severity:** {severity} | **Risk:** {risk_level} | **Agent:** `{selected_agent}`
**Branch:** `{branch}` | **Base Commit:** `{base_commit_sha}`

## Root Cause
{root_cause}

## Proposed Solution
{proposed_solution}

## Expected Files
{files_md}

## Testing Strategy
1. Add regression test reproducing the reported bug (must fail before fix).
2. Apply minimal scoped fix within allowed directories.
3. Re-run regression test and existing test suite.
4. Run build & security checks.

## Deployment & Rollback
- Deploy to preview and verify.
- Merge only when all checks pass and policy permits.
- Monitor production health; auto-rollback on failure.
"""

    content_hash = compute_plan_hash(plan_json)
    return {
        "plan_json": plan_json,
        "plan_markdown": plan_markdown,
        "content_hash": content_hash,
        "branch_name": branch,
    }


def render_approval_email_html(
    ticket_code: str,
    project_name: str,
    title: str,
    root_cause: str,
    expected_files: List[str],
    risk_level: str,
    review_url: str,
) -> str:
    """Render clean HTML approval email. Link opens authenticated review page (GET never approves!)."""
    files_html = "".join(f"<li><code>{f}</code></li>" for f in expected_files) or "<li>Scoped files pending</li>"
    return f"""<!DOCTYPE html>
<html>
<body style="font-family: Inter, system-ui, sans-serif; color: #111827; max-width: 640px; margin: 0 auto; padding: 24px;">
  <h2 style="margin-bottom: 4px;">Approval Required | {ticket_code}</h2>
  <p style="color: #4b5563; margin-top: 0;"><strong>{project_name}</strong> — {title}</p>
  <div style="background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; margin: 16px 0;">
    <h3 style="margin-top: 0; font-size: 14px;">Root Cause</h3>
    <p style="font-size: 14px; margin-bottom: 0;">{root_cause}</p>
  </div>
  <h3 style="font-size: 14px;">Expected Files</h3>
  <ul style="font-size: 13px;">{files_html}</ul>
  <p style="font-size: 13px;"><strong>Estimated Risk:</strong> {risk_level}</p>
  <p style="margin-top: 24px;">
    <a href="{review_url}" style="background: #111827; color: #ffffff; padding: 10px 18px; border-radius: 6px; text-decoration: none; font-size: 14px;">
      Review Plan &amp; Decide
    </a>
  </p>
  <p style="color: #6b7280; font-size: 12px; margin-top: 16px;">
    Opening this link will NOT trigger code execution. An explicit authenticated POST action is required.
  </p>
</body>
</html>"""
