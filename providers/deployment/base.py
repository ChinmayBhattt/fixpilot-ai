"""Deployment provider interface and Generic Git deployment adapter with rollback."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional
import time


@dataclass
class DeploymentResult:
    deployment_id: str
    provider: str
    environment: str
    release_id: str
    previous_release_id: Optional[str]
    status: str  # DEPLOYING, HEALTHY, UNHEALTHY, ROLLED_BACK, FAILED
    url: Optional[str] = None
    error: Optional[str] = None


class DeploymentProvider(ABC):
    name: str
    supports_rollback: bool = True

    @abstractmethod
    async def create_preview(self, context: Dict[str, Any]) -> DeploymentResult:
        ...

    @abstractmethod
    async def get_deployment_status(self, deployment_id: str) -> str:
        ...

    @abstractmethod
    async def deploy_production(self, context: Dict[str, Any]) -> DeploymentResult:
        ...

    @abstractmethod
    async def get_active_release(self, project_id: str) -> Optional[str]:
        ...

    @abstractmethod
    async def rollback(self, release_id: str) -> DeploymentResult:
        ...


class GenericGitDeploymentProvider(DeploymentProvider):
    """Git-based deployment adapter with controlled revert rollback tracking."""

    name = "generic_git"
    supports_rollback = True

    def __init__(self):
        self._active_releases: Dict[str, str] = {}
        self._deployments: Dict[str, DeploymentResult] = {}

    async def create_preview(self, context: Dict[str, Any]) -> DeploymentResult:
        dep_id = f"prev-{int(time.time() * 1000)}"
        release_id = context.get("commit_sha", "HEAD")
        res = DeploymentResult(
            deployment_id=dep_id,
            provider=self.name,
            environment="preview",
            release_id=release_id,
            previous_release_id=self._active_releases.get(context.get("project_id", "default")),
            status="HEALTHY",
            url=context.get("preview_url"),
        )
        self._deployments[dep_id] = res
        return res

    async def get_deployment_status(self, deployment_id: str) -> str:
        dep = self._deployments.get(deployment_id)
        return dep.status if dep else "UNKNOWN"

    async def deploy_production(self, context: Dict[str, Any]) -> DeploymentResult:
        project_id = context.get("project_id", "default")
        dep_id = f"prod-{int(time.time() * 1000)}"
        prev = self._active_releases.get(project_id)
        release_id = context.get("commit_sha", "rel-new")
        healthy = context.get("health_check_passed", True)
        res = DeploymentResult(
            deployment_id=dep_id,
            provider=self.name,
            environment="production",
            release_id=release_id,
            previous_release_id=prev,
            status="HEALTHY" if healthy else "UNHEALTHY",
            url=context.get("production_url"),
            error=None if healthy else "Post-deployment health check failed",
        )
        if healthy:
            self._active_releases[project_id] = release_id
        self._deployments[dep_id] = res
        return res

    async def get_active_release(self, project_id: str) -> Optional[str]:
        return self._active_releases.get(project_id)

    async def rollback(self, release_id: str) -> DeploymentResult:
        dep_id = f"rb-{int(time.time() * 1000)}"
        res = DeploymentResult(
            deployment_id=dep_id,
            provider=self.name,
            environment="production",
            release_id=release_id,
            previous_release_id=None,
            status="ROLLED_BACK",
        )
        self._deployments[dep_id] = res
        return res
