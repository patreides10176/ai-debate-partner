"""Merge one analysis into the user's rhetorical profile."""

from app.models import Analysis, RhetoricalProfile
from app.models.types import utcnow
from app.schemas.profile import CountedLabel, ProfileRead

_MAX_ITEMS = 8
_LABEL_LIMIT = 160


def empty_profile(user_id: str) -> ProfileRead:
    return ProfileRead(
        user_id=user_id,
        strengths=[],
        weaknesses=[],
        recurring_fallacies=[],
        style_traits=[],
        session_count=0,
        updated_at=None,
    )


def to_profile_read(profile: RhetoricalProfile) -> ProfileRead:
    return ProfileRead(
        user_id=profile.user_id,
        strengths=_as_labels(profile.strengths),
        weaknesses=_as_labels(profile.weaknesses),
        recurring_fallacies=_as_labels(profile.recurring_fallacies),
        style_traits=_as_labels(profile.style_traits),
        session_count=profile.session_count,
        updated_at=profile.updated_at,
    )


def apply_analysis(profile: RhetoricalProfile, analysis: Analysis) -> None:
    """Fold this session's findings into running counts."""
    profile.strengths = _merge(profile.strengths, analysis.strongest_points)
    profile.weaknesses = _merge(profile.weaknesses, analysis.weakest_points)
    profile.recurring_fallacies = _merge(
        profile.recurring_fallacies,
        [
            item["name"]
            for item in analysis.fallacies
            if isinstance(item, dict) and item.get("name")
        ],
    )
    profile.style_traits = _merge(profile.style_traits, analysis.style_observations)
    profile.session_count = (profile.session_count or 0) + 1
    profile.updated_at = utcnow()


def _merge(existing: list | None, incoming: list[str]) -> list[dict]:
    counts: dict[str, dict] = {}
    order: list[str] = []
    for item in existing or []:
        if not isinstance(item, dict):
            continue
        label = _clean(str(item.get("label", "")))
        if not label:
            continue
        key = label.casefold()
        if key not in counts:
            order.append(key)
        counts[key] = {"label": label, "count": int(item.get("count", 1))}
    for raw in incoming:
        label = _clean(raw)
        if not label:
            continue
        key = label.casefold()
        if key in counts:
            counts[key]["count"] += 1
        else:
            order.append(key)
            counts[key] = {"label": label, "count": 1}
    ranked = sorted(order, key=lambda key: (-counts[key]["count"], counts[key]["label"].casefold()))
    return [counts[key] for key in ranked[:_MAX_ITEMS]]


def _clean(value: str) -> str:
    compact = " ".join(value.split())
    return compact[:_LABEL_LIMIT].strip()


def _as_labels(items: list | None) -> list[CountedLabel]:
    labels: list[CountedLabel] = []
    for item in items or []:
        if isinstance(item, dict) and item.get("label"):
            labels.append(CountedLabel(label=str(item["label"]), count=int(item.get("count", 1))))
    return labels
