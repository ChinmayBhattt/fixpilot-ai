"""Customer & admin email notification templates (never leak internal secrets/logs)."""
from typing import Dict


def render_user_side_resolution_email(ticket_code: str, project_name: str, guidance: str, app_url: str) -> Dict[str, str]:
    subject = f"Update Regarding Your Report #{ticket_code}"
    body = (
        f"Hi,\n\n"
        f"Thank you for reporting this issue to {project_name} (#{ticket_code}).\n\n"
        f"We investigated the reported page and found:\n{guidance}\n\n"
        f"Please try using the official link below:\n{app_url}\n\n"
        f"If the issue continues, simply reply to this email with a screenshot and we will reopen your ticket.\n\n"
        f"Best regards,\nTeam {project_name}"
    )
    return {"subject": subject, "body": body}


def render_bug_resolved_email(ticket_code: str, project_name: str, summary: str, app_url: str) -> Dict[str, str]:
    subject = f"Resolved: Your Report #{ticket_code} on {project_name}"
    body = (
        f"Hi,\n\n"
        f"Thank you for reporting #{ticket_code}.\n\n"
        f"Our team has resolved the issue: {summary}\n\n"
        f"You can verify the fix here: {app_url}\n\n"
        f"If anything still looks unexpected, please reply to this email and we will take another look right away.\n\n"
        f"Best regards,\nTeam {project_name}"
    )
    return {"subject": subject, "body": body}
