from __future__ import annotations

from pathlib import Path

from aqt.qt import (
    QColor,
    QLabel,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPixmap,
    QRectF,
    Qt,
    QWidget,
)


class CardPreview(QLabel):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("previewCard")
        self.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.setContentsMargins(12, 28, 12, 12)
        self.setWordWrap(True)
        self.setMinimumHeight(160)
        self._scene: Path | None = None
        self._image = QPixmap()
        self._opacity = 0.0
        self._base = QColor("white")
        self.show_answer(False)

    def show_answer(self, answer: bool) -> None:
        word = "Tokyo" if answer else "[...]"
        self.setText(f"The capital of Japan is <b>{word}</b>.")

    def set_scene(self, path: Path, opacity: int, dark: bool) -> None:
        if opacity and path != self._scene:
            self._scene = path
            self._image = QPixmap(str(path))
        self._opacity = opacity / 100
        self._base = QColor("#2D2D2D" if dark else "#FFFFFF")
        self.update()

    def paintEvent(self, event: QPaintEvent | None) -> None:
        painter = QPainter(self)
        bounds = QRectF(self.rect())
        clip = QPainterPath()
        clip.addRoundedRect(bounds, 12, 12)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipPath(clip)
        painter.fillRect(bounds, self._base)
        if self._opacity and not self._image.isNull():
            # Mirror the reviewer's crop and lighter area behind the question.
            size = self._image.size().scaled(
                self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding
            )
            x = (self.width() - size.width()) // 2
            y = round((self.height() - size.height()) * 0.42)
            painter.setOpacity(self._opacity)
            painter.drawPixmap(x, y, size.width(), size.height(), self._image)
            painter.setOpacity(1)
            fade = QLinearGradient(0, 0, 0, self.height() * 0.7)
            tint = QColor(self._base)
            tint.setAlphaF(0.55)
            fade.setColorAt(0, tint)
            tint.setAlpha(0)
            fade.setColorAt(1, tint)
            painter.fillRect(bounds, fade)
        painter.end()
        super().paintEvent(event)
