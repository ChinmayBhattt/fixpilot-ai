"""Provider-independent coding agent framework & workspace-tooled custom engine."""
import os
import subprocess
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from security.path_guard import validate_workspace_path


@dataclass
class AgentExecutionResult:
    execution_id: str
    provider_name: str
    model_name: str
    status: str  # SUCCEEDED, FAILED, CANCELLED, QUOTA_EXHAUSTED, UNAVAILABLE
    modified_files: List[str] = field(default_factory=list)
    git_diff: str = ""
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    test_results: Dict[str, Any] = field(default_factory=dict)
    duration_seconds: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    error_message: Optional[str] = None


class CodingAgentProvider(ABC):
    name: str
    is_free_tier: bool = True

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        ...

    @abstractmethod
    async def analyze_repository(self, context: Dict[str, Any]) -> Dict[str, Any]:
        ...

    @abstractmethod
    async def generate_plan(self, context: Dict[str, Any]) -> Dict[str, Any]:
        ...

    @abstractmethod
    async def execute(self, approved_plan: Dict[str, Any], workspace: str | Path) -> AgentExecutionResult:
        ...

    @abstractmethod
    async def review_changes(self, workspace: str | Path) -> Dict[str, Any]:
        ...

    @abstractmethod
    async def cancel(self, execution_id: str) -> bool:
        ...


