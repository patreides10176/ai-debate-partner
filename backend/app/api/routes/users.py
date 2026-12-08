"""Local debater identity, profile, and session list."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_debate_service
from app.core.errors import NotFoundError
from app.models import RhetoricalProfile, User
from app.schemas.debate import DebateSummary
from app.schemas.profile import ProfileRead
from app.schemas.user import UserCreate, UserRead
from app.services.debate import DebateService, to_summary
from app.services.profile import empty_profile, to_profile_read

router = APIRouter()


@router.post("", response_model=UserRead, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    user = User(display_name=payload.display_name.strip())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: str, db: Session = Depends(get_db)) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found.")
    return user


@router.get("/{user_id}/profile", response_model=ProfileRead)
def get_profile(user_id: str, db: Session = Depends(get_db)) -> ProfileRead:
    if db.get(User, user_id) is None:
        raise NotFoundError("User not found.")
    profile = db.scalar(select(RhetoricalProfile).where(RhetoricalProfile.user_id == user_id))
    if profile is None:
        return empty_profile(user_id)
    return to_profile_read(profile)


@router.get("/{user_id}/debates", response_model=list[DebateSummary])
def list_debates(
    user_id: str,
    db: Session = Depends(get_db),
    debates: DebateService = Depends(get_debate_service),
) -> list[DebateSummary]:
    return [to_summary(debate) for debate in debates.list_for_user(db, user_id)]
