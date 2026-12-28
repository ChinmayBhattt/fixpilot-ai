"""Centralized AI Provider Router enforcing BILLING_MODE=FREE_ONLY guardrails."""
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


class QuotaExhaustedError(RuntimeError):
    """Raised when an AI provider hits its free quota or rate limit."""


class PaidProviderBlockedError(PermissionError):
    """Raised when attempting to invoke a paid provider in FREE_ONLY mode."""


@dataclass
class AIResponse:
    provider: str
    model: str
    content: str
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0


class AIProvider(ABC):
    name: str
    is_free_tier: bool = True

    @abstractmethod
    def status(self) -> str:
        ...

    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = "", json_mode: bool = False) -> AIResponse:
        ...


class GeminiProvider(AIProvider):
    name = "gemini"
    is_free_tier = True

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    def status(self) -> str:
        return "READY" if self.api_key else "AWAITING_CREDENTIALS"

    async def generate(self, prompt: str, system_prompt: str = "", json_mode: bool = False) -> AIResponse:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        import httpx
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        payload: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        }
        if system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
        if json_mode:
            payload["generationConfig"] = {"responseMimeType": "application/json"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, params={"key": self.api_key}, json=payload)
            if resp.status_code == 429:
                raise QuotaExhaustedError("Gemini free-tier quota or rate limit exceeded")
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            usage = data.get("usageMetadata", {})
            return AIResponse(
                provider=self.name,
                model=self.model,
                content=text,
                input_tokens=usage.get("promptTokenCount", 0),
                output_tokens=usage.get("candidatesTokenCount", 0),
                estimated_cost_usd=0.0,
            )


class GroqProvider(AIProvider):
    name = "groq"
    is_free_tier = True

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key if api_key is not None else os.getenv("GROQ_API_KEY", "")
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    def status(self) -> str:
        return "READY" if self.api_key else "AWAITING_CREDENTIALS"

    async def generate(self, prompt: str, system_prompt: str = "", json_mode: bool = False) -> AIResponse:
        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")
        import httpx
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        payload: Dict[str, Any] = {"model": self.model, "messages": messages}
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
            )
            if resp.status_code == 429:
                raise QuotaExhaustedError("Groq free-tier rate limit exceeded")
            resp.raise_for_status()
            data = resp.json()
            usage = data.get("usage", {})
            return AIResponse(
                provider=self.name,
                model=self.model,
                content=data["choices"][0]["message"]["content"],
                input_tokens=usage.get("prompt_tokens", 0),
                output_tokens=usage.get("completion_tokens", 0),
                estimated_cost_usd=0.0,
            )


class DisabledPaidProvider(AIProvider):
    def __init__(self, name: str, env_key: str, model_env: str, default_model: str):
        self.name = name
        self.is_free_tier = False
        self.env_key = env_key
        self.api_key = os.getenv(env_key, "")
        self.model = os.getenv(model_env, default_model)

    def status(self) -> str:
        allow_paid = os.getenv("ALLOW_PAID_PROVIDERS", "false").lower() == "true"
        if not allow_paid:
            return "PAID_PROVIDER_DISABLED"
        return "READY" if self.api_key else "AWAITING_CREDENTIALS"

    async def generate(self, prompt: str, system_prompt: str = "", json_mode: bool = False) -> AIResponse:
        allow_paid = os.getenv("ALLOW_PAID_PROVIDERS", "false").lower() == "true"
        if not allow_paid:
            raise PaidProviderBlockedError(
                f"Provider {self.name!r} is disabled because BILLING_MODE=FREE_ONLY / ALLOW_PAID_PROVIDERS=false"
            )
        raise RuntimeError(f"Paid provider {self.name!r} requires explicit client configuration ({self.env_key})")


class AIProviderRouter:
    """Routes AI calls with free-only guardrails and automatic fallback."""

    def __init__(self, providers: Optional[List[AIProvider]] = None):
        self.billing_mode = os.getenv("BILLING_MODE", "FREE_ONLY")
        self.allow_paid = os.getenv("ALLOW_PAID_PROVIDERS", "false").lower() == "true"
        self.providers: List[AIProvider] = providers or [
            GeminiProvider(),
            GroqProvider(),
            DisabledPaidProvider("openai", "OPENAI_API_KEY", "OPENAI_MODEL", "gpt-4o-mini"),
            DisabledPaidProvider("anthropic", "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
        ]

    def list_statuses(self) -> List[Dict[str, Any]]:
        return [
            {"name": p.name, "is_free_tier": p.is_free_tier, "status": p.status()}
            for p in self.providers
        ]

    async def generate_with_fallback(
        self, prompt: str, system_prompt: str = "", json_mode: bool = False
    ) -> AIResponse:
        errors: List[str] = []
        for provider in self.providers:
            if not provider.is_free_tier and not self.allow_paid:
                continue
            if provider.status() != "READY":
                continue
            try:
                return await provider.generate(prompt, system_prompt=system_prompt, json_mode=json_mode)
            except QuotaExhaustedError as exc:
                errors.append(f"{provider.name}: {exc}")
                continue
        if errors:
            raise QuotaExhaustedError("; ".join(errors))
        raise RuntimeError("No READY free-tier AI provider available (configure GEMINI_API_KEY or GROQ_API_KEY)")
