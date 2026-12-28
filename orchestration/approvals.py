"""Cryptographic single-use administrator approval tokens bound to plan & commit."""
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict


class ApprovalValidationError(ValueError):
    """Raised when an approval token is invalid, expired, replayed, or mismatched."""


@dataclass
class ApprovalTokenPayload:
    organization_id: str
    project_id: str
    ticket_id: str
    plan_id: str
    plan_version: int
    plan_content_hash: str
    base_commit_sha: str
    admin_id: str
    expires_at: datetime


def compute_plan_hash(plan_json: Dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 hash of an implementation plan payload."""
    canonical = json.dumps(plan_json, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def hash_token(raw_token: str) -> str:
    """Store only SHA-256 hashes of approval tokens in the database."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_approval_token(
    secret_key: str,
    organization_id: str,
    project_id: str,
    ticket_id: str,
    plan_id: str,
    plan_version: int,
    plan_content_hash: str,
    base_commit_sha: str,
    admin_id: str = "admin",
    expiration_minutes: int = 1440,
) -> tuple[str, str, datetime]:
    """Generate a single-use HMAC-signed approval token and return (raw_token, token_hash, expires_at)."""
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expiration_minutes)
    nonce = secrets.token_urlsafe(24)
    binding = f"{organization_id}:{project_id}:{ticket_id}:{plan_id}:{plan_version}:{plan_content_hash}:{base_commit_sha}:{admin_id}:{int(expires_at.timestamp())}:{nonce}"
    sig = hmac.new(secret_key.encode("utf-8"), binding.encode("utf-8"), hashlib.sha256).hexdigest()
    raw_token = f"{nonce}.{sig}"
    return raw_token, hash_token(raw_token), expires_at


def verify_approval_token(
    raw_token: str,
    stored_token_hash: str,
    used_at: datetime | None,
    expires_at: datetime,
    expected_plan_hash: str,
    stored_plan_hash: str,
    expected_commit_sha: str,
    stored_commit_sha: str,
) -> None:
    """Verify single-use approval token integrity, expiration, replay, and binding."""
    if not raw_token:
        raise ApprovalValidationError("Approval token is required")

    if used_at is not None:
        raise ApprovalValidationError("Approval token has already been used (replay rejected)")

    now = datetime.now(timezone.utc)
    exp = expires_at if expires_at.tzinfo else expires_at.replace(tzinfo=timezone.utc)
    if now > exp:
        raise ApprovalValidationError("Approval token has expired")

    if not hmac.compare_digest(hash_token(raw_token), stored_token_hash):
        raise ApprovalValidationError("Approval token signature/hash mismatch")

    if not hmac.compare_digest(expected_plan_hash, stored_plan_hash):
        raise ApprovalValidationError("Implementation plan changed after approval token was issued")

    if expected_commit_sha and stored_commit_sha and expected_commit_sha != stored_commit_sha:
        raise ApprovalValidationError("Repository base commit SHA changed since plan was created")
