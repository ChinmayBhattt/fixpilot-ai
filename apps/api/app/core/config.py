"""Application configuration with free-first billing guardrails."""
import os
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_name: str = "FixPilot AI"
    app_brand_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    secret_key: str = "dev-only-change-me-in-production-64-bytes-minimum"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Free-first guardrails
    billing_mode: str = "FREE_ONLY"
    allow_paid_providers: bool = False
    auto_enable_billing: bool = False
    kill_switch_enabled: bool = False

    # Limits
    default_coding_agent: str = "custom"
    max_agent_retries: int = 3
    max_agent_runtime_minutes: int = 20
    max_concurrent_jobs: int = 2
    approval_expiration_minutes: int = 1440
    auto_merge_enabled: bool = False
    auto_deploy_enabled: bool = False
    auto_rollback_enabled: bool = True

    # Database
    database_url: str = "sqlite:///./fixpilot_dev.db"

    # Security
    allowed_target_domains: str = "localhost,127.0.0.1"
    github_webhook_secret: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_domain_list(self) -> List[str]:
        return [d.strip() for d in self.allowed_target_domains.split(",") if d.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
