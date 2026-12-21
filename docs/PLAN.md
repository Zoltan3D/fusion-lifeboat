# Fusion Lifeboat – Project plan

Status: agreed on 2026-12-19. Phase 0 done; phase 1 written and tested against a simulated
Fusion, waiting for the first test on a real account (docs/TESTING.md).

## Goal

Back up every design of a Fusion account to local disk, reliably, even on large accounts
(hundreds of heavy projects), with any Fusion license including the free personal one. The
export may take days; what matters is that it never gets lost, never saturates the PC, and
always shows where it is.

## Decisions

| Topic | Decision |
|---|---|
| Mode | Fusion add-in only. No standalone cloud client, no APS credentials, no paid cloud API. |
| Base code | Fork of nofuturekid/fusion-export (independent project, history kept). |
| License | GPL-3.0-or-later + attribution terms (see NOTICE.md). Free forever. |
| Platform | Windows. macOS since 0.7.0, as an untested beta (docs/MACOS.md). |
| Language | English UI first, translations later. |
| Versions | Global default + per-project override: latest only / last N / all. |
| Version layout | One folder per design: `Design/Design.f3d`, `Design/Sketches/`, `Design/Versions/v11/Design v11.f3d` (layout 2, 2026-12-19; layout 1 was flat). |
| Folder layout | `<target>/<hub>/<project>/<folders>/`, same tree as the Data Panel. |
| Supervisor | PowerShell script first, small .exe with a window for the public release. |
| Branding | Slot for the author's company in README and About dialog, empty until the author decides. |
| Disclaimer | "Not affiliated with Autodesk" everywhere; no Autodesk logo. |

## Architecture

### 1. Add-in (inside Fusion)

- **Inventory**: walks hubs, projects and folders through the Data API without opening any
  document; counts designs, drawings, other files and versions per node; cached.
- **Selection**: tree with checkboxes down to folder level, version policy per project, saved
  between sessions.
- **Event-driven worker**: one file per tick of a custom event instead of one long loop, so
  Fusion stays responsive and the run can be paused.
- **Per-file hygiene**: close the document without saving, drop every Python reference to it,
  `gc.collect()`, `adsk.doEvents()`, configurable pause (default 2 s).
- **Journal (SQLite)**: one row per file version with state `todo`, `in_progress`, `done`,
  `failed`, `quarantined`, attempt count, error, timings. Transactions make it crash-safe.
- **Quarantine**: on start, a row still `in_progress` is the file that brought Fusion down;
  its attempt count goes up, and after 2 attempts it is quarantined and skipped.
- **status.json** (rewritten atomically after each file): current file, counts per state,
  ETA, Fusion process id and executable path, edition (standard/Insider), RAM, free disk,
  heartbeat timestamp.
- **Auto-resume**: runs on startup and resumes an unfinished run.
- **Formats**: f3d/f3z, STEP, sketch DXF, drawing PDF/DWG, uploaded files (already in the base).

### 2. Supervisor (Windows, outside Fusion)

- Reads `status.json`; never touches credentials.
- Restarts **the same Fusion the add-in runs in** (path and edition reported by the add-in),
  so a user with standard and Insider installs gets the right one. If an update moved the
  install folder, looks for the new folder of the same edition. Manual override possible.
- Finding Fusion after an update (seen on a real machine, 2026-12-19): every update installs
  into a new `webdeploy\<stream>\<hash>` folder (`production` = standard,
  `pre-production` = Insider), old folders are never removed (35+ of them), and one version can
  be split over several hash folders of the same date, not all holding `Fusion360.exe`. So:
  1. use the exe path the add-in last wrote to status.json; 2. if it is gone, look in
  `%LOCALAPPDATA%\Autodesk\webdeploy\<same stream>\*\` and
  `%ProgramFiles%\Autodesk\webdeploy\<same stream>\*\` (all-users installs) for folders
  that really contain `Fusion360.exe` and take the newest exe; never switch streams.
- First full backup (2026-12-19): Fusion's committed memory grew to ~50 GB after ~100
  designs, the PC reached 112/113 GB commit and other programs failed. The add-in now stops
  and asks for a restart above a limit; the supervisor will do that restart itself.
- Detects: process gone (crash), heartbeat stale for X minutes (freeze), RAM above a threshold
  or every N files (preventive restart), free disk below a threshold (pause).
- Closes the crash reporter window before restarting.
- Shows progress while Fusion is down.

## Phases

| Phase | Content | Done when |
|---|---|---|
| 0 | Import base code with history and credits, rename, license, NOTICE, README, plan, CI | Repository pushed, tests green |
| 1 | Inventory, selection with version policy, event-driven worker, SQLite journal, quarantine, status.json, progress panel | The author's real account exports unattended except for manual Fusion restarts |
| 2 | Supervisor (PowerShell) | Multi-day export without anyone watching |
| 3 | Older versions layout, final HTML report, optional Fusion cache cleanup (only when nothing is waiting to upload), disk watch | Comfortable for other users |
| 4 | Timeline export as JSON, separate Solidcraft importer | Simple designs rebuild parametrically |
| 5 | Public release, .exe supervisor, author branding | Decided by the author |

## Test plan

1. Small project, all formats.
2. Heavy project with assemblies and external references (f3z).
3. Forced crash (kill Fusion mid-file): resume, quarantine after the second crash.
4. Standard and Insider installed; both open at the same time.
5. Whether standard and Insider share the add-in folder.
6. Free personal license account (10 active documents limit).
7. Full account run.

## Open questions

- Does opening documents read-only for export count against the personal license's
  active-document limit?
- Where does Fusion Insider load add-ins from? (Its install stream is `pre-production`:
  `webdeploy\pre-production\<hash>\Fusion360.exe`, seen on the first real test.)
- Which Fusion cache folders are safe to clear, and how to check that nothing is waiting to
  upload?
