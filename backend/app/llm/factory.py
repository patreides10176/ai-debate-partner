"""Select a provider from settings."""

from app.core.config import Settings
from app.core.errors import ProviderConfigError
from app.llm.anthropic import AnthropicProvider
from app.llm.base import LLMProvider
from app.llm.mock import MockProvider
from app.llm.openai_compatible import OpenAICompatibleProvider

_OPENAI_DEFAULTS = {
    "openai": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "grok": ("https://api.x.ai/v1", "grok-3"),
}


def build_llm(settings: Settings) -> LLMProvider:
    """Return the configured provider.

    ``mock`` is the default and needs no key. ``openai`` and ``grok`` share
    an OpenAI-compatible adapter. ``anthropic`` uses the Messages API.
    """
    provider = settings.llm_provider.strip().lower()
    if provider in {"mock", "offline"}:
        return MockProvider(model=settings.llm_model or "mock-debate-1")
    if provider in {"openai", "gpt"}:
        return _openai_compatible(settings, key="openai", name="openai")
    if provider in {"grok", "xai"}:
        return _openai_compatible(settings, key="grok", name="grok")
    if provider in {"anthropic", "claude"}:
        return AnthropicProvider(
            api_key=settings.llm_api_key,
            model=settings.llm_model or "claude-sonnet-4-5",
            timeout=settings.llm_timeout_seconds,
            base_url=settings.llm_base_url or "https://api.anthropic.com",
        )
    raise ProviderConfigError(
        f"Unknown LLM_PROVIDER '{settings.llm_provider}'. "
        "Use mock, grok, anthropic, or openai."
    )


def _openai_compatible(settings: Settings, *, key: str, name: str) -> OpenAICompatibleProvider:
    default_url, default_model = _OPENAI_DEFAULTS[key]
    return OpenAICompatibleProvider(
        name=name,
        base_url=settings.llm_base_url or default_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model or default_model,
        timeout=settings.llm_timeout_seconds,
    )
