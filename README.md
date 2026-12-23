# Fusion Lifeboat

**English** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

**Back up every Autodesk Fusion design you own to your own disk, and keep a copy that does
not depend on your Autodesk account.** Fusion archive (`.f3d`), STEP, sketch DXF, drawing
PDF, previews, and a catalog you can browse without Fusion.

Made by **[Zoltan3D](https://zoltan3d.fr)**, free and open source (GPL-3.0).
**Not affiliated with, endorsed by or supported by Autodesk.** Autodesk and Fusion are
trademarks of Autodesk, Inc.

[![Download](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Download&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Support on Ko-fi](https://img.shields.io/badge/Support-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Donate-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="The Fusion Lifeboat panel in Fusion: inventory and selection">
  <img src="docs/images/window-catalog.png" width="470" alt="The catalog: every backed-up design with its preview, browsable without Fusion">
</p>

> ♥ **Fusion Lifeboat is free.** If it saved your work, you can support its development on
> **[Ko-fi](https://ko-fi.com/zoltan3d)** or **[PayPal](https://paypal.me/Zoltan3D)**. Thank you!

> **Status: beta.** Windows, and macOS as an **barely tested beta** (see below). Used for real on an account with more than 1,000
> designs. Read [Before you start](#before-you-start) once: during a backup Fusion looks frozen,
> and that is normal.

> [!CAUTION]
> **📧 Autodesk will send you emails for designs with linked designs. This is normal: not a bug, not spam,
> and it cannot be avoided.**
>
> Simple designs send no email. But for every design that
> **uses other designs** (linked parts, fixture, machine), Autodesk prepares a `.f3z` in its cloud and
> **sends you an email**: about 50 on an account of 1,100 files, possibly hundreds if you work mostly
> with assemblies or keep old versions. Fusion Lifeboat cannot turn these emails off, so it saves
> everything else first, shows you the number, and starts only when you press **Get the .f3z files**.
> The files arrive in your backup by themselves: let the emails come and **delete them all at once at the
> end** (Gmail, for example, groups them into one conversation). Would you rather not see them at all?
> Filter `from:noreply@autodesk.com "is ready to be downloaded"` (Gmail syntax).
>
> **Only the first backup sends many emails.** Later ones send an email only for designs with linked
> designs that you have edited since.
>
> **Fusion also opens its own "Job Status" window** while Autodesk prepares these files. Fusion Lifeboat
> cannot prevent that either. You can close it: the backup continues.

> ⚠️ **macOS: beta, barely tested.** One user has run 0.7.0 in a real Fusion on a Mac: the backup seemed
> to work, and the two display problems reported are fixed in 0.8.0. The author has no Mac, so these fixes
> are not confirmed yet. Try it on a few designs first, and [tell us what happens](https://github.com/Zoltan3D/fusion-lifeboat/issues/1):
> testers wanted! Guide: [docs/MACOS.md](docs/MACOS.md).

## Why another backup add-in?

Other Fusion exporters exist, and Fusion Lifeboat started from one of them
([fusion-export](https://github.com/nofuturekid/fusion-export), credited below). But when it
really mattered, on an account with more than 1,000 designs and 11,000 versions, the ones we
tried did not do the job:

- **Some are abandoned** or no longer updated, and break with current Fusion versions.
- **Others try to export everything in one go**: Fusion opens design after design, its memory
  keeps growing, the PC runs out of memory, and Fusion (sometimes Windows too) freezes or
  crashes. You start again from zero, without knowing what was saved.
- **They don't tell you what is going on**: Fusion freezes while it exports, and you can't tell a
  busy Fusion from a dead one.

Fusion Lifeboat was built for exactly that case: one file at a time, in the background, with a
journal that survives crashes, memory and disk guards, a window that keeps showing the
progress outside Fusion, and a backup you can browse without Fusion or an Autodesk account.

## What it does

Your designs live in Autodesk's cloud. If your subscription ends, your licence changes or your
account is closed, you can lose access to years of work. Fusion can export designs one by one;
Fusion Lifeboat exports **all of them**, in the folder tree you know, and keeps going for hours
without you watching:

- **Inventory first**: every hub, project and folder with its number of designs and versions,
  before anything is exported. Tick what you want; choose per project how many versions to keep.
- **One file at a time**: open in the background, export, close, release memory, next file.
  What is done stays done; running it again only exports what is new.
- **Survives Fusion crashes**: a journal knows the state of every file. After a crash the
  backup resumes by itself; a file that crashes Fusion twice is set aside, and if Fusion hangs
  on one format the others are kept.
- **Watches your PC**: pauses when Fusion uses too much memory or a disk runs low, and tells you
  what to do.
- **Follow it from outside Fusion**: a small window keeps showing the progress while Fusion is
  busy, and its catalog shows your backup as a grid of previews.

## Install

1. Download **`FusionLifeboat-x.y.z.zip`** from the
   [latest release](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) (not the
   green "Code > Download ZIP" button: that one adds an extra folder level).
   **The same zip is for Windows and macOS.**
2. Unzip it. You get a folder named **`FusionLifeboat`**.
3. Move that folder into Fusion's add-in folder. Paste this in the Explorer address bar:
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   On a Mac (barely tested beta): in the Finder, **Go > Go to Folder...**, paste
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins**, tab **Add-Ins**, select
   **FusionLifeboat**, click **Run** (tick *Run on Startup* to have it every time).

The **Fusion Lifeboat** button is then in **Utilities > Add-Ins** and opens the panel.

**Update:** the add-in tells you when a new version is out and can install it itself. By hand:
replace the `FusionLifeboat` folder, then stop and run the add-in again (or restart Fusion).
Your settings and backups are kept.

Requirements: Windows 10 or 11 (or macOS, barely tested beta), a current Fusion (standard or Insider), and enough free disk
space on the backup disk.

**Languages:** English, French, German, Italian, Spanish, Portuguese (Brazil) and Japanese. The panel and the window follow
Fusion's language; the menu at the top of the panel (also in *Settings*) changes it.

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

   <img src="docs/images/panel-selection.png" width="420" alt="Selection tree with versions per project">

4. **What to write**: *Complete backup* (archive, STEP, sketches, drawing PDF, uploaded files)
   or your own choice of formats.
5. **Start backup**. Pause, Resume and Stop stay at the top of the panel. The panel size
   buttons **S M L XL** make it bigger.

When it is done, the **Problems** list shows the files that could not be saved, with **Retry**
and **Skip** for each:

<img src="docs/images/panel-problems.png" width="420" alt="Problems list with Retry and Skip">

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
processor, and the progress. It only reads. See [supervisor/README.md](supervisor/README.md).

<img src="docs/images/window-backup.png" width="620" alt="The Backup tab while Fusion is busy on a big design">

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

<img src="docs/images/window-catalog.png" width="620" alt="The Catalog tab">

A copy of the window is kept in every backup (`.fusion-lifeboat/viewer/`) with
**Fusion Lifeboat Viewer.cmd** at its root: double-click it to browse the backup on any
Windows PC, without Fusion, the add-in or an Autodesk account, also after moving the backup
to another disk. A backup made on a Mac gets **Fusion Lifeboat Viewer.command** instead, for Macs.

## Tools and help

<img src="docs/images/panel-tools-settings.png" width="420" alt="Problems, Tools and Settings in the panel">

### Something went wrong?

**Report a problem...** in the panel makes a small zip in `.fusion-lifeboat/reports/` and
opens the bug form on GitHub with the versions filled in. Nothing is sent by itself: you
describe what happened and drag the zip into the page. It holds the end of the log, the
counters, memory and disk figures, versions and settings, never your designs or exported
files. With **Hide the names** (default) hub, project, folder and file names, the target
folder and your Windows user name are replaced by codes.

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

Screenshots in `docs/images`: `panel-selection.png` and `panel-problems.png` are the real
panel rendered with made-up data (`scripts/screenshots/demo_state.py` runs the engine against a
simulated Fusion account, `scripts/screenshots/shoot.py` renders `palette.html`; needs
Playwright and Chrome; it also writes `panel-backup.png` and `panel-tools.png`). The others are
captures of a real backup with project and file names replaced.

Bugs and ideas: [open an issue](https://github.com/Zoltan3D/fusion-lifeboat/issues) (the
panel's *Tools > Report a problem* fills in the versions for you). See
[CONTRIBUTING.md](CONTRIBUTING.md).

## Support the project

Fusion Lifeboat is developed by **Zoltan3D** ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) and given away for free. If it saved your
designs, a coffee helps keep it maintained:

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (card or PayPal, one-off or monthly)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Reporting bugs, sharing it with other Fusion users and starring the repository help too.

## Credits

Fusion Lifeboat started from [fusion-export](https://github.com/nofuturekid/fusion-export) by
Thomas Kroll (GPL-3.0-or-later). Its full commit history is kept in this repository. See
[NOTICE.md](NOTICE.md) for what was changed.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE), with the additional attribution term in
[NOTICE.md](NOTICE.md).
