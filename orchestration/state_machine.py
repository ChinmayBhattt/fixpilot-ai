"""Durable 33-state workflow state machine matching the FixPilot AI specification."""
from enum import Enum
from typing import Dict, Set


class WorkflowState(str, Enum):
    RECEIVED = "RECEIVED"
    NORMALIZING = "NORMALIZING"
    ANALYZING = "ANALYZING"
    VERIFYING = "VERIFYING"
    NEEDS_INFORMATION = "NEEDS_INFORMATION"
    USER_SIDE_RESOLUTION = "USER_SIDE_RESOLUTION"
    DUPLICATE = "DUPLICATE"
    INVESTIGATING = "INVESTIGATING"
    ROOT_CAUSE_IDENTIFIED = "ROOT_CAUSE_IDENTIFIED"
    PLANNING = "PLANNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    QUEUED = "QUEUED"
    PROVISIONING_WORKSPACE = "PROVISIONING_WORKSPACE"
    IMPLEMENTING = "IMPLEMENTING"
    TESTING = "TESTING"
    REVIEWING = "REVIEWING"
    PUBLISHING_PATCH = "PUBLISHING_PATCH"
    PULL_REQUEST_CREATED = "PULL_REQUEST_CREATED"
    PREVIEW_DEPLOYING = "PREVIEW_DEPLOYING"
    PREVIEW_VERIFYING = "PREVIEW_VERIFYING"
    READY_TO_MERGE = "READY_TO_MERGE"
    MERGING = "MERGING"
    PRODUCTION_DEPLOYING = "PRODUCTION_DEPLOYING"
    MONITORING = "MONITORING"
    CUSTOMER_NOTIFICATION = "CUSTOMER_NOTIFICATION"
    RESOLVED = "RESOLVED"
    FAILED = "FAILED"
    QUOTA_EXHAUSTED = "QUOTA_EXHAUSTED"
    CANCELLED = "CANCELLED"
    ROLLED_BACK = "ROLLED_BACK"
    SECURITY_REVIEW_REQUIRED = "SECURITY_REVIEW_REQUIRED"


TERMINAL_STATES: Set[WorkflowState] = {
    WorkflowState.RESOLVED,
    WorkflowState.REJECTED,
    WorkflowState.DUPLICATE,
    WorkflowState.CANCELLED,
    WorkflowState.ROLLED_BACK,
}

