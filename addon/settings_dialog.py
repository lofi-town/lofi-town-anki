from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any, cast

from aqt.qt import (
    QAction,
    QButtonGroup,
    QCheckBox,
    QColor,
    QColorDialog,
    QComboBox,
    QDialog,
    QFont,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QIcon,
    QLabel,
    QPixmap,
    QPushButton,
    QScrollArea,
    QSize,
    QSizePolicy,
    QSlider,
    QSpinBox,
    Qt,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .card_preview import CardPreview
from .configuration import (
    DEFAULT_CONFIG,
    PALETTES,
    REVIEW_SCENES,
    normalize_config,
    theme_tokens,
)
from .fonts import load_cozy_font_family
from .mascot import CozyBunnyLabel
from .study_settings import StudyCompanionSettings, StudyCompanionValues
from .updates import VERSION


class ThemeSettingsDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        config: dict[str, Any],
        dark_mode: bool,
        ankihub_installed: bool,
        save: Callable[[dict[str, Any]], None],
        update_action: QAction,
        github_updates: bool,
    ) -> None:
        super().__init__(parent)
        self._saved = normalize_config(config)
        self._draft = deepcopy(self._saved)
        self._dark_mode = dark_mode
        self._save = save
        self._palette_buttons: dict[str, QPushButton] = {}
        self._resources_path = Path(__file__).resolve().parent / "resources"
        self._loading_controls = False
        self.clear_activity = False

        self.setObjectName("lofiTownSettings")
        self.setWindowTitle(f"Lofi Town {VERSION} Settings")
        self.setMinimumSize(820, 610)
        self.resize(900, 650)
        if font_family := load_cozy_font_family():
            self.setFont(QFont(font_family))

        root = QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(18)
        root.addWidget(self._build_preview(), 5)
        root.addWidget(self._build_controls(ankihub_installed), 6)
        self._update_button.setDefaultAction(update_action)
        self._check_updates.setVisible(github_updates)
        self._load_controls(self._draft)
        self._connect_controls()
        self._update_preview()

    def _build_preview(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName("previewPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("PREVIEW", panel)
        title.setObjectName("previewEyebrow")
        self._preview_mascot = CozyBunnyLabel(
            self._resources_path,
            QSize(68, 80),
            panel,
        )
        self._preview_mascot.set_motion(self._draft["motion"])
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(self._preview_mascot)
        layout.addLayout(header)

        scene = QFrame(panel)
        scene.setObjectName("windowScene")
        scene_layout = QVBoxLayout(scene)
        scene_layout.setContentsMargins(18, 16, 18, 18)
        scene_layout.setSpacing(10)

        window_header = QHBoxLayout()
        self._scene_title = QLabel(scene)
        self._scene_title.setObjectName("sceneTitle")
        self._scene_badge = QLabel(scene)
        self._scene_badge.setObjectName("sceneBadge")
        window_header.addWidget(self._scene_title)
        window_header.addStretch(1)
        window_header.addWidget(self._scene_badge)
        scene_layout.addLayout(window_header)
        self._preview_card = CardPreview(scene)
        ink = "#FFFFFF" if self._dark_mode else "#161616"
        self._preview_card.setStyleSheet(
            f"color:{ink}; background:transparent; font-size:16px;"
        )
        scene_layout.addWidget(self._preview_card, 1)
        study = QPushButton("Show Answer", scene)
        study.setObjectName("previewStudy")
        study.setFixedHeight(48)
        study.setCheckable(True)
        study.setAutoDefault(False)
        study.toggled.connect(self._preview_card.show_answer)
        study.toggled.connect(
            lambda shown: study.setText("Show Question" if shown else "Show Answer")
        )
        scene_layout.addWidget(study)

        self._preview_session = QFrame(scene)
        self._preview_session.setObjectName("previewSession")
        self._preview_session.setFixedHeight(48)
        session_layout = QHBoxLayout(self._preview_session)
        session_layout.setContentsMargins(11, 8, 11, 8)
        session_layout.setSpacing(8)
        self._preview_session_brand = QLabel("LOFI.TOWN GOALS", self._preview_session)
        self._preview_session_brand.setObjectName("previewSessionBrand")
        self._preview_session_facts = QLabel(
            "7 answers · 12 due", self._preview_session
        )
        self._preview_session_facts.setObjectName("previewSessionFacts")
        self._preview_session_time = QLabel("25:00 focus", self._preview_session)
        self._preview_session_time.setObjectName("previewSessionTime")
        session_layout.addWidget(self._preview_session_brand)
        session_layout.addWidget(self._preview_session_facts)
        session_layout.addStretch(1)
        session_layout.addWidget(self._preview_session_time)
        scene_layout.addWidget(self._preview_session)
        layout.addWidget(scene, 1)

        self._preview_panel = panel
        return panel

    def _build_controls(self, ankihub_installed: bool) -> QFrame:
        shell = QFrame(self)
        shell.setObjectName("controlsShell")
        shell_layout = QVBoxLayout(shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)

        scroll = QScrollArea(shell)
        scroll.setObjectName("settingsScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget(scroll)
        content.setObjectName("settingsContent")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 22, 24, 16)
        layout.setSpacing(16)

        title = QLabel("Study room", content)
        title.setObjectName("title")
        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch(1)
        self._update_button = QToolButton(content)
        self._update_button.setObjectName("updateButton")
        self._update_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        header.addWidget(self._update_button)
        layout.addLayout(header)
        if ankihub_installed:
            status = QLabel("AnkiHub views are excluded from theming.", content)
            status.setObjectName("compatibilityBadge")
            layout.addWidget(status, 0, Qt.AlignmentFlag.AlignLeft)

        self._enabled = QCheckBox("Study room enabled", content)
        self._enabled.setObjectName("masterToggle")
        layout.addWidget(self._enabled)

        self._add_scene_controls(content, layout)

        layout.addWidget(self._section_label("Accent color", content))
        palette_row = QHBoxLayout()
        palette_row.setSpacing(8)
        self._palette_group = QButtonGroup(self)
        self._palette_group.setExclusive(True)
        for key, palette in PALETTES.items():
            button = QPushButton(palette["label"], content)
            button.setCheckable(True)
            button.setProperty("palette", key)
            button.setAccessibleName(f"{palette['label']} palette")
            self._palette_group.addButton(button)
            self._palette_buttons[key] = button
            palette_row.addWidget(button)
        layout.addLayout(palette_row)

        custom_row = self._setting_row(
            "Custom accent",
            "Overrides the selected accent.",
            content,
        )
        self._custom_accent_enabled = QCheckBox("Custom", custom_row)
        self._accent_button = QPushButton("Choose…", custom_row)
        custom_layout = cast(QHBoxLayout, custom_row.layout())
        custom_layout.addWidget(self._custom_accent_enabled)
        custom_layout.addWidget(self._accent_button)
        layout.addWidget(custom_row)

        layout.addWidget(self._section_label("Decks", content))
        self._activity = QCheckBox("Study heatmap and daily streak", content)
        self._bunny = QCheckBox("Bunny companion on Decks", content)
        layout.addWidget(self._activity)
        activity_note = QLabel(
            "Counts answers on this computer from the day you start. "
            "Earlier reviews and other devices are excluded.",
            content,
        )
        activity_note.setWordWrap(True)
        activity_note.setObjectName("settingDescription")
        layout.addWidget(activity_note)
        layout.addWidget(self._bunny)
        self._clear_activity = QCheckBox(
            "Clear this profile's activity on save", content
        )
        layout.addWidget(self._clear_activity)

        self._study_settings = StudyCompanionSettings(content)
        layout.addWidget(self._study_settings)

        layout.addWidget(self._section_label("Appearance", content))
        self._color_mode = QComboBox(content)
        self._color_mode.addItem("Light", "light")
        self._color_mode.addItem("Follow Anki", "follow_anki")
        self._color_mode.addItem("Dark", "dark")
        layout.addWidget(
            self._row_with_control(
                "Color mode",
                "Light, dark, or match Anki.",
                self._color_mode,
                content,
            )
        )

        self._density = QComboBox(content)
        self._density.addItem("Comfortable", "cozy")
        self._density.addItem("Compact", "compact")
        layout.addWidget(
            self._row_with_control(
                "Deck spacing",
                "Adjust deck row height.",
                self._density,
                content,
            )
        )

        self._motion = QComboBox(content)
        self._motion.addItem("System", "system")
        self._motion.addItem("On", "full")
        self._motion.addItem("Reduced", "reduced")
        layout.addWidget(
            self._row_with_control(
                "Motion",
                "Use system preference or override it.",
                self._motion,
                content,
            )
        )

        self._font_scale = QSlider(Qt.Orientation.Horizontal, content)
        self._font_scale.setRange(90, 120)
        self._font_scale.setSingleStep(5)
        self._font_scale.setTickInterval(5)
        layout.addWidget(
            self._row_with_control(
                "Text size",
                "Does not affect card content.",
                self._font_scale,
                content,
            )
        )

        self._corner_radius = QSlider(Qt.Orientation.Horizontal, content)
        self._corner_radius.setRange(8, 24)
        self._corner_radius.setSingleStep(2)
        layout.addWidget(
            self._row_with_control(
                "Roundness",
                "Adjust panel and control corners.",
                self._corner_radius,
                content,
            )
        )

        layout.addWidget(self._section_label("Details", content))
        self._texture = QCheckBox("Paper texture", content)
        self._native_window = QCheckBox("Theme native window", content)
        self._low_resource = QCheckBox("Low-resource mode", content)
        self._low_resource.setToolTip("Hide card scenes, textures and animations.")
        layout.addWidget(self._texture)
        layout.addWidget(self._native_window)
        layout.addWidget(self._low_resource)
        self._check_updates = QCheckBox("Check GitHub for updates daily", content)
        layout.addWidget(self._check_updates)
        layout.addStretch(1)

        scroll.setWidget(content)
        shell_layout.addWidget(scroll, 1)

        footer = QFrame(shell)
        footer.setObjectName("footer")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(18, 13, 18, 16)
        reset = QPushButton("Defaults", footer)
        reset.setObjectName("resetButton")
        cancel = QPushButton("Cancel", footer)
        cancel.setObjectName("cancelButton")
        self._footer_status = QLabel("No unsaved changes", footer)
        self._footer_status.setObjectName("footerStatus")
        self._save_button = QPushButton("Save", footer)
        self._save_button.setObjectName("saveButton")
        self._save_button.setDefault(True)
        reset.clicked.connect(self._restore_defaults)
        cancel.clicked.connect(self.reject)
        self._save_button.clicked.connect(self._save_and_close)
        footer_layout.addWidget(reset)
        footer_layout.addWidget(self._footer_status)
        footer_layout.addStretch(1)
        footer_layout.addWidget(cancel)
        footer_layout.addWidget(self._save_button)
        shell_layout.addWidget(footer)
        return shell

    def _add_scene_controls(self, content: QWidget, layout: QVBoxLayout) -> None:
        layout.addWidget(self._section_label("Flashcard background", content))
        self._review_backdrop = QCheckBox("Show scene on cards", content)
        layout.addWidget(self._review_backdrop)
        scenes = QGridLayout()
        scenes.setSpacing(8)
        self._scene_group = QButtonGroup(self)
        self._scene_buttons: dict[str, QToolButton] = {}
        for index, (key, name) in enumerate(REVIEW_SCENES.items()):
            button = QToolButton(content)
            button.setObjectName("sceneChoice")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            button.setCheckable(True)
            button.setText(name)
            button.setAccessibleName(f"{name} background")
            image = QPixmap(str(self._resources_path / f"{key}.webp"))
            button.setIcon(QIcon(image.scaledToWidth(192)))
            button.setIconSize(QSize(96, 54))
            self._scene_group.addButton(button)
            self._scene_buttons[key] = button
            scenes.addWidget(button, index // 3, index % 3)
        layout.addLayout(scenes)

        opacity_row = QHBoxLayout()
        opacity_label = QLabel("Opacity", content)
        opacity_label.setObjectName("settingTitle")
        opacity_row.addWidget(opacity_label)
        self._opacity_slider = QSlider(Qt.Orientation.Horizontal, content)
        self._opacity = QSpinBox(content)
        self._opacity.setObjectName("sceneOpacity")
        self._opacity.setSuffix("%")
        for control in (self._opacity_slider, self._opacity):
            control.setRange(0, 100)
            control.setAccessibleName("Background opacity")
            opacity_row.addWidget(control)
        self._opacity_slider.valueChanged.connect(self._opacity.setValue)
        self._opacity.valueChanged.connect(self._opacity_slider.setValue)
        layout.addLayout(opacity_row)

    def _section_label(self, text: str, parent: QWidget) -> QLabel:
        label = QLabel(text.upper(), parent)
        label.setObjectName("sectionLabel")
        return label

    def _setting_row(self, title: str, description: str, parent: QWidget) -> QFrame:
        row = QFrame(parent)
        row.setObjectName("settingRow")
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(12, 12, 12, 12)
        row_layout.setSpacing(12)
        copy = QWidget(row)
        copy.setObjectName("settingCopy")
        copy_layout = QVBoxLayout(copy)
        copy_layout.setContentsMargins(0, 0, 0, 0)
        copy_layout.setSpacing(2)
        title_label = QLabel(title, copy)
        title_label.setObjectName("settingTitle")
        description_label = QLabel(description, copy)
        description_label.setObjectName("settingDescription")
        description_label.setWordWrap(True)
        copy_layout.addWidget(title_label)
        copy_layout.addWidget(description_label)
        row_layout.addWidget(copy, 1)
        return row

    def _row_with_control(
        self,
        title: str,
        description: str,
        control: QWidget,
        parent: QWidget,
    ) -> QFrame:
        row = self._setting_row(title, description, parent)
        control.setMinimumWidth(160)
        row_layout = cast(QHBoxLayout, row.layout())
        row_layout.addWidget(control)
        return row

    def _connect_controls(self) -> None:
        self._enabled.toggled.connect(self._on_control_change)
        for key, button in self._palette_buttons.items():
            button.clicked.connect(
                lambda _checked=False, value=key: self._select_palette(value)
            )
        self._custom_accent_enabled.toggled.connect(self._on_control_change)
        self._accent_button.clicked.connect(self._choose_accent)
        self._study_settings.changed.connect(self._on_control_change)
        self._scene_group.buttonClicked.connect(self._on_scene_change)
        self._opacity.valueChanged.connect(self._on_scene_change)
        for combo in (self._color_mode, self._density, self._motion):
            combo.currentIndexChanged.connect(self._on_control_change)
        for slider in (self._font_scale, self._corner_radius):
            slider.valueChanged.connect(self._on_control_change)
        for checkbox in (
            self._texture,
            self._native_window,
            self._review_backdrop,
            self._activity,
            self._clear_activity,
            self._bunny,
            self._check_updates,
            self._low_resource,
        ):
            checkbox.toggled.connect(self._on_control_change)

    def _load_controls(self, config: dict[str, Any]) -> None:
        self._loading_controls = True
        try:
            self._enabled.setChecked(config["enabled"])
            self._palette_buttons[config["palette"]].setChecked(True)
            self._custom_accent_enabled.setChecked(config["custom_accent_enabled"])
            self._study_settings.load(config)
            self._set_combo(self._color_mode, config["color_mode"])
            self._set_combo(self._density, config["density"])
            self._set_combo(self._motion, config["motion"])
            self._font_scale.setValue(round(config["font_scale"] * 100))
            self._corner_radius.setValue(config["corner_radius"])
            self._texture.setChecked(config["texture"])
            self._native_window.setChecked(config["native_window"])
            self._review_backdrop.setChecked(config["review_backdrop"])
            self._scene_buttons[config["review_scene"]].setChecked(True)
            self._opacity.setValue(config["village_opacity"])
            self._activity.setChecked(config["study_activity"])
            self._clear_activity.setChecked(False)
            self._bunny.setChecked(config["study_bunny"])
            self._check_updates.setChecked(config["check_updates"])
            self._low_resource.setChecked(config["low_resource"])
        finally:
            self._loading_controls = False

    def _set_combo(self, combo: QComboBox, value: Any) -> None:
        index = combo.findData(value)
        combo.setCurrentIndex(max(0, index))

    def _select_palette(self, palette: str) -> None:
        self._draft["palette"] = palette
        self._on_control_change()

    def _choose_accent(self) -> None:
        initial = QColor(self._draft["custom_accent"])
        color = QColorDialog.getColor(initial, self, "Choose an accent color")
        if not color.isValid():
            return
        self._draft["custom_accent"] = color.name().upper()
        self._custom_accent_enabled.setChecked(True)
        self._on_control_change()

    def _on_scene_change(self, *_args: Any) -> None:
        if self._loading_controls:
            return
        self._draft["review_scene"] = next(
            key for key, button in self._scene_buttons.items() if button.isChecked()
        )
        self._draft["village_opacity"] = self._opacity.value()
        self._update_scene()
        self._update_save_button()

    def _on_control_change(self, *_args: Any) -> None:
        if self._loading_controls:
            return
        checked_palette = next(
            (
                key
                for key, button in self._palette_buttons.items()
                if button.isChecked()
            ),
            self._draft["palette"],
        )
        self._draft.update(
            enabled=self._enabled.isChecked(),
            palette=checked_palette,
            color_mode=self._color_mode.currentData(),
            custom_accent_enabled=self._custom_accent_enabled.isChecked(),
            density=self._density.currentData(),
            font_scale=self._font_scale.value() / 100,
            corner_radius=self._corner_radius.value(),
            motion=self._motion.currentData(),
            texture=self._texture.isChecked(),
            native_window=self._native_window.isChecked(),
            review_backdrop=self._review_backdrop.isChecked(),
            study_activity=self._activity.isChecked(),
            study_bunny=self._bunny.isChecked(),
            check_updates=self._check_updates.isChecked(),
            low_resource=self._low_resource.isChecked(),
        )
        self._draft.update(self._study_settings.values().to_config())
        self._draft = normalize_config(self._draft)
        self._update_preview()

    def _restore_defaults(self) -> None:
        self._draft = deepcopy(DEFAULT_CONFIG)
        self._load_controls(self._draft)
        self._update_preview()

    def _save_and_close(self) -> None:
        self._on_control_change()
        self.clear_activity = self._clear_activity.isChecked()
        self._save(self._draft)
        self.accept()

    def _update_preview(self) -> None:
        mode = self._draft["color_mode"]
        if mode == "follow_anki":
            mode = "dark" if self._dark_mode else "light"
        tokens = theme_tokens(self._draft, mode)
        self._preview_mascot.set_motion(self._draft["motion"])
        radius = self._draft["corner_radius"]
        self._accent_button.setStyleSheet(
            f"background:{tokens['accent']}; color:{tokens['accent_text']}; "
            "border:0; "
            "border-radius:10px; padding:7px 10px;"
        )
        for key, button in self._palette_buttons.items():
            accent = PALETTES[key]["accent"]
            selected = key == self._draft["palette"]
            border_width = "3px" if selected else "1px"
            background = tokens["accent_soft"] if selected else tokens["surface"]
            button.setStyleSheet(
                f"QPushButton {{ background:{background}; color:{tokens['text']}; "
                f"border:{border_width} solid {accent}; "
                "border-radius:10px; padding:9px 6px; font-weight:700; }"
            )
        self.setStyleSheet(_dialog_stylesheet(tokens, radius))
        enabled = self._draft["enabled"]
        study = StudyCompanionValues.from_config(self._draft)
        session_enabled = enabled and study.session_hud
        self._preview_panel.setEnabled(enabled)
        self._preview_session.setVisible(session_enabled)
        self._preview_session_brand.setVisible(not study.hud_compact)
        self._preview_session_brand.setText(
            "LOFI.TOWN FOCUS" if study.hud_show_timer else "LOFI.TOWN GOALS"
        )
        facts = []
        if study.hud_show_answers:
            if study.session_target_answers:
                remaining = max(0, study.session_target_answers - 7)
                facts.append(
                    "Goal complete" if not remaining else f"{remaining} to goal"
                )
            else:
                facts.append("7 answers · Set goal")
        if study.hud_show_remaining:
            facts.append("12 due")
        self._preview_session_facts.setText(" · ".join(facts))
        self._preview_session_facts.setVisible(bool(facts))
        self._preview_session_time.setVisible(study.hud_show_timer)
        if study.focus_minutes:
            self._preview_session_time.setText(f"{study.focus_minutes}:00 focus")
        else:
            self._preview_session_time.setText("elapsed time")
        self._study_settings.set_available(enabled)
        self._activity.setEnabled(enabled)
        self._bunny.setEnabled(enabled and self._activity.isChecked())
        self._review_backdrop.setEnabled(enabled and not self._draft["low_resource"])
        self._update_scene()
        self._texture.setEnabled(enabled and not self._draft["low_resource"])
        self._update_save_button()

    def _update_scene(self) -> None:
        active = self._review_backdrop.isEnabled() and self._review_backdrop.isChecked()
        for button in self._scene_buttons.values():
            button.setEnabled(active)
        self._opacity.setEnabled(active)
        self._opacity_slider.setEnabled(active)
        key = self._draft["review_scene"]
        opacity = self._draft["village_opacity"] if active else 0
        self._scene_title.setText(REVIEW_SCENES[key] if active else "Flashcard")
        if self._draft["low_resource"]:
            self._scene_badge.setText("Low-resource mode")
        else:
            self._scene_badge.setText(f"{opacity}%" if active else "Background off")
        self._preview_card.set_scene(
            self._resources_path / f"{key}.webp", opacity, self._dark_mode
        )

    def _update_save_button(self) -> None:
        dirty = self._draft != self._saved or self._clear_activity.isChecked()
        self._footer_status.setText(
            "Unsaved changes" if dirty else "No unsaved changes"
        )
        self._save_button.setEnabled(dirty)


def _dialog_stylesheet(tokens: dict[str, str], radius: int) -> str:
    return f"""
QDialog#lofiTownSettings {{
    background: {tokens["bg"]};
    color: {tokens["text"]};
}}
QFrame#previewPanel, QFrame#controlsShell {{
    background: {tokens["surface"]};
    border: 1px solid {tokens["border"]};
    border-radius: {radius + 7}px;
}}
QFrame#previewPanel {{
    background: {tokens["raised"]};
}}
QLabel#previewEyebrow, QLabel#sectionLabel {{
    color: {tokens["accent_ink"]};
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
}}
QFrame#windowScene {{
    background: {tokens["card"]};
    border: 1px solid {tokens["border"]};
    border-radius: {radius + 5}px;
}}
QLabel#sceneTitle {{
    color: {tokens["text"]};
    font-size: 18px;
    font-weight: 800;
}}
QLabel#sceneBadge {{
    background: {tokens["accent_soft"]};
    color: {tokens["accent_ink"]};
    border-radius: 9px;
    font-size: 11px;
    font-weight: 800;
    padding: 4px 8px;
}}
QToolButton#sceneChoice, QSpinBox#sceneOpacity {{
    background: {tokens["surface"]};
    color: {tokens["text"]};
    border: 1px solid {tokens["border"]};
    border-radius: 10px;
    padding: 6px 4px;
    font-size: 12px;
    font-weight: 700;
}}
QToolButton#sceneChoice:checked {{
    background: {tokens["accent_soft"]};
    border: 3px solid {tokens["accent"]};
    padding: 4px 2px;
}}
QToolButton#sceneChoice:hover, QToolButton#sceneChoice:focus,
QSpinBox#sceneOpacity:focus {{ border-color: {tokens["accent_ink"]}; }}
QToolButton#sceneChoice:disabled, QSpinBox#sceneOpacity:disabled {{
    background: {tokens["secondary"]};
    color: {tokens["text_muted"]};
    border-color: {tokens["border"]};
}}
QPushButton#previewStudy {{
    background: {tokens["accent"]};
    color: {tokens["accent_text"]};
    border: 0;
    border-bottom: 4px solid {tokens["accent_drop"]};
    border-radius: {max(10, radius - 2)}px;
    font-size: 14px;
    font-weight: 800;
    padding: 13px;
}}
QFrame#previewSession {{
    background: {tokens["surface"]};
    border: 1px solid {tokens["border"]};
    border-radius: {max(8, radius - 5)}px;
}}
QLabel#previewSessionBrand {{
    color: {tokens["accent_ink"]};
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.8px;
}}
QLabel#previewSessionFacts {{
    color: {tokens["text_soft"]};
    font-size: 11px;
}}
QLabel#previewSessionTime {{
    color: {tokens["text"]};
    font-size: 11px;
    font-weight: 750;
}}
QLabel#settingDescription {{
    color: {tokens["text_soft"]};
}}
QLabel#title {{
    color: {tokens["text"]};
    font-size: 24px;
    font-weight: 800;
}}
QLabel#compatibilityBadge {{
    background: {tokens["accent_soft"]};
    color: {tokens["accent_ink"]};
    border-radius: 11px;
    font-size: 12px;
    font-weight: 750;
    padding: 7px 10px;
}}
QScrollArea#settingsScroll, QWidget#settingsContent {{
    background: transparent;
    border: 0;
}}
QFrame#settingRow {{
    background: {tokens["card"]};
    border: 1px solid {tokens["border"]};
    border-radius: {max(10, radius - 3)}px;
}}
QWidget#settingCopy {{ background: transparent; }}
QLabel#settingTitle {{ color: {tokens["text"]}; font-weight: 750; }}
QLabel#settingDescription {{ font-size: 11px; }}
QCheckBox {{ color: {tokens["text"]}; font-weight: 650; spacing: 8px; }}
QCheckBox::indicator {{
    background: {tokens["card"]};
    border: 2px solid {tokens["border"]};
    border-radius: 7px;
    height: 20px;
    width: 20px;
}}
QCheckBox::indicator:checked {{
    background: {tokens["accent"]};
    border-color: {tokens["accent"]};
}}
QCheckBox::indicator:hover, QCheckBox::indicator:focus {{
    border-color: {tokens["accent"]};
}}
QCheckBox:disabled, QLabel:disabled {{ color: {tokens["text_muted"]}; }}
QCheckBox#masterToggle {{
    background: {tokens["hover"]};
    border: 1px solid {tokens["border"]};
    border-radius: {max(10, radius - 2)}px;
    color: {tokens["text"]};
    font-size: 14px;
    font-weight: 800;
    padding: 11px;
}}
QComboBox {{
    background: {tokens["surface"]};
    color: {tokens["text"]};
    border: 1px solid {tokens["border"]};
    border-radius: 10px;
    min-height: 30px;
    padding: 2px 9px;
}}
QComboBox QAbstractItemView {{
    background: {tokens["card"]};
    color: {tokens["text"]};
    selection-background-color: {tokens["accent_soft"]};
}}
QComboBox:disabled {{
    background: {tokens["secondary"]};
    color: {tokens["text_muted"]};
}}
QComboBox:hover, QComboBox:focus {{ border-color: {tokens["accent"]}; }}
QSlider::groove:horizontal {{
    background: {tokens["secondary"]};
    border-radius: 3px;
    height: 6px;
}}
QSlider::sub-page:horizontal {{
    background: {tokens["accent"]};
    border-radius: 3px;
}}
QSlider::handle:horizontal:disabled, QSlider::sub-page:horizontal:disabled {{
    background: {tokens["border"]};
}}
QSlider::handle:horizontal {{
    background: {tokens["accent"]};
    border: 3px solid {tokens["card"]};
    border-radius: 10px;
    height: 17px;
    margin: -7px 0;
    width: 17px;
}}
QFrame#footer {{
    background: {tokens["card"]};
    border-top: 1px solid {tokens["border"]};
    border-bottom-left-radius: {radius + 7}px;
    border-bottom-right-radius: {radius + 7}px;
}}
QLabel#footerStatus {{
    color: {tokens["text_muted"]};
    font-size: 11px;
}}
QToolButton#updateButton {{
    border-radius: 10px;
    padding: 8px 12px;
    font-weight: 750;
    color: {tokens["accent_ink"]};
    background: {tokens["accent_soft"]};
}}
QToolButton#updateButton:hover, QToolButton#updateButton:focus {{
    background: {tokens["hover"]};
}}
QToolButton#updateButton:disabled {{
    color: {tokens["text_muted"]};
    background: {tokens["secondary"]};
}}
QPushButton#resetButton, QPushButton#cancelButton, QPushButton#saveButton {{
    border-radius: 999px;
    font-weight: 750;
    padding: 9px 14px;
}}
QPushButton#resetButton, QPushButton#cancelButton {{
    background: {tokens["surface"]};
    color: {tokens["text_soft"]};
    border: 1px solid {tokens["border"]};
}}
QPushButton#saveButton {{
    background: {tokens["accent"]};
    color: {tokens["accent_text"]};
    border: 0;
    border-bottom: 4px solid {tokens["accent_drop"]};
}}
QPushButton#saveButton:disabled {{
    background: {tokens["secondary"]};
    color: {tokens["text_muted"]};
    border: 1px solid {tokens["border"]};
}}
"""
