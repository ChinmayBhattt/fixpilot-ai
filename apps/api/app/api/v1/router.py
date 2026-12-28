"""Versioned FastAPI v1 REST API router for FixPilot AI."""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.db_models import (
    AgentRun,
    AuditLog,
    Deployment,
    ImplementationPlan,
    Notification,
    Organization,
    Project,
    Ticket,
    TicketEvent,
    UsageRecord,
    WebhookEvent,
)
from app.services.workflow_service import (
    decide_plan_approval,
    ensure_default_org_and_project,
    execute_rollback_if_unhealthy,
    ingest_email_idempotent,
    investigate_and_plan,
    log_audit,
)
from integrations.registry import get_integrations_status
from orchestration.approvals import ApprovalValidationError
from providers.ai.router import AIProviderRouter
from providers.coding.base import get_coding_agent_registry
from security.webhook_auth import verify_hmac_signature

router = APIRouter(prefix="/api/v1")


class IngestEmailRequest(BaseModel):
    provider: str = "manual_test"
    message_id: str
    sender: str
    recipient: str = "support@example.com"
    subject: str
    body_text: str
    project_id: Optional[str] = None
    thread_id: Optional[str] = None


class InvestigateRequest(BaseModel):
    base_commit_sha: str = "HEAD"
    browser_reproduced: bool = False
    browser_notes: str = ""


class PlanDecisionRequest(BaseModel):
    token: str
    admin_id: str = "admin"
    comment: str = ""
    current_commit_sha: Optional[str] = None


class ProjectCreateRequest(BaseModel):
    name: str
    slug: str
    production_domain: Optional[str] = None
    staging_domain: Optional[str] = None
    framework: str = "fastapi"
    hosting_provider: str = "generic_git"
    health_check_url: Optional[str] = None
    preferred_coding_agent: str = "custom"


class KillSwitchRequest(BaseModel):
    enabled: bool


@router.get("/health")
def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "billing_mode": settings.billing_mode,
        "allow_paid_providers": settings.allow_paid_providers,
        "kill_switch_enabled": settings.kill_switch_enabled,
    }


@router.get("/overview")
def overview_metrics(db: Session = Depends(get_db)):
    org, _ = ensure_default_org_and_project(db)
    tickets = db.query(Ticket).all()
    usage = db.query(UsageRecord).all()
    deployments = db.query(Deployment).all()
    return {
        "organization": org.name,
        "billing_mode": org.billing_mode,
        "kill_switch_enabled": org.kill_switch_enabled,
        "metrics": {
            "total_issues": len(tickets),
            "resolved_issues": sum(1 for t in tickets if t.status == "RESOLVED"),
            "user_side_resolutions": sum(1 for t in tickets if t.category == "USER_INPUT_ERROR"),
            "pending_approvals": sum(1 for t in tickets if t.status == "AWAITING_APPROVAL"),
            "security_reviews": sum(1 for t in tickets if t.status == "SECURITY_REVIEW_REQUIRED"),
            "active_investigations": sum(1 for t in tickets if t.status in {"ANALYZING", "VERIFYING", "INVESTIGATING", "PLANNING"}),
            "active_coding_agents": db.query(AgentRun).filter_by(status="RUNNING").count(),
            "successful_deployments": sum(1 for d in deployments if d.status == "HEALTHY"),
            "rollbacks": sum(1 for d in deployments if d.status == "ROLLED_BACK"),
            "total_input_tokens": sum(u.input_tokens for u in usage),
            "total_output_tokens": sum(u.output_tokens for u in usage),
            "estimated_cost_usd": round(sum(u.estimated_cost_usd for u in usage), 4),
        },
    }


@router.get("/projects")
def list_projects(db: Session = Depends(get_db)):
    ensure_default_org_and_project(db)
    projects = db.query(Project).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "slug": p.slug,
            "production_domain": p.production_domain,
            "framework": p.framework,
            "hosting_provider": p.hosting_provider,
            "preferred_coding_agent": p.preferred_coding_agent,
            "health_check_url": p.health_check_url,
            "auto_merge_enabled": p.auto_merge_enabled,
            "auto_deploy_enabled": p.auto_deploy_enabled,
            "auto_rollback_enabled": p.auto_rollback_enabled,
        }
        for p in projects
    ]


