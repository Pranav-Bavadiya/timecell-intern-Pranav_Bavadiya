"""Unified router for LLM providers."""

from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Protocol

from dotenv import load_dotenv

from common.llm.claude_client import ClaudeClient
from common.llm.gemini_client import GeminiClient
from common.llm.openai_client import OpenAIClient

load_dotenv()


class LLMClient(Protocol):
    """Contract implemented by all provider clients."""

    def generate(
        self, prompt: str, *, max_tokens: int = 512, temperature: float = 0.2
    ) -> str:
        """Generate a completion from a text prompt."""


@dataclass(frozen=True)
class LLMConfig:
    """Configuration for selecting and instantiating an LLM provider."""

    provider: str
    model: str
    api_key: str


DEFAULT_MODEL_BY_PROVIDER: dict[str, str] = {
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4o",
    "claude": "claude-3-5-sonnet-latest",
}

API_KEY_ENV_BY_PROVIDER: dict[str, str] = {
    "gemini": "GEMINI_API_KEY",
    "openai": "OPENAI_API_KEY",
    "claude": "CLAUDE_API_KEY",
}


def _resolve_api_key(provider_key: str) -> str:
    """
    Resolve provider API key from configured reference.

    Supports two formats in API_KEY_ENV_BY_PROVIDER:
    1) Environment variable name (recommended), e.g. GEMINI_API_KEY
    2) Direct API key string (legacy/manual fallback)
    """
    raw_value = API_KEY_ENV_BY_PROVIDER[provider_key].strip()
    if not raw_value:
        return ""

    # Heuristic: uppercase underscore names are treated as env var names.
    looks_like_env_name = raw_value.replace("_", "").isalnum() and raw_value.isupper()
    if looks_like_env_name:
        return os.getenv(raw_value, "").strip()
    return raw_value


def get_llm_client(config: LLMConfig) -> LLMClient:
    """
    Return a provider-specific client behind a unified interface.

    Raises:
        ValueError: If provider name is unsupported.
    """
    provider = config.provider.strip().lower()
    if provider == "openai":
        return OpenAIClient(model=config.model, api_key=config.api_key)
    if provider == "gemini":
        return GeminiClient(model=config.model, api_key=config.api_key)
    if provider == "claude":
        return ClaudeClient(model=config.model, api_key=config.api_key)
    raise ValueError(f"Unsupported LLM provider: {config.provider}")


def build_llm_config(provider: str, model: str | None = None) -> LLMConfig:
    """Build config from provider choice and provider-specific env variable."""
    provider_key = provider.strip().lower()
    if provider_key not in DEFAULT_MODEL_BY_PROVIDER:
        raise ValueError(f"Unsupported LLM provider: {provider}")

    api_key = _resolve_api_key(provider_key)
    if not api_key:
        env_var = API_KEY_ENV_BY_PROVIDER[provider_key]
        raise ValueError(f"Missing API key. Set environment variable '{env_var}'.")

    selected_model = model.strip() if model else DEFAULT_MODEL_BY_PROVIDER[provider_key]
    return LLMConfig(provider=provider_key, model=selected_model, api_key=api_key)


def generate_explanation(
    prompt: str,
    *,
    provider: str = "gemini",
    model: str | None = None,
    max_tokens: int = 1200,
    temperature: float = 0.2,
) -> str:
    """Generate explanation text using the requested provider via one interface."""
    config = build_llm_config(provider=provider, model=model)
    client = get_llm_client(config)
    return client.generate(
        prompt=prompt,
        max_tokens=max_tokens,
        temperature=temperature,
    )
