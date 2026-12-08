"""FastAPI application factory."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import sessionmaker
from starlette.exceptions import HTTPException

from app import __version__
from app.api import api_router
from app.core.config import Settings, get_settings
from app.core.errors import (
    AnalysisExistsError,
    AppError,
    DebateClosedError,
    DebateEmptyError,
    LLMOutputError,
    NotFoundError,
    ProviderConfigError,
)
from app.db.base import Base
from app.db.session import make_engine
from app.llm.factory import build_llm
from app.models import Analysis, DebateSession, Message, RhetoricalProfile, User  # noqa: F401
from app.services.analysis import AnalysisService
from app.services.debate import DebateService
from app.services.research import build_research


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine = make_engine(settings.database_url)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    llm = build_llm(settings)
    research = build_research(settings.research_provider)
    debate_service = DebateService(llm=llm, research=research)
    analysis_service = AnalysisService(llm=llm, debates=debate_service)

    app = FastAPI(
        title="AI Debate Partner",
        version=__version__,
        summary=(
            "A personalized opponent that cites sources, remembers weak spots, "
            "and reviews the debate."
        ),
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.debate_service = debate_service
    app.state.analysis_service = analysis_service

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router, prefix="/api")
    _register_errors(app)
    _mount_frontend(app)
    return app


STATIC_DIR = Path(__file__).resolve().parent / "static"


class SPAStaticFiles(StaticFiles):
    """Serve the built UI, and return index.html for client-side routes."""

    async def get_response(self, path: str, scope):
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            if exc.status_code == 404 and not scope["path"].startswith("/api"):
                return await super().get_response("index.html", scope)
            raise


def _mount_frontend(app: FastAPI) -> None:
    index = STATIC_DIR / "index.html"
    if not index.is_file():
        return
    app.mount("/", SPAStaticFiles(directory=STATIC_DIR, html=True), name="frontend")


def _register_errors(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    def not_found(_: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(DebateClosedError)
    def closed(_: Request, exc: DebateClosedError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @app.exception_handler(AnalysisExistsError)
    def exists(_: Request, exc: AnalysisExistsError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": exc.message})

    @app.exception_handler(DebateEmptyError)
    def empty(_: Request, exc: DebateEmptyError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": exc.message})

    @app.exception_handler(ProviderConfigError)
    def provider(_: Request, exc: ProviderConfigError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": exc.message})

    @app.exception_handler(LLMOutputError)
    def llm_output(_: Request, exc: LLMOutputError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": exc.message})

    @app.exception_handler(AppError)
    def app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})


app = create_app()
