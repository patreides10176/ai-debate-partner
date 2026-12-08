"""Rhetorical profile schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class CountedLabel(BaseModel):
    label: str
    count: int = Field(ge=1)


class ProfileRead(BaseModel):
    user_id: str
    strengths: list[CountedLabel]
    weaknesses: list[CountedLabel]
    recurring_fallacies: list[CountedLabel]
    style_traits: list[CountedLabel]
    session_count: int
    updated_at: datetime | None = None
