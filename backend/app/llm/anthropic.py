"""Thin client for the Anthropic Messages API."""

import httpx

from app.core.errors import LLMOutputError, ProviderConfigError
from app.llm.base import LLMMessage, LLMResult

_ANTHROPIC_VERSION = "2023-06-01"


class AnthropicProvider:
    """POST ``/v1/messages``. The system prompt is sent separately, as required."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        timeout: float,
        base_url: str = "https://api.anthropic.com",
    ) -> None:
        if not api_key:
            raise ProviderConfigError(
                "Anthropic is selected but LLM_API_KEY is empty. "
                "Set the key or switch LLM_PROVIDER=mock."
            )
        if not model:
            raise ProviderConfigError("Anthropic is selected but LLM_MODEL is empty.")
        self.name = "anthropic"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")

    def complete(self, messages: list[LLMMessage], *, purpose: str) -> LLMResult:
        system_parts = [message.content for message in messages if message.role == "system"]
        dialogue = [
            {"role": message.role, "content": message.content}
            for message in messages
            if message.role != "system"
        ]
        if not dialogue or dialogue[0]["role"] != "user":
            dialogue.insert(0, {"role": "user", "content": "Begin."})
        payload = {
            "model": self.model,
            "max_tokens": 1400 if purpose == "analysis" else 900,
            "temperature": 0.2 if purpose == "analysis" else 0.7,
            "system": "\n\n".join(system_parts),
            "messages": dialogue,
        }
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": _ANTHROPIC_VERSION,
            "content-type": "application/json",
        }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    f"{self.base_url}/v1/messages",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
        except httpx.HTTPError as exc:
            raise LLMOutputError(f"Anthropic request failed: {exc}") from exc
        try:
            content = body["content"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMOutputError("Anthropic returned an unexpected payload.") from exc
        if not isinstance(content, str) or not content.strip():
            raise LLMOutputError("Anthropic returned an empty completion.")
        return LLMResult(content=content, provider=self.name, model=self.model)
