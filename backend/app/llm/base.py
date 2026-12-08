"""Provider interface. Adapters stay thin and share this contract."""

from typing import Literal, Protocol

from pydantic import BaseModel, Field


class LLMMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class LLMResult(BaseModel):
    content: str
    provider: str
    model: str


class LLMProvider(Protocol):
    """One completion call. ``purpose`` lets adapters tune JSON mode."""

    name: str

    def complete(
        self,
        messages: list[LLMMessage],
        *,
        purpose: Literal["debate", "analysis"],
    ) -> LLMResult: ...


Purpose = Literal["debate", "analysis"]


class ChatRequest(BaseModel):
    """Documented shape of a provider call. Adapters may ignore unused fields."""

    messages: list[LLMMessage]
    purpose: Purpose = "debate"
    temperature: float = Field(default=0.7, ge=0, le=2)
