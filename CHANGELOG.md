# Changelog

All notable changes to this add-in. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow
[Semantic Versioning](https://semver.org/).

Changes that come from someone else (a merged pull request, or an issue or report that led to
the change) are credited at the end of their line as `(#N, thanks @handle)`.

## [Unreleased]

## [0.8.3] - unreleased

- **STEP files now include hidden bodies and components.** Fusion leaves them out unless told
  otherwise, so a STEP file could be incomplete. The Fusion archives always had everything.
  Thanks to Woodcat64 for the report.
- **Backups made by older versions:** the panel offers "Redo the STEP files" (also in Tools). Only
  the STEP files are written again, but Fusion opens each design, so you choose when.
- "Redo the STEP files" can be given up on the way: the STEP files you already have are kept.
- **Files Fusion could not download are tried again by themselves**, at the end of the backup and at
  the next Start. When several fail in a row, the panel asks to restart Fusion, which has most
  likely lost its connection to Autodesk.
- **Memory:** the panel asks to restart Fusion when that frees enough memory, instead of blaming the
  other programs.
- A .f3z that Autodesk does not deliver is asked for a second time in another way. If it still does
  not come, the message says how to export it by hand.
- At the end of a backup, failures of earlier backups are counted apart from the new ones.
- Fixed: a few words stayed in English during the inventory, whatever the language.

## [0.8.2] - 2026-12-23

- Fixed on macOS: with many designs, the Catalog cut off the previews and hid the names. Thanks to
  DangerousBroccoli679 for the photo.
- **Slow or stuck?** The Fusion Lifeboat window and the panel now say when the last file was saved,
  and the window how many were saved in the last hour. After 15 minutes without news it names the
  design Fusion is probably stuck on, and what to do. Thanks to charlie-x for the idea.
- **Start backup did nothing** when no project was ticked, without saying so. The first inventory
  now ticks everything, and Start always tells why it has nothing to do. Thanks to Nali01.
- The panel says how many files there are to back up as soon as the inventory is done, and when
  you tick or untick something. It showed the numbers of the previous backup.
- A calmer panel: shorter texts with the rest under "More details", and during a backup only the
  progress is shown. Thanks again to charlie-x.
- macOS: two users made a full backup on their own Mac. Still a beta.

(0.8.1 was a test version, never published.)

## [0.8.0] - 2026-12-22

- **Important fix: designs that use other designs** (linked parts, but also a fixture or a
  machine in Manufacture). Their Fusion archive held only links, and Fusion refused to open it:
  "New design cannot be created from a local file containing external references". They now get
  a real .f3z with everything inside. Thanks to Atran Machining for the report.
- **Existing backups repair themselves:** the archives already written are checked once, and the
  next Start backup writes only the bad ones again. Their STEP, DXF and PDF were fine.
- Every Fusion archive is checked after it is written: Fusion sometimes leaves an almost empty
  file and says it worked. Such a file is now listed as a problem.
- **Important fix: designs with the same name** in the same folder. Fusion lists them in a
  changing order, so a new inventory could swap their folders (Part, Part_2...). Each design now
  keeps its folder for good. Designs that share a name are written again once, to be sure.
- Autodesk packs each .f3z in its cloud: it takes longer, and it sends you an email for each
  (you can ignore it). Fusion Lifeboat saves everything else first, tells you how many emails
  to expect, and asks for the .f3z only when you press Get the .f3z files. This happens
  once: later backups only do it for designs you have edited. Fusion then
  opens its own Job Status window, which you can close. To open a .f3z, use Upload in Fusion's
  Data Panel (see the README).
- The .f3z export uses a command of Fusion that is not documented, learned from Norbert Rovira's
  fusion-local-backup (MIT).
- Fixed on macOS: the L and XL panel sizes gave an error, and the panel could end up above or
  below the screen with no way to grab it. It now stays on the screen; the button in Fusion's
  toolbar brings a lost panel back (issue #2, thanks to charlie-x).
- Fixed: the panel's title and buttons really are always visible, and nothing moves any more
  while a backup works. Only the part below them scrolls (issue #2).
- On macOS, the Fusion Lifeboat window no longer stays above the others unless you tick
  "Always on top" (issue #3, thanks to charlie-x).
- The GitHub account is now Zoltan3D: links and update check follow.

## [0.7.1] - 2026-12-22

- Fixed: on Windows, the Fusion Lifeboat window (Backup and Catalog tabs) stayed in English
  whatever the language chosen. It now follows it in all 7 languages.
- Now translated too: the Recent list, the add-in's own error messages in the list of
  problems, and the tooltip of the button in Fusion. Fusion's own error messages and the log
  file stay in English.
- The Recent list no longer shows the technical memory figures; they are still in the log.

## [0.7.0] - 2026-12-22

- **macOS version, as an untested beta.** It has never run in a real Fusion on a Mac: only its
  window and its memory measurements were checked, on an automated Mac without Fusion. Try it
  on a few designs first and tell us what happens in issue #1. Guide: docs/MACOS.md.
- One zip for both: the same `FusionLifeboat-0.7.0.zip` is for Windows and macOS.
- On a Mac: the same window with the Backup and Catalog tabs, using only what macOS already
  has; Fusion Lifeboat Viewer.command at the root of each backup opens it without Fusion.
- On a Mac: the memory guard uses the figure Activity Monitor shows and macOS' own memory
  pressure; texts speak of the Finder, Force Quit and the startup disk, in all 7 languages.
  Folder icons are for Windows Explorer only.
- The update dialog shows what is new in your language.
- Windows: nothing else changes.

## [0.6.0] - 2026-12-20

First public release of Fusion Lifeboat, a new add-in built from fusion-export 0.1.1.

- In English, French, German, Italian, Spanish, Portuguese (Brazil) and Japanese: the panel,
  its messages and the window follow Fusion's language, or the one chosen in the panel's
  header (also in Settings). READMEs in the same languages.
- Panel in Fusion: target folder, inventory of every hub, project and folder, selection
  with checkboxes, versions to keep (latest, last N, all) globally and per project, formats.
- Backup one file version at a time, designs opened in the background, latest versions
  first; journal with the state of every file version; one folder per design.
- Survives crashes: resume after a restart with a countdown, quarantine after two crashes,
  partial save when Fusion stops on one format; Retry and Skip per file.
- Guards: pauses or asks to restart Fusion when its memory is too high, pauses when a disk
  runs low.
- Fusion Lifeboat window outside Fusion: Backup tab (live progress while Fusion is busy) and
  Catalog tab (grid of previews); a copy in every backup opens without Fusion.
- Design previews (`preview.png`) and folder icons in Windows Explorer.
- Problem reports without names, update check.
- Made by Zoltan3D: links to zoltan3d.fr, Facebook, Ko-fi and PayPal in the panel's footer
  (opened in your browser) and the window; a Sponsor button on GitHub.

The full development history is in CHANGELOG.md.

## Development history before the first release

### Changed (the panel got too long)

- **Tools** section, closed by default: *Repair missing previews* (was "Fetch missing
  previews"), how to browse the backup without Fusion, and *Report a problem*.
- Panel size buttons **S M L XL** in the panel's header (the frame's border is thin to grab);
  the size is remembered.
- The Fusion Lifeboat window has a large resize grip in its bottom-right corner.

### Added (a design hung on its STEP export for good)

- Each format is recorded in the journal as soon as it is written. If Fusion hangs or dies
  while writing one (and you end it in the Task Manager), the formats already written are
  kept, that one is given up for this file, and the backup goes on with the next file after
  restart instead of opening it again. Shown as **partial** in the problems list. A backup
  interrupted under 0.5.0 is recognized from its last `status.json`.
- **Retry** and **Skip** for each file in the problems list; **Undo skip** for skipped
  files. Skipped files are never exported again, also by a new run or *Retry all*.
- The window's Backup tab says, after 10 minutes on one format, that closing Fusion is safe
  and what will happen.

### Added (previews and catalog)

- `preview.png` in each design's folder: the cloud thumbnail (`DataFile.thumbnail`, Fusion of
  November 2025 and later), fetched in the background without waiting, after the design's
  latest version is exported.
- The preview as the folder icon in Windows Explorer (`folder.ico` and `desktop.ini`, hidden;
  a `desktop.ini` not written by Fusion Lifeboat is left alone). Settings for both.
- **Fetch missing previews**: pictures for designs backed up before, four at a time, without
  opening any design or exporting anything again. Stop ends it.
- The monitor window became the **Fusion Lifeboat window** with two tabs: *Backup* (the
  monitor) and *Catalog* (grid of previews, folder tree, search, sort, open folder / `.f3d` /
  STEP). The catalog reads the backup folder itself, so it needs no Fusion and shows designs
  added later. **Catalog** button in the panel.
- A copy of the window in every backup (`.fusion-lifeboat/viewer/`) with
  `Fusion Lifeboat Viewer.cmd` at the root, to browse a backup without Fusion, the add-in or an
  Autodesk account, on any Windows PC.

### Added (phase 1)

- Panel instead of the old dialog: target folder, inventory, selection tree, formats, backup
  controls and live progress.
- Inventory of every hub, project and folder with counts of designs, drawings, other files and
  versions; nothing is opened or downloaded. One cloud folder per step.
- Selection with checkboxes down to folder level; new subfolders of a ticked folder are ticked.
- Version policy: latest only, last N or all versions, globally and per project. Older versions
  go to `<name> - versions/v<N>`.
- Journal (`.fusion-lifeboat/journal.sqlite`) with the state of every file version, committed
  before each document is opened.
- Quarantine: a file version that was being exported when Fusion went down is retried once,
  then quarantined; the backup goes on.
- Backup one file version per step: open, export, close without saving, release memory, pause
  (2 s by default), hand control back to Fusion. Latest versions of every file come first.
- `status.json` after every step (progress, time left, current file, Fusion memory, edition and
  executable, free disk) and `%APPDATA%/FusionLifeboat/current.json` pointing to it.
- Resume after restart: a running backup continues by itself when Fusion starts again.
- Pause after 5 failures in a row (offline or signed out) instead of failing every file.
- A document the user has open is exported but never closed; with unsaved changes it is left
  alone and reported.

### Fixed (first test of 0.4)

- A moved or unplugged backup folder is named in the panel ("Backup folder not found ...
press Choose... and select its new place"); choosing a folder that holds a backup says how
  many versions are already saved and continues from there. The backup was already portable
  (paths in the journal are relative); this makes it obvious.
- Reorganizing no longer marks designs without any sketch as "sketch DXF missing" (they never
  had a sketch folder), so they are not reopened for nothing.
- The "Reorganize backup folder" button was hidden behind the "Paused" banner, and Resume
  would have continued in the old layout. The reorganize banner now comes first, Resume waits
  for it, an automatic resume pauses instead, and versions not exported yet are pointed at
  the new layout during the reorganization.
- Monitor window: rows overlapped and text was cut on a 4K screen at 175 %; the layout is now
  computed from the real text size on screen.
- The add-in version is shown in the panel title and footer and in the monitor window.

### Changed (user feedback)

- **One folder per design and drawing**: `<name>/<name>.f3d`, `<name>.step`, `Sketches/`,
  `Versions/v<N>/<name> v<N>.f3d ...`. The flat layout (everything mixed in the project folder,
  `<name> - Sketches`, `<name> - versions`) was unreadable. Uploaded files stay next to the
  designs. A design named like a cloud subfolder gets `<name> (design)`.
- A one-time "Reorganize backup folder" moved the author's first backup into this layout; the
  button was removed afterwards. If a design's folder has to change later (a new cloud folder
  takes its name), its files are moved by themselves before the next backup, nothing is
  exported again.
- Start, Pause, Resume, Stop and Monitor are in the top bar, always visible, with a small
  progress line; they used to be at the bottom of the panel.

### Added (user feedback)

- "Report a problem...": makes a zip next to the journal (end of the log, status, journal
  summary, versions, settings; never designs, exported files or cloud data) and opens the
  GitHub bug form pre-filled. Nothing is sent by itself. "Hide the names" (on by default)
  replaces hub, project, folder and file names, the target folder and the Windows user name
  by stable codes. New bug form with matching fields.
- The monitor is now a small Windows window (Windows Forms through the built-in PowerShell: no
  .exe, nothing installed, no console): coloured banner, progress bar, current file and timer,
  Fusion CPU and memory, PC memory, disks, recent files, "Always on top". The console version
  stays. The add-in removes the internet mark from its monitor files so Windows does not ask,
  and the start warning explains what the window is.
- The monitor window moved into the add-in (`FusionLifeboat/monitor/`) and is opened by the
  add-in: by itself when a backup starts (setting) and with the button "Open monitor window";
  never twice (it records its process id). It is detached from Fusion so it survives a crash.
- A warning before the backup starts explains that Fusion will look frozen and must not be
  used meanwhile, how Pause/Stop work, the monitor window and what happens after a crash; with
  "Don't show this again" (back on in Settings).

### Fixed (live diagnosis of the first full backup)

- After a Fusion restart the backup no longer starts at once (it froze a Fusion that had barely
  started): the panel opens with a 60 s countdown and "Resume now" / "Don't resume", so no
  user ever has to edit a file to get out. After 2 automatic resumes in a row that finish no
  file, automatic resume stops and waits for the user.
- When the PC's memory is full but Fusion holds less than a quarter of it, the backup pauses
  and names the other programs as the cause, instead of asking for a Fusion restart.
- A corrupt design made Fusion grow by 18 GB each time it was opened, and it was reopened at
  every new start, twice (background, then with a window). Failed files are no longer retried
  by a new run (only by Retry), and no second attempt follows one that grew Fusion by more
  than 4 GB.
- When memory is already short before anything was exported in this Fusion session (Windows
  itself was full), the backup pauses and says to restart Windows, instead of asking for
  Fusion restarts in a loop.

### Added (after the first full backup made the PC unstable)

- Designs are opened in the background (no tab, no 3D display), which should use much less
  memory; a design that fails this way is retried once with a window. Drawings keep a window.
  Setting "Open designs in the background".
- Memory growth of Fusion measured per step (open, archive, STEP, sketch DXF, close) for every
  file, in the log line and summed per run in the panel, to find what makes Fusion grow.
- Memory guard, checked before every file: when Fusion's committed memory passes a limit
  (default 40 % of the PC's RAM, at least 6 GB) or the whole PC passes 85 % of RAM + page
  file, the backup stops between two files and asks to restart Fusion; it continues by
  itself after the restart. "Continue anyway" is possible.
- Disk guard: pause when the backup disk or the Windows disk (page file, Fusion cache) has
  less than 5 GB free.
- status.json: Fusion private memory, PC memory (RAM and commit), free space on the Windows
  disk; shown in the panel and the monitor.

### Added (feedback from the first test)

- `supervisor/Monitor.cmd`: a read-only console window that shows the backup from outside
  Fusion (current file and for how long, Fusion CPU and memory, responding or not, progress),
  because Fusion and its panel freeze while a big design is exported.
- `current.since` in status.json: when the current file started.
- Status banner at the top of the panel: what is happening now, a spinner while working,
  "last sign of life" and running time; a warning when Fusion has not answered for 30 s.
- The result of the last inventory or backup stays shown (and is kept in the journal) instead
  of a bare "idle".
- Inventory totals (projects, folders, designs, drawings, versions) under the tree; live
  folder and file counts during the inventory; counters for saved, to do, failed, quarantine.

### Fixed

- Settings moved from the add-in folder to `%APPDATA%/FusionLifeboat/settings.json` (moved
  automatically): updating by replacing the add-in folder no longer loses them, nor the running
  backup to resume.
- Fusion hardly responded during the inventory: a folder with 499 files was read in one
  step. File details are now read 25 at a time with a 0.25 s pause between steps.
- The panel stayed empty ("This site can't be reached", `file:///C:/%5CUsers...`): Fusion
  now gets a proper `file:///C:/...` URL for `palette.html`.

### Removed

- The old one-loop export dialog, `export-state.json` and `scan-cache.json` (replaced by the
  journal).

### Changed (phase 0)

- Forked from fusion-export 0.1.1 and renamed to Fusion Lifeboat: add-in folder and files
  `FusionLifeboat`, new manifest ID, new command and event IDs (so it can run next to
  fusion-export), metadata folder `.fusion-lifeboat/`, update check against
  `xTremePower/fusion-lifeboat`.
- Added NOTICE.md (origin, modifications, additional GPL terms) and docs/PLAN.md.

## Earlier history (fusion-export by Thomas Kroll)

The entries below are fusion-export's own releases, kept unchanged. "Fusion Export" and
`.fusion-export/` there are the names Fusion Lifeboat replaced.

## [0.1.1] - 2026-12-01

### Fixed

- Designs with external references are saved as `.f3z` instead of `.f3z.f3d`, so they are no
  longer exported again on every run (#33). Nothing to do after updating: the next run exports
  each of these designs once more, which replaces the old `Name.f3z.f3d` with `Name.f3z`.

## [0.1.0] - 2026-11-01

### Added

- Fusion Export button in Utilities > Add-Ins with a dialog for the scope (active document,
  Data Panel folder, project, selected projects, everything), subfolders on or off, content
  profiles (complete backup, archives, STEP, drawing PDF, or custom formats), re-export and
  scan only (#26).
- Exports designs as Fusion archive (`.f3d`, or `.f3z` with external references), STEP and
  sketch DXF, and drawings as PDF and DWG.
- Files uploaded to Fusion (DXF, STEP, images, ...) are downloaded as they are (#18).
- Export tree `<hub>/<project>/<folders>/` with names safe for shells and Windows.
- "Keep cloud folder path" off exports a folder or project straight into the target folder
  (#10).
- `export-state.json`: designs changed in the cloud are exported again, up-to-date ones are
  skipped, newly ticked formats are added.
- `scan-cache.json`: a cancelled export can resume without walking the cloud folders again;
  the question shows the age of the list and that only a fresh scan finds changes (#1).
- Sibling folders, projects or hubs whose names only differ in removed characters or case get
  separate target folders (`Name`, `Name_2`) (#2).
- Update check once a day with Install, Later and Skip this version; downloads are checked
  against the release's `SHA256SUMS` (#9).
- `export-log.txt` with one line per file and run, and `SCAN` lines with the scan time per
  phase (#4).
- State, scan cache and log live in `.fusion-export/` inside the target folder (#5).
