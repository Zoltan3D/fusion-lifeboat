# Fusion Lifeboat

**Reliable bulk backup for Autodesk Fusion.** Export every design you have in the cloud to your
own disk (Fusion archive, STEP, sketch DXF, drawing PDF) and keep a copy that does not depend on
your Autodesk account.

> **Status: pre-alpha (phase 0).** This repository currently holds the code of
> [fusion-export](https://github.com/nofuturekid/fusion-export), renamed and prepared for the
> work described in [docs/PLAN.md](docs/PLAN.md). Do not rely on it for a real backup yet.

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

| Format | What you get |
|---|---|
| Fusion archive | `Name.f3d`, or `Name.f3z` for designs with external references: the full design with timeline, sketches and parameters |
| STEP | `Name.step`: the bodies, for other CAD software |
| Sketch DXF | `Name - Sketches/<sketch>.dxf`: every sketch of every component |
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

The **Fusion Lifeboat** button then sits in **Utilities > Add-Ins**. State, scan cache and log
are written to `.fusion-lifeboat/` inside the target folder.

## Development

The add-in is one Python file for now, `FusionLifeboat/FusionLifeboat.py`. Tests cover the logic
that does not need Fusion, with a stub of the `adsk` modules:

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
