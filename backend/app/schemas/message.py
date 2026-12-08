"""Debate turn schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.citation import Source


class MessageRead(BaseModel):
    id: str
    role: str
    content: str
    citations: list[Source] = Field(default_factory=list)
    turn_index: int
    created_at: datetime

    model_config = {"from_attributes": True}
