"""FastAPI dependencies."""

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.services.analysis import AnalysisService
from app.services.debate import DebateService


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request) -> Generator[Session, None, None]:
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_debate_service(request: Request) -> DebateService:
    return request.app.state.debate_service


def get_analysis_service(request: Request) -> AnalysisService:
    return request.app.state.analysis_service
