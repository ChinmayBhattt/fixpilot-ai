"""Constant-time HMAC webhook signature verification."""
import hashlib
import hmac


def verify_hmac_signature(payload: bytes, signature_header: str, secret: str) -> bool:
    """Verify GitHub-style `sha256=<hex>` webhook signatures using constant-time comparison."""
    if not secret or not signature_header:
        return False
    expected_digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    provided = signature_header.strip()
    if provided.startswith("sha256="):
        provided = provided[len("sha256="):]
    return hmac.compare_digest(expected_digest, provided)
