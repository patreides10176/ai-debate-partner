"""Thin client for OpenAI-compatible chat completions (OpenAI and xAI Grok)."""

import httpx

from app.core.errors import LLMOutputError, ProviderConfigError
from app.llm.base import LLMMessage, LLMResult


class OpenAICompatibleProvider:
    """POST ``{base_url}/chat/completions`` with a bearer token."""

    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float,
    ) -> None:
        if not api_key:
            raise ProviderConfigError(
                f"{name} is selected but LLM_API_KEY is empty. "
                "Set the key or switch LLM_PROVIDER=mock."
            )
        if not model:
            raise ProviderConfigError(f"{name} is selected but LLM_MODEL is empty.")
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def complete(self, messages: list[LLMMessage], *, purpose: str) -> LLMResult:
        payload: dict = {
            "model": self.model,
            "messages": [message.model_dump() for message in messages],
            "temperature": 0.2 if purpose == "analysis" else 0.7,
        }
        payload["response_format"] = {"type": "json_object"}
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
        except httpx.HTTPError as exc:
            raise LLMOutputError(f"{self.name} request failed: {exc}") from exc
        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMOutputError(f"{self.name} returned an unexpected payload.") from exc
        if not isinstance(content, str) or not content.strip():
            raise LLMOutputError(f"{self.name} returned an empty completion.")
        return LLMResult(content=content, provider=self.name, model=self.model)
