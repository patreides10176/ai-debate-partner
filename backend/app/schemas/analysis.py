"""Analysis schemas, including the JSON contract the model must satisfy."""

from datetime import datetime

from pydantic import BaseModel, Field


class FallacyFinding(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    explanation: str = Field(min_length=1, max_length=500)
    excerpt: str = Field(min_length=1, max_length=300)


class AnalysisPayload(BaseModel):
    """Validated model output for a finished debate."""

    strongest_points: list[str] = Field(min_length=1, max_length=6)
    weakest_points: list[str] = Field(min_length=1, max_length=6)
    fallacies: list[FallacyFinding] = Field(default_factory=list, max_length=6)
    suggested_improvements: list[str] = Field(min_length=1, max_length=6)
    style_observations: list[str] = Field(min_length=1, max_length=6)
    session_summary: str = Field(min_length=1, max_length=800)


class AnalysisRead(BaseModel):
    id: str
    session_id: str
    strongest_points: list[str]
    weakest_points: list[str]
    fallacies: list[FallacyFinding]
    suggested_improvements: list[str]
    style_observations: list[str]
    session_summary: str
    created_at: datetime

    model_config = {"from_attributes": True}
