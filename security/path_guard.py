"""Workspace path traversal and allowed-directory enforcement for coding agents."""
from pathlib import Path
from typing import Iterable, Optional


class PathSecurityError(PermissionError):
    """Raised when a coding agent attempts to access a restricted or out-of-workspace path."""


DEFAULT_RESTRICTED = {".env", ".git", "secrets", "credentials", "id_rsa"}


def validate_workspace_path(
    workspace_root: str | Path,
    relative_path: str,
    allowed_directories: Optional[Iterable[str]] = None,
    restricted_patterns: Optional[Iterable[str]] = None,
) -> Path:
    """Resolve and verify a path stays safely inside the workspace and allowed directories."""
    root = Path(workspace_root).resolve()
    candidate = (root / relative_path).resolve()

    if root != candidate and root not in candidate.parents:
        raise PathSecurityError(f"Path traversal blocked: {relative_path!r}")

    rel = candidate.relative_to(root)
    rel_parts = set(rel.parts)
    restricted = {p.strip("/") for p in (restricted_patterns or DEFAULT_RESTRICTED)}
    for r in restricted:
        if r in rel_parts or candidate.name == r or candidate.name.startswith(".env"):
            raise PathSecurityError(f"Access to restricted path blocked: {rel}")

    if allowed_directories:
        allowed_prefixes = [a.strip("/") for a in allowed_directories if a.strip("/")]
        if allowed_prefixes and str(rel) != ".":
            rel_str = rel.as_posix()
            if not any(rel_str == p or rel_str.startswith(p + "/") for p in allowed_prefixes):
                raise PathSecurityError(f"Path {rel_str!r} is outside allowed directories: {allowed_prefixes}")

    return candidate
