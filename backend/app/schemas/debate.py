"""Debate session schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.analysis import AnalysisRead
from app.schemas.message import MessageRead


class DebateCreate(BaseModel):
    user_id: str = Field(min_length=1, max_length=36)
    topic: str = Field(min_length=3, max_length=300)
    user_stance: str = Field(min_length=3, max_length=300)


class TurnCreate(BaseModel):
    content: str = Field(min_length=1, max_length=8000)


class DebateModelOutput(BaseModel):
    """JSON the debate model returns. Citations are ids, not free-form URLs."""

    reply: str = Field(min_length=1, max_length=4000)
    cited_source_ids: list[str] = Field(default_factory=list, max_length=6)


class DebateSummary(BaseModel):
    id: str
    user_id: str
    topic: str
    user_stance: str
    opponent_stance: str
    status: str
    summary: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DebateDetail(DebateSummary):
    messages: list[MessageRead]
    analysis: AnalysisRead | None = None


class TurnResult(BaseModel):
    debate: DebateDetail
    user_message: MessageRead
    assistant_message: MessageRead