class WorkspaceTools:
    """Safe, allowlisted workspace tools exposed to coding agents."""

    ALLOWED_CMD_PREFIXES = ("pytest", "python -m pytest", "python3 -m pytest", "python -m py_compile", "python3 -m py_compile", "npm test", "npm run build", "git status", "git diff")

    def __init__(self, workspace_root: str | Path, allowed_directories: Optional[Iterable[str]] = None):
        self.root = Path(workspace_root).resolve()
        self.allowed_directories = list(allowed_directories) if allowed_directories else None
        self.tool_log: List[Dict[str, Any]] = []

    def _log(self, name: str, args: Dict[str, Any], summary: str, allowed: bool = True) -> None:
        self.tool_log.append({"tool": name, "args": args, "summary": summary, "allowed": allowed})

    def list_directory(self, rel_path: str = ".") -> List[str]:
        target = validate_workspace_path(self.root, rel_path, self.allowed_directories)
        items = sorted(p.name for p in target.iterdir())
        self._log("list_directory", {"path": rel_path}, f"{len(items)} items")
        return items

    def read_file(self, rel_path: str) -> str:
        target = validate_workspace_path(self.root, rel_path, self.allowed_directories)
        content = target.read_text(encoding="utf-8")
        self._log("read_file", {"path": rel_path}, f"{len(content)} bytes")
        return content

    def write_file(self, rel_path: str, content: str) -> str:
        target = validate_workspace_path(self.root, rel_path, self.allowed_directories)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        self._log("write_file", {"path": rel_path}, f"wrote {len(content)} bytes")
        return str(target.relative_to(self.root))

    def search_code(self, needle: str, rel_dir: str = ".") -> List[str]:
        target = validate_workspace_path(self.root, rel_dir, self.allowed_directories)
        hits: List[str] = []
        for path in target.rglob("*"):
            if not path.is_file() or any(part.startswith(".git") or part == "__pycache__" for part in path.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8")
                if needle in text:
                    hits.append(str(path.relative_to(self.root)))
            except (UnicodeDecodeError, PermissionError):
                continue
        self._log("search_code", {"needle": needle, "dir": rel_dir}, f"{len(hits)} hits")
        return hits

    def run_allowed_command(self, command: str, timeout: int = 60) -> Dict[str, Any]:
        stripped = command.strip()
        if not any(stripped.startswith(prefix) for prefix in self.ALLOWED_CMD_PREFIXES):
            self._log("run_allowed_command", {"command": stripped}, "BLOCKED", allowed=False)
            raise PermissionError(f"Command not in allowlist: {stripped!r}")
        proc = subprocess.run(
            stripped,
            shell=True,
            cwd=str(self.root),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        res = {"exit_code": proc.returncode, "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-2000:]}
        self._log("run_allowed_command", {"command": stripped}, f"exit={proc.returncode}")
        return res

    def get_git_diff(self) -> str:
        proc = subprocess.run(["git", "diff"], cwd=str(self.root), capture_output=True, text=True, timeout=15)
        self._log("get_git_diff", {}, f"{len(proc.stdout)} bytes")
        return proc.stdout

    def get_git_status(self) -> str:
        proc = subprocess.run(["git", "status", "--short"], cwd=str(self.root), capture_output=True, text=True, timeout=15)
        self._log("get_git_status", {}, proc.stdout.strip()[:200])
        return proc.stdout


class CustomAgenticCodingEngine(CodingAgentProvider):
    """Free-first default coding agent using allowlisted WorkspaceTools."""

    name = "custom"
    is_free_tier = True

    async def health_check(self) -> Dict[str, Any]:
        return {"provider": self.name, "status": "READY", "is_free_tier": True}

    async def analyze_repository(self, context: Dict[str, Any]) -> Dict[str, Any]:
        workspace = context.get("workspace")
        if not workspace:
            return {"files_scanned": 0, "summary": "No workspace path provided"}
        tools = WorkspaceTools(workspace, context.get("allowed_directories"))
        items = tools.list_directory(".")
        return {"files_scanned": len(items), "top_level": items, "tool_calls": tools.tool_log}

    async def generate_plan(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "root_cause": context.get("root_cause", "Investigation pending"),
            "proposed_solution": context.get("proposed_solution", "Apply scoped fix and add regression tests"),
            "expected_files": context.get("expected_files", []),
        }

    async def execute(self, approved_plan: Dict[str, Any], workspace: str | Path) -> AgentExecutionResult:
        start = time.monotonic()
        execution_id = approved_plan.get("execution_id", f"run-{int(time.time())}")
        tools = WorkspaceTools(workspace, approved_plan.get("allowed_directories"))
        modified: List[str] = []

        # Apply explicit structured edits if provided (deterministic mode / tests)
        edits = approved_plan.get("file_edits", [])
        try:
            for edit in edits:
                path = edit["path"]
                content = edit["content"]
                modified.append(tools.write_file(path, content))

            test_cmd = approved_plan.get("test_command")
            test_res: Dict[str, Any] = {}
            if test_cmd:
                test_res = tools.run_allowed_command(test_cmd)
                status = "SUCCEEDED" if test_res["exit_code"] == 0 else "FAILED"
            else:
                status = "SUCCEEDED"

            diff = tools.get_git_diff() if (Path(workspace) / ".git").exists() else ""
            return AgentExecutionResult(
                execution_id=execution_id,
                provider_name=self.name,
                model_name="deterministic-workspace-engine",
                status=status,
                modified_files=modified,
                git_diff=diff,
                tool_calls=tools.tool_log,
                test_results=test_res,
                duration_seconds=round(time.monotonic() - start, 3),
            )
        except Exception as exc:
            return AgentExecutionResult(
                execution_id=execution_id,
                provider_name=self.name,
                model_name="deterministic-workspace-engine",
                status="FAILED",
                modified_files=modified,
                tool_calls=tools.tool_log,
                duration_seconds=round(time.monotonic() - start, 3),
                error_message=str(exc),
            )

    async def review_changes(self, workspace: str | Path) -> Dict[str, Any]:
        tools = WorkspaceTools(workspace)
        return {"status": "reviewed", "git_status": tools.get_git_status() if (Path(workspace) / ".git").exists() else ""}

    async def cancel(self, execution_id: str) -> bool:
        return True


class ExternalCLIAdapter(CodingAgentProvider):
    """Adapter for external headless coding CLIs (Codex, Claude Code, Antigravity SDK)."""

    def __init__(self, name: str, command_hint: str, is_free_tier: bool, env_key: str):
        self.name = name
        self.command_hint = command_hint
        self.is_free_tier = is_free_tier
        self.env_key = env_key

    async def health_check(self) -> Dict[str, Any]:
        allow_paid = os.getenv("ALLOW_PAID_PROVIDERS", "false").lower() == "true"
        if not self.is_free_tier and not allow_paid:
            return {"provider": self.name, "status": "PAID_PROVIDER_DISABLED", "command": self.command_hint}
        has_key = bool(os.getenv(self.env_key, ""))
        return {
            "provider": self.name,
            "status": "READY" if has_key else "AWAITING_CREDENTIALS",
            "command": self.command_hint,
        }

    async def analyze_repository(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"provider": self.name, "status": (await self.health_check())["status"]}

    async def generate_plan(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"provider": self.name, "status": (await self.health_check())["status"]}

    async def execute(self, approved_plan: Dict[str, Any], workspace: str | Path) -> AgentExecutionResult:
        hc = await self.health_check()
        return AgentExecutionResult(
            execution_id=approved_plan.get("execution_id", f"{self.name}-unavailable"),
            provider_name=self.name,
            model_name=self.name,
            status="UNAVAILABLE",
            error_message=f"Adapter {self.name} is {hc['status']}. Configure {self.env_key} (command: {self.command_hint}).",
        )

    async def review_changes(self, workspace: str | Path) -> Dict[str, Any]:
        return {"provider": self.name, "status": (await self.health_check())["status"]}

    async def cancel(self, execution_id: str) -> bool:
        return False


def get_coding_agent_registry() -> List[CodingAgentProvider]:
    return [
        CustomAgenticCodingEngine(),
        ExternalCLIAdapter("open_source", "aider / opencode (bring your own free API key)", True, "GEMINI_API_KEY"),
        ExternalCLIAdapter("antigravity", "pip install google-antigravity (Gemini API key required)", True, "GEMINI_API_KEY"),
        ExternalCLIAdapter("codex", "codex exec --sandbox workspace-write --json", False, "OPENAI_API_KEY"),
        ExternalCLIAdapter("claude", "claude -p --allowedTools Read,Edit,Bash", False, "ANTHROPIC_API_KEY"),
    ]
