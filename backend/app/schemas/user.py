"""User request and response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=120)


class UserRead(BaseModel):
    id: str
    display_name: str
    created_at: datetime

    model_config = {"from_attributes": True}
