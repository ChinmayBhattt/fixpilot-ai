"""SQLAlchemy ORM models mirroring database/migrations/001_initial_schema.sql."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Organization(Base):
    __tablename__ = "organizations"
    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(200), nullable=False)
    slug = Column(String(120), unique=True, nullable=False)
    admin_email = Column(String(255), nullable=False)
    support_email = Column(String(255))
    billing_mode = Column(String(32), default="FREE_ONLY", nullable=False)
    kill_switch_enabled = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)


class Project(Base):
    __tablename__ = "projects"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    slug = Column(String(120), nullable=False)
    production_domain = Column(String(255))
    staging_domain = Column(String(255))
    hosting_provider = Column(String(64), default="generic_git")
    framework = Column(String(64), default="fastapi")
    build_command = Column(String(255))
    test_command = Column(String(255))
    health_check_url = Column(String(500))
    preferred_coding_agent = Column(String(64), default="custom")
    max_retries = Column(Integer, default=3)
    auto_merge_enabled = Column(Boolean, default=False)
    auto_deploy_enabled = Column(Boolean, default=False)
    auto_rollback_enabled = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=_now)
    __table_args__ = (UniqueConstraint("organization_id", "slug", name="uq_org_project_slug"),)


class EmailRecord(Base):
    __tablename__ = "emails"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="SET NULL"))
    provider = Column(String(32), nullable=False)
    external_message_id = Column(String(255), nullable=False)
    thread_id = Column(String(255))
    sender = Column(String(255), nullable=False)
    recipient = Column(String(255), nullable=False)
    subject = Column(String(500), nullable=False)
    body_text = Column(Text)
    prompt_injection_flagged = Column(Boolean, default=False)
    received_at = Column(DateTime(timezone=True), default=_now)
    __table_args__ = (UniqueConstraint("provider", "external_message_id", name="uq_provider_msg"),)


class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_code = Column(String(32), unique=True, nullable=False, index=True)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    source_email_id = Column(String(36), ForeignKey("emails.id", ondelete="SET NULL"))
    reporter_email = Column(String(255))
    title = Column(String(500), nullable=False)
    description = Column(Text)
    affected_url = Column(String(1000))
    reported_http_status = Column(Integer)
    expected_behavior = Column(Text)
    actual_behavior = Column(Text)
    severity = Column(String(24), default="MEDIUM")
    category = Column(String(64))
    status = Column(String(64), default="RECEIVED", index=True)
    confidence = Column(Float)
    security_sensitive = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=_now)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    events = relationship("TicketEvent", back_populates="ticket", cascade="all, delete-orphan")
    investigations = relationship("Investigation", back_populates="ticket", cascade="all, delete-orphan")
    plans = relationship("ImplementationPlan", back_populates="ticket", cascade="all, delete-orphan")


class TicketEvent(Base):
    __tablename__ = "ticket_events"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_state = Column(String(64))
    new_state = Column(String(64), nullable=False)
    trigger_event = Column(String(120), nullable=False)
    actor = Column(String(120), nullable=False)
    event_metadata = Column("metadata", JSON, default=dict)
    error_details = Column(Text)
    created_at = Column(DateTime(timezone=True), default=_now)

    ticket = relationship("Ticket", back_populates="events")


class Investigation(Base):
    __tablename__ = "investigations"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    http_status = Column(Integer)
    response_time_ms = Column(Float)
    reproduced = Column(Boolean, default=False)
    classification = Column(String(64))
    confidence = Column(Float)
    root_cause = Column(Text)
    reasoning_summary = Column(Text)
    evidence = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=_now)

    ticket = relationship("Ticket", back_populates="investigations")


class ImplementationPlan(Base):
    __tablename__ = "implementation_plans"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    version = Column(Integer, default=1)
    status = Column(String(32), default="AWAITING_APPROVAL")
    root_cause = Column(Text, nullable=False)
    proposed_solution = Column(Text, nullable=False)
    expected_files = Column(JSON, default=list)
    allowed_directories = Column(JSON, default=list)
    risk_level = Column(String(24), default="LOW")
    base_commit_sha = Column(String(64), nullable=False)
    branch_name = Column(String(120), nullable=False)
    plan_markdown = Column(Text, nullable=False)
    plan_json = Column(JSON, nullable=False)
    content_hash = Column(String(64), nullable=False)
    selected_agent = Column(String(64), default="custom")
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime(timezone=True), default=_now)

    ticket = relationship("Ticket", back_populates="plans")


class Approval(Base):
    __tablename__ = "approvals"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    plan_id = Column(String(36), ForeignKey("implementation_plans.id", ondelete="CASCADE"), nullable=False)
    plan_version = Column(Integer, nullable=False)
    plan_content_hash = Column(String(64), nullable=False)
    base_commit_sha = Column(String(64), nullable=False)
    admin_id = Column(String(120), default="admin")
    token_hash = Column(String(64), unique=True, nullable=False)
    decision = Column(String(32))
    comment = Column(Text)
    used_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)


class AgentRun(Base):
    __tablename__ = "agent_runs"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)
    plan_id = Column(String(36), ForeignKey("implementation_plans.id", ondelete="SET NULL"))
    provider_name = Column(String(64), nullable=False)
    model_name = Column(String(120))
    status = Column(String(32), default="QUEUED")
    attempt_number = Column(Integer, default=1)
    modified_files = Column(JSON, default=list)
    git_diff = Column(Text)
    duration_seconds = Column(Float, default=0.0)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), default=_now)


class Job(Base):
    __tablename__ = "jobs"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="CASCADE"))
    job_type = Column(String(64), nullable=False)
    idempotency_key = Column(String(255), unique=True, nullable=False)
    payload = Column(JSON, default=dict)
    status = Column(String(32), default="QUEUED", index=True)
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    last_error = Column(Text)
    created_at = Column(DateTime(timezone=True), default=_now)


class Deployment(Base):
    __tablename__ = "deployments"
    id = Column(String(36), primary_key=True, default=_uuid)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="SET NULL"))
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(64), default="generic_git")
    environment = Column(String(32), nullable=False)
    release_id = Column(String(120), nullable=False)
    previous_release_id = Column(String(120))
    url = Column(String(500))
    status = Column(String(32), default="DEPLOYING")
    created_at = Column(DateTime(timezone=True), default=_now)


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    ticket_id = Column(String(36), ForeignKey("tickets.id", ondelete="SET NULL"))
    channel = Column(String(32), default="email")
    recipient = Column(String(255), nullable=False)
    subject = Column(String(500), nullable=False)
    body = Column(Text, nullable=False)
    status = Column(String(32), default="DRY_RUN")
    created_at = Column(DateTime(timezone=True), default=_now)


class WebhookEvent(Base):
    __tablename__ = "webhook_events"
    id = Column(String(36), primary_key=True, default=_uuid)
    provider = Column(String(64), nullable=False)
    delivery_id = Column(String(255), nullable=False)
    event_type = Column(String(120), nullable=False)
    signature_valid = Column(Boolean, default=False)
    processed = Column(Boolean, default=False)
    payload = Column(JSON, default=dict)
    received_at = Column(DateTime(timezone=True), default=_now)
    __table_args__ = (UniqueConstraint("provider", "delivery_id", name="uq_webhook_delivery"),)


class UsageRecord(Base):
    __tablename__ = "usage_records"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(64), nullable=False)
    model = Column(String(120))
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    runtime_seconds = Column(Float, default=0.0)
    estimated_cost_usd = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=_now)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String(36), primary_key=True, default=_uuid)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"))
    actor = Column(String(120), nullable=False)
    action = Column(String(120), nullable=False)
    resource_type = Column(String(64), nullable=False)
    resource_id = Column(String(64))
    details = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=_now)