@router.post("/projects")
def create_project(payload: ProjectCreateRequest, db: Session = Depends(get_db)):
    org, _ = ensure_default_org_and_project(db)
    proj = Project(
        organization_id=org.id,
        name=payload.name,
        slug=payload.slug,
        production_domain=payload.production_domain,
        staging_domain=payload.staging_domain,
        framework=payload.framework,
        hosting_provider=payload.hosting_provider,
        health_check_url=payload.health_check_url,
        preferred_coding_agent=payload.preferred_coding_agent,
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return {"id": proj.id, "slug": proj.slug, "name": proj.name}


@router.post("/tickets/ingest-email")
def ingest_email_endpoint(payload: IngestEmailRequest, db: Session = Depends(get_db)):
    ticket, created = ingest_email_idempotent(
        db=db,
        provider=payload.provider,
        external_message_id=payload.message_id,
        sender=payload.sender,
        recipient=payload.recipient,
        subject=payload.subject,
        body_text=payload.body_text,
        project_id=payload.project_id,
        thread_id=payload.thread_id,
    )
    return {
        "created": created,
        "id": ticket.id,
        "ticket_code": ticket.ticket_code,
        "status": ticket.status,
        "category": ticket.category,
        "security_sensitive": ticket.security_sensitive,
    }


@router.get("/tickets")
def list_tickets(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Ticket).order_by(Ticket.created_at.desc())
    if status:
        q = q.filter(Ticket.status == status)
    return [
        {
            "id": t.id,
            "ticket_code": t.ticket_code,
            "title": t.title,
            "reporter_email": t.reporter_email,
            "affected_url": t.affected_url,
            "reported_http_status": t.reported_http_status,
            "severity": t.severity,
            "category": t.category,
            "status": t.status,
            "security_sensitive": t.security_sensitive,
            "created_at": t.created_at.isoformat() if t.created_at else None,
        }
        for t in q.all()
    ]


@router.get("/tickets/{ticket_id}")
def get_ticket_detail(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter((Ticket.id == ticket_id) | (Ticket.ticket_code == ticket_id)).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    events = db.query(TicketEvent).filter_by(ticket_id=ticket.id).order_by(TicketEvent.created_at.asc()).all()
    plans = db.query(ImplementationPlan).filter_by(ticket_id=ticket.id).order_by(ImplementationPlan.version.desc()).all()
    return {
        "id": ticket.id,
        "ticket_code": ticket.ticket_code,
        "title": ticket.title,
        "description": ticket.description,
        "reporter_email": ticket.reporter_email,
        "affected_url": ticket.affected_url,
        "reported_http_status": ticket.reported_http_status,
        "severity": ticket.severity,
        "category": ticket.category,
        "status": ticket.status,
        "confidence": ticket.confidence,
        "security_sensitive": ticket.security_sensitive,
        "timeline": [
            {
                "previous_state": e.previous_state,
                "new_state": e.new_state,
                "trigger_event": e.trigger_event,
                "actor": e.actor,
                "metadata": e.event_metadata,
                "error_details": e.error_details,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in events
        ],
        "plans": [
            {
                "id": p.id,
                "version": p.version,
                "status": p.status,
                "root_cause": p.root_cause,
                "expected_files": p.expected_files,
                "risk_level": p.risk_level,
                "branch_name": p.branch_name,
                "plan_markdown": p.plan_markdown,
                "content_hash": p.content_hash,
            }
            for p in plans
        ],
    }


@router.post("/tickets/{ticket_id}/investigate")
async def investigate_ticket_endpoint(ticket_id: str, payload: InvestigateRequest, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter((Ticket.id == ticket_id) | (Ticket.ticket_code == ticket_id)).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return await investigate_and_plan(
        db=db,
        ticket=ticket,
        base_commit_sha=payload.base_commit_sha,
        browser_reproduced=payload.browser_reproduced,
        browser_notes=payload.browser_notes,
    )


@router.get("/plans")
def list_plans(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(ImplementationPlan).order_by(ImplementationPlan.created_at.desc())
    if status:
        q = q.filter(ImplementationPlan.status == status)
    plans = q.all()
    results = []
    for p in plans:
        t = db.query(Ticket).filter_by(id=p.ticket_id).first()
        results.append(
            {
                "id": p.id,
                "ticket_id": p.ticket_id,
                "ticket_code": t.ticket_code if t else None,
                "title": t.title if t else None,
                "version": p.version,
                "status": p.status,
                "root_cause": p.root_cause,
                "proposed_solution": p.proposed_solution,
                "expected_files": p.expected_files,
                "risk_level": p.risk_level,
                "branch_name": p.branch_name,
                "selected_agent": p.selected_agent,
                "plan_markdown": p.plan_markdown,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
        )
    return results


@router.get("/plans/{plan_id}/approve")
def approve_plan_get_blocked(plan_id: str):
    """Explicit safety guardrail: GET requests NEVER trigger plan approval or execution."""
    return {
        "executed": False,
        "message": "Opening an email link (GET) never triggers approval or deployment. Submit an authenticated POST request.",
    }


@router.post("/plans/{plan_id}/approve")
def approve_plan(plan_id: str, payload: PlanDecisionRequest, db: Session = Depends(get_db)):
    plan = db.query(ImplementationPlan).filter_by(id=plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    try:
        return decide_plan_approval(
            db, plan, "APPROVED", payload.token, payload.admin_id, payload.comment, payload.current_commit_sha
        )
    except ApprovalValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/plans/{plan_id}/reject")
def reject_plan(plan_id: str, payload: PlanDecisionRequest, db: Session = Depends(get_db)):
    plan = db.query(ImplementationPlan).filter_by(id=plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    try:
        return decide_plan_approval(db, plan, "REJECTED", payload.token, payload.admin_id, payload.comment)
    except ApprovalValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/plans/{plan_id}/request-changes")
def request_changes_plan(plan_id: str, payload: PlanDecisionRequest, db: Session = Depends(get_db)):
    plan = db.query(ImplementationPlan).filter_by(id=plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    try:
        return decide_plan_approval(db, plan, "CHANGES_REQUESTED", payload.token, payload.admin_id, payload.comment)
    except ApprovalValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/integrations")
def list_integrations():
    return get_integrations_status()


@router.get("/providers/health")
async def providers_health():
    ai_router = AIProviderRouter()
    coding = []
    for agent in get_coding_agent_registry():
        coding.append(await agent.health_check())
    return {
        "billing_mode": ai_router.billing_mode,
        "allow_paid_providers": ai_router.allow_paid,
        "ai_providers": ai_router.list_statuses(),
        "coding_agents": coding,
    }


@router.get("/deployments")
def list_deployments(db: Session = Depends(get_db)):
    return [
        {
            "id": d.id,
            "ticket_id": d.ticket_id,
            "environment": d.environment,
            "release_id": d.release_id,
            "previous_release_id": d.previous_release_id,
            "status": d.status,
            "url": d.url,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in db.query(Deployment).order_by(Deployment.created_at.desc()).all()
    ]


@router.post("/deployments/{deployment_id}/rollback")
def rollback_deployment(deployment_id: str, db: Session = Depends(get_db)):
    dep = db.query(Deployment).filter_by(id=deployment_id).first()
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found")
    rolled = execute_rollback_if_unhealthy(db, dep, reason="Manual/automated rollback triggered")
    return {"id": rolled.id, "status": rolled.status, "restored_release_id": rolled.previous_release_id}


@router.get("/notifications")
def list_notifications(db: Session = Depends(get_db)):
    return [
        {
            "id": n.id,
            "ticket_id": n.ticket_id,
            "channel": n.channel,
            "recipient": n.recipient,
            "subject": n.subject,
            "status": n.status,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in db.query(Notification).order_by(Notification.created_at.desc()).all()
    ]


@router.get("/audit-logs")
def list_audit_logs(db: Session = Depends(get_db)):
    return [
        {
            "id": a.id,
            "actor": a.actor,
            "action": a.action,
            "resource_type": a.resource_type,
            "resource_id": a.resource_id,
            "details": a.details,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(200).all()
    ]


@router.post("/admin/kill-switch")
def toggle_kill_switch(payload: KillSwitchRequest, db: Session = Depends(get_db)):
    org, _ = ensure_default_org_and_project(db)
    org.kill_switch_enabled = payload.enabled
    log_audit(db, org.id, "admin", "KILL_SWITCH_TOGGLED", "organization", org.id, {"enabled": payload.enabled})
    db.commit()
    return {"kill_switch_enabled": org.kill_switch_enabled}


@router.post("/webhooks/github")
async def github_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_github_delivery: str = Header(default=""),
    x_github_event: str = Header(default="unknown"),
    x_hub_signature_256: str = Header(default=""),
):
    settings = get_settings()
    body = await request.body()
    if settings.github_webhook_secret and not verify_hmac_signature(body, x_hub_signature_256, settings.github_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    delivery_id = x_github_delivery or f"no-id-{len(body)}"
    existing = db.query(WebhookEvent).filter_by(provider="github", delivery_id=delivery_id).first()
    if existing:
        return {"duplicate": True, "delivery_id": delivery_id}

    evt = WebhookEvent(
        provider="github",
        delivery_id=delivery_id,
        event_type=x_github_event,
        signature_valid=bool(settings.github_webhook_secret),
        processed=True,
    )
    db.add(evt)
    db.commit()
    return {"duplicate": False, "delivery_id": delivery_id, "event": x_github_event}
