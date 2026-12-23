# Fusion Lifeboat: the full guide

**English** · [Français](GUIDE.fr.md) · [Deutsch](GUIDE.de.md) · [Italiano](GUIDE.it.md) · [Español](GUIDE.es.md) · [Português (Brasil)](GUIDE.pt-BR.md) · [日本語](GUIDE.ja.md)

[Back to the main page](../README.md)

The short version is on the [main page](../README.md). Here is everything else.

## Before you start

- **Fusion will look frozen** for seconds or minutes at a time while it opens and exports a big
  design: its window and the panel stop moving, Windows may say "Not responding". It is
  working. The **Fusion Lifeboat window** (outside Fusion) keeps showing what it is doing and
  whether Fusion still uses the processor.
- **Don't work in Fusion during a backup**; your other programs stay usable.
- **Fusion's memory grows** with every design it opens and only a restart gives it back. The
  backup stops between two files and asks you to restart Fusion when it gets too high, then
  continues by itself.
- Your designs in the cloud are **never changed**: every design is closed without saving.

## Use

1. **Target folder**: where the backup goes (a local disk with plenty of space).
2. **Take inventory**: lists every hub, project and folder with its number of designs,
   drawings and versions. Nothing is opened or downloaded.
3. **Tick** what to back up (the first time, everything is ticked). Choose how many versions to keep for all projects (*latest only*,
   *last N*, *all*), and override it per project in the tree.

   <img src="images/panel-selection.png" width="420" alt="Selection tree with versions per project">

4. **What to write**: *Complete backup* (archive, STEP, sketches, drawing PDF, uploaded files)
   or your own choice of formats.
5. **Start backup**. Pause, Resume and Stop stay at the top of the panel. The panel size
   buttons **S M L XL** make it bigger.

When it is done, the **Problems** list shows the files that could not be saved, with **Retry**
and **Skip** for each:

<img src="images/panel-problems.png" width="420" alt="Problems list with Retry and Skip">

- **Failed**: Fusion reported an error (often a damaged design). *Retry* later, or open it in
  Fusion to check it.
- **Quarantined**: Fusion crashed twice while opening it; it was set aside so the backup could
  go on.
- **Partial**: Fusion stopped (or you closed it) while writing one format, for example a STEP
  that never ends. The formats already written are kept.
- **Skip**: never export it again; *Undo skip* brings it back.

### If Fusion crashes or hangs

Restart Fusion: about 20 seconds later the panel opens with a 60 s countdown, then the backup
continues (**Don't resume** cancels it). If one design keeps Fusion busy for very long (the
window says so after 10 minutes) and its memory keeps growing, closing Fusion in the Task
Manager is safe: what is written is kept and the backup goes on with the next file.

## What you get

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

**Opening a `.f3z`:** not with *Open from my computer*. In Fusion's Data Panel, open a project, click
**Upload** and choose the `.f3z`: the design and those it uses appear there. Autodesk packs these
files in its cloud, so they take longer, and it sends you an email for each one (ignore it).

## Outside Fusion: the Fusion Lifeboat window

### Backup tab

While Fusion exports a big design it freezes, panel included. The **Fusion Lifeboat window**
opens next to Fusion when the backup starts (or with **Monitor**): it runs outside Fusion and
its *Backup* tab keeps showing the current file, for how long, whether Fusion still uses the
processor, and the progress. It only reads. See [supervisor/README.md](../supervisor/README.md).

<img src="images/window-backup.png" width="620" alt="The Backup tab while Fusion is busy on a big design">

The bottom-right corner of the window is a large grip: drag it to resize.

### Previews and the Catalog tab (also without Fusion)

Each design's folder gets `preview.png`, the picture Fusion shows in its data panel, and
Windows Explorer shows it as the folder's icon (`folder.ico` + `desktop.ini`, hidden; a
`desktop.ini` you made yourself is never touched). For designs saved before previews existed,
**Tools > Repair missing previews** downloads only the pictures: no design is opened, nothing is
exported again. Needs Fusion of November 2025 or later (`DataFile.thumbnail`).

The *Catalog* tab of the same window (**Catalog** button) shows the backup as a grid of
previews with a folder tree, search, and sort by name or date; double-click opens a design's
folder, right-click opens the `.f3d` (in Fusion if installed) or the STEP file. It reads the
backup folder itself every time, so designs added later or copied in by hand show up too.

<img src="images/window-catalog.png" width="620" alt="The Catalog tab">

A copy of the window is kept in every backup (`.fusion-lifeboat/viewer/`) with
**Fusion Lifeboat Viewer.cmd** at its root: double-click it to browse the backup on any
Windows PC, without Fusion, the add-in or an Autodesk account, also after moving the backup
to another disk. A backup made on a Mac gets **Fusion Lifeboat Viewer.command** instead, for Macs.

## Tools and help

<img src="images/panel-tools-settings.png" width="420" alt="Problems, Tools and Settings in the panel">

### Something went wrong?

**Report a problem...** in the panel makes a small zip in `.fusion-lifeboat/reports/` and
opens the bug form on GitHub with the versions filled in. Nothing is sent by itself: you
describe what happened and drag the zip into the page. It holds the end of the log, the
counters, memory and disk figures, versions and settings, never your designs or exported
files. With **Hide the names** (default) hub, project, folder and file names, the target
folder and your Windows user name are replaced by codes.

## Update by hand

The add-in offers new versions by itself. By hand: replace the `FusionLifeboat` folder, then stop and run the
add-in again (or restart Fusion). Your settings and backups are kept.

Requirements: Windows 10 or 11, or macOS (beta); a current Fusion (standard or Insider); enough free space on
the backup disk. The panel follows Fusion's language; the menu at its top changes it.

## Files it writes

In `.fusion-lifeboat/`, inside the target folder:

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

The pictures in `docs/images` show the real panel and window with made-up data: `scripts/screenshots/`
(`demo_state.py` and `shoot.py` for the panel, `demo_parts.py` and `demo_movie.py` for the animation and the
window).

Bugs and ideas: [open an issue](https://github.com/Zoltan3D/fusion-lifeboat/issues) (the
panel's *Tools > Report a problem* fills in the versions for you). See
[CONTRIBUTING.md](../CONTRIBUTING.md).
