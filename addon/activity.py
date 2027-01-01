from __future__ import annotations

from datetime import date
from typing import Any

PROFILE_KEY = "lofi_town_daily_answers"


def record_answer(profile: dict[str, Any], day: date) -> None:
    counts = profile.get(PROFILE_KEY)
    if not isinstance(counts, dict):
        counts = profile[PROFILE_KEY] = {}
    key = day.isoformat()
    previous = counts.get(key, 0)
    counts[key] = previous + 1 if _valid_count(previous) else 1


def daily_answers(profile: dict[str, Any]) -> dict[str, int]:
    counts = profile.get(PROFILE_KEY)
    if not isinstance(counts, dict):
        return {}
    result = {}
    for day, count in counts.items():
        if not isinstance(day, str) or not _valid_count(count):
            continue
        try:
            if date.fromisoformat(day).isoformat() == day:
                result[day] = count
        except ValueError:
            continue
    return result


def _valid_count(count: Any) -> bool:
    return type(count) is int and count > 0
