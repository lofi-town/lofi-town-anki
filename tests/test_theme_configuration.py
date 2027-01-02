from __future__ import annotations

from addon.configuration import (
    DEFAULT_CONFIG,
    PALETTES,
    _contrast_ratio,
    contrast_text,
    is_hex_color,
    mix_colors,
    normalize_config,
    theme_tokens,
)


def test_invalid_values_fall_back_and_numbers_are_bounded() -> None:
    config = normalize_config(
        {
            "enabled": "yes",
            "palette": {},
            "font_scale": 4,
            "corner_radius": -3,
            "custom_accent": "red",
            "focus_minutes": 999,
            "break_minutes": -5,
            "session_target_answers": 9_999,
        }
    )

    assert config["enabled"] == DEFAULT_CONFIG["enabled"]
    assert config["palette"] == DEFAULT_CONFIG["palette"]
    assert config["font_scale"] == 1.2
    assert config["corner_radius"] == 8
    assert config["custom_accent"] == DEFAULT_CONFIG["custom_accent"]
    assert config["focus_minutes"] == 180
    assert config["break_minutes"] == 0
    assert config["session_target_answers"] == 5_000


def test_scene_defaults_migrate_once_and_preserve_other_choices() -> None:
    previous = {"config_version": 6, "village_opacity": 22, "review_backdrop": False}
    saved = normalize_config(previous)
    assert saved["review_scene"] == "town-square"
    assert not saved["review_backdrop"]
    assert saved["village_opacity"] == 35
    assert normalize_config(dict(previous, village_opacity=12))["village_opacity"] == 12
    for value in (0, 1, 22, 35, 63, 100):
        saved.update(village_opacity=value, review_scene="fishing-pier")
        assert normalize_config(saved) == saved
    assert normalize_config({"village_opacity": -1})["village_opacity"] == 0


def test_valid_custom_accent_is_normalized_and_used() -> None:
    config = normalize_config(
        {
            "custom_accent_enabled": True,
            "custom_accent": "#12abef",
        }
    )

    assert config["custom_accent"] == "#12ABEF"
    assert theme_tokens(config, "light")["accent"] == "#12ABEF"


def test_booleans_are_not_treated_as_numbers() -> None:
    config = normalize_config({"font_scale": True, "corner_radius": False})
    assert config["font_scale"] == 1.0
    assert config["corner_radius"] == 14


def test_legacy_default_migrates_to_game_palette_in_light_mode() -> None:
    config = normalize_config(
        {
            "config_version": 1,
            "palette": "sunroom",
            "color_mode": "follow_anki",
            "custom_accent_enabled": False,
            "custom_accent": "#E66B2E",
            "corner_radius": 16,
            "texture": True,
        }
    )

    assert config["config_version"] == 7
    assert config["palette"] == "tangerine"
    assert config["color_mode"] == "light"
    assert config["custom_accent"] == "#F2762E"
    assert config["corner_radius"] == 14
    assert config["texture"] is False


def test_game_accents_share_the_warm_neutral_base() -> None:
    tangerine = theme_tokens({"config_version": 2, "palette": "tangerine"}, "light")
    grape = theme_tokens({"config_version": 2, "palette": "grape"}, "light")

    assert tangerine["bg"] == grape["bg"] == "#F6E6C4"
    assert tangerine["surface"] == grape["surface"] == "#FFF7E6"
    assert tangerine["text"] == grape["text"] == "#4A2E12"
    assert tangerine["accent"] == "#F2762E"
    assert tangerine["accent_drop"] == "#C4551A"


def test_accent_text_meets_normal_text_contrast() -> None:
    for palette in PALETTES:
        for mode in ("light", "dark"):
            tokens = theme_tokens({"palette": palette}, mode)
            assert _contrast_ratio(tokens["accent_ink"], tokens["surface"]) >= 4.5


def test_color_helpers_validate_and_mix() -> None:
    assert is_hex_color("#A1b2C3")
    assert not is_hex_color("#FFF")
    assert not is_hex_color("rgb(1, 2, 3)")
    assert mix_colors("#123456", "#ABCDEF", 0) == "#123456"
    assert mix_colors("#123456", "#ABCDEF", 1) == "#ABCDEF"
    assert contrast_text("#F4B72A") == "#24170D"


def test_study_flow_settings_are_normalized() -> None:
    config = normalize_config(
        {
            "session_hud": False,
            "focus_minutes": 50,
            "break_minutes": 10,
            "session_target_answers": 75,
            "hud_show_answers": False,
            "hud_show_remaining": False,
            "hud_show_timer": False,
            "hud_show_progress": False,
            "hud_compact": True,
            "hud_position": "bottom",
            "review_focus_mode": True,
            "show_rating_shortcuts": False,
            "lofi_town_breaks": False,
            "low_resource": True,
        }
    )

    assert config["session_hud"] is False
    assert config["focus_minutes"] == 50
    assert config["break_minutes"] == 10
    assert config["session_target_answers"] == 75
    assert config["hud_show_answers"] is False
    assert config["hud_show_remaining"] is False
    assert config["hud_show_timer"] is False
    assert config["hud_show_progress"] is False
    assert config["hud_compact"] is True
    assert config["hud_position"] == "bottom"
    assert config["review_focus_mode"] is True
    assert config["show_rating_shortcuts"] is False
    assert config["lofi_town_breaks"] is False
    assert config["low_resource"] is True


def test_v3_config_preserves_existing_focus_choice() -> None:
    config = normalize_config(
        {
            "config_version": 3,
            "focus_minutes": 50,
            "session_hud": True,
        }
    )

    assert config["config_version"] == 7
    assert config["focus_minutes"] == 50
    assert config["break_minutes"] == 0
    assert config["session_target_answers"] == 0
    assert config["hud_show_progress"] is True
    assert config["hud_position"] == "top"


def test_v4_timer_defaults_migrate_to_card_goals() -> None:
    config = normalize_config(
        {
            "config_version": 4,
            "focus_minutes": 25,
            "break_minutes": 5,
            "hud_show_timer": True,
        }
    )

    assert config["config_version"] == 7
    assert config["focus_minutes"] == 0
    assert config["break_minutes"] == 0
    assert config["hud_show_timer"] is False


def test_v4_custom_timer_settings_are_preserved() -> None:
    config = normalize_config(
        {
            "config_version": 4,
            "focus_minutes": 37,
            "break_minutes": 8,
            "hud_show_timer": True,
        }
    )

    assert config["focus_minutes"] == 37
    assert config["break_minutes"] == 8
    assert config["hud_show_timer"] is True
