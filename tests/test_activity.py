from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from addon.activity import PROFILE_KEY, daily_answers, record_answer
from addon.configuration import DEFAULT_CONFIG, normalize_config


def test_days_are_local_to_each_profile_and_survive_a_restart() -> None:
    first: dict[str, Any] = {}
    second: dict[str, Any] = {}
    record_answer(first, date(2026, 12, 31))
    first = json.loads(json.dumps(first))
    record_answer(first, date(2026, 12, 31))
    record_answer(first, date(2027, 1, 1))
    assert daily_answers(first) == {"2026-12-31": 2, "2027-01-01": 1}
    assert daily_answers(second) == {}
    assert second == {}


def test_only_real_dates_and_positive_integer_counts_reach_the_calendar() -> None:
    profile = {
        PROFILE_KEY: {
            "2026-02-29": 23,
            "bad'/>": 10,
            "2024-02-29": 5,
            "2026-05-01": None,
            "2026-05-02": True,
            "2026-05-03": -10,
        }
    }
    record_answer(profile, date(2026, 5, 1))
    assert daily_answers(profile) == {"2024-02-29": 5, "2026-05-01": 1}


def test_new_and_upgraded_defaults_show_activity_and_village_without_strip() -> None:
    data = json.loads((Path("addon") / "config.json").read_text())
    assert data["theme"] == DEFAULT_CONFIG
    for old in (
        None,
        {"config_version": 5, "session_hud": True, "review_backdrop": False},
    ):
        theme = normalize_config(old)
        assert theme["review_backdrop"] and theme["study_activity"]
        assert not theme["session_hud"] and not theme["study_bunny"]
        assert theme["check_updates"]
        assert theme["village_opacity"] == 35
        assert theme["review_scene"] == "town-square"


def test_custom_strip_and_new_opt_outs_survive_migration() -> None:
    old = {"config_version": 5, "session_hud": True, "session_target_answers": 50}
    theme = normalize_config(old)
    assert theme["session_hud"] and theme["session_target_answers"] == 50
    theme.update(
        review_backdrop=False,
        study_activity=False,
        check_updates=False,
        village_opacity=999,
        session_target_answers=0,
    )
    saved = normalize_config(theme)
    assert saved["session_hud"]
    assert not saved["study_activity"] and not saved["review_backdrop"]
    assert not saved["check_updates"]
    assert saved["village_opacity"] == 100
