# Fusion Lifeboat

**Reliable bulk backup for Autodesk Fusion.** Export every design you have in the cloud to your
own disk (Fusion archive, STEP, sketch DXF, drawing PDF) and keep a copy that does not depend on
your Autodesk account.

> **Status: pre-alpha (phase 1, untested in Fusion).** The inventory, selection, journal,
> quarantine and resume are written and tested against a simulated Fusion, not yet on a real
> account. See [docs/TESTING.md](docs/TESTING.md) and [docs/PLAN.md](docs/PLAN.md).

> Fusion Lifeboat is an independent project. It is **not affiliated with, endorsed by or
> supported by Autodesk**. Autodesk and Fusion are trademarks of Autodesk, Inc.

## Why another exporter?

Existing bulk exporters run the whole export in one long loop inside Fusion. On large accounts
Fusion slows down, freezes or crashes after a while, and you are left guessing what was saved.
Fusion Lifeboat is built around one goal: **an export that can run for days and always tells you
where it is.**

Planned (see [docs/PLAN.md](docs/PLAN.md)):

- **Inventory first**: every hub, project and folder with its number of designs and versions,
  before anything is exported.
- **Selection**: tick the projects and folders to back up; choose per project whether to export
  the latest version, the last *N* versions or all of them.
- **Your folder tree, kept**: `<hub>/<project>/<folders>/<design>`, exactly as in the Data Panel.
- **One file at a time**: open, export, close, release memory, pause, hand control back to
  Fusion, next file.
- **Crash-proof journal**: every file is *to do*, *in progress*, *done*, *failed* or
  *quarantined*. A file that crashes Fusion twice is set aside and the export goes on.
- **Progress you can read even when Fusion is down**: a `status.json` updated after every file.
- **Supervisor (Windows)**: restarts the right Fusion (standard or Insider) after a crash, a
  freeze or when memory grows too large, and pauses when the disk fills up.
- Later: design history (timeline) as JSON, for rebuilding designs in other CAD software.

## Formats

Every design and drawing gets a folder of its own, in the same tree as the Data Panel:

```
<target>/<hub>/<project>/<folders>/
    Bracket/
        Bracket.f3d             (or Bracket.f3z with external references)
        Bracket.step
        Sketches/               one DXF per sketch
        Versions/v11/           older versions, if you keep them: Bracket v11.f3d, ...
    Assembly drawing/
        Assembly drawing.pdf
    notice.pdf                  uploaded files, as they are
```

| Format | What you get |
|---|---|
| Fusion archive | `Name.f3d`, or `Name.f3z` for designs with external references: the full design with timeline, sketches and parameters |
| STEP | `Name.step`: the bodies, for other CAD software |
| Sketch DXF | `Sketches/<sketch>.dxf`: every sketch of every component |
| Drawing PDF | `Drawing.pdf`: all sheets in one file |
| Drawing DWG | `Drawing.dwg` (uses a preview API of Fusion) |
| Uploaded files | DXF, STEP, images and other files uploaded to Fusion, downloaded as they are |

A `.f3d`/`.f3z` keeps everything but only opens in Fusion (any license, including the free
personal one). A STEP opens everywhere but has no history. Keep both.

## Install (developers, current state)

