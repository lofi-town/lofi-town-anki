from __future__ import annotations

import io
import time
from concurrent.futures import Future
from pathlib import Path

from aqt import mw
from aqt.addons import InstallError
from aqt.qt import QAction, QMessageBox, QTimer
from aqt.utils import openLink, showInfo

from .configuration import normalize_config
from .updates import PACKAGE, RELEASES, VERSION, Release, check_release, download_update


class UpdateChecker:
    def __init__(self, package: str) -> None:
        self.action = QAction("Check for Lofi Town Updates...", mw)
        mw.form.menuTools.addAction(self.action)
        self.managed = (
            package == PACKAGE
            and not Path(mw.addonManager.addonsFolder(package)).is_symlink()
        )
        if not self.managed:
            self.action.triggered.connect(
                lambda: mw.check_for_addon_updates(by_user=True)
            )
            return
        self.action.triggered.connect(lambda: self._check(manual=True))
        self.pending: Release | None = None
        self.retry_after = 0.0
        self.timer = QTimer(mw)
        self.timer.timeout.connect(self._on_decks)
        self.timer.start(60 * 60 * 1000)

    def on_decks(self, _browser: object) -> None:
        if self.managed:
            QTimer.singleShot(0, self._on_decks)

    def _on_decks(self) -> None:
        if mw.state != "deckBrowser" or not self.action.isEnabled():
            return
        config = mw.addonManager.getConfig(__name__) or {}
        if not normalize_config(config.get("theme"))["check_updates"]:
            return
        if self.pending:
            self._offer(self.pending)
            return
        last = config.get("last_update_check", 0)
        now = time.time()
        if isinstance(last, int | float) and 0 <= now - last < 86400:
            return
        if now >= self.retry_after:
            self._check(manual=False)

    def _check(self, *, manual: bool) -> None:
        self.action.setEnabled(False)
        self.retry_after = time.time() + 3600

        def done(future: Future[Release | None]) -> None:
            self.action.setEnabled(True)
            if future.exception():
                if manual:
                    self._fallback("Could not check for updates.")
                return
            config = mw.addonManager.getConfig(__name__) or {}
            config["last_update_check"] = int(time.time())
            mw.addonManager.writeConfig(__name__, config)
            release = future.result()
            self.pending = None
            if not release:
                if manual:
                    showInfo(f"Lofi Town {VERSION} is up to date.", parent=mw)
                return
            if manual or normalize_config(config.get("theme"))["check_updates"]:
                if manual or mw.state == "deckBrowser":
                    self._offer(release)
                else:
                    self.pending = release

        if manual:
            mw.taskman.with_progress(
                check_release,
                done,
                label="Checking for updates...",
                uses_collection=False,
            )
        else:
            mw.taskman.run_in_background(check_release, done, uses_collection=False)

    def _offer(self, release: Release) -> None:
        self.pending = None
        dialog = QMessageBox(mw)
        dialog.setWindowTitle("Lofi Town update")
        dialog.setText(f"Lofi Town {release.version} is available.")
        dialog.setInformativeText(
            f"You have {VERSION}. Install the update from GitHub and restart Anki "
            "when you finish studying. Your settings will stay in place."
        )
        install = dialog.addButton("Install update", QMessageBox.ButtonRole.AcceptRole)
        later = dialog.addButton("Later", QMessageBox.ButtonRole.RejectRole)
        dialog.setDefaultButton(later)
        dialog.exec()
        if dialog.clickedButton() != install:
            return
        self.action.setEnabled(False)

        def done(future: Future[bytes]) -> None:
            self.action.setEnabled(True)
            if future.exception():
                self._fallback("Could not download and verify the update.")
                return
            try:
                result = mw.addonManager.install(io.BytesIO(future.result()))
            except OSError:
                self._fallback("Anki could not replace the add-on files.")
                return
            if isinstance(result, InstallError):
                self._fallback("Anki could not install the update.")
                return
            self.action.setEnabled(False)
            showInfo(
                f"Lofi Town {release.version} is installed. Restart Anki to use it.",
                parent=mw,
            )

        mw.taskman.with_progress(
            lambda: download_update(release),
            done,
            label="Downloading Lofi Town...",
            uses_collection=False,
        )

    @staticmethod
    def _fallback(message: str) -> None:
        answer = QMessageBox.question(
            mw, "Lofi Town", f"{message}\n\nOpen the release page in your browser?"
        )
        if answer == QMessageBox.StandardButton.Yes:
            openLink(f"{RELEASES}/latest")
