"""Debate loop: open a session, take a turn, persist both sides."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import DebateClosedError, LLMOutputError, NotFoundError
from app.llm.base import LLMMessage, LLMProvider
from app.llm.parsing import extract_json_object
from app.models import DebateSession, Message, RhetoricalProfile, User
from app.models.types import utcnow
from app.prompts.debate import build_debate_messages
from app.prompts.memory import render_memory_context
from app.schemas.citation import Source
from app.schemas.debate import DebateCreate, DebateDetail, DebateModelOutput, DebateSummary
from app.schemas.message import MessageRead
from app.services.research import ResearchProvider

_MEMORY_LIMIT = 5


def opponent_stance_for(user_stance: str) -> str:
    return f"Against the claim that {user_stance.strip().rstrip('.')}"


class DebateService:
    def __init__(self, llm: LLMProvider, research: ResearchProvider) -> None:
        self.llm = llm
        self.research = research

    def create_session(self, db: Session, payload: DebateCreate) -> DebateSession:
        user = db.get(User, payload.user_id)
        if user is None:
            raise NotFoundError("User not found.")
        debate = DebateSession(
            user_id=user.id,
            topic=payload.topic.strip(),
            user_stance=payload.user_stance.strip(),
            opponent_stance=opponent_stance_for(payload.user_stance),
            status="active",
        )
        db.add(debate)
        db.commit()
        db.refresh(debate)
        return debate

    def get_debate(self, db: Session, debate_id: str) -> DebateSession:
        debate = db.scalar(
            select(DebateSession)
            .where(DebateSession.id == debate_id)
            .options(selectinload(DebateSession.messages), selectinload(DebateSession.analysis))
        )
        if debate is None:
            raise NotFoundError("Debate not found.")
        return debate

    def list_for_user(self, db: Session, user_id: str) -> list[DebateSession]:
        if db.get(User, user_id) is None:
            raise NotFoundError("User not found.")
        return list(
            db.scalars(
                select(DebateSession)
                .where(DebateSession.user_id == user_id)
                .order_by(DebateSession.created_at.desc())
            )
        )

    def compose_turn_messages(self, db: Session, debate: DebateSession, user_turn: str):
        """Build the provider prompt, including memory and retrieved sources."""
        profile = db.scalar(
            select(RhetoricalProfile).where(RhetoricalProfile.user_id == debate.user_id)
        )
        past = list(
            db.scalars(
                select(DebateSession)
                .where(
                    DebateSession.user_id == debate.user_id,
                    DebateSession.id != debate.id,
                    DebateSession.status == "completed",
                )
                .order_by(DebateSession.updated_at.desc())
                .limit(_MEMORY_LIMIT)
            )
        )
        sources = self.research.retrieve(
            topic=debate.topic,
            user_stance=debate.user_stance,
            query=user_turn,
        )
        history = [MessageRead.model_validate(message) for message in debate.messages]
        messages = build_debate_messages(
            topic=debate.topic,
            user_stance=debate.user_stance,
            opponent_stance=debate.opponent_stance,
            memory_block=render_memory_context(profile, past),
            sources=sources,
            history=history,
            user_turn=user_turn,
        )
        return messages, sources

    def take_turn(
        self,
        db: Session,
        debate_id: str,
        content: str,
    ) -> tuple[DebateSession, Message, Message]:
        debate = self.get_debate(db, debate_id)
        if debate.status != "active":
            raise DebateClosedError()
        user_turn = content.strip()
        messages, sources = self.compose_turn_messages(db, debate, user_turn)
        output = self._complete_debate(messages)
        citations = _resolve_citations(output.cited_source_ids, sources)

        start = len(debate.messages)
        user_message = Message(
            session_id=debate.id,
            role="user",
            content=user_turn,
            citations=[],
            turn_index=start,
        )
        assistant_message = Message(
            session_id=debate.id,
            role="assistant",
            content=output.reply.strip(),
            citations=[citation.model_dump() for citation in citations],
            turn_index=start + 1,
        )
        debate.updated_at = utcnow()
        db.add_all([user_message, assistant_message])
        db.commit()
        db.refresh(debate)
        return self.get_debate(db, debate.id), user_message, assistant_message

    def _complete_debate(self, messages) -> DebateModelOutput:
        result = self.llm.complete(messages, purpose="debate")
        try:
            payload = extract_json_object(result.content)
            return DebateModelOutput.model_validate(payload)
        except Exception as first_error:
            repair = list(messages)
            repair.append(LLMMessage(role="assistant", content=result.content))
            repair.append(
                LLMMessage(
                    role="user",
                    content=(
                        "That was not valid JSON for "
                        '{"reply": string, "cited_source_ids": string[]}. '
                        f"Error: {first_error}. Return only the JSON object."
                    ),
                )
            )
            second = self.llm.complete(repair, purpose="debate")
            try:
                payload = extract_json_object(second.content)
                return DebateModelOutput.model_validate(payload)
            except Exception as exc:
                raise LLMOutputError("The opponent reply was not valid JSON.") from exc


def to_summary(debate: DebateSession) -> DebateSummary:
    return DebateSummary.model_validate(debate)


def to_detail(debate: DebateSession) -> DebateDetail:
    return DebateDetail.model_validate(debate)


def _resolve_citations(cited_ids: list[str], sources: list[Source]) -> list[Source]:
    by_id = {source.id: source for source in sources}
    resolved: list[Source] = []
    seen: set[str] = set()
    for source_id in cited_ids:
        source = by_id.get(source_id)
        if source is None or source.id in seen:
            continue
        seen.add(source.id)
        resolved.append(source)
    return resolved
