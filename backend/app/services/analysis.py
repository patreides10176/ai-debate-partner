"""Post-debate analysis and profile update."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AnalysisExistsError, DebateEmptyError, LLMOutputError
from app.llm.base import LLMMessage, LLMProvider
from app.llm.parsing import extract_json_object
from app.models import Analysis, RhetoricalProfile
from app.models.types import utcnow
from app.prompts.analysis import build_analysis_messages
from app.schemas.analysis import AnalysisPayload, AnalysisRead
from app.schemas.message import MessageRead
from app.services.debate import DebateService
from app.services.profile import apply_analysis


class AnalysisService:
    def __init__(self, llm: LLMProvider, debates: DebateService) -> None:
        self.llm = llm
        self.debates = debates

    def analyze(self, db: Session, debate_id: str) -> Analysis:
        debate = self.debates.get_debate(db, debate_id)
        if debate.analysis is not None:
            raise AnalysisExistsError()
        user_turns = [message for message in debate.messages if message.role == "user"]
        if not user_turns:
            raise DebateEmptyError()

        transcript = [MessageRead.model_validate(message) for message in debate.messages]
        messages = build_analysis_messages(
            topic=debate.topic,
            user_stance=debate.user_stance,
            messages=transcript,
        )
        payload = self._complete_analysis(messages)
        analysis = Analysis(
            session_id=debate.id,
            strongest_points=payload.strongest_points,
            weakest_points=payload.weakest_points,
            fallacies=[item.model_dump() for item in payload.fallacies],
            suggested_improvements=payload.suggested_improvements,
            style_observations=payload.style_observations,
            session_summary=payload.session_summary,
        )
        debate.summary = payload.session_summary
        debate.status = "completed"
        debate.updated_at = utcnow()

        profile = db.scalar(
            select(RhetoricalProfile).where(RhetoricalProfile.user_id == debate.user_id)
        )
        if profile is None:
            profile = RhetoricalProfile(
                user_id=debate.user_id,
                strengths=[],
                weaknesses=[],
                recurring_fallacies=[],
                style_traits=[],
                session_count=0,
            )
            db.add(profile)
        apply_analysis(profile, analysis)

        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis

    def _complete_analysis(self, messages: list[LLMMessage]) -> AnalysisPayload:
        result = self.llm.complete(messages, purpose="analysis")
        try:
            return AnalysisPayload.model_validate(extract_json_object(result.content))
        except Exception as first_error:
            repair = list(messages)
            repair.append(LLMMessage(role="assistant", content=result.content))
            repair.append(
                LLMMessage(
                    role="user",
                    content=(
                        "That JSON did not match the analysis schema. "
                        f"Error: {first_error}. Return only a corrected JSON object."
                    ),
                )
            )
            second = self.llm.complete(repair, purpose="analysis")
            try:
                return AnalysisPayload.model_validate(extract_json_object(second.content))
            except Exception as exc:
                raise LLMOutputError("The analysis was not valid JSON.") from exc


def to_analysis_read(analysis: Analysis) -> AnalysisRead:
    return AnalysisRead.model_validate(analysis)