ALLOWED_TRANSITIONS: Dict[WorkflowState, Set[WorkflowState]] = {
    WorkflowState.RECEIVED: {WorkflowState.NORMALIZING, WorkflowState.ANALYZING, WorkflowState.DUPLICATE, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.CANCELLED},
    WorkflowState.NORMALIZING: {WorkflowState.ANALYZING, WorkflowState.DUPLICATE, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.FAILED},
    WorkflowState.ANALYZING: {WorkflowState.VERIFYING, WorkflowState.NEEDS_INFORMATION, WorkflowState.USER_SIDE_RESOLUTION, WorkflowState.DUPLICATE, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.QUOTA_EXHAUSTED, WorkflowState.FAILED},
    WorkflowState.VERIFYING: {WorkflowState.INVESTIGATING, WorkflowState.USER_SIDE_RESOLUTION, WorkflowState.NEEDS_INFORMATION, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.DUPLICATE, WorkflowState.FAILED},
    WorkflowState.NEEDS_INFORMATION: {WorkflowState.RECEIVED, WorkflowState.ANALYZING, WorkflowState.CANCELLED, WorkflowState.RESOLVED},
    WorkflowState.USER_SIDE_RESOLUTION: {WorkflowState.CUSTOMER_NOTIFICATION, WorkflowState.RESOLVED, WorkflowState.ANALYZING},
    WorkflowState.INVESTIGATING: {WorkflowState.ROOT_CAUSE_IDENTIFIED, WorkflowState.NEEDS_INFORMATION, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.QUOTA_EXHAUSTED, WorkflowState.FAILED},
    WorkflowState.ROOT_CAUSE_IDENTIFIED: {WorkflowState.PLANNING, WorkflowState.SECURITY_REVIEW_REQUIRED, WorkflowState.FAILED},
    WorkflowState.PLANNING: {WorkflowState.AWAITING_APPROVAL, WorkflowState.QUOTA_EXHAUSTED, WorkflowState.FAILED},
    WorkflowState.AWAITING_APPROVAL: {WorkflowState.APPROVED, WorkflowState.REJECTED, WorkflowState.PLANNING, WorkflowState.CANCELLED},
    WorkflowState.APPROVED: {WorkflowState.QUEUED, WorkflowState.CANCELLED},
    WorkflowState.QUEUED: {WorkflowState.PROVISIONING_WORKSPACE, WorkflowState.IMPLEMENTING, WorkflowState.QUOTA_EXHAUSTED, WorkflowState.CANCELLED, WorkflowState.FAILED},
    WorkflowState.PROVISIONING_WORKSPACE: {WorkflowState.IMPLEMENTING, WorkflowState.FAILED, WorkflowState.CANCELLED},
    WorkflowState.IMPLEMENTING: {WorkflowState.TESTING, WorkflowState.REVIEWING, WorkflowState.QUOTA_EXHAUSTED, WorkflowState.FAILED, WorkflowState.CANCELLED},
    WorkflowState.TESTING: {WorkflowState.REVIEWING, WorkflowState.IMPLEMENTING, WorkflowState.PUBLISHING_PATCH, WorkflowState.FAILED, WorkflowState.CANCELLED},
    WorkflowState.REVIEWING: {WorkflowState.PUBLISHING_PATCH, WorkflowState.IMPLEMENTING, WorkflowState.FAILED},
    WorkflowState.PUBLISHING_PATCH: {WorkflowState.PULL_REQUEST_CREATED, WorkflowState.FAILED},
    WorkflowState.PULL_REQUEST_CREATED: {WorkflowState.PREVIEW_DEPLOYING, WorkflowState.READY_TO_MERGE, WorkflowState.FAILED},
    WorkflowState.PREVIEW_DEPLOYING: {WorkflowState.PREVIEW_VERIFYING, WorkflowState.FAILED},
    WorkflowState.PREVIEW_VERIFYING: {WorkflowState.READY_TO_MERGE, WorkflowState.IMPLEMENTING, WorkflowState.FAILED},
    WorkflowState.READY_TO_MERGE: {WorkflowState.MERGING, WorkflowState.CANCELLED},
    WorkflowState.MERGING: {WorkflowState.PRODUCTION_DEPLOYING, WorkflowState.FAILED},
    WorkflowState.PRODUCTION_DEPLOYING: {WorkflowState.MONITORING, WorkflowState.ROLLED_BACK, WorkflowState.FAILED},
    WorkflowState.MONITORING: {WorkflowState.CUSTOMER_NOTIFICATION, WorkflowState.ROLLED_BACK, WorkflowState.FAILED},
    WorkflowState.CUSTOMER_NOTIFICATION: {WorkflowState.RESOLVED, WorkflowState.FAILED},
    WorkflowState.FAILED: {WorkflowState.QUEUED, WorkflowState.PLANNING, WorkflowState.ROLLED_BACK, WorkflowState.CANCELLED},
    WorkflowState.QUOTA_EXHAUSTED: {WorkflowState.QUEUED, WorkflowState.ANALYZING, WorkflowState.INVESTIGATING, WorkflowState.PLANNING, WorkflowState.CANCELLED},
    WorkflowState.SECURITY_REVIEW_REQUIRED: {WorkflowState.AWAITING_APPROVAL, WorkflowState.REJECTED, WorkflowState.CANCELLED},
    WorkflowState.RESOLVED: set(),
    WorkflowState.REJECTED: set(),
    WorkflowState.DUPLICATE: set(),
    WorkflowState.CANCELLED: set(),
    WorkflowState.ROLLED_BACK: set(),
}


def can_transition(current: str | WorkflowState, target: str | WorkflowState) -> bool:
    cur_state = WorkflowState(current)
    tgt_state = WorkflowState(target)
    return tgt_state in ALLOWED_TRANSITIONS.get(cur_state, set())


def validate_transition(current: str | WorkflowState, target: str | WorkflowState) -> WorkflowState:
    cur_state = WorkflowState(current)
    tgt_state = WorkflowState(target)
    if not can_transition(cur_state, tgt_state):
        raise ValueError(f"Invalid workflow transition: {cur_state.value} -> {tgt_state.value}")
    return tgt_state
