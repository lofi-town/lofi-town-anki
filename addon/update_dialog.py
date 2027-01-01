from __future__ import annotations

import io
import time
from concurrent.futures import Future
from pathlib import Path

from aqt import mw
from aqt.addons import InstallError
from aqt.qt import QAction, QApplication, QMessageBox, QTimer
from aqt.utils import openLink, showInfo

from .configuration import normalize_config
from .updates import PACKAGE, RELEASES, VERSION, Release, check_release, download_update

DAY = 24 * 60 * 60


class UpdateChecker:
    def __init__(self, package: str) -> None:
        self.action = QAction(mw)
        self._set_action("Check for Lofi Town Updates...", "Check for updates")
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
        self.action.triggered.connect(self._manual_update)
        self.available: Release | None = None
        self.pending = False
        self.next_check = 0.0
        self.timer = QTimer(mw)
        self.timer.timeout.connect(self._on_decks)
        self.timer.start(60 * 60 * 1000)

    def _set_action(self, menu: str, button: str, *, enabled: bool = True) -> None:
        self.action.setEnabled(enabled)
        self.action.setText(menu)
        self.action.setIconText(button)

    def _manual_update(self) -> None:
        if self.available and time.time() < self.next_check:
            self._offer(self.available)
        else:
            self._check(manual=True)

    def on_decks(self, _browser: object) -> None:
        if self.managed and (self.pending or time.time() >= self.next_check):
            QTimer.singleShot(0, self._on_decks)

    @staticmethod
    def _can_prompt() -> bool:
        return mw.state == "deckBrowser" and QApplication.activeModalWidget() is None

    def _on_decks(self) -> None:
        if not self.action.isEnabled() or not self._can_prompt():
            return
        now = time.time()
        if not self.pending and now < self.next_check:
            return
        config = mw.addonManager.getConfig(__name__) or {}
        if not normalize_config(config.get("theme"))["check_updates"]:
            return
        if self.pending and self.available and now < self.next_check:
            self._offer(self.available)
            return
        last = config.get("last_update_check", 0)
        if isinstance(last, int | float) and 0 <= now - last < DAY:
            self.next_check = last + DAY
            return
        self._check(manual=False)

    def _check(self, *, manual: bool) -> None:
        self._set_action(
            "Checking for Lofi Town Updates...", "Checking...", enabled=False
        )
        self.next_check = time.time() + 3600
        self.pending = False
        self.available = None

        def done(future: Future[Release | None]) -> None:
            self._set_action("Check for Lofi Town Updates...", "Check for updates")
            if future.exception():
                if manual:
                    self._fallback("Could not check for updates.")
                return
            config = mw.addonManager.getConfig(__name__) or {}
            config["last_update_check"] = int(time.time())
            self.next_check = config["last_update_check"] + DAY
            mw.addonManager.writeConfig(__name__, config)
            release = future.result()
            if not release:
                if manual:
                    showInfo(f"Lofi Town {VERSION} is up to date.", parent=mw)
                return
            self.available = release
            self._set_action(
                f"Update Lofi Town to {release.version}...",
                f"Update to {release.version}",
            )
            if manual or normalize_config(config.get("theme"))["check_updates"]:
                if manual or self._can_prompt():
                    self._offer(release)
                else:
                    self.pending = True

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
        self.pending = False
        self.action.setEnabled(False)
        dialog = QMessageBox(QApplication.activeModalWidget() or mw)
        dialog.setWindowTitle("Lofi Town update")
        dialog.setText(f"Update Lofi Town from {VERSION} to {release.version}?")
        dialog.setInformativeText(
            "Anki will download and install the update from GitHub. "
            "Your settings will stay in place. Restart Anki when you finish studying."
        )
        install = dialog.addButton("Install update", QMessageBox.ButtonRole.AcceptRole)
        later = dialog.addButton("Later", QMessageBox.ButtonRole.RejectRole)
        dialog.setDefaultButton(later)
        dialog.exec()
        accepted = dialog.clickedButton() == install
        dialog.deleteLater()
        if not accepted:
            self.action.setEnabled(True)
            return
        self._set_action("Updating Lofi Town...", "Updating...", enabled=False)

        def done(future: Future[bytes]) -> None:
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
            self.timer.stop()
            self.available = None
            self._set_action(
                f"Restart Anki to use Lofi Town {release.version}",
                "Restart Anki to finish",
                enabled=False,
            )
            showInfo(
                f"Lofi Town {release.version} is installed. Restart Anki to use it.",
                parent=mw,
            )

        mw.taskman.with_progress(
            lambda: download_update(release),
            done,
            label="Downloading and verifying Lofi Town...",
            uses_collection=False,
        )

    def _fallback(self, message: str) -> None:
        self.available = None
        self._set_action("Check for Lofi Town Updates...", "Check for updates")
        dialog = QMessageBox(QApplication.activeModalWidget() or mw)
        dialog.setWindowTitle("Lofi Town update")
        dialog.setText(message)
        retry = dialog.addButton("Try again", QMessageBox.ButtonRole.AcceptRole)
        page = dialog.addButton("Release page", QMessageBox.ButtonRole.ActionRole)
        dialog.addButton(QMessageBox.StandardButton.Cancel)
        dialog.setDefaultButton(retry)
        dialog.exec()
        clicked = dialog.clickedButton()
        dialog.deleteLater()
        if clicked == retry:
            self._check(manual=True)
        elif clicked == page:
            openLink(f"{RELEASES}/latest")
