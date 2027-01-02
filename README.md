# Lofi Town for Anki

The official Lofi Town companion add-on keeps the live town beside your
flashcards in a resizable Anki panel. Choose from six scenes for your flashcard background.
On Decks, a calendar shows how often you study and your current streak.

[Download the latest release](https://github.com/lofi-town/lofi-town-anki/releases/latest/download/lofi-town.ankiaddon)
or [view all releases](https://github.com/lofi-town/lofi-town-anki/releases).

<table>
  <tr>
    <td><img src="docs/images/lofi-town-panel.jpeg" alt="The live Lofi Town panel inside Anki" width="320"></td>
    <td><img src="docs/images/settings.png" alt="Six scenes with a flashcard preview and opacity slider" width="640"></td>
  </tr>
  <tr>
    <td align="center">Live town panel</td>
    <td align="center">Optional Anki theme and study controls</td>
  </tr>
</table>

## Requirements

- Anki Desktop 25.09.5 through 26.08.1.
- macOS, Windows, or Linux.
- An internet connection for the Lofi Town panel.

AnkiMobile and AnkiDroid do not load desktop add-ons.
[Download Anki Desktop from the official Anki site](https://apps.ankiweb.net/)
if it is not already installed.

## Install

1. Download
   [`lofi-town.ankiaddon`](https://github.com/lofi-town/lofi-town-anki/releases/latest/download/lofi-town.ankiaddon)
   and its optional
   [SHA-256 checksum](https://github.com/lofi-town/lofi-town-anki/releases/latest/download/lofi-town.ankiaddon.sha256).
2. Open Anki Desktop and choose **Tools > Add-ons**.
3. Choose **Install from file**, then select `lofi-town.ankiaddon`.
4. Restart Anki when installation finishes.
5. Choose **Tools > Lofi Town** to open the panel.

### Verify the download

Each release includes `lofi-town.ankiaddon.sha256`. Download it beside the
add-on and compare the published checksum before installing.

macOS:

```sh
shasum -a 256 lofi-town.ankiaddon
```

Linux:

```sh
sha256sum lofi-town.ankiaddon
```

Windows PowerShell:

```powershell
Get-FileHash .\lofi-town.ankiaddon -Algorithm SHA256
```

## First use

- Choose **Tools > Lofi Town** to show or hide the panel.
- Drag the panel edge to resize it or drag it between the left and right sides.
- Use the title-bar pop-out button to move Lofi Town into its own window or
  dock it back into Anki.
- Choose **Tools > Lofi Town Settings...** to change your card background, turn
  on the bunny companion, or bring back the reviewer strip.
- Google and Discord sign-in open in the system browser and return to Anki.
  Keep Anki running until sign-in finishes.

Panel visibility, size, placement, zoom, settings, and the isolated Lofi Town
browser profile are stored locally by the add-on. If you hide the panel before
quitting Anki, the town waits to load until you open it again.

The embedded Lofi Town service uses its own account, cookie, and service data.
See [PRIVACY.md](PRIVACY.md) and the
[Lofi Town privacy policy](https://www.lofi.town/privacy-policy).

## Change your flashcard background

1. Open **Tools > Lofi Town Settings...**.
2. Under **Flashcard background**, select a scene. The preview uses a sample card.
3. Drag **Opacity** or enter a percentage. Select **Show Answer** to preview the other side.
4. Select **Save** to apply the scene to both sides of your cards.

Town Square starts at 35%. Turn off **Show scene on cards** to hide the
background and keep your settings. Low-resource mode also hides scenes.
All six scenes work offline.

## Update

**From 1.4.0 onward**, choose **Tools > Check for Lofi Town Updates...**.
Choose **Install update**. Anki downloads, verifies and installs the package.
Restart Anki when you finish studying.

GitHub installations also check for updates once a day on Decks. Choose
**Later** to keep studying. Starting in 1.4.1, you can return to
**Tools > Lofi Town Settings...** and choose the available version or
**Check for updates**. Turn off **Check GitHub for updates daily** there
if you prefer to check manually.

**If you have 1.3.1 or earlier**, [download the update](https://github.com/lofi-town/lofi-town-anki/releases/latest/download/lofi-town.ankiaddon).
Open the file with Anki Desktop and restart Anki. If the file does not open,
choose **Tools > Add-ons > Install from file**. Leave the old copy installed so
Anki keeps your settings and local Lofi Town session.

If you installed from AnkiWeb, use **Tools > Add-ons > Check for Updates**.
Keep using the same installation source to avoid duplicate copies.

## Remove

1. In Anki, choose **Tools > Add-ons**.
2. Select **Lofi Town** and choose **Delete**.
3. Restart Anki.

Removing the add-on does not delete or reschedule cards.
Lofi Town account data is managed separately under the
[Lofi Town privacy policy](https://www.lofi.town/privacy-policy).

## Features

- Runs the full Lofi Town app from `https://app.lofi.town` in a resizable panel
  with one-click docked and floating layouts.
- Keeps sign-in, music, game state, and browser storage isolated from normal
  browsing sessions.
- Adds customizable light and dark Anki themes with adjustable color, spacing,
  text size, roundness, motion, and texture.
- Offers Town Square, Fishing Pier, Evernight Peak, The Arctic, Vivid Swamp
  and Volcanic Island without changing card templates.
- Shows daily answer counts by year, month or week. Select a day to see its
  month. Select the date above the calendar to return to today.
- Counts each day with at least one answer toward your streak. Yesterday's
  streak stays active until the end of today. Days change at local midnight.
- Offers a bunny companion with a progress bar for the first 25 answers each day.
- Offers a reviewer strip with card-count goals, quick choices, a countdown
  and a progress bar.
- Keeps timers and custom focus and break lengths available as opt-in controls.
- Adds answer-key hints and quiet reviewer mode.
- Lets users independently hide answers, remaining cards, time, or progress,
  and move the reviewer strip below Anki's answer buttons.
- Shows an in-memory recap after a review session with answers, completed
  targets, and optional focused-time and focus-block facts.
- Reveals the existing Lofi Town panel after a focus block or completed deck.
- Leaves card templates and AnkiHub-owned views unchanged.

![Study calendar and optional bunny on Decks with example activity](docs/images/study-activity.png)

The calendar above uses sample counts. Your calendar starts with your first answer.

## Privacy and safety

The heatmap counts answers on this computer while study activity is enabled.
Each answer counts, including repeats. Earlier reviews and reviews on other
devices are excluded. Daily totals stay in the local Anki profile. The add-on
does not query or change the collection or send study data to Lofi Town or GitHub.

The panel loads the Lofi Town web service. Its network requests and account
data are governed by the [Lofi Town privacy policy](https://www.lofi.town/privacy-policy).
Cookies, local storage, and cache files stay in the add-on's isolated local
browser profile. See [PRIVACY.md](PRIVACY.md) for the complete data boundary.

- Top-level panel navigation is restricted to `https://app.lofi.town`.
- Public HTTPS links open in the system browser.
- Local, credential-bearing, file, and custom-scheme links are rejected.
- OAuth callbacks use a random, single-use local address and expire after five
  minutes.
- Camera, microphone, location, notifications, downloads, screen capture, and
  clipboard access are disabled.
- Authorization codes are never logged or persisted by the add-on.

Report security issues privately according to [SECURITY.md](SECURITY.md).

## Troubleshooting

- **The panel is hidden:** choose **Tools > Lofi Town**.
- **The panel is blank or unavailable:** use the reload button in its title bar,
  then try the external-browser button to confirm `app.lofi.town` is reachable.
- **Browser sign-in does not return to Anki:** keep Anki open, retry once, and
  report the provider, operating system, and Anki version if it still fails.
- **Anki feels slow:** enable **Low-resource mode** in **Lofi Town Settings** and
  disable the paper texture or flashcard background.
- **The add-on stopped working after an Anki update:** confirm the Anki version
  is in the supported range and install the latest Lofi Town release.

For reproducible problems, [open a GitHub issue](https://github.com/lofi-town/lofi-town-anki/issues/new)
with the operating system, Anki version, add-on version, and steps to reproduce.
Do not attach card content, account details, or authorization codes.

The medical-student forum research behind the study features is documented in
[`research/med-student-anki-needs.md`](research/med-student-anki-needs.md).

## Development

Python 3.10 or newer and GNU Make are required.

```sh
make bootstrap
make help
make lint typecheck test check-package
make install-dev
```

`make install-dev` uses the standard Anki add-on directory for the current
operating system. Set `ANKI_ADDONS_DIR` to override it.

To run the Qt construction smoke test, install a supported `aqt[qt]` wheel in
`.venv`, then run `make qt-smoke`.

`make package` creates `dist/lofi-town.ankiaddon`. The archive is reproducible,
has no wrapper directory, excludes caches, and includes only the
`user_files/README.txt` placeholder from persistent storage.

See [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## Release checklist

Before publishing a release:

1. Confirm `http://127.0.0.1:*/**` is in the Supabase authentication redirect
   allowlist.
2. Verify Google and Discord sign-in from a packaged add-on.
3. Verify the live town connection from the packaged add-on.
4. Update `RELEASE_NOTES.md` and the version in `pyproject.toml`.
5. Push a matching tag such as `v1.3.1`.

The tag workflow runs the full checks and publishes `lofi-town.ankiaddon` and
its SHA-256 checksum to GitHub Releases.

## License

The source code is licensed under the [GNU Affero General Public License,
version 3 or later](LICENSE). Copyright 2026 Lofi Town contributors.

The Bricolage Grotesque font remains under the SIL Open Font License. Lofi Town
names, logos, and mascot artwork are not licensed under the AGPL; see
[TRADEMARKS.md](TRADEMARKS.md).
