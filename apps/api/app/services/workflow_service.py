"""Core durable workflow service orchestrating tickets, plans, approvals, and deployments."""
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.db_models import (
    AgentRun,
    Approval,
    AuditLog,
    Deployment,
    EmailRecord,
    ImplementationPlan,
    Investigation,
    Job,
    Notification,
    Organization,
    Project,
    Ticket,
    TicketEvent,
)
from agents.email_agent.analyzer import analyze_email
from agents.investigation_agent.verifier import classify_issue, verify_http_endpoint
from agents.planning_agent.planner import build_implementation_plan, render_approval_email_html
from agents.communication_agent.templates import render_bug_resolved_email, render_user_side_resolution_email
from orchestration.approvals import (
    ApprovalValidationError,
    generate_approval_token,
    verify_approval_token,
)
from orchestration.state_machine import WorkflowState, validate_transition


def ensure_default_org_and_project(db: Session) -> tuple[Organization, Project]:
    """Ensure a default organization and demo project exist on first startup."""
    org = db.query(Organization).filter_by(slug="hackers-unity-demo").first()
    if not org:
        org = Organization(
            name="Hackers Unity (Demo Org)",
            slug="hackers-unity-demo",
            admin_email="admin@example.com",
            support_email="support@example.com",
            billing_mode="FREE_ONLY",
        )
        db.add(org)
        db.flush()

    proj = db.query(Project).filter_by(organization_id=org.id, slug="hackers-unity-portal").first()
    if not proj:
        proj = Project(
            organization_id=org.id,
            name="Hackers Unity Portal",
            slug="hackers-unity-portal",
            production_domain="http://localhost:8081",
            staging_domain="http://localhost:8081",
            hosting_provider="generic_git",
            framework="fastapi",
            build_command="python -m py_compile main.py",
            test_command="pytest",
            health_check_url="http://localhost:8081/health",
            preferred_coding_agent="custom",
        )
        db.add(proj)
        db.flush()

    db.commit()
    db.refresh(org)
    db.refresh(proj)
    return org, proj


def _next_ticket_code(db: Session) -> str:
    count = db.query(Ticket).count()
    return f"BUG-{1001 + count}"


def transition_ticket(
    db: Session,
    ticket: Ticket,
    target_state: WorkflowState,
    trigger_event: str,
    actor: str = "system",
    metadata: Optional[Dict[str, Any]] = None,
    error_details: Optional[str] = None,
) -> TicketEvent:
    prev = ticket.status
    validate_transition(prev, target_state)
    ticket.status = target_state.value
    evt = TicketEvent(
        ticket_id=ticket.id,
        previous_state=prev,
        new_state=target_state.value,
        trigger_event=trigger_event,
        actor=actor,
        event_metadata=metadata or {},
        error_details=error_details,
    )
    db.add(evt)
    db.flush()
    return evt


