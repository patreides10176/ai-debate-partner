"""Create debates, exchange turns, and request analysis."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_analysis_service, get_db, get_debate_service
from app.schemas.analysis import AnalysisRead
from app.schemas.debate import DebateCreate, DebateDetail, TurnCreate, TurnResult
from app.schemas.message import MessageRead
from app.services.analysis import AnalysisService, to_analysis_read
from app.services.debate import DebateService, to_detail

router = APIRouter()


@router.post("", response_model=DebateDetail, status_code=201)
def create_debate(
    payload: DebateCreate,
    db: Session = Depends(get_db),
    debates: DebateService = Depends(get_debate_service),
) -> DebateDetail:
    created = debates.create_session(db, payload)
    return to_detail(debates.get_debate(db, created.id))


@router.get("/{debate_id}", response_model=DebateDetail)
def get_debate(
    debate_id: str,
    db: Session = Depends(get_db),
    debates: DebateService = Depends(get_debate_service),
) -> DebateDetail:
    return to_detail(debates.get_debate(db, debate_id))


@router.post("/{debate_id}/turns", response_model=TurnResult)
def post_turn(
    debate_id: str,
    payload: TurnCreate,
    db: Session = Depends(get_db),
    debates: DebateService = Depends(get_debate_service),
) -> TurnResult:
    debate, user_message, assistant_message = debates.take_turn(db, debate_id, payload.content)
    return TurnResult(
        debate=to_detail(debate),
        user_message=MessageRead.model_validate(user_message),
        assistant_message=MessageRead.model_validate(assistant_message),
    )


@router.post("/{debate_id}/analysis", response_model=AnalysisRead, status_code=201)
def post_analysis(
    debate_id: str,
    db: Session = Depends(get_db),
    analysis: AnalysisService = Depends(get_analysis_service),
) -> AnalysisRead:
    return to_analysis_read(analysis.analyze(db, debate_id))
