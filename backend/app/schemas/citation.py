"""Citation shape shared by retrieval, the model, and stored turns."""

from pydantic import BaseModel, Field


class Source(BaseModel):
    """A source the opponent may cite.

    Mock sources use a ``mock://`` locator and ``is_mock=True``. Live
    retrieval adapters should set ``is_mock=False`` and a real locator.
    """

    id: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=300)
    publisher: str = Field(min_length=1, max_length=200)
    locator: str = Field(min_length=1, max_length=500)
    snippet: str = Field(min_length=1, max_length=600)
    is_mock: bool = False