def log_audit(
    db: Session,
    org_id: Optional[str],
    actor: str,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    db.add(
        AuditLog(
            organization_id=org_id,
            actor=actor,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
        )
    )


def ingest_email_idempotent(
    db: Session,
    provider: str,
    external_message_id: str,
    sender: str,
    recipient: str,
    subject: str,
    body_text: str,
    project_id: Optional[str] = None,
    thread_id: Optional[str] = None,
) -> tuple[Ticket, bool]:
    """Ingest incoming email idempotently. Returns (ticket, created_new)."""
    existing_email = (
        db.query(EmailRecord)
        .filter_by(provider=provider, external_message_id=external_message_id)
        .first()
    )
    if existing_email:
        existing_ticket = db.query(Ticket).filter_by(source_email_id=existing_email.id).first()
        if existing_ticket:
            return existing_ticket, False

    org, default_proj = ensure_default_org_and_project(db)
    project = db.query(Project).filter_by(id=project_id).first() if project_id else default_proj
    if not project:
        project = default_proj

    analysis = analyze_email(subject=subject, body_text=body_text)

    email_rec = EmailRecord(
        organization_id=org.id,
        project_id=project.id,
        provider=provider,
        external_message_id=external_message_id,
        thread_id=thread_id or external_message_id,
        sender=sender,
        recipient=recipient,
        subject=subject,
        body_text=analysis["description"],
        prompt_injection_flagged=analysis["prompt_injection_flagged"],
    )
    db.add(email_rec)
    db.flush()

    ticket = Ticket(
        ticket_code=_next_ticket_code(db),
        organization_id=org.id,
        project_id=project.id,
        source_email_id=email_rec.id,
        reporter_email=sender,
        title=analysis["title"],
        description=analysis["description"],
        affected_url=analysis["affected_url"],
        reported_http_status=analysis["reported_http_status"],
        expected_behavior=analysis["expected_behavior"],
        actual_behavior=analysis["actual_behavior"],
        severity=analysis["severity"],
        status=WorkflowState.RECEIVED.value,
        confidence=analysis["confidence"],
        security_sensitive=analysis["security_sensitive"],
    )
    db.add(ticket)
    db.flush()

    db.add(
        TicketEvent(
            ticket_id=ticket.id,
            previous_state=None,
            new_state=WorkflowState.RECEIVED.value,
            trigger_event="email_received",
            actor=f"email:{provider}",
            event_metadata={"sender": sender, "prompt_injection_flagged": analysis["prompt_injection_flagged"]},
        )
    )

    if analysis["prompt_injection_flagged"]:
        ticket.category = "SECURITY_REPORT"
        transition_ticket(
            db,
            ticket,
            WorkflowState.SECURITY_REVIEW_REQUIRED,
            "prompt_injection_detected",
            actor="security:prompt_guard",
            metadata={"rules": analysis["prompt_injection_rules"]},
        )
        log_audit(
            db,
            org.id,
            "security:prompt_guard",
            "PROMPT_INJECTION_BLOCKED",
            "ticket",
            ticket.id,
            {"rules": analysis["prompt_injection_rules"]},
        )

    db.commit()
    db.refresh(ticket)
    return ticket, True


async def investigate_and_plan(
    db: Session,
    ticket: Ticket,
    base_commit_sha: str = "HEAD",
    browser_reproduced: bool = False,
    browser_notes: str = "",
) -> Dict[str, Any]:
    """Run Bug Verification Engine, classify, and branch to user-side reply, security review, or plan."""
    settings = get_settings()
    project = db.query(Project).filter_by(id=ticket.project_id).first()
    org = db.query(Organization).filter_by(id=ticket.organization_id).first()

    if ticket.status == WorkflowState.SECURITY_REVIEW_REQUIRED.value:
        return {"ticket_status": ticket.status, "classification": ticket.category, "plan": None}

    if ticket.status == WorkflowState.RECEIVED.value:
        transition_ticket(db, ticket, WorkflowState.ANALYZING, "start_analysis", "agent:email")
    if ticket.status == WorkflowState.ANALYZING.value:
        transition_ticket(db, ticket, WorkflowState.VERIFYING, "start_verification", "agent:verifier")

    email_analysis = analyze_email(ticket.title, ticket.description or "")
    http_result: Optional[Dict[str, Any]] = None
    if ticket.affected_url:
        target = ticket.affected_url
        if target.startswith("/") and project and project.production_domain:
            target = project.production_domain.rstrip("/") + target
        if target.startswith("http"):
            http_result = await verify_http_endpoint(
                target,
                allowed_domains=settings.allowed_domain_list,
                allow_localhost=True,
            )

    classification = classify_issue(
        email_analysis=email_analysis,
        http_result=http_result,
        browser_reproduced=browser_reproduced,
        browser_notes=browser_notes,
    )
    ticket.category = classification["category"]
    ticket.confidence = classification["confidence"]

    inv = Investigation(
        ticket_id=ticket.id,
        http_status=(http_result or {}).get("http_status"),
        response_time_ms=(http_result or {}).get("response_time_ms"),
        reproduced=bool(
            browser_reproduced or ((http_result or {}).get("http_status") or 0) >= 400
        ),
        classification=classification["category"],
        confidence=classification["confidence"],
        root_cause=classification["reasoning"],
        reasoning_summary=classification["reasoning"],
        evidence={"http": http_result, "browser_reproduced": browser_reproduced},
    )
    db.add(inv)
    db.flush()

    action = classification["recommended_action"]
    if action == "USER_SIDE_RESOLUTION":
        transition_ticket(db, ticket, WorkflowState.USER_SIDE_RESOLUTION, "classified_user_side", "agent:triage")
        msg = render_user_side_resolution_email(
            ticket_code=ticket.ticket_code,
            project_name=project.name if project else "Application",
            guidance=classification["reasoning"],
            app_url=(project.production_domain if project else "") or "https://example.com",
        )
        db.add(
            Notification(
                organization_id=ticket.organization_id,
                ticket_id=ticket.id,
                channel="email",
                recipient=ticket.reporter_email or "customer@example.com",
                subject=msg["subject"],
                body=msg["body"],
                status="DRY_RUN",
            )
        )
        transition_ticket(db, ticket, WorkflowState.CUSTOMER_NOTIFICATION, "user_resolution_email_queued", "agent:comms")
        transition_ticket(db, ticket, WorkflowState.RESOLVED, "auto_resolved_user_side", "agent:comms")
        db.commit()
        return {"ticket_status": ticket.status, "classification": ticket.category, "plan": None}

    if action == "SECURITY_REVIEW_REQUIRED":
        transition_ticket(db, ticket, WorkflowState.SECURITY_REVIEW_REQUIRED, "security_sensitive_issue", "agent:triage")
        db.commit()
        return {"ticket_status": ticket.status, "classification": ticket.category, "plan": None}

    if action == "NEEDS_INFORMATION":
        transition_ticket(db, ticket, WorkflowState.NEEDS_INFORMATION, "missing_evidence", "agent:triage")
        db.commit()
        return {"ticket_status": ticket.status, "classification": ticket.category, "plan": None}

    # Platform / backend / frontend bug -> generate implementation plan + single-use approval token
    transition_ticket(db, ticket, WorkflowState.INVESTIGATING, "start_code_investigation", "agent:investigator")
    transition_ticket(db, ticket, WorkflowState.ROOT_CAUSE_IDENTIFIED, "root_cause_found", "agent:investigator")
    transition_ticket(db, ticket, WorkflowState.PLANNING, "generate_implementation_plan", "agent:planner")

    built = build_implementation_plan(
        ticket_code=ticket.ticket_code,
        project_name=project.name if project else "Project",
        title=ticket.title,
        root_cause=classification["reasoning"],
        proposed_solution=(
            f"1. Add regression test reproducing {ticket.ticket_code}.\n"
            f"2. Fix validated defect on `{ticket.affected_url or 'reported route'}`.\n"
            f"3. Run automated tests, build verification, and security scans."
        ),
        expected_files=[
            "examples/demo-target-app/main.py" if (project and project.framework == "fastapi") else "src/app/page.tsx",
            "tests/test_regression.py",
        ],
        allowed_directories=["examples/demo-target-app", "src", "app", "lib", "tests"],
        base_commit_sha=base_commit_sha,
        severity=ticket.severity,
        risk_level="LOW" if not ticket.security_sensitive else "HIGH",
        selected_agent=project.preferred_coding_agent if project else settings.default_coding_agent,
        max_retries=project.max_retries if project else settings.max_agent_retries,
    )

    plan_version = db.query(ImplementationPlan).filter_by(ticket_id=ticket.id).count() + 1
    plan = ImplementationPlan(
        ticket_id=ticket.id,
        version=plan_version,
        status="AWAITING_APPROVAL",
        root_cause=built["plan_json"]["root_cause"],
        proposed_solution=built["plan_json"]["proposed_solution"],
        expected_files=built["plan_json"]["expected_files"],
        allowed_directories=built["plan_json"]["allowed_directories"],
        risk_level=built["plan_json"]["risk_level"],
        base_commit_sha=base_commit_sha,
        branch_name=built["branch_name"],
        plan_markdown=built["plan_markdown"],
        plan_json=built["plan_json"],
        content_hash=built["content_hash"],
        selected_agent=built["plan_json"]["selected_agent"],
        max_retries=built["plan_json"]["max_retries"],
    )
    db.add(plan)
    db.flush()

    raw_token, token_hash, expires_at = generate_approval_token(
        secret_key=settings.secret_key,
        organization_id=ticket.organization_id,
        project_id=ticket.project_id,
        ticket_id=ticket.id,
        plan_id=plan.id,
        plan_version=plan.version,
        plan_content_hash=plan.content_hash,
        base_commit_sha=plan.base_commit_sha,
        expiration_minutes=settings.approval_expiration_minutes,
    )

    approval = Approval(
        organization_id=ticket.organization_id,
        project_id=ticket.project_id,
        ticket_id=ticket.id,
        plan_id=plan.id,
        plan_version=plan.version,
        plan_content_hash=plan.content_hash,
        base_commit_sha=plan.base_commit_sha,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    db.add(approval)
    db.flush()

    transition_ticket(db, ticket, WorkflowState.AWAITING_APPROVAL, "approval_email_sent", "agent:planner")

    review_url = f"{settings.app_brand_url}/approvals?plan={plan.id}&token={raw_token}"
    html = render_approval_email_html(
        ticket_code=ticket.ticket_code,
        project_name=project.name if project else "Project",
        title=ticket.title,
        root_cause=plan.root_cause,
        expected_files=plan.expected_files,
        risk_level=plan.risk_level,
        review_url=review_url,
    )
    db.add(
        Notification(
            organization_id=ticket.organization_id,
            ticket_id=ticket.id,
            channel="email",
            recipient=org.admin_email if org else "admin@example.com",
            subject=f"Approval Required | {ticket.ticket_code} | {ticket.title}",
            body=html,
            status="DRY_RUN",
        )
    )
    db.commit()
    db.refresh(plan)
    return {
        "ticket_status": ticket.status,
        "classification": ticket.category,
        "plan_id": plan.id,
        "approval_token": raw_token,  # Returned for local admin review / testing only
        "review_url": review_url,
    }


def decide_plan_approval(
    db: Session,
    plan: ImplementationPlan,
    decision: str,  # APPROVED, REJECTED, CHANGES_REQUESTED
    raw_token: str,
    admin_id: str = "admin",
    comment: str = "",
    current_commit_sha: Optional[str] = None,
) -> Dict[str, Any]:
    """Process authenticated POST approval decision with single-use cryptographic token check."""
    settings = get_settings()
    ticket = db.query(Ticket).filter_by(id=plan.ticket_id).first()
    org = db.query(Organization).filter_by(id=ticket.organization_id).first()

    if decision == "APPROVED" and (settings.kill_switch_enabled or (org and org.kill_switch_enabled)):
        raise ApprovalValidationError("Admin kill switch is ENABLED — new executions are blocked")

    approvals = db.query(Approval).filter_by(plan_id=plan.id).order_by(Approval.created_at.desc()).all()
    if not approvals:
        raise ApprovalValidationError("No approval record found for this plan")

    approval = approvals[0]
    verify_approval_token(
        raw_token=raw_token,
        stored_token_hash=approval.token_hash,
        used_at=approval.used_at,
        expires_at=approval.expires_at,
        expected_plan_hash=plan.content_hash,
        stored_plan_hash=approval.plan_content_hash,
        expected_commit_sha=current_commit_sha or plan.base_commit_sha,
        stored_commit_sha=approval.base_commit_sha,
    )

    approval.decision = decision
    approval.admin_id = admin_id
    approval.comment = comment
    approval.used_at = datetime.now(timezone.utc)
    plan.status = decision

    log_audit(
        db,
        ticket.organization_id,
        admin_id,
        f"PLAN_{decision}",
        "implementation_plan",
        plan.id,
        {"ticket_code": ticket.ticket_code, "comment": comment},
    )

    job_id = None
    if decision == "APPROVED":
        transition_ticket(db, ticket, WorkflowState.APPROVED, "admin_approved_plan", actor=admin_id)
        transition_ticket(db, ticket, WorkflowState.QUEUED, "job_enqueued", actor="orchestrator")
        idem_key = f"exec:{ticket.id}:plan:{plan.id}:v{plan.version}"
        existing_job = db.query(Job).filter_by(idempotency_key=idem_key).first()
        if not existing_job:
            job = Job(
                organization_id=ticket.organization_id,
                ticket_id=ticket.id,
                job_type="EXECUTE_CODING_AGENT",
                idempotency_key=idem_key,
                payload={"plan_id": plan.id, "branch_name": plan.branch_name, "agent": plan.selected_agent},
                status="QUEUED",
            )
            db.add(job)
            db.flush()
            job_id = job.id
        else:
            job_id = existing_job.id
    elif decision == "REJECTED":
        transition_ticket(db, ticket, WorkflowState.REJECTED, "admin_rejected_plan", actor=admin_id)
    else:
        transition_ticket(db, ticket, WorkflowState.PLANNING, "admin_requested_changes", actor=admin_id)

    db.commit()
    return {"plan_status": plan.status, "ticket_status": ticket.status, "job_id": job_id}


def execute_rollback_if_unhealthy(
    db: Session,
    deployment: Deployment,
    reason: str = "Post-deployment health check failed",
) -> Deployment:
    """Automatic rollback to previous healthy release (Scenario F)."""
    deployment.status = "ROLLED_BACK"
    ticket = db.query(Ticket).filter_by(id=deployment.ticket_id).first() if deployment.ticket_id else None
    if ticket:
        if ticket.status in {WorkflowState.PRODUCTION_DEPLOYING.value, WorkflowState.MONITORING.value, WorkflowState.FAILED.value}:
            transition_ticket(
                db,
                ticket,
                WorkflowState.ROLLED_BACK,
                "automatic_rollback_triggered",
                actor="service:monitor",
                error_details=reason,
            )
        log_audit(
            db,
            ticket.organization_id,
            "service:monitor",
            "AUTOMATIC_ROLLBACK",
            "deployment",
            deployment.id,
            {"restored_release_id": deployment.previous_release_id, "reason": reason},
        )
    db.commit()
    db.refresh(deployment)
    return deployment
