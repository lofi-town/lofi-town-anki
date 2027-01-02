# Lofi Town settings

Open **Tools > Lofi Town Settings...** to customize Anki. The add-on also
updates the panel values as you move, resize, show, or hide Lofi Town.

- `visible`: Show the panel when the Anki profile opens.
- `area`: Dock on the `left` or `right` side.
- `width`: Remembered dock width in pixels, from 320 to 1200.
- `floating`: Reopen as a floating panel.
- `geometry`: Saved floating-window geometry.
- `zoom_factor`: Web content scale, from 0.5 to 2.0.

The `theme` section stores the selected Lofi Town accent, color mode, spacing,
text scale, corner radius, motion, texture, and optional flashcard background.
The add-on leaves card templates and AnkiHub views unchanged.

- `review_backdrop` shows the selected scene behind cards. Low-resource mode hides it.
- `review_scene` accepts `town-square` (default), `fishing-pier`, `evernight-peak`,
  `arctic`, `vivid-swamp` or `volcanic-island`.
- `village_opacity` accepts 0 to 100 percent. The default is 35 percent.
- `study_activity` shows a heatmap and streak on Decks. It counts answers
  from this computer by local date in each Anki profile, starting when enabled.
- `study_bunny` adds a bunny and progress toward 25 daily answers on Decks.
- `check_updates` allows daily GitHub release checks for file installations.
  Choose **Check for updates** in Lofi Town Settings to check manually.
  Select **Install update** and restart Anki when you finish studying.
- `session_hud` turns on the optional reviewer strip and session recaps.

The optional reviewer strip shows reviewer answer events and Anki's rendered
New, Learn, and Review counts. It never queries or writes the collection. The
review goal is a local answer-event count, not a claim about unique cards or
mastery. It can be changed from the reviewer without changing the saved default.
Timers, focus blocks, and timed
breaks are optional. They are non-modal and never reveal, answer, or reschedule
cards. Lofi Town break prompts reveal the existing authenticated dock and can be
disabled.

`focus_minutes` accepts values from 0 through 180. Zero shows elapsed time only
when the timer is enabled.
`break_minutes` accepts values from 0 through 60. `session_target_answers`
accepts values from 0 through 5000, with zero meaning that no default goal is
shown. The reviewer also offers quick goals of 25, 50, 100, and 200 answers,
plus a custom value from 1 through 5000.

The reviewer strip can independently show or hide answers, Anki's remaining
count, time, and progress. Time-based actions, progress, and recap facts stay
hidden when the timer is disabled. The strip can use a compact layout and sit
above or below Anki's answer controls. The session recap is kept in memory only
long enough to render the next deck, overview, or completed-deck screen.