1. Copy the `FusionLifeboat` folder into Fusion's add-in folder:
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`
2. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins**, tab **Add-Ins**, select
   **FusionLifeboat**, click **Run**.

The **Fusion Lifeboat** button then sits in **Utilities > Add-Ins** and opens the panel.

## Use

1. **Target folder**: where the backup goes (a local disk with plenty of space).
2. **Take inventory**: lists every hub, project and folder with its number of designs,
   drawings and versions. Nothing is opened or downloaded.
3. **Tick** what to back up. Choose how many versions to keep for all projects (latest only,
   last N, all), and override it per project in the tree.
4. **What to write**: a profile (complete backup by default) or your own formats.
5. **Start backup** and follow it in the panel: progress, time left, current file, failures
   and quarantined files. Pause, Resume and Stop at any time.

What is done stays done: running the backup again only exports what is new or missing.

Fusion's memory grows with every design it opens and only a restart gives it back; on the
first full backup it filled a 64 GB PC after about 100 designs. So the backup watches it:
above a limit (default 40 % of the PC's RAM) it stops between two files and asks you to
restart Fusion (File > Exit, then start it), and continues by itself afterwards. It also
pauses when the backup disk or the Windows disk runs low on space.

If Fusion crashes, restart it: about 20 seconds later the panel opens with a 60 s countdown,
then the backup continues (setting *Resume a running backup when Fusion starts again*).
**Don't resume** cancels it from the panel; Fusion stays usable during the countdown. If Fusion
stops twice in a row right after resuming, automatic resume waits for you. A file that crashes Fusion twice is put in
quarantine and the backup goes on. If Fusion hangs while writing one format (a STEP that never
ends) and you close it in the Task Manager, what was already written for that file is kept,
that format is given up and the backup goes on with the next file (*partial*). The problems
list has **Retry** and **Skip** for each file; *Retry all* retries every one except the files
you skipped.
Closing Fusion during a backup also resumes it next time; press **Stop** first if you do not
want that.

### Follow it from outside Fusion

While Fusion exports a big design it freezes, panel included. The **Fusion Lifeboat window**
opens next to Fusion when the backup starts (or with **Monitor**): it runs outside Fusion and
its *Backup* tab keeps showing the current file, for how long, whether Fusion still uses the
processor, and the progress. It only reads. See [supervisor/README.md](supervisor/README.md).

### Previews and catalog (also without Fusion)

Each design's folder gets `preview.png`, the picture Fusion shows in its data panel, and
Windows Explorer shows it as the folder's icon (`folder.ico` + `desktop.ini`, hidden; a
`desktop.ini` you made yourself is never touched). For designs saved before previews existed,
**Tools > Repair missing previews** downloads only the pictures: no design is opened, nothing is
exported again. Needs Fusion of November 2025 or later (`DataFile.thumbnail`).

The *Catalog* tab of the same window (**Catalog** button) shows the backup as a grid of
previews with a folder tree, search, and sort by name or date; double-click opens a design's
folder, right-click opens the `.f3d` (in Fusion if installed) or the STEP file. It reads the
backup folder itself every time, so designs added later or copied in by hand show up too.

A copy of the window is kept in every backup (`.fusion-lifeboat/viewer/`) with
**Fusion Lifeboat Viewer.cmd** at its root: double-click it to browse the backup on any
Windows PC, without Fusion, the add-in or an Autodesk account, also after moving the backup
to another disk.

### Something went wrong?

**Report a problem...** in the panel makes a small zip in `.fusion-lifeboat/reports/` and
opens the bug form on GitHub with the versions filled in. Nothing is sent by itself: you
describe what happened and drag the zip into the page. It holds the end of the log, the
counters, memory and disk figures, versions and settings, never your designs or exported
files. With **Hide the names** (default) hub, project, folder and file names, the target
folder and your Windows user name are replaced by codes.

### Files in `.fusion-lifeboat/` (inside the target folder)

| File | Purpose |
|---|---|
| `journal.sqlite` | inventory, selection, version policies and the state of every file version |
| `status.json` | what the backup is doing now; readable while Fusion is frozen or closed |
| `export-log.txt` | one line per file and event, for people |

Settings (target folder, pause, resume after restart, ...) are kept in
`%APPDATA%\FusionLifeboat\settings.json`, outside the add-in folder, so replacing the add-in
folder to update it keeps them. `%APPDATA%\FusionLifeboat\current.json` points to the current
`status.json`.

## Development

`FusionLifeboat/FusionLifeboat.py` is the Fusion side (engine, panel, exports),
`FusionLifeboat/lifeboat/` the logic that needs no Fusion (journal, version policy, status) and
`FusionLifeboat/palette.html` the panel. Tests run without Fusion: a stub of the `adsk` modules
for the pure logic and a simulated Fusion (hubs, projects, documents, crashes) for the engine:

```sh
python -m pip install ruff==0.17.3 pytest==9.2.0
ruff format --check . && ruff check . && pytest
```

## Credits

Fusion Lifeboat started from [fusion-export](https://github.com/nofuturekid/fusion-export) by
Thomas Kroll (GPL-3.0-or-later). Its full commit history is kept in this repository. See
[NOTICE.md](NOTICE.md) for what was changed.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE), with the additional attribution term in
[NOTICE.md](NOTICE.md).
