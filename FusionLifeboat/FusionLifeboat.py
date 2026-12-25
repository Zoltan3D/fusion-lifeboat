# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
# Based on fusion-export, Copyright (C) 2026 Thomas Kroll.
# Modifications Copyright (C) 2026 xTremePower. See NOTICE.md.
"""Fusion Lifeboat: reliable bulk backup of Fusion designs and drawings.

Adds "Fusion Lifeboat" to Utilities > Add-Ins. The button opens a panel to:

1. choose a target folder,
2. take an inventory of every hub, project and folder (nothing is opened or downloaded),
3. tick what to back up and choose per project how many versions to keep,
4. run the backup one file version at a time, with a pause between files so Fusion and the
   PC can breathe, and follow it live.

Files land in <target>/<hub>/<project>/<folders>/, the same tree as in the Data Panel; older
versions go to "<name> - versions/v<N>". <target>/.fusion-lifeboat/ holds:
  journal.sqlite   inventory, selection, version policies and the state of every file version
  status.json      what the backup is doing right now, readable from outside Fusion
  export-log.txt   one line per file and step, for people

A file version that was being exported when Fusion went down is retried once and then put in
quarantine, so a design that crashes Fusion cannot stop the backup. With "Resume after
restart" on, the backup continues by itself when Fusion starts again.
"""

import gc
import hashlib
import importlib
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
import zipfile

import adsk.core
import adsk.drawing
import adsk.fusion

ADDIN_DIR = os.path.dirname(os.path.abspath(__file__))
if ADDIN_DIR not in sys.path:
    sys.path.insert(0, ADDIN_DIR)

# Stop + Run in Scripts and Add-Ins, or a new version copied while Fusion runs: the modules of
# before are still in memory. Load each one again BEFORE those that use it, or the new journal
# asks the old i18n for a function it does not have, and the add-in does not start.
for _name in ("i18n", "archive", "policy", "layout", "journal", "status", "report", "thumbs"):
    _name = "lifeboat." + _name
    if _name in sys.modules:
        importlib.reload(sys.modules[_name])

import lifeboat.archive  # noqa: E402
import lifeboat.i18n  # noqa: E402
import lifeboat.journal  # noqa: E402
import lifeboat.layout  # noqa: E402
import lifeboat.policy  # noqa: E402
import lifeboat.report  # noqa: E402
import lifeboat.status  # noqa: E402
import lifeboat.thumbs  # noqa: E402
from lifeboat import archive as lbarchive  # noqa: E402
from lifeboat import report as lbreport  # noqa: E402
from lifeboat import status as lbstatus  # noqa: E402
from lifeboat import thumbs as lbthumbs  # noqa: E402
from lifeboat.i18n import join, tr  # noqa: E402
from lifeboat.journal import CLOUD_STEP, JOURNAL_FILE, Journal  # noqa: E402

CMD_ID = "xtremepowerFusionLifeboat"
TICK_EVENT_ID = "xtremepowerFusionLifeboatTick"
RESUME_EVENT_ID = "xtremepowerFusionLifeboatResume"
UPDATE_EVENT_ID = "xtremepowerFusionLifeboatUpdate"
PALETTE_ID = "xtremepowerFusionLifeboatPalette"
PALETTE_HTML = os.path.join(ADDIN_DIR, "palette.html")
# Links the panel may open in the browser (and no other).
LINKS = {
    "kofi": "https://ko-fi.com/zoltan3d",
    "paypal": "https://paypal.me/Zoltan3D",
    "site": "https://zoltan3d.fr",
    "facebook": "https://www.facebook.com/Zoltan3D/",
    "github": "https://github.com/Zoltan3D/fusion-lifeboat",
}
# Panel sizes (S, M, L, XL buttons in its header): the frame's border is thin to grab.
PANEL_SIZES = {"small": (440, 620), "normal": (520, 760), "large": (680, 940), "tall": (760, 0)}
MONITOR_DIR = os.path.join(ADDIN_DIR, "monitor")
INCOMING_DIR = "incoming"  # in <backup>/.fusion-lifeboat/: where Fusion puts the .f3z
CLOUD_PARALLEL = 3  # .f3z asked for at the same time
CLOUD_TIMEOUT = 600  # seconds before a .f3z is given up
STEP_KEYS = {"Fusion archive": "f3d", "STEP": "step", "sketch DXF": "dxf", "PDF": "pdf",
             "DWG": "dwg"}  # fmt: skip  # export step shown -> format key in the journal
VIEWER_NAME = "FusionLifeboat-Viewer.ps1"
MONITOR_SCRIPT = os.path.join(MONITOR_DIR, VIEWER_NAME)  # the window: backup + catalog tabs
VIEWER_DIR = "viewer"  # copy of the viewer in <backup>/.fusion-lifeboat/, usable without Fusion
VIEWER_LAUNCHER = "Fusion Lifeboat Viewer.cmd"  # at the root of the backup
# macOS: the same window as a script for macOS' own osascript (nothing to install) + its page.
MAC_VIEWER_NAME = "FusionLifeboat-Viewer.js"
MAC_VIEWER_PAGE = "FusionLifeboat-Viewer.html"
MAC_VIEWER_LAUNCHER = "Fusion Lifeboat Viewer.command"
REPO = "Zoltan3D/fusion-lifeboat"
CHECK_INTERVAL = 24 * 3600  # seconds between update checks

MAX_NAME = 80  # keep Windows paths below 260 characters
# Settings live outside the add-in folder, so replacing that folder to update the add-in keeps
# them (target folder, running backup to resume, pause, ...).
SETTINGS = os.path.join(os.path.dirname(lbstatus.pointer_path()), "settings.json")
OLD_SETTINGS = os.path.join(ADDIN_DIR, "settings.json")  # where versions up to 0.3 kept them
META_DIR = ".fusion-lifeboat"  # in the target folder: journal, status and log
LOG_FILE = "export-log.txt"

DEFAULTS = {
    "profile": "complete",
    "custom": {},
    "pause": 2.0,  # seconds between two files: Fusion processes its events meanwhile
    "max_crashes": 2,  # a file that brought Fusion down this often is quarantined
    "max_failures_in_a_row": 5,  # then pause: probably offline or signed out
    "auto_resume": True,  # continue a running backup when Fusion starts again
    "open_hidden": True,  # open designs without a window: no tab, no 3D display, less memory
    "max_fusion_gb": 0.0,  # restart Fusion above this much memory; 0 = 40 % of the PC's RAM
    "min_free_gb": 5.0,  # pause when the backup disk or the Windows disk has less free space
    "update_check": True,
    "linked_f3z": False,  # ask Autodesk for the .f3z of linked designs (it emails each one)
    "hide_start_warning": False,  # "Don't show again" on the warning before a backup starts
    "open_monitor": True,  # open the monitor window (outside Fusion) when a backup starts
    "panel_size": "normal",
    "previews": True,
    "folder_icons": True,
    "language": "auto",  # "auto" = Fusion's language, or a code of lifeboat.i18n.LANGUAGES
}
SCAN_CHUNK = 25  # file details read per inventory step; each read can be a cloud call
SCAN_PAUSE = 0.25  # seconds between inventory steps, for Fusion's own events (window, mouse)
RETRY_MAX_GROWTH_MB = 4096  # no second attempt with a window after a first one this heavy
MAX_AUTO_RESUMES = 2  # automatic resumes in a row that finish no file before stopping
RESUME_COUNTDOWN = 60  # seconds the panel shows "resumes in ..." with Resume now / Don't
RESUME_DELAY = 20  # seconds after add-in start before resuming, so Fusion can finish loading
PREVIEW_TIMEOUT = 60  # seconds to wait for one thumbnail from the cloud
PREVIEW_PARALLEL = 4  # thumbnails asked for at once when fetching the missing ones

DESIGN_EXTENSIONS = ("f3d", "f3z")
DRAWING_EXTENSIONS = ("f2d",)
# Native Fusion files other than designs and drawings (electronics, ...): DataFile.download
# refuses them and there is no export for them yet.
NATIVE_EXTENSIONS = ("flbr", "fsch", "fbrd", "f3dt")
FORMATS = [  # (key, label, default, file kind it applies to)
    ("f3d", "Fusion archive (f3d/f3z)", True, "design"),
    ("step", "STEP", True, "design"),
    ("dxf", "Sketches as DXF", False, "design"),
    ("pdf", "Drawings as PDF", False, "drawing"),
    ("dwg", "Drawings as DWG (preview API)", False, "drawing"),
    ("orig", "Other files as uploaded (DXF, STEP, images, ...)", True, "upload"),
]
PROFILES = [  # (key, label, formats); None = the checkboxes ("Custom")
    (
        "complete",
        "Complete backup (archive, STEP, sketches, drawing PDF, uploads)",
        {"f3d", "step", "dxf", "pdf", "orig"},
    ),
    ("archive", "Fusion archives and uploaded files", {"f3d", "orig"}),
    ("step", "STEP only (for other CAD software)", {"step"}),
    ("drawings", "Drawings as PDF only", {"pdf"}),
    ("custom", "Custom ...", None),
]


def profile_formats(profile, custom):
    """Format switches for a profile key; custom holds the checkbox values for "Custom"."""
    chosen = next((fmts for key, _, fmts in PROFILES if key == profile), None)
    if chosen is None:
        return {key: bool(custom.get(key)) for key, _, _, _ in FORMATS}
    return {key: key in chosen for key, _, _, _ in FORMATS}


handlers = []


# --- names and files (tested in tests/) -------------------------------------------


def safe(name):
    """File or folder name for the export tree: no quotes (they break shell use), nothing
    Windows forbids, at most MAX_NAME characters."""
    name = re.sub(r"['`‘’]", "", name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    return (name or "_")[:MAX_NAME]


def unique_names(names):
    """Export names for the files of one cloud folder, in order. Fusion allows the same name
    twice in a folder; later ones get _2, _3. Rescans must give the same result, or the
    export state would point at the wrong files."""
    used = set()
    result = []
    for raw in names:
        base = safe(raw)
        name, n = base, 2
        while name.lower() in used:
            name = f"{base}_{n}"
            n += 1
        used.add(name.lower())
        result.append(name)
    return result


def kind(ext):
    if ext in DESIGN_EXTENSIONS:
        return "design"
    if ext in DRAWING_EXTENSIONS:
        return "drawing"
    if ext in NATIVE_EXTENSIONS:
        return None
    return "upload"  # a file someone uploaded: downloadable as it is


def stable_names(items, previous, reserved=()):
    """Export names for one cloud folder: [(id, name)] -> [export name]. The cloud lists files
    in a changing order, so a file keeps the name it had (previous: {id: name}) as long as it
    still fits; only new ones get the next free _2, _3. reserved: names on disk that belong to
    files no longer in the cloud, whose backup must not be overwritten."""
    result, used = {}, set()
    for fid, raw in items:
        base, name = safe(raw).lower(), previous.get(fid)
        rest = (name or "").lower().removeprefix(base)
        fits = name and name.lower().startswith(base) and re.fullmatch(r"(_\d+)?", rest)
        if fits and name.lower() not in used:
            result[fid] = name
            used.add(name.lower())
    used |= {r.lower() for r in reserved}
    for fid, raw in items:
        if fid not in result:
            base = safe(raw)
            name, n = base, 2
            while name.lower() in used:
                name, n = f"{base}_{n}", n + 1
            result[fid] = name
            used.add(name.lower())
    return [result[fid] for fid, _ in items]


def output_exists(folder, name, fmt_key):
    base = os.path.join(folder, name)
    if fmt_key == "f3d":
        return os.path.exists(base + ".f3d") or os.path.exists(base + ".f3z")
    if fmt_key in ("dxf", "orig"):
        return True  # no fixed file name (sketch folder, uploaded name); trust the state
    return os.path.exists(f"{base}.{fmt_key}")


def task_key(task):
    return (task["file_id"], task["version"])


def arrived_f3z(folder, design_name=""):
    """The finished .f3z in a request's folder, or None while it is on its way."""
    try:
        names = [n for n in os.listdir(folder) if n.lower().endswith(".f3z")]
    except OSError:
        return None
    for name in names:
        path = os.path.join(folder, name)
        if lbarchive.check(path) == lbarchive.OK:
            return path
    if os.name == "nt" and ":" in design_name and not names:
        # Fusion names the file after the design; on Windows "gear 1:6" becomes an empty
        # "gear 1" with the archive in its hidden stream "6.f3z".
        stream, copy = os.path.join(folder, design_name + ".f3z"), os.path.join(folder, "copy.tmp")
        try:
            shutil.copyfile(stream, copy)
            if lbarchive.check(copy) == lbarchive.OK:
                return copy
        except OSError:
            return None
    return None


def upload_path(item):
    """Target file of an uploaded file: its export name, plus its extension if the name lacks
    it. Both are cleaned like every other name, so the file stays inside its folder."""
    folder, name, _, ext, _ = item
    ext = safe(ext)
    if not name.lower().endswith("." + ext.lower()):
        name = f"{name}.{ext}"
    return os.path.join(folder, name)


def applicable(ext, fmt):
    """Ticked formats that apply to a file of this extension."""
    k = kind(ext)
    return [key for key, _, _, applies in FORMATS if applies == k and fmt.get(key)]


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, type(default)) else default
    except (OSError, ValueError):
        return default


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def meta_path(root, name):
    """Path of a metadata file in <root>/.fusion-lifeboat/. Files from versions that kept them
    in <root> itself are moved there."""
    folder = os.path.join(root, META_DIR)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    old = os.path.join(root, name)
    if os.path.exists(old) and not os.path.exists(path):
        os.replace(old, path)
    return path


def meta_path_only(root, name):
    """Where a metadata file would be, without creating anything."""
    return os.path.join(root, META_DIR, name)


def append_log(root, line):
    with open(meta_path(root, LOG_FILE), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_settings():
    if not os.path.exists(SETTINGS) and os.path.exists(OLD_SETTINGS):
        save_settings(load_json(OLD_SETTINGS, {}))  # move them once, keep the old file
    return load_json(SETTINGS, {})


def save_settings(settings):
    os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
    save_json(SETTINGS, settings)


# --- cloud: where things are and where they go ---------------------------------


def items_of(collection):
    """All items of a Fusion collection. asArray() fetches them in one call where the
    collection has it, item(i) one by one otherwise."""
    if hasattr(collection, "asArray"):
        return list(collection.asArray())
    return [collection.item(i) for i in range(collection.count)]


def name_among(siblings, target):
    """Export name of target among its siblings (cloud objects with .id and .name), so two
    siblings whose names only differ in removed characters or case get separate folders."""
    for sibling, name in zip(siblings, unique_names(s.name for s in siblings), strict=True):
        if sibling.id == target.id:
            return name
    return safe(target.name)


# --- export --------------------------------------------------------------------


def has_references(design):
    occs = design.rootComponent.allOccurrences
    return any(occs.item(i).isReferencedComponent for i in range(occs.count))


class NeedsWindow(RuntimeError):
    """The document must be open in a window (Fusion packs only the active document)."""


def cloud_links(data_file):
    """The cloud says this file uses other designs: (it does, they can be found)."""
    try:
        if not data_file.hasChildReferences:
            return False, False
        return True, data_file.childReferences.count > 0
    except Exception:
        return False, False


def uses_other_designs(doc, data_file):
    """Linked parts, but also a fixture or a machine in Manufacture: a single .f3d of such a
    design cannot be opened again (see lifeboat/archive.py)."""
    try:
        if doc.documentReferences.count > 0:
            return True
    except Exception:  # noqa: S110  # then the other signs
        pass
    try:
        design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        if design and has_references(design):
            return True
    except Exception:  # noqa: S110
        pass
    return all(cloud_links(data_file))


def export_sketches(design, folder, name):
    """All sketches of all components as DXF into the design's 'Sketches' folder, replacing
    an older export. Returns the count. (Each design has its own folder: see policy.py.)"""
    target = os.path.join(folder, lifeboat.policy.SKETCHES_DIR)
    if os.path.isdir(target):
        shutil.rmtree(target)
    comps = design.allComponents
    sketches = []
    for c in range(comps.count):
        comp = comps.item(c)
        prefix = "" if comp.id == design.rootComponent.id else comp.name + " - "
        for i in range(comp.sketches.count):
            sketch = comp.sketches.item(i)
            sketches.append((prefix + sketch.name, sketch))
    names = unique_names(label for label, _ in sketches)
    for fname, (_, sketch) in zip(names, sketches, strict=True):
        os.makedirs(target, exist_ok=True)
        if not sketch.saveAsDXF(os.path.join(target, fname + ".dxf")):
            raise RuntimeError(
                lifeboat.i18n.fmt("the DXF export of sketch '{sketch}' failed", sketch=sketch.name)
            )
    return len(sketches)


def include_hidden(opts):
    """Fusion leaves hidden bodies and components out of a STEP file unless told otherwise.
    These options are recent and hardly documented. The class is asked, not the object:
    setting an unknown attribute on a Fusion object raises nothing. Returns whether both
    were set."""
    names = ("isIncludingInvisibleBodies", "isIncludingInvisibleComponents")
    done = 0
    for name in names:
        if hasattr(type(opts), name):
            try:
                setattr(opts, name, True)
                done += 1
            except Exception:  # this Fusion has the option but refuses it
                pass
    return done == len(names)


def export_design(design, folder, name, keys, status):
    em = design.exportManager
    written, notes = [], []
    if "f3d" in keys:
        status("Fusion archive")
        path = os.path.join(folder, name + ".f3d")
        opts = em.createFusionArchiveExportOptions(path, design.rootComponent)
        if not em.execute(opts):
            raise RuntimeError(lifeboat.i18n.english(tr("the Fusion archive export failed")))
        # Fusion can say it worked and leave an empty file (seen 4 times in 1108 designs).
        if lbarchive.check(path) == lbarchive.BROKEN:
            raise RuntimeError(lifeboat.i18n.english(tr("Fusion wrote an incomplete archive")))
        other = os.path.join(folder, name + ".f3z")
        if os.path.exists(other):  # the design used others when it was exported before
            os.remove(other)
        written.append("f3d")
        notes.append(".f3d")
    if "step" in keys:
        status("STEP")
        opts = em.createSTEPExportOptions(
            os.path.join(folder, name + ".step"), design.rootComponent
        )
        hidden = include_hidden(opts)
        if not em.execute(opts):
            raise RuntimeError(lifeboat.i18n.english(tr("the STEP export failed")))
        written.append("step")
        notes.append(".step")
        if not hidden:
            notes.append(tr("(without hidden bodies: this Fusion cannot add them to a STEP file)"))
    if "dxf" in keys:
        status("sketch DXF")
        notes.append(tr("{n} sketch DXF", n=export_sketches(design, folder, name)))
        written.append("dxf")
    return written, notes


def export_drawing(drawing, folder, name, keys, status):
    em = drawing.exportManager
    written, notes = [], []
    if "pdf" in keys:
        status("PDF")
        opts = em.createPDFExportOptions(os.path.join(folder, name + ".pdf"))
        opts.openPDF = False
        if not em.execute(opts):
            raise RuntimeError(lifeboat.i18n.english(tr("the PDF export failed")))
        written.append("pdf")
        notes.append(".pdf")
    if "dwg" in keys:
        status("DWG")
        if not hasattr(em, "createDWGExportOptions"):
            raise RuntimeError(lifeboat.i18n.english(tr("this Fusion version cannot export DWG")))
        opts = em.createDWGExportOptions(os.path.join(folder, name + ".dwg"))
        if not em.execute(opts):
            raise RuntimeError(lifeboat.i18n.english(tr("the DWG export failed")))
        written.append("dwg")
        notes.append(".dwg")
    return written, notes


def export_document(doc, folder, name, keys, status=lambda step: None):
    os.makedirs(folder, exist_ok=True)
    # Drawing first: itemByProductType raises (instead of returning None) on a drawing.
    drawing_doc = adsk.drawing.DrawingDocument.cast(doc)
    if drawing_doc and drawing_doc.drawing:
        return export_drawing(drawing_doc.drawing, folder, name, keys, status)
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    if design:
        return export_design(design, folder, name, keys, status)
    raise RuntimeError(lifeboat.i18n.english(tr("neither a design nor a drawing")))


# --- what to write for a file -----------------------------------------------------


def wanted_for(fmt):
    """Function ext -> format keys to write, for the journal's planner. Electronics and other
    native files Fusion cannot export give []."""
    return lambda ext: applicable(ext, fmt) if kind(ext) else []


# --- engine: inventory and backup, one small step per event ------------------------


def fire_later(delay, event_id):
    """Fire a custom event after delay seconds from a worker thread. Between now and then
    Fusion runs its own event loop: this is the "breathing" between two steps."""
    timer = threading.Timer(
        delay, lambda: adsk.core.Application.get().fireCustomEvent(event_id, "")
    )
    timer.daemon = True
    timer.start()
    return timer


TAG_LABELS = {
    "OK": "Saved", "FAIL": "Failed", "QUARANTINE": "Quarantine", "PARTIAL": "Partial",
    "WARN": "Warning", "ERROR": "Error", "SCAN": "Inventory", "SCANFAIL": "Not readable",
    "RUN": "Backup", "PREVIEW": "Previews", "REPORT": "Report", "LAYOUT": "Folders",
    "MEMORY": "Memory", "ROOT": "Folder", "WAIT": "Waiting",
}  # fmt: skip


def tag_label(tag):
    """What the Recent list shows for an event's code in the log."""
    return tr(TAG_LABELS.get(tag, tag))


class Engine:
    """Everything the panel drives. Each step (one cloud folder during the inventory, one file
    version during the backup) runs in its own custom event, then hands control back to
    Fusion. No step ever loops over many files."""

    def __init__(self):
        self.app = adsk.core.Application.get()
        self.root = None
        self.journal = None
        self.mode = "idle"  # idle, scanning, running, paused
        self.plan = None
        self.message = ""
        self.cloud, self.asked, self.audit = [], None, None  # see request_f3z()
        self.cloud_count = self.cloud_lost = self.cloud_received = 0
        self.cloud_broken = ""
        self.second_try = set()  # .f3z that never came once: asked for again, see request_f3z()
        self.held = False
        self.written_names = {}  # folder -> [(name on disk, file id)], during an inventory
        self.timer = None
        self.busy = False
        self.ready = False  # the panel's page has loaded
        self.recent = []
        self.current = None
        self.current_task = None  # the journal row being exported
        self.step_written, self.step_key = [], None
        self.run_started = None
        self.scan_started = None
        self.outcome = None  # last finished inventory or backup, shown until the next one
        self.trace = None
        self.files_this_session = 0  # files handled since Fusion (and the add-in) started
        self.missing_root = None  # last target folder, not found any more
        self.countdown_until = 0
        self.memory_by_step = {}  # step -> {"mb": total growth, "files": count}, this run
        self.failures_in_a_row = 0
        self.queue = []
        self.scan_id = None
        self.scan_errors = 0
        self.scan_counts = {"folders": 0, "files": 0}
        self.previews = Previews(self)
        self.apply_language()

    # --- settings and log ---------------------------------------------------------

    def settings(self):
        return {**DEFAULTS, **load_settings()}

    def save(self, **values):
        settings = load_settings()
        settings.update(values)
        save_settings(settings)

    def log(self, tag, what, detail=""):
        """One event: in English in the log file, in the user's language in the panel's and
        the window's Recent list."""
        en = lifeboat.i18n.english
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{tag}\t{en(what)}\t{en(detail)}"
        entry = {"time": time.strftime("%H:%M:%S"), "tag": tag, "label": tag_label(tag),
                 "what": what, "detail": detail}  # fmt: skip
        self.recent = ([entry] + self.recent)[:30]
        if self.root:
            try:
                append_log(self.root, line)
            except OSError:
                pass

    # --- target folder and journal ------------------------------------------------

    def open_root(self, root):
        if self.journal and self.root == root:
            return
        if self.journal:
            self.journal.close()
        self.root = root
        self.journal = Journal(meta_path(root, JOURNAL_FILE))
        self.adopt_last_step(root)
        for q in self.journal.recover(self.settings()["max_crashes"]):
            what = os.path.join(q["rel_folder"], q["export_name"])
            if q.get("partial"):
                self.log("PARTIAL", what, f"v{q['version']}: {q['partial']}")
            else:
                self.log(
                    "QUARANTINE", what, tr("Fusion stopped during this file ({n}x)", n=q["crashes"])
                )
        run = self.journal.get("run") or {}
        self.plan = run.get("plan")
        self.outcome = self.journal.get("outcome")
        self.save(root=root)
        self.install_viewer()

    def adopt_last_step(self, root):
        """Fusion Lifeboat 0.5.0 and older recorded formats only once a whole file was done.
        If Fusion died (or was closed) under such a version, the last status.json still says
        which format it was writing; the formats before it are taken as written when their
        file on disk is newer than the start of that export."""
        try:
            with open(meta_path(root, lbstatus.STATUS_FILE), encoding="utf-8") as f:
                current = (json.load(f) or {}).get("current") or {}
        except (OSError, ValueError):
            return
        key = STEP_KEYS.get(current.get("step"))
        rows = [r for r in self.journal.in_progress() if not r["step"]]
        if not key or len(rows) != 1:
            return
        row = rows[0]
        wanted = json.loads(row["wanted"] or "[]")
        order = list(STEP_KEYS.values())  # the order export_design/export_drawing write in
        folder = os.path.join(root, row["rel_folder"])
        base = os.path.join(folder, row["export_name"])
        before = []
        for k in order[: order.index(key)]:
            paths = [base + ".f3d", base + ".f3z"] if k == "f3d" else [f"{base}.{k}"]
            fresh = [p for p in paths if os.path.exists(p)
                     and os.path.getmtime(p) >= (row["started"] or 0) - 5]  # fmt: skip
            if k in wanted and fresh:
                before.append(k)
        self.journal.progress(row, before, key)

    def reorganize(self, automatic=False):
        """Move already exported files to where the layout now puts them (e.g. a new cloud
        folder took a design's name) and update the journal, so nothing is exported again.
        Runs by itself before a backup starts. Returns (moved, notes)."""
        self.need_root()
        if self.mode in ("scanning", "running", "restart", "countdown"):
            raise UserError(tr("Pause or stop the backup first."))
        moves = self.journal.layout_moves()
        notes = []
        places = {move["old"] for move in moves}
        for move in moves:
            if move["new"] in places:
                # Its new place still holds another design (two of them swapped names in the
                # cloud): both are written again rather than taken for each other.
                done, remarks = [], []
            else:
                done, remarks = lifeboat.layout.move_outputs(self.root, move)
            self.journal.relocate(move["file_id"], move["version"], *move["new"], done)
            for remark in remarks:
                notes.append(f"{move['new'][0]}/{move['new'][1]}: {remark}")
        self.journal.retarget_pending()  # not yet exported: just point them at the new place
        self.journal.commit()
        removed = lifeboat.layout.remove_empty_legacy_dirs(self.root)
        self.journal.set("layout", lifeboat.policy.LAYOUT)
        for note in notes:
            self.log("LAYOUT", tr("note"), note)
        text = tr(
            "Backup folder reorganized: {n} exported versions moved, {removed} old folders "
            "removed. Nothing was exported again.",
            n=len(moves),
            removed=removed,
        )
        self.log("LAYOUT", tr("reorganized"), text)
        if not automatic:
            self.message = text
            self.outcome = {"kind": "layout", "ok": not notes, "text": self.message,
                            "time": time.strftime("%H:%M")}  # fmt: skip
            self.journal.set("outcome", self.outcome)
            self.publish()
            self.send("snapshot", self.snapshot())
        return len(moves), notes

    def need_root(self):
        if not self.journal:
            raise UserError(tr("Choose a target folder first."))

    # --- scheduling ---------------------------------------------------------------

    def schedule(self, delay):
        if self.timer:
            self.timer.cancel()
        self.timer = fire_later(delay, TICK_EVENT_ID)

    def on_tick(self):
        if self.busy:  # never run two steps at once
            return
        self.busy = True
        try:
            if self.mode == "scanning":
                self.scan_step()
            elif self.mode == "running":
                self.export_step()
            elif self.mode == "countdown":
                self.countdown_step()
            elif self.mode == "previews":
                self.previews_step()
            elif self.cloud:  # paused: what was asked for still arrives
                self.poll_cloud()
                self.publish()
                if self.cloud:
                    self.schedule(1.0)
            elif self.audit is not None and self.mode == "idle":
                self.archive_check_step()
            elif self.previews.pending:  # thumbnails asked for at the end of a backup
                self.previews.poll()
                if self.previews.pending:
                    self.schedule(1.0)
        except Exception:
            self.mode = "paused" if self.mode == "running" else "idle"
            self.previews.reset()
            self.message = tr("Stopped by an error, see the log: {error}", error=last_line())
            self.log("ERROR", tr("engine"), traceback.format_exc().replace("\n", " | "))
            self.publish()
        finally:
            self.busy = False

    # --- inventory ----------------------------------------------------------------

    def start_scan(self):
        self.need_root()
        if self.mode in ("scanning", "running", "restart", "countdown"):
            raise UserError(tr("Wait until the current inventory or backup is paused or done."))
        if self.mode == "previews":
            raise UserError(tr("Wait until the previews are fetched, or press Stop."))
        self.mode = "scanning"
        self.outcome = None
        self.scan_started = time.time()
        self.scan_id = self.journal.begin_scan()
        self.scan_errors = 0
        self.scan_counts = {"folders": 0, "files": 0}
        self.queue = [("hubs",)]
        self.message = tr("Inventory started")
        self.written_names = self.journal.written_names()
        self.log("SCAN", tr("started"))
        self.publish()
        self.schedule(0.05)

    def scan_step(self):
        if not self.queue:
            return self.finish_scan()
        job = self.queue.pop()
        try:
            self.scan_job(job)
        except Exception:
            self.scan_errors += 1
            self.log("SCANFAIL", job[2] if len(job) > 2 else job[0], last_line())
        self.journal.commit()
        self.publish(throttle=True)
        self.schedule(SCAN_PAUSE)

    def node_names(self, nodes, parent_id):
        previous = self.journal.node_names(parent_id)
        return stable_names([(n.id, n.name) for n in nodes], previous)

    def scan_job(self, job):
        scan, j = self.scan_id, self.journal
        if job[0] == "hubs":
            hubs = items_of(self.app.data.dataHubs)
            names = self.node_names(hubs, None)
            for n, (hub, name) in enumerate(zip(hubs, names, strict=True)):
                j.add_node(hub.id, None, "hub", hub.name, name, None, scan, n)
            self.queue.extend(
                ("hub", h, nm) for h, nm in reversed(list(zip(hubs, names, strict=True)))
            )
        elif job[0] == "hub":
            _, hub, rel = job
            self.message = tr("Inventory: projects of {hub}", hub=hub.name)
            projects = items_of(hub.dataProjects)
            names = self.node_names(projects, hub.id)
            for n, (project, name) in enumerate(zip(projects, names, strict=True)):
                path = os.path.join(rel, name)
                j.add_node(project.id, hub.id, "project", project.name, path, project.id, scan, n)
            self.queue.extend(
                ("project", p, os.path.join(rel, nm), p.id)
                for p, nm in reversed(list(zip(projects, names, strict=True)))
            )
        elif job[0] in ("project", "folder"):
            # List the folder in one call; reading each file's details is the slow part and
            # happens in chunks (next branch), so Fusion stays responsive on big folders.
            _, obj, rel, node_id = job[:4]
            folder = obj.rootFolder if job[0] == "project" else obj
            project_id = obj.id if job[0] == "project" else job[4]
            self.message = tr("Inventory: {folder}", folder=rel)
            files = items_of(folder.dataFiles)
            self.queue.append(("details", folder, rel, node_id, project_id, files, []))
        else:  # "details": the next chunk of file details of one folder
            _, folder, rel, node_id, project_id, files, details = job
            start = len(details)
            chunk = files[start : start + SCAN_CHUNK]
            details.extend((f.name, f.id, f.fileExtension, f.versionNumber) for f in chunk)
            self.scan_counts["files"] += len(chunk)
            self.message = tr(
                "Inventory: {folder} ({done} of {total} files)",
                folder=rel,
                done=len(details),
                total=len(files),
            )
            if len(details) < len(files):
                self.queue.append(job)  # more to read: continue in the next step
                return
            # Names need every file of the folder: duplicates get _2, _3.
            here = {d[1] for d in details}
            reserved = [nm for nm, fid in self.written_names.get(rel, ()) if fid not in here]
            exports = stable_names([(d[1], d[0]) for d in details], j.file_names(node_id), reserved)
            for n, ((name, fid, ext, version), export) in enumerate(
                zip(details, exports, strict=True)
            ):
                j.add_file(fid, node_id, project_id, name, export, ext, version, scan, n)
            subs = items_of(folder.dataFolders)
            names = self.node_names(subs, node_id)
            for n, (sub, name) in enumerate(zip(subs, names, strict=True)):
                j.add_node(sub.id, node_id, "folder", sub.name, os.path.join(rel, name),
                           project_id, scan, n)  # fmt: skip
            self.queue.extend(
                ("folder", s, os.path.join(rel, nm), s.id, project_id)
                for s, nm in reversed(list(zip(subs, names, strict=True)))
            )
            self.scan_counts["folders"] += 1

    def finish_scan(self):
        c = self.scan_counts
        took = lbstatus.format_elapsed(time.time() - (self.scan_started or time.time()))
        if self.scan_errors:
            # Incomplete: keep what was known before instead of forgetting unseen folders.
            self.journal.set("scanned_at", time.strftime("%Y-%m-%d %H:%M"))
            text = tr(
                "Inventory finished with {errors} errors: {folders} folders, {files} files in "
                "{took}. See Recent activity, then run it again.",
                errors=self.scan_errors,
                folders=c["folders"],
                files=c["files"],
                took=took,
            )
        else:
            self.journal.end_scan(self.scan_id)
            text = tr(
                "Inventory finished: {folders} folders, {files} files in {took}.",
                folders=c["folders"],
                files=c["files"],
                took=took,
            )
        if self.journal.tick_all_at_first():
            text = join(text, tr("Everything is ticked: untick what you don't want."))
        todo = self.expected()["todo"]
        text = join(
            text, tr("{n} files to back up.", n=todo) if todo else tr("Nothing new to back up.")
        )
        self.outcome = {
            "kind": "scan",
            "ok": not self.scan_errors,
            "text": text,
            "time": time.strftime("%H:%M"),
        }
        self.journal.set("outcome", self.outcome)
        self.message = text
        self.log(
            "SCAN",
            tr("finished"),
            tr("{folders} folders, {files} files in {time}", folders=c["folders"],
               files=c["files"], time=took),
        )  # fmt: skip
        self.mode = "idle"
        self.scan_started = None
        self.publish()
        self.send("snapshot", self.snapshot())

    # --- backup -------------------------------------------------------------------

    def expected(self):
        s = self.settings()
        return self.journal.expected(wanted_for(profile_formats(s["profile"], s["custom"])))

    def nothing_to_do(self, counts):
        """Start had nothing to export: say why, or it looks as if the button did nothing."""
        ok, problems = False, counts["failed"] + counts["quarantined"]
        if not self.journal.any_checked():
            kind, text = (
                "unticked",
                tr("Tick your projects in step 2, or press All, then Start backup."),
            )
        elif problems:
            kind = "problems"
            text = tr("{n} files have a problem: Retry or Skip each in the list below.", n=problems)
        elif not counts["done"]:
            kind, text = "empty", tr("What you ticked has no file for the formats of step 3.")
        else:
            ok, kind = True, "uptodate"
            text = tr(
                "All {n} files ticked are already backed up. After changes in Fusion, take the "
                "inventory again.",
                n=counts["done"],
            )
        self.message = text
        self.outcome = {"kind": kind, "ok": ok, "text": text, "time": time.strftime("%H:%M")}
        self.publish()

    def start_run(self):
        self.need_root()
        if self.mode in ("scanning", "running", "restart", "countdown", "previews"):
            raise UserError(tr("Already busy."))
        if not self.journal.get("scanned_at"):
            raise UserError(tr("Take the inventory first."))
        if self.journal.layout_moves():  # e.g. a new cloud folder now has a design's name
            self.reorganize(automatic=True)  # moves the files, nothing is exported again
        s = self.settings()
        fmt = profile_formats(s["profile"], s["custom"])
        if not any(fmt.values()):
            raise UserError(tr("No format is ticked."))
        root = self.root
        self.start_archive_check()
        while self.audit is not None:
            self.archive_check_step()
            adsk.doEvents()

        def exists(rel_folder, name, key):
            return output_exists(os.path.join(root, rel_folder), name, key)

        self.plan = self.journal.plan(wanted_for(fmt), exists)
        counts = self.journal.counts(self.plan)
        if not counts["todo"]:
            self.nothing_to_do(counts)
            return
        self.journal.set("run", {"plan": self.plan, "state": "running", "started": time.time()})
        self.save(active_root=root)
        self.log("RUN", tr("started"), tr("{n} file versions to export", n=counts["todo"]))
        self.begin_running()

    def open_monitor(self, automatic=False, tab=""):
        """Open the viewer window (backup and catalog tabs) unless one is already open."""
        if automatic and not self.settings()["open_monitor"]:
            return
        if monitor_running():
            if tab and not automatic:
                raise UserError(tr("The Fusion Lifeboat window is already open: use its tabs."))
            return
        try:
            error = launch_monitor(self.root, tab)
        except Exception:
            error = last_line()
        if error and not automatic:
            raise UserError(error)
        if error:
            self.log("WARN", tr("monitor window"), error)

    def make_report(self, hide_names=True):
        """Problem report: a zip next to the journal and the GitHub bug form, pre-filled.
        Nothing is sent: the user attaches the zip if they want to."""
        self.need_root()
        import platform

        status = self.status()
        sysmem = status.get("system") or {}
        info = {
            "addin_version": installed_version(),
            "fusion_version": getattr(self.app, "version", None),
            "fusion_edition": (status.get("fusion") or {}).get("edition"),
            "os": platform.platform(),
            "python": platform.python_version(),
            "ram_gb": round(sysmem["total_mb"] / 1024) if sysmem.get("total_mb") else None,
        }
        path, issue = lbreport.build(
            meta_dir=os.path.dirname(self.journal.path),
            journal=self.journal,
            plan=self.plan,
            info=info,
            settings=self.settings(),
            status=status,
            hide_names=hide_names,
            user=os.environ.get("USERNAME") or os.environ.get("USER"),
        )
        url = lbreport.issue_url(REPO, info, issue, os.path.basename(path))
        self.log("REPORT", os.path.basename(path), tr("names hidden") if hide_names else "")
        reveal(path)
        open_in_system(url)
        return {"ok": True, "path": path, "url": url}

    # --- previews and the viewer ----------------------------------------------------

    def start_previews(self):
        """Fetch the thumbnails missing in already backed-up design folders. Downloads small
        pictures only: no design is opened, nothing is exported again."""
        self.need_root()
        if self.mode not in ("idle", "paused"):  # a paused backup stays paused meanwhile
            raise UserError(tr("Pause the backup first (or wait until the inventory is done)."))
        folders = {t["rel_folder"]: t for t in self.journal.preview_targets()}
        todo = [folders[rel] for rel in lbthumbs.missing(self.root, list(folders))]
        if not todo:
            self.message = tr("Every backed-up design already has its preview.")
            self.outcome = {"kind": "previews", "ok": True, "text": self.message,
                            "time": time.strftime("%H:%M")}  # fmt: skip
            self.publish()
            return
        self.previews.begin(todo)
        self.mode_before_previews = self.mode
        self.mode = "previews"
        self.outcome = None
        self.message = tr("Fetching {n} previews", n=len(todo))
        self.log("PREVIEW", tr("started"), tr("{n} design folders without preview", n=len(todo)))
        self.publish()
        self.schedule(0.2)

    def previews_step(self):
        p = self.previews
        p.poll()
        while p.queue and len(p.pending) < PREVIEW_PARALLEL:
            row = p.queue.pop(0)
            label = os.path.join(row["rel_folder"], row["export_name"])
            folder = os.path.join(self.root, row["rel_folder"])
            try:
                data_file = self.app.data.findFileById(row["file_id"])
                if not data_file:
                    raise RuntimeError(
                        lifeboat.i18n.english(tr("not found in the cloud (deleted or moved?)"))
                    )
                p.request(data_file, folder, label)
            except Exception:
                p.counts["none"] += 1
                self.log(
                    "PREVIEW",
                    label,
                    lifeboat.i18n.join(tr("no preview:"), lifeboat.i18n.again(last_line())),
                )
            if not p.supported:
                p.queue = []
        if not p.queue and not p.pending:
            return self.finish_previews()
        done = p.counts["saved"] + p.counts["none"]
        self.message = tr("Previews: {done} of {total}", done=done, total=p.total)
        self.publish(throttle=True)
        self.schedule(0.5)

    def finish_previews(self, stopped=False):
        p = self.previews
        if self.timer:
            self.timer.cancel()
        self.mode = getattr(self, "mode_before_previews", "idle")  # back to paused, if it was
        text = tr(
            "Previews: {saved} saved, {none} without preview.",
            saved=p.counts["saved"],
            none=p.counts["none"],
        )
        if stopped:
            text = join(tr("Stopped."), text, tr("Tools > Repair missing previews gets the rest."))
        elif not p.supported:
            text = tr(
                "This Fusion version cannot give the cloud thumbnails (Fusion of November 2025 "
                "or later is needed)."
            )
        if self.mode == "paused":
            text = join(text, tr("The backup is still paused: Resume continues it."))
        ok = stopped or p.supported
        p.reset()
        self.outcome = {"kind": "previews", "ok": ok, "text": text,
                        "time": time.strftime("%H:%M")}  # fmt: skip
        self.journal.set("outcome", self.outcome)
        self.message = text
        self.log("PREVIEW", tr("finished"), text)
        self.install_viewer()
        self.publish()

    def install_viewer(self):
        """Copy the viewer into the backup (<root>/.fusion-lifeboat/viewer/) with a launcher at
        the root, so the catalog opens without Fusion, the add-in or an Autodesk account."""
        if not self.root or sys.platform not in ("win32", "darwin"):
            return
        try:
            install_viewer(self.root)
        except OSError:
            self.log(
                "WARN",
                tr("window"),
                lifeboat.i18n.join(tr("could not copy the window into the backup:"), last_line()),
            )

    def begin_running(self):
        self.mode = "running"
        self.outcome = None
        self.cloud_broken, self.cloud_lost, self.cloud_received = "", 0, 0
        if not self.cloud:
            shutil.rmtree(meta_path_only(self.root, INCOMING_DIR), ignore_errors=True)
        self.memory_by_step = {}
        self.run_started = time.time()
        self.open_monitor(automatic=True)
        self.failures_in_a_row = 0
        self.message = tr("Backup running")
        self.publish()
        adsk.doEvents()
        self.schedule(1.0)  # the panel shows the numbers before Fusion is busy with a design

    def pause(self, reason=None):
        reason = reason or tr("Paused")
        if self.mode not in ("running", "restart", "countdown"):
            return
        self.mode = "paused"
        if self.timer:
            self.timer.cancel()
        self.journal.set("run", {**(self.journal.get("run") or {}), "state": "paused"})
        self.message = reason
        self.log("RUN", tr("paused"), reason)
        self.publish()
        if self.cloud:
            self.schedule(1.0)

    def resume(self):
        self.need_root()
        if self.mode not in ("paused", "restart", "countdown") or not self.plan:
            raise UserError(tr("Nothing paused to resume."))
        self.journal.set(
            "run", {**(self.journal.get("run") or {}), "state": "running", "auto_resumes": 0}
        )
        self.log("RUN", tr("resumed"))
        self.begin_running()

    def stop_run(self):
        if self.mode == "previews":
            return self.finish_previews(stopped=True)
        if self.mode not in ("running", "paused", "restart", "countdown"):
            return
        if self.timer:
            self.timer.cancel()
        self.mode = "idle"
        if self.journal:
            self.drop_cloud()
            self.journal.set("run", {**(self.journal.get("run") or {}), "state": "stopped"})
        self.save(active_root=None)
        self.message = tr("Stopped. Start backup continues where it stopped.")
        self.outcome = {"kind": "stop", "ok": True, "text": self.message,
                        "time": time.strftime("%H:%M")}  # fmt: skip
        if self.journal:
            self.journal.set("outcome", self.outcome)
        self.log("RUN", tr("stopped"))
        self.publish()

    def resume_after_restart(self):
        """Called a little after Fusion has started. A backup that was running is NOT resumed
        at once: the panel opens with a countdown and "Resume now" / "Don't resume", so a user
        whose Fusion freezes on a heavy file always has a way out without editing files."""
        s = self.settings()
        root = s.get("active_root")
        if not (root and s.get("auto_resume") and os.path.isdir(root)):
            return
        self.open_root(root)  # counts the crash of the task that was running, if any
        run = self.journal.get("run") or {}
        if run.get("state") != "running" or not run.get("plan"):
            return
        self.plan = run["plan"]
        attempts = int(run.get("auto_resumes", 0)) + 1
        self.journal.set("run", {**run, "auto_resumes": attempts})
        try:
            self.show_palette()
        except Exception:  # the backup matters more than the panel
            self.log("WARN", tr("panel"), last_line())
        if attempts > MAX_AUTO_RESUMES:
            # Fusion went down again and again right after resuming: stop the loop.
            self.mode = "running"  # so pause() applies
            self.pause(
                tr(
                    "Not resumed automatically: Fusion stopped {n} times in a row right after "
                    "resuming, before finishing a file. Press Resume when you are ready, or look "
                    "at the problems list first.",
                    n=attempts - 1,
                )
            )
            return
        self.mode = "countdown"
        self.countdown_until = time.time() + RESUME_COUNTDOWN
        self.message = tr("The backup that was running resumes by itself.")
        self.log(
            "RUN",
            tr("resumes after the restart"),
            tr("in {n} s unless cancelled", n=RESUME_COUNTDOWN),
        )
        self.publish()
        self.schedule(1)

    def countdown_step(self):
        left = self.countdown_until - time.time()
        if left <= 0:
            self.log("RUN", tr("resumed"), tr("countdown over"))
            return self.begin_running()
        self.message = tr("The backup that was running resumes in {n} s.", n=int(left) + 1)
        self.publish()
        self.schedule(min(1.0, left))

    def data_file(self, task):
        data_file = self.app.data.findFileById(task["file_id"])
        if not data_file:
            raise RuntimeError(
                lifeboat.i18n.english(
                    tr("not found in the cloud (deleted or moved?): take the inventory again")
                )
            )
        if int(task["version"]) == data_file.versionNumber:
            return data_file
        for version in items_of(data_file.versions):
            if version.versionNumber == int(task["version"]):
                return version
        raise RuntimeError(
            lifeboat.i18n.fmt("version {version} not found in the cloud", version=task["version"])
        )

    def already_open(self, data_file):
        """The user's own open document for exactly this file version, if any."""
        for doc in items_of(self.app.documents):
            try:
                df = doc.dataFile
                if df and df.id == data_file.id and df.versionNumber == data_file.versionNumber:
                    return doc
            except Exception:  # unsaved documents have no data file
                continue
        return None

    def check_guard(self):
        """Memory and disk limits, checked before every file. Returns True when the backup
        stopped (restart Fusion, or pause until the user frees disk space)."""
        s = self.settings()
        drive = lbstatus.system_drive()
        verdict = lbstatus.guard(
            fusion=lbstatus.process_memory(),
            system=lbstatus.system_memory(),
            target_free_gb=lbstatus.disk_free_gb(self.root),
            system_free_gb=lbstatus.disk_free_gb(drive) if drive else None,
            max_fusion_gb=float(s["max_fusion_gb"]),
            min_free_gb=float(s["min_free_gb"]),
        )
        if not verdict:
            return False
        action, message = verdict
        used = (lbstatus.process_memory() or {}).get("private_mb") or 0
        if action == "restart" and not self.files_this_session and used < 6 * 1024:
            # Nothing exported since Fusion started: a Fusion restart cannot help. Pause
            # instead of asking for restarts in a loop (seen when Windows itself was full).
            self.pause(
                tr(
                    "Memory is already short before anything was exported in this Fusion "
                    "session, so restarting Fusion will not help. Restart Windows (or close "
                    "other programs), then Resume. Details: {details}",
                    details=message,
                )
            )
        elif action == "restart":
            self.need_restart(message)
        else:
            self.pause(message)
        return True

    def need_restart(self, message):
        """Stop between two files and ask for a Fusion restart. The journal keeps the run as
        running, so it continues by itself when Fusion starts again (auto resume)."""
        if self.timer:
            self.timer.cancel()
        self.mode = "restart"
        self.message = message
        self.log("MEMORY", tr("restart Fusion"), message)
        self.publish()

    def open_and_export(self, data_file, folder, task, keys, label, visible):
        """Open one cloud version, export it, close it without saving, whatever happens."""
        doc = self.app.documents.open(data_file, visible)
        try:
            if not doc:
                raise RuntimeError(lifeboat.i18n.english(tr("Fusion could not open the document")))
            self.trace.segment("open")

            def status(step):
                self.trace.segment(self.trace.current)
                self.trace.current = step
                self.step(label, step)

            self.trace.current = "export"
            result = self.export_open(doc, data_file, folder, task, keys, status, visible)
            self.trace.segment(self.trace.current)
            self.trace.current = None
            return result
        finally:
            if doc is not None and self.asked and self.asked["keep_open"]:
                self.asked["doc"] = doc  # closed by end_cloud_job()
            elif doc is not None:
                self.close_document(doc, label)
            doc = None

    def close_document(self, doc, label):
        try:
            doc.close(False)  # never save anything in the user's cloud
        except Exception:
            self.log("WARN", label, lifeboat.i18n.join(tr("could not close it:"), last_line()))

    def export_open(self, doc, data_file, folder, task, keys, status, visible):
        """Write the formats of an open document. A design that uses others gets a .f3z,
        requested here and collected by poll_cloud()."""
        name, keys = task["export_name"], list(keys)
        linked = "f3d" in keys and uses_other_designs(doc, data_file)
        if linked:
            if self.may_ask_autodesk() and not visible:
                raise NeedsWindow
            keys.remove("f3d")
        written, notes = export_document(doc, folder, name, keys, status) if keys else ([], [])
        path = os.path.join(folder, name + ".f3d")
        if "f3d" in written and lbarchive.check(path) == lbarchive.LINKS:
            says_linked, found = cloud_links(data_file)
            if says_linked and not found:
                notes.append(tr("(linked designs missing in the cloud: see the STEP file)"))
            else:  # a link the API did not tell about
                written.remove("f3d")
                self.journal.forget(task, "f3d")
                os.remove(path)  # only links: of no use without Fusion's cloud
                if self.may_ask_autodesk() and not visible:
                    raise NeedsWindow
                linked = True
        if linked and self.may_ask_autodesk():
            status("linked designs")
            self.asked = self.request_f3z(doc, folder, name, task_key(task) in self.second_try)
        elif linked:
            self.held = True
            notes.append(tr("(.f3z with its linked designs: waiting for your OK)"))
        return written, notes

    # --- .f3z: a design with the designs it uses ------------------------------------

    def may_ask_autodesk(self):
        """Autodesk sends an email for every .f3z: never without the user's OK, given once the
        number is known (see fetch_linked)."""
        return bool(self.settings()["linked_f3z"])

    def fetch_linked(self):
        """The user agreed: write the .f3z that were put aside, and future ones directly."""
        self.need_root()
        if self.mode in ("scanning", "running", "restart", "countdown", "previews"):
            raise UserError(tr("Pause or stop first."))
        self.save(linked_f3z=True)
        self.journal.release_held()
        self.start_run()

    def request_f3z(self, doc, folder, name, again=False):
        """Ask Fusion for a real .f3z, as File > Export does. The API has no call for it: this
        text command exports the active document. Autodesk packs it in its cloud and Fusion
        downloads it some seconds or minutes later, the document can be closed meanwhile.
        (Approach learned from github.com/norbertut/fusion-local-backup, MIT.)

        Some designs never arrive although exporting them by hand works. They get a second try
        that is closer to what a hand does: alone, the document left open until the file is
        there, and a short path in the temporary folder."""
        if self.cloud_broken:
            raise RuntimeError(self.cloud_broken)
        doc.activate()
        adsk.doEvents()
        active = self.app.activeDocument
        if active.dataFile.id != doc.dataFile.id:
            raise RuntimeError(lifeboat.i18n.english(tr("Fusion did not show the document")))
        self.cloud_count += 1
        target = os.path.join(
            meta_path_only(self.root, INCOMING_DIR), f"{int(time.time())}-{self.cloud_count}"
        )
        if again:
            target = tempfile.mkdtemp(prefix="flb-")
        os.makedirs(target, exist_ok=True)
        self.app.executeTextCommand(f'data.fileExport f3z "{target}"')
        return {"dir": target, "folder": folder, "name": name, "since": time.time(),
                "design": doc.dataFile.name, "keep_open": again}  # fmt: skip

    def poll_cloud(self):
        """Put the .f3z that arrived in place; give up those that never come."""
        for job in list(self.cloud):
            task, label = job["task"], job["label"]
            arrived = arrived_f3z(job["dir"], job["design"])
            if arrived:
                base = os.path.join(job["folder"], job["name"])
                try:
                    os.makedirs(job["folder"], exist_ok=True)
                    shutil.move(arrived, base + ".part")  # may come from another disk
                    os.replace(base + ".part", base + ".f3z")
                except OSError:
                    continue  # still being written: next time
                if os.path.exists(base + ".f3d"):  # held only links
                    os.remove(base + ".f3d")
                self.journal.finish(task, ["f3d"])
                self.cloud_received += 1
                self.log("OK", label, tr(".f3z with its linked designs"))
            elif time.time() - job["since"] > CLOUD_TIMEOUT and self.ask_again(job):
                pass
            elif time.time() - job["since"] > CLOUD_TIMEOUT:
                error = lifeboat.i18n.english(
                    tr(
                        "Autodesk did not deliver the .f3z of this design with linked designs. "
                        "You can do it by hand: open it in Fusion, File > Export, type f3z, save "
                        "it in this design's folder of the backup, then press Skip here. If "
                        "Fusion shows linked designs that are out of date, update them first."
                    )
                )
                self.journal.fail(task, error)
                self.log("FAIL", label, lifeboat.i18n.again(error))
                if self.cloud_lost >= CLOUD_PARALLEL and not self.cloud_received:
                    self.cloud_broken = error  # do not wait 10 minutes for each of the others
            else:
                continue
            self.cloud.remove(job)
            self.end_cloud_job(job)

    def ask_again(self, job):
        """A .f3z that never came: put its task back for a second try, once."""
        key = task_key(job["task"])
        if key in self.second_try or not self.count_lost():
            return False
        self.second_try.add(key)
        self.journal.release(job["task"])
        self.log("WARN", job["label"], tr("the .f3z did not come: asked for again"))
        return True

    def count_lost(self):
        """Whether Autodesk's packing still seems to work."""
        self.cloud_lost += 1
        return self.cloud_lost < CLOUD_PARALLEL or self.cloud_received > 0

    def end_cloud_job(self, job):
        if job.get("doc"):
            self.close_document(job.pop("doc"), job["label"])
        shutil.rmtree(job["dir"], ignore_errors=True)

    def wait_for_cloud(self):
        self.message = tr(
            "Waiting for {n} designs with linked designs: Autodesk packs them in its cloud (and "
            "sends you an email for each, which you can ignore)",
            n=len(self.cloud),
        )
        self.publish()
        self.schedule(1.0)

    def drop_cloud(self):
        for job in self.cloud:
            self.journal.release(job["task"])
            self.end_cloud_job(job)
        self.cloud = []

    # --- archives written by 0.7.2 and older ----------------------------------------

    def start_archive_check(self):
        """Once per backup: find the Fusion archives that cannot be opened again."""
        if self.audit is not None:
            return
        same = 0
        if not self.journal.get("names_checked"):
            groups = {}
            for f in self.journal.file_list():
                groups.setdefault((f["folder_id"], safe(f["name"]).lower()), []).append(f)
            twins = [f["file_id"] for g in groups.values() if len(g) > 1 for f in g]
            same = self.journal.redo_all(twins)
            self.journal.set("names_checked", 1)
        if self.journal.get("archives_checked") and not same:
            return
        todo = [] if self.journal.get("archives_checked") else self.journal.archives()
        self.audit = {"todo": todo, "bad": 0, "same": same}
        self.schedule(0.5)

    def archive_check_step(self, limit=60):
        audit = self.audit
        for _ in range(min(limit, len(audit["todo"]))):
            task = audit["todo"].pop()
            base = os.path.join(self.root, task["rel_folder"], task["export_name"])
            path = next((base + e for e in (".f3z", ".f3d") if os.path.exists(base + e)), None)
            if path and lbarchive.check(path) != lbarchive.OK:
                self.journal.redo_archive(task)
                audit["bad"] += 1
        if audit["todo"]:
            return self.schedule(0.1)
        self.audit = None
        self.journal.set("archives_checked", 1)
        texts = []
        if audit["bad"]:
            texts.append(tr(
                "{n} Fusion archives of this backup cannot be opened again: they lack the "
                "designs they use, or are incomplete. Press Start backup: only these are "
                "written again. Their other formats are fine.",
                n=audit["bad"],
            ))  # fmt: skip
        if audit["same"]:
            texts.append(tr(
                "{n} designs have the same name as another one: older versions of Fusion "
                "Lifeboat could mix up their folders. Press Start backup: they are written again.",
                n=audit["same"],
            ))  # fmt: skip
        if texts:
            text = join(*texts)
            self.outcome = {"kind": "archives", "ok": False, "text": text,
                            "time": time.strftime("%H:%M")}  # fmt: skip
            self.journal.set("outcome", self.outcome)
            self.message = text
            self.log("WARN", tr("archives"), text)
        self.publish()

    def add_memory_stats(self, trace):
        """Sum of memory growth per step over the run: shows which step makes Fusion grow."""
        for name, delta in trace.deltas:
            stats = self.memory_by_step.setdefault(name, {"mb": 0, "files": 0})
            stats["mb"] += delta
            stats["files"] += 1

    def export_step(self):
        self.previews.poll()
        self.poll_cloud()
        if self.check_guard():
            return
        task = self.journal.next_task(self.plan)
        alone = task and task_key(task) in self.second_try or any(j.get("doc") for j in self.cloud)
        if self.cloud and (task is None or alone or len(self.cloud) >= CLOUD_PARALLEL):
            return self.wait_for_cloud()
        if task is None:
            return None if self.second_pass() else self.finish_run()
        what = os.path.join(task["rel_folder"], task["export_name"])
        label = f"{what}.{task['ext']}" + (
            "" if task["version"] == task["latest"] else f" (v{task['version']})"
        )
        self.current = {
            "file": label,
            "version": task["version"],
            "step": "opening",
            "since": time.time(),  # lets an outside monitor say "busy on this file for 3 min"
        }
        self.journal.start(task)  # committed before Fusion touches the document
        task["started"] = time.time()
        self.current_task = task  # step() records each format as it is written
        self.step_written, self.step_key = [], None
        self.message = tr("Opening {file}", file=label)
        self.publish()
        adsk.doEvents()

        written, notes = [], []
        self.held = False
        self.trace = MemoryTrace()
        try:
            keys = sorted(set(json.loads(task["wanted"])) - set(json.loads(task["done"] or "[]")))
            data_file = self.data_file(task)
            folder = os.path.join(self.root, task["rel_folder"])
            if kind(task["ext"]) == "upload":
                self.step(label, "download")
                os.makedirs(folder, exist_ok=True)
                path = upload_path((folder, task["export_name"], None, task["ext"], None))
                if not data_file.download(path, None):
                    raise RuntimeError(lifeboat.i18n.english(tr("the download failed")))
                written, notes = ["orig"], [tr("downloaded")]
            elif keys == ["f3d"] and not self.may_ask_autodesk() and all(cloud_links(data_file)):
                self.held = True  # no need to open it to know
                notes = [tr("(.f3z with its linked designs: waiting for your OK)")]
            else:
                user_doc = self.already_open(data_file)
                if user_doc is not None:
                    # The user has this very version open: export it, but never close it.
                    if user_doc.isModified:
                        raise RuntimeError(
                            lifeboat.i18n.english(
                                tr(
                                    "open in Fusion with unsaved changes: save or close it, "
                                    "then Retry"
                                )
                            )
                        )
                    written, notes = self.export_open(
                        user_doc, data_file, folder, task, keys, lambda s: self.step(label, s), True
                    )
                    user_doc = None
                else:
                    hidden = bool(self.settings()["open_hidden"]) and kind(task["ext"]) == "design"
                    if hidden and "f3d" in keys and self.may_ask_autodesk():
                        hidden = not all(cloud_links(data_file))  # see NeedsWindow
                    try:
                        written, notes = self.open_and_export(
                            data_file, folder, task, keys, label, visible=not hidden
                        )
                    except NeedsWindow:
                        self.step_written, self.step_key = [], None
                        written, notes = self.open_and_export(
                            data_file, folder, task, keys, label, visible=True
                        )
                    except Exception:
                        if not hidden or self.trace.growth_mb() > RETRY_MAX_GROWTH_MB:
                            # A design that already made Fusion grow this much (a corrupt
                            # one took 18 GB) is not opened a second time.
                            raise
                        # Some designs may need a window to export: try once more with one.
                        self.log("WARN", label, lifeboat.i18n.join(
                            tr("export in the background failed, trying again with a window:"),
                            lifeboat.i18n.again(last_line())))  # fmt: skip
                        written, notes = self.open_and_export(
                            data_file, folder, task, keys, label, visible=True
                        )
                        notes.append(tr("(with window)"))
            if self.held:
                self.journal.hold(task, written)
            elif self.asked:  # its .f3z arrives later: poll_cloud() finishes the task
                self.journal.progress(task, written, CLOUD_STEP)
                self.cloud.append({**self.asked, "task": task, "label": label, "notes": notes})
            else:
                self.journal.finish(task, written)
            if "step" in written:
                self.journal.mark_step_full(task)
            self.failures_in_a_row = 0
            ok = True
            if (
                task["version"] == task["latest"]
                and lifeboat.policy.own_folder(task["ext"])
                and self.settings()["previews"]
            ):
                self.previews.request(data_file, folder, label)
        except Exception:
            self.asked = None
            self.journal.fail(task, last_line(), written)
            self.failures_in_a_row += 1
            ok, error = False, last_line()
        finally:
            data_file = None
            self.current = None
            self.current_task = None
            waiting, self.asked = self.asked, None
            gc.collect()  # drop Python's references to the closed document now
            adsk.doEvents()
            self.trace.segment("close")
        memory = self.trace.summary()
        self.add_memory_stats(self.trace)
        self.files_this_session += 1
        if self.files_this_session == 1:
            run = self.journal.get("run") or {}
            if run.get("auto_resumes"):
                self.journal.set("run", {**run, "auto_resumes": 0})
        detail = lifeboat.i18n.join(*notes) if ok else lifeboat.i18n.again(error)
        if memory:  # for the log only
            detail = lifeboat.i18n.both(detail, f"{lifeboat.i18n.english(detail)}  [{memory}]")
        if waiting:
            detail = lifeboat.i18n.join(detail, tr("(.f3z with its linked designs: requested)"))
        self.log("WAIT" if waiting else "OK" if ok else "FAIL", label, detail)

        limit = self.settings()["max_failures_in_a_row"]
        if self.failures_in_a_row >= limit and lifeboat.journal.is_download_error(error):
            return self.need_restart(
                tr(
                    "Fusion could not download the last {n} files: it has probably lost its "
                    "connection to Autodesk. Check your internet connection, then close Fusion "
                    "(File > Exit) and start it again: the backup continues by itself, and these "
                    "files are tried again at the end.",
                    n=limit,
                )
            )
        if self.failures_in_a_row >= limit:
            return self.pause(
                tr(
                    "Paused: {n} files failed in a row. Check that Fusion is online and signed "
                    "in, then Resume.",
                    n=limit,
                )
            )
        self.publish()
        self.schedule(float(self.settings()["pause"]))

    def step(self, label, step):
        """A new export step starts, so the one before it is written. Both are committed to
        the journal: if Fusion dies during this step, what is already written is kept and
        this step is given up, instead of hanging on it again."""
        key = STEP_KEYS.get(step)
        task = getattr(self, "current_task", None)
        if task and key and self.journal:
            if self.step_key and self.step_key not in self.step_written:
                self.step_written.append(self.step_key)
            self.step_key = key
            try:
                self.journal.progress(task, self.step_written, key)
            except Exception:
                self.log("WARN", label, lifeboat.i18n.join(tr("journal:"), last_line()))
        if self.current:
            self.current["step"] = step
        self.message = tr("{file}: writing {step}", file=label, step=tr(step))
        self.publish(throttle=True)
        adsk.doEvents()

    def second_pass(self):
        """Before finishing, once per run: try the files Fusion could not download again."""
        run = self.journal.get("run") or {}
        if run.get("second_pass"):
            return False
        self.journal.set("run", {**run, "second_pass": True})
        count = self.journal.retry_downloads(self.plan)
        if not count:
            return False
        self.log("RUN", tr("retry"), tr("{n} files Fusion could not download", n=count))
        self.failures_in_a_row = 0
        self.publish()
        self.schedule(1.0)
        return True

    def finish_run(self):
        counts = self.journal.counts(self.plan)
        started = (self.journal.get("run") or {}).get("started") or 0
        older = self.journal.failed_before(self.plan, started)
        self.journal.set("run", {**(self.journal.get("run") or {}), "state": "finished"})
        self.save(active_root=None)
        self.mode = "idle"
        took = lbstatus.format_elapsed(time.time() - (self.run_started or time.time()))
        partial = sum(1 for p in self.journal.problems(self.plan) if p["kind"] == "partial")
        problems = counts["failed"] + counts["quarantined"] + partial
        text = tr(
            "Backup finished in {took}: {saved} saved, {failed} failed, {quarantined} in "
            "quarantine.",
            took=took,
            saved=counts["done"],
            failed=counts["failed"] - older,
            quarantined=counts["quarantined"],
        )
        if partial:
            text = join(
                text, tr("{n} saved only in part (Fusion stopped on one format).", n=partial)
            )
        if older:
            text = join(
                text, tr("{n} had already failed before and were not tried again.", n=older)
            )
        if problems:
            text = join(text, tr("See the list of problems below: Retry or Skip each."))
        self.outcome = {"kind": "run", "ok": not problems, "text": text,
                        "time": time.strftime("%H:%M")}  # fmt: skip
        self.journal.set("outcome", self.outcome)
        self.message = text
        self.log("RUN", tr("finished"), text)
        self.install_viewer()
        self.publish()
        if self.previews.pending:
            self.schedule(1.0)

    def retry(self, keys=None):
        """keys: [[file_id, version], ...] for some files; None = every problem listed."""
        self.need_root()
        if not self.plan:
            raise UserError(tr("No backup to retry yet."))
        self.journal.retry(self.plan, keys)
        self.log(
            "RUN",
            tr("retry"),
            tr("all problems") if keys is None else tr("{n} file(s)", n=len(keys)),
        )
        self.publish()

    def old_steps(self):
        """How many STEP files an older version wrote without the hidden bodies."""
        s = self.settings()
        return len(self.journal.old_steps(wanted_for(profile_formats(s["profile"], s["custom"]))))

    def redo_steps(self):
        self.need_root()
        if self.mode != "idle":
            raise UserError(tr("Pause or stop first."))
        s = self.settings()
        fmt = profile_formats(s["profile"], s["custom"])
        count = self.journal.redo_steps(wanted_for(fmt))
        if not count:
            raise UserError(tr("No STEP file to write again: all are up to date."))
        self.log("RUN", "STEP", tr("{n} STEP files to write again", n=count))
        self.start_run()

    def cancel_steps(self):
        """Give up writing the STEP files again: the older ones, still on disk, count again."""
        self.need_root()
        if self.mode in ("paused", "restart", "countdown"):
            self.stop_run()
        if self.mode != "idle":
            raise UserError(tr("Pause or stop first."))

        def exists(rel_folder, name):
            return output_exists(os.path.join(self.root, rel_folder), name, "step")

        count = self.journal.cancel_steps(exists)
        self.journal.set("steps_later", True)
        self.message = tr("{n} STEP files stay as they were.", n=count)
        self.log("RUN", "STEP", self.message)
        self.publish()

    def skip(self, keys, undo=False):
        """Skip: never export these file versions again (what is written stays). Undo puts
        them back for the next Start or Resume."""
        self.need_root()
        if self.mode in ("running", "scanning", "previews"):
            raise UserError(tr("Pause first."))
        if undo:
            self.journal.unskip(keys)
        else:
            self.journal.skip(keys)
        self.log("RUN", tr("undo skip") if undo else tr("skip"), tr("{n} file(s)", n=len(keys)))
        self.publish()

    # --- reporting ----------------------------------------------------------------

    def status(self):
        counts = self.journal.counts(self.plan) if (self.journal and self.plan) else {}
        if self.mode == "idle" and self.journal and self.journal.get("scanned_at"):
            counts = self.expected()  # what Start would do now, not what the last run did
        phase = self.mode
        if self.mode == "scanning":
            c = self.scan_counts
            counts = {}
            found = tr("{folders} folders, {files} files found so far", **c)
            message = f"{self.message} · {found}"
        else:
            message = self.message
        spt = self.journal.seconds_per_task(self.plan, self.run_started) if self.plan else None
        if self.mode == "scanning":
            started = self.scan_started
        elif self.mode == "previews":
            started = self.previews.started
        else:
            started = self.run_started
        status = lbstatus.build(
            phase=phase,
            root=self.root,
            counts=counts,
            current=self.current,
            message=message,
            seconds_per_task=spt,
            pause=float(self.settings()["pause"]),
            started=started,
            fusion_version=getattr(self.app, "version", None),
            recent=self.recent[:15],
            outcome=self.outcome,
            scan=dict(self.scan_counts) if self.mode == "scanning" else None,
            memory_by_step=self.memory_by_step or None,
            countdown_until=self.countdown_until if self.mode == "countdown" else None,
            addin_version=installed_version(),
        )
        status["language"] = lifeboat.i18n.current()  # for the window outside Fusion
        pace = self.journal.pace(self.run_started) if self.mode == "running" else (None, 0)
        status["last_saved"], status["saved_hour"] = pace
        status["held"] = self.journal.held() if self.journal else 0
        idle = self.mode == "idle" and self.journal and self.journal.get("scanned_at")
        status["old_steps"] = self.old_steps() if idle else 0
        busy = self.mode in ("running", "scanning", "previews")
        status["steps_pending"] = self.journal.pending_steps() if self.journal and not busy else 0
        status["steps_later"] = bool(self.journal and self.journal.get("steps_later"))
        if self.mode == "previews":
            p = self.previews
            done = p.counts["saved"] + p.counts["none"]
            status.update(total=p.total, finished=done, previews={"total": p.total, **p.counts})
        return status

    _last_publish = 0.0

    def publish(self, throttle=False):
        """status.json + the panel. throttle: at most twice a second (inventory, steps)."""
        now = time.time()
        if throttle and now - self._last_publish < 0.5:
            return
        self._last_publish = now
        if not self.root:
            return
        data = self.status()
        try:
            path = meta_path(self.root, lbstatus.STATUS_FILE)
            lbstatus.write_atomic(path, data)
            lbstatus.write_atomic(
                lbstatus.pointer_path(),
                {"root": self.root, "status": path, "pid": os.getpid(), "updated": now},
            )
        except OSError:
            pass
        data["problems"] = self.journal.problems(self.plan) if self.plan else []
        self.send("progress", data)

    def fusion_language(self):
        """Fusion's own user interface language as a code ('en' when unknown)."""
        user_language = self.app.preferences.generalPreferences.userLanguage
        return lifeboat.i18n.from_fusion(user_language, getattr(adsk.core, "UserLanguages", None))

    def apply_language(self):
        """Use the language of the settings, or Fusion's when it is 'auto'."""
        setting = self.settings().get("language", "auto")
        return lifeboat.i18n.set_language(lifeboat.i18n.resolve(setting, self.fusion_language))

    def snapshot(self):
        """Everything the panel shows, sent when it loads and after an inventory."""
        s = self.settings()
        lang = lifeboat.i18n.current()
        data = {
            "root": self.root,
            "mode": self.mode,
            "settings": {k: s[k] for k in DEFAULTS},
            "profiles": [[k, tr(label)] for k, label, _ in PROFILES],
            "formats": [[k, tr(label), d] for k, label, d, _ in FORMATS],
            "language": lang,
            "languages": lifeboat.i18n.LANGUAGES,
            "fusion_language": lifeboat.i18n.resolve("auto", self.fusion_language),
            "strings": lifeboat.i18n.catalog(lang),
            "tree": [],
            "policy": lifeboat.policy.DEFAULT_POLICY,
            "overrides": {},
            "scanned_at": None,
            "version": installed_version(),
            "mac": sys.platform == "darwin",
            "missing_root": self.missing_root,
        }
        if self.journal:
            data.update(
                tree=self.journal.tree(),
                policy=self.journal.global_policy(),
                overrides=self.journal.overrides(),
                scanned_at=self.journal.get("scanned_at"),
            )
            data["status"] = self.status()
            data["status"]["problems"] = self.journal.problems(self.plan) if self.plan else []
        return data

    # --- panel --------------------------------------------------------------------

    def show_palette(self):
        ui = self.app.userInterface
        palette = ui.palettes.itemById(PALETTE_ID)
        if not palette:
            self.ready = False
            width, height = self.panel_size(self.settings().get("panel_size", "normal"))
            palette = ui.palettes.add(
                PALETTE_ID, "Fusion Lifeboat", file_url(PALETTE_HTML), True, True, True, width,
                height,
            )  # fmt: skip
            handler = PaletteHandler()
            palette.incomingFromHTML.add(handler)
            handlers.append(handler)
        palette.isVisible = True
        self.keep_on_screen(palette)  # the button in Fusion's toolbar brings a lost panel back

    def screen_area(self):
        """(left, top, width, height) a window can use, told by the panel's page. Mac only: on
        Windows the page and Fusion do not count in the same pixels, and the size presets fit."""
        area = self.settings().get("screen") if sys.platform == "darwin" else None
        if not isinstance(area, dict):
            return None
        try:
            left, top, width, height = (int(area[k]) for k in ("left", "top", "width", "height"))
        except (KeyError, TypeError, ValueError):
            return None
        return (left, top, width, height) if width > 300 and height > 300 else None

    def keep_on_screen(self, palette):
        """Move the panel back when its title bar is above the screen (macOS then gives no way
        to grab it) or its bottom below it."""
        area = self.screen_area()
        if not area:
            return
        left, top, width, height = area
        try:
            x = min(max(palette.left, left), max(left, left + width - palette.width))
            y = min(max(palette.top, top), max(top, top + height - palette.height))
            if (x, y) != (palette.left, palette.top):
                palette.setPosition(int(x), int(y))
        except Exception:
            self.log("WARN", tr("panel"), last_line())

    def panel_size(self, name):
        """(width, height) of a size preset; height 0 = nearly the height of Fusion's window."""
        width, height = PANEL_SIZES.get(name, PANEL_SIZES["normal"])
        if not height:
            try:
                height = max(600, int(self.app.activeViewport.height) + 60)
            except Exception:
                height = 1000
        area = self.screen_area()
        if area:
            width, height = min(width, area[2] - 40), min(height, area[3] - 60)
        return width, height

    def resize_panel(self, name):
        if name not in PANEL_SIZES:
            raise UserError(tr("Unknown panel size."))
        palette = self.app.userInterface.palettes.itemById(PALETTE_ID)
        if palette:
            self.set_panel_size(palette, *self.panel_size(name))
            self.keep_on_screen(palette)
        self.save(panel_size=name)

    def set_panel_size(self, palette, width, height):
        """Ask Fusion for this size. Its own limits can be narrower than ours (seen on macOS:
        "The width cannot be less than minimum width or greater than maximum width"): lift
        them, else take the largest size it accepts."""
        if not hasattr(palette, "setSize"):
            palette.width, palette.height = width, height
            return
        for limit in ("setMinimumSize", "setMaximumSize"):
            try:
                getattr(palette, limit)(0, 0)  # 0 = no limit
            except Exception:  # noqa: S110  # then the attempts below find what fits
                pass
        for w in (width, 640, 600, 560, 520, 480, 440, 400):
            for h in (height, 760, 620):
                if w <= width and h <= height:
                    try:
                        palette.setSize(w, h)
                        return
                    except RuntimeError:
                        continue

    def send(self, action, data):
        if not self.ready:
            return
        palette = self.app.userInterface.palettes.itemById(PALETTE_ID)
        if palette:
            try:
                palette.sendInfoToHTML(action, json.dumps(data))
            except Exception:
                pass

    def handle(self, action, data):
        """Requests from the panel. Returns what the page gets back."""
        if sys.platform == "darwin" and isinstance(data.get("screen"), dict):
            if data["screen"] != self.settings().get("screen"):
                self.save(screen=data["screen"])
        if action == "ready":
            self.ready = True
            palette = self.app.userInterface.palettes.itemById(PALETTE_ID)
            if palette and self.screen_area():  # it may have opened taller than the screen
                name = self.settings().get("panel_size", "normal")
                if palette.height > self.screen_area()[3]:
                    self.set_panel_size(palette, *self.panel_size(name))
                self.keep_on_screen(palette)
            if not self.journal:
                root = self.settings().get("root")
                if root and os.path.isdir(root):
                    self.open_root(root)
                elif root:
                    self.missing_root = root  # moved, renamed, or a disk not plugged in
            if self.journal and self.mode == "idle":
                self.start_archive_check()
            return self.snapshot()
        if action == "choose_root":
            dlg = self.app.userInterface.createFolderDialog()
            dlg.title = tr("Target folder for the backup")
            if self.root and os.path.isdir(self.root):
                dlg.initialDirectory = self.root
            if dlg.showDialog() == adsk.core.DialogResults.DialogOK:
                if self.mode in ("scanning", "running", "restart", "countdown", "previews"):
                    raise UserError(tr("Pause or stop first."))
                found = os.path.exists(meta_path_only(dlg.folder, JOURNAL_FILE))
                self.missing_root = None
                self.open_root(dlg.folder)
                if found:
                    done = self.journal.db.execute(
                        "SELECT COUNT(*) FROM tasks WHERE state = 'done'"
                    ).fetchone()[0]
                    self.log(
                        "ROOT",
                        tr("existing backup found"),
                        tr("{n} versions already saved", n=done),
                    )
                    self.message = tr(
                        "Existing backup found here: {n} versions already saved. It continues "
                        "from here; nothing is exported again.",
                        n=done,
                    )
                    self.outcome = {"kind": "root", "ok": True, "text": self.message,
                                    "time": time.strftime("%H:%M")}  # fmt: skip
                    self.publish()
            return self.snapshot()
        if action == "report":
            return self.make_report(bool(data.get("hide_names", True)))
        if action == "open_link":
            url = LINKS.get(data.get("link"))
            if not url:
                raise UserError(tr("Unknown link."))
            open_in_system(url)
            return {"ok": True}
        if action == "panel_size":
            self.resize_panel(data.get("size"))
            return {"ok": True}
        if action == "open_monitor":
            self.open_monitor(tab=data.get("tab") or "")
            return {"ok": True}
        if action == "open_root":
            if self.root:
                open_in_system(self.root)
            return {}
        if action == "previews":
            self.start_previews()
        elif action == "scan":
            self.start_scan()
        elif action == "check":
            self.need_root()
            self.journal.set_checked(data.get("ids", []), bool(data.get("checked")))
        elif action == "policy":
            self.need_root()
            pol = data.get("policy")
            if data.get("project_id"):
                self.journal.set_override(data["project_id"], pol)  # None = follow global
            else:
                self.journal.set_global_policy(pol)
        elif action == "settings":
            allowed = {k: v for k, v in data.items() if k in DEFAULTS}
            if "pause" in allowed:
                allowed["pause"] = min(60.0, max(0.0, float(allowed["pause"])))
            if "max_crashes" in allowed:
                allowed["max_crashes"] = min(10, max(1, int(allowed["max_crashes"])))
            if "max_fusion_gb" in allowed:
                allowed["max_fusion_gb"] = min(1024.0, max(0.0, float(allowed["max_fusion_gb"])))
            if "min_free_gb" in allowed:
                allowed["min_free_gb"] = min(1000.0, max(0.0, float(allowed["min_free_gb"])))
            if "max_failures_in_a_row" in allowed:
                allowed["max_failures_in_a_row"] = min(
                    100, max(1, int(allowed["max_failures_in_a_row"]))
                )
            self.save(**allowed)
            if "language" in allowed:
                self.apply_language()
                return self.snapshot()  # the panel translates itself again
        elif action == "start":
            self.start_run()
        elif action == "fetch_linked":
            self.fetch_linked()
        elif action == "redo_steps":
            self.redo_steps()
        elif action == "cancel_steps":
            self.cancel_steps()
        elif action == "steps_later":  # the button in Tools stays
            self.need_root()
            self.journal.set("steps_later", True)
            self.publish()
        elif action == "pause":
            self.pause()
        elif action == "dont_resume":
            self.pause(tr("Not resumed. Press Resume whenever you want to continue."))
        elif action == "resume":
            self.resume()
        elif action == "stop":
            self.stop_run()
        elif action == "retry":
            self.retry(data.get("keys"))
        elif action in ("skip", "unskip"):
            self.skip(data.get("keys") or [], undo=action == "unskip")
        else:
            return {}
        if action in ("check", "policy", "settings") and self.mode == "idle" and self.journal:
            self.publish()  # another number of files to back up
        return {"ok": True, "mode": self.mode, "message": self.message}


class Previews:
    """Design thumbnails from the cloud, saved as preview.png (and the folder icon) in each
    design's folder: see lifeboat/thumbs.py.

    DataFile.thumbnail (Fusion of November 2025 and later) only STARTS a download and returns
    a future; poll() saves the pictures that arrived. Nothing here waits, so Fusion never
    freezes for a thumbnail."""

    def __init__(self, engine):
        self.engine = engine
        self.supported = True
        self.reset()

    def reset(self):
        self.pending = []  # [future, folder, label, asked at]
        self.queue = []  # journal rows still to ask for ("Repair missing previews")
        self.total = 0
        self.started = None
        self.counts = {"saved": 0, "none": 0}

    def begin(self, rows):
        self.reset()
        self.queue = list(rows)
        self.total = len(rows)
        self.started = time.time()

    def request(self, data_file, folder, label):
        """Ask Fusion for the thumbnail of a cloud file. False if it cannot."""
        if not self.supported:
            return False
        try:
            future = data_file.thumbnail
        except AttributeError:
            self.supported = False
            self.engine.log("WARN", tr("previews"), tr("this Fusion version has no cloud previews"))
            return False
        if future is None:
            self.counts["none"] += 1
            return False
        self.pending.append([future, folder, label, time.time()])
        return True

    def poll(self):
        """Save the thumbnails that arrived; give up on the ones that take too long."""
        if not self.pending:
            return
        failed_state = getattr(getattr(adsk.core, "FutureStates", None), "FailedFutureState", -1)
        waiting = []
        for item in self.pending:
            future, folder, label, asked = item
            try:
                data = future.dataObject
                if data:
                    self.save(folder, data)
                    self.counts["saved"] += 1
                    continue
                if future.state == failed_state:
                    raise RuntimeError(
                        lifeboat.i18n.english(tr("no preview in the cloud for this file"))
                    )
                if time.time() - asked > PREVIEW_TIMEOUT:
                    raise RuntimeError(lifeboat.i18n.english(tr("no answer from the cloud")))
                waiting.append(item)
            except Exception:
                self.counts["none"] += 1
                self.engine.log(
                    "PREVIEW",
                    label,
                    lifeboat.i18n.join(tr("no preview:"), lifeboat.i18n.again(last_line())),
                )
        self.pending = waiting

    def save(self, folder, data):
        import base64

        png = base64.b64decode(data.getAsBase64String())
        lbthumbs.save_preview(folder, png)
        # Folder icons are a Windows Explorer mechanism (desktop.ini): nothing to do on a Mac.
        if self.engine.settings()["folder_icons"] and sys.platform != "darwin":
            try:
                lbthumbs.set_folder_icon(folder)
            except (OSError, ValueError):
                self.engine.log("WARN", folder, lifeboat.i18n.join(tr("folder icon:"), last_line()))


def open_in_system(target):
    """Open a folder or a web page the way a double-click would."""
    if sys.platform == "win32":
        os.startfile(target)  # noqa: S606
    elif sys.platform == "darwin":
        import subprocess

        subprocess.Popen(["/usr/bin/open", target], env=clean_env())  # noqa: S603
    elif target.startswith("https://"):
        import webbrowser

        webbrowser.open(target)


def reveal(path):
    """Show a file, selected, in the Explorer or the Finder."""
    import subprocess

    if sys.platform == "win32":
        subprocess.Popen(["explorer.exe", "/select,", path])  # noqa: S603, S607
    elif sys.platform == "darwin":
        subprocess.Popen(["/usr/bin/open", "-R", path], env=clean_env())  # noqa: S603


def clean_env():
    """The environment for a program started from Fusion, without the library and Python
    paths Fusion sets for itself."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("DYLD_", "PYTHON", "QT"))}


def write_if_changed(path, data):
    """Write bytes unless the file already holds them. Returns True if written."""
    try:
        with open(path, "rb") as f:
            if f.read() == data:
                return False
    except OSError:
        pass
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)
    return True


def viewer_files():
    """(files of the viewer for this system, its launcher's name, the launcher's bytes)"""
    if sys.platform == "darwin":
        text = mac_launcher_text().encode("utf-8")
        return [MAC_VIEWER_NAME, MAC_VIEWER_PAGE], MAC_VIEWER_LAUNCHER, text
    return [VIEWER_NAME], VIEWER_LAUNCHER, viewer_launcher_text().encode("ascii")


def install_viewer(root):
    """Copy the viewer into <root>/.fusion-lifeboat/viewer/ and write the launcher at the
    root. Written by the add-in itself, so the system does not see them as downloaded files
    and runs them without asking. Only rewritten when the add-in brings a newer viewer."""
    names, launcher_name, launcher_data = viewer_files()
    sources = [os.path.join(MONITOR_DIR, name) for name in names]
    if not all(os.path.exists(src) for src in sources):
        return
    folder = os.path.join(root, META_DIR, VIEWER_DIR)
    os.makedirs(folder, exist_ok=True)
    # The translations the window reads (same catalogs as the panel).
    copies = [(src, os.path.join(folder, os.path.basename(src))) for src in sources]
    src_i18n = lifeboat.i18n.I18N_DIR
    if os.path.isdir(src_i18n):
        dst_i18n = os.path.join(folder, "i18n")
        os.makedirs(dst_i18n, exist_ok=True)
        copies += [
            (os.path.join(src_i18n, name), os.path.join(dst_i18n, name))
            for name in sorted(os.listdir(src_i18n))
            if name.endswith(".json")
        ]
    for src, dst in copies:
        with open(src, "rb") as f:
            write_if_changed(dst, f.read())
    launcher = os.path.join(root, launcher_name)
    write_if_changed(launcher, launcher_data)
    if sys.platform == "darwin" and not os.access(launcher, os.X_OK):
        os.chmod(launcher, 0o755)  # noqa: S103  # the Finder runs it on a double-click


def mac_launcher_text():
    """The double-click launcher at the root of a backup made on a Mac. It finds everything
    from its own place, so it keeps working when the backup is moved."""
    return (
        "#!/bin/sh\n"
        "# Fusion Lifeboat Viewer: browse this backup (works without Fusion or an Autodesk\n"
        "# account) and follow a running backup. Free software, GPL-3.0. Not affiliated with\n"
        "# Autodesk.\n"
        'here=$(cd "$(dirname "$0")" && pwd)\n'
        f'viewer="$here/{META_DIR}/{VIEWER_DIR}"\n'
        'log="$HOME/Library/Application Support/FusionLifeboat"\n'
        'mkdir -p "$log"\n'
        f'nohup /usr/bin/osascript -l JavaScript "$viewer/{MAC_VIEWER_NAME}" "$viewer" "$here" '
        'catalog >"$log/window.log" 2>&1 </dev/null &\n'
        'echo "Fusion Lifeboat Viewer is opening. You can close this Terminal window."\n'
    )


def viewer_launcher_text():
    """The double-click launcher at the root of a backup. %~dp0 = the backup's folder, so it
    keeps working when the backup is moved to another disk or PC."""
    script = "%~dp0" + META_DIR + "\\" + VIEWER_DIR + "\\" + VIEWER_NAME
    return (
        "@echo off\r\n"
        "rem Fusion Lifeboat Viewer: browse this backup (works without Fusion or an Autodesk\r\n"
        "rem account) and follow a running backup. Free software, GPL-3.0. Not affiliated with\r\n"
        "rem Autodesk.\r\n"
        'start "" powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File '
        f'"{script}" -Root "%~dp0." -Tab catalog\r\n'
    )


def file_url(path):
    """A proper file:/// URL for a local path. Fusion's browser does not accept a bare Windows
    path: C:\\Users\\... became file:///C:/%5CUsers%5C... and the panel stayed empty."""
    if re.match(r"^[A-Za-z]:[\\/]", path) or "\\" in path:
        return pathlib.PureWindowsPath(path).as_uri()
    return pathlib.PurePosixPath(path).as_uri()


class MemoryTrace:
    """Fusion's committed memory before and after each step of one file (open, archive,
    STEP, sketch DXF, close), to find out what makes Fusion grow. Silent where memory cannot
    be measured."""

    def __init__(self):
        self.last = self.measure()
        self.start = self.last
        self.current = None
        self.deltas = []

    @staticmethod
    def measure():
        mem = lbstatus.process_memory()
        return mem.get("private_mb") if mem else None

    def segment(self, name):
        now = self.measure()
        if name and now is not None and self.last is not None:
            self.deltas.append((name, now - self.last))
        self.last = now

    def growth_mb(self):
        now = self.measure()
        if now is None or self.start is None:
            return 0
        return now - self.start

    def summary(self):
        if self.start is None or self.last is None:
            return ""
        parts = ", ".join(f"{n} {d:+d}" for n, d in self.deltas)
        return f"mem {self.last - self.start:+d} MB: {parts}"


def monitor_running():
    """A monitor window is open: it writes its process id next to the settings."""
    if MAC_WINDOW is not None:
        MAC_WINDOW.poll()  # a closed child stays in the process table until it is asked for
    pid_file = os.path.join(os.path.dirname(lbstatus.pointer_path()), "monitor.pid")
    try:
        with open(pid_file, encoding="ascii") as f:
            return lbstatus.pid_alive(int(f.read().strip() or 0))
    except (OSError, ValueError):
        return False


def unblock_monitor_files():
    """Files downloaded from the internet carry a hidden 'Zone.Identifier' mark that makes
    Windows ask before running them. The monitor scripts are part of this add-in, which the
    user installed on purpose: remove the mark, like Windows' own Unblock-File does."""
    for name in os.listdir(MONITOR_DIR):
        try:
            os.remove(os.path.join(MONITOR_DIR, name) + ":Zone.Identifier")
        except OSError:
            pass  # no mark, or not an NTFS disk


MAC_WINDOW = None  # the window's process, when this Fusion started it


def mac_window_log():
    return os.path.join(os.path.dirname(lbstatus.pointer_path()), "window.log")


def launch_mac_monitor(root=None, tab=""):
    """The macOS window: osascript (part of macOS) runs the viewer in its own session, so it
    outlives Fusion."""
    script = os.path.join(MONITOR_DIR, MAC_VIEWER_NAME)
    if not os.path.exists(script):
        return tr("Monitor script not found: {path}", path=script)
    import subprocess

    args = [
        "/usr/bin/osascript", "-l", "JavaScript", script, MONITOR_DIR, root or "",
        tab or "backup",
    ]  # fmt: skip
    global MAC_WINDOW
    os.makedirs(os.path.dirname(mac_window_log()), exist_ok=True)
    with open(mac_window_log(), "wb") as log:  # its errors, for problem reports
        MAC_WINDOW = subprocess.Popen(  # noqa: S603
            args, env=clean_env(), start_new_session=True, close_fds=True,
            stdin=subprocess.DEVNULL, stdout=log, stderr=log,
        )  # fmt: skip
    return None


def launch_monitor(root=None, tab=""):
    """Open the viewer window as its own process, so it keeps running when Fusion freezes or
    crashes. No console window: only its own window appears. Returns an error text, or None."""
    if sys.platform == "darwin":
        return launch_mac_monitor(root, tab)
    if sys.platform != "win32":
        return tr("The monitor window is for Windows and macOS.")
    if not os.path.exists(MONITOR_SCRIPT):
        return tr("Monitor script not found: {path}", path=MONITOR_SCRIPT)
    import subprocess

    unblock_monitor_files()
    args = [
        "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
        "-File", MONITOR_SCRIPT,
    ]  # fmt: skip
    if root:
        args += ["-Root", root]
    if tab:
        args += ["-Tab", tab]
    no_console = 0x08000000  # CREATE_NO_WINDOW
    flags = no_console | subprocess.CREATE_NEW_PROCESS_GROUP
    breakaway = 0x01000000  # CREATE_BREAKAWAY_FROM_JOB: survive Fusion closing or crashing
    try:
        subprocess.Popen(args, creationflags=flags | breakaway, close_fds=True)  # noqa: S603
    except OSError:  # Fusion's job does not allow breaking away: start it inside then
        subprocess.Popen(args, creationflags=flags, close_fds=True)  # noqa: S603
    return None


class UserError(Exception):
    """A problem the user can fix; shown in the panel as is."""


def last_line():
    lines = traceback.format_exc().strip().splitlines()
    return lines[-1] if lines else ""


ENGINE = None


def engine():
    global ENGINE
    if ENGINE is None:
        ENGINE = Engine()
    return ENGINE


class PaletteHandler(adsk.core.HTMLEventHandler):
    def notify(self, args):
        html_args = adsk.core.HTMLEventArgs.cast(args)
        try:
            data = json.loads(html_args.data) if html_args.data else {}
        except ValueError:
            data = {}
        try:
            result = engine().handle(html_args.action, data if isinstance(data, dict) else {})
        except UserError as e:
            result = {"error": str(e)}
        except Exception:
            result = {"error": last_line()}
            engine().log("ERROR", "panel " + str(html_args.action), traceback.format_exc())
        html_args.returnData = json.dumps(result)


class TickHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        engine().on_tick()


class ResumeHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        app = adsk.core.Application.get()
        if not getattr(app, "isStartupComplete", True):
            fire_later(10, RESUME_EVENT_ID)  # Fusion is still loading
            return
        try:
            engine().resume_after_restart()
        except Exception:
            engine().log("ERROR", "resume after restart", traceback.format_exc())


class ShowPaletteHandler(adsk.core.CommandCreatedEventHandler):
    """The toolbar button only opens the panel."""

    def notify(self, args):
        try:
            engine().show_palette()
        except Exception:
            adsk.core.Application.get().userInterface.messageBox(
                tr("Fusion Lifeboat could not open its panel:") + "\n" + traceback.format_exc()
            )


# --- add-in start and stop -----------------------------------------------------------


def register_event(app, event_id, handler):
    try:
        app.unregisterCustomEvent(event_id)  # leftover from a crashed session
    except Exception:
        pass
    app.registerCustomEvent(event_id).add(handler)
    handlers.append(handler)


def tooltip():
    """The text under the button's name in Fusion's toolbar, in the user's language."""
    try:
        engine().apply_language()
    except Exception:  # noqa: S110  # English then
        pass
    return tr(
        "Back up your Fusion projects to disk: inventory, selection, versions, and a backup that "
        "survives crashes. Not affiliated with Autodesk."
    )


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        register_event(app, TICK_EVENT_ID, TickHandler())
        register_event(app, RESUME_EVENT_ID, ResumeHandler())
        register_event(app, UPDATE_EVENT_ID, UpdateHandler())
        cmd_def = ui.commandDefinitions.itemById(CMD_ID)
        if not cmd_def:
            cmd_def = ui.commandDefinitions.addButtonDefinition(
                CMD_ID,
                "Fusion Lifeboat",
                str(tooltip()),
                os.path.join(ADDIN_DIR, "resources"),
            )
        on_created = ShowPaletteHandler()
        cmd_def.commandCreated.add(on_created)
        handlers.append(on_created)
        for panel in addin_panels(ui):
            if not panel.controls.itemById(CMD_ID):
                control = panel.controls.addCommand(cmd_def)
                control.isPromotedByDefault = True
                control.isPromoted = True
        settings = {**DEFAULTS, **load_settings()}
        if settings.get("active_root") and settings.get("auto_resume"):
            fire_later(RESUME_DELAY, RESUME_EVENT_ID)
        check_in_background()
    except Exception:
        ui.messageBox(tr("Fusion Lifeboat failed to start:") + "\n" + traceback.format_exc())


def stop(context):
    global ENGINE
    app = adsk.core.Application.get()
    ui = app.userInterface
    if ENGINE is not None:
        if ENGINE.timer:
            ENGINE.timer.cancel()
        if ENGINE.journal:
            ENGINE.journal.close()
        ENGINE = None
    for event_id in (TICK_EVENT_ID, RESUME_EVENT_ID, UPDATE_EVENT_ID):
        try:
            app.unregisterCustomEvent(event_id)
        except Exception:
            pass
    palette = ui.palettes.itemById(PALETTE_ID)
    if palette:
        palette.deleteMe()
    for panel in addin_panels(ui):
        control = panel.controls.itemById(CMD_ID)
        if control:
            control.deleteMe()
    cmd_def = ui.commandDefinitions.itemById(CMD_ID)
    if cmd_def:
        cmd_def.deleteMe()
    handlers.clear()


# --- update check ----------------------------------------------------------------


def parse_version(text):
    """'v1.2.3' or '1.2.3' -> (1, 2, 3); None if it is not X.Y.Z."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", text.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def installed_version():
    return load_json(os.path.join(ADDIN_DIR, "FusionLifeboat.manifest"), {}).get("version", "0.0.0")


def is_newer(candidate, current):
    """A test build (1.2.3-test4, see scripts/test_zip.py) is older than the release 1.2.3."""
    base, test, _ = current.partition("-test")
    new, cur = parse_version(candidate), parse_version(base)
    return bool(new and cur and (new >= cur if test else new > cur))


def check_due(settings, now):
    """Whether to ask GitHub now: the check is on, and it never ran or the last one is a
    day old."""
    if not settings.get("update_check", True):
        return False
    last = settings.get("update_checked")
    return last is None or now - last >= CHECK_INTERVAL


def checksum_for(sums_text, filename):
    """SHA-256 for filename from a sha256sum-style SHA256SUMS file, or None."""
    for line in sums_text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == filename:
            return parts[0].lower()
    return None


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "fusion-lifeboat-addin"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def latest_release():
    """(version, notes, {asset name: url}) of the latest GitHub release."""
    data = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest"))
    assets = {a["name"]: a["browser_download_url"] for a in data.get("assets", [])}
    return data["tag_name"].lstrip("v"), data.get("body") or "", assets


def notes_for_language(body, lang):
    """The part of release notes in one language: the notes are written with
    <!-- lang:xx --> ... <!-- /lang --> blocks (scripts/release_notes.py). Falls back to
    English, then to the whole text; Markdown made readable in a message box."""
    blocks = dict(re.findall(r"<!-- lang:([\w-]+) -->(.*?)<!-- /lang -->", body or "", re.S))
    text = blocks.get(lang) or blocks.get("en") or body or ""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"^\s*[-*] ", "• ", text, flags=re.M)
    return text.replace("`", "").replace("**", "").strip()


def install_release(version, assets):
    """Download, verify and unpack the release zip over the add-in folder. settings.json
    stays. The new code runs after a Fusion restart."""
    zip_name = f"FusionLifeboat-{version}.zip"
    if zip_name not in assets or "SHA256SUMS" not in assets:
        raise RuntimeError(f"release {version} lacks {zip_name} or SHA256SUMS")
    expected = checksum_for(fetch(assets["SHA256SUMS"]).decode(), zip_name)
    payload = fetch(assets[zip_name], timeout=120)
    if not expected or hashlib.sha256(payload).hexdigest() != expected:
        raise RuntimeError("checksum mismatch, nothing installed")
    with tempfile.TemporaryDirectory() as tmp:
        zpath = os.path.join(tmp, zip_name)
        with open(zpath, "wb") as f:
            f.write(payload)
        with zipfile.ZipFile(zpath) as z:
            for member in z.namelist():  # no absolute paths or ../ in the archive
                if member.startswith("/") or ".." in member.split("/"):
                    raise RuntimeError(f"unsafe path in archive: {member}")
            z.extractall(tmp)
        src = os.path.join(tmp, "FusionLifeboat")
        manifest = load_json(os.path.join(src, "FusionLifeboat.manifest"), {})
        if manifest.get("version") != version:
            raise RuntimeError("archive does not hold the expected version")
        shutil.copytree(src, ADDIN_DIR, dirs_exist_ok=True)


def check_in_background():
    """Ask GitHub in a worker thread so Fusion's start is not delayed; the answer goes to the
    main thread through a custom event."""
    settings = load_settings()
    now = time.time()
    if not check_due(settings, now):
        return
    settings["update_checked"] = now
    save_settings(settings)

    def work():
        try:
            version, notes, assets = latest_release()
        except Exception:
            return  # offline or rate limited: try again tomorrow
        if is_newer(version, installed_version()) and version != settings.get("update_skip"):
            payload = json.dumps({"version": version, "notes": notes, "assets": assets})
            adsk.core.Application.get().fireCustomEvent(UPDATE_EVENT_ID, payload)

    threading.Thread(target=work, daemon=True).start()


class UpdateHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        ui = adsk.core.Application.get().userInterface
        try:
            info = json.loads(args.additionalInfo)
            version = info["version"]
            notes = notes_for_language(info["notes"], lifeboat.i18n.current())
            if len(notes) > 1200:
                notes = notes[:1200] + " ..."
            answer = ui.messageBox(
                tr(
                    "Fusion Lifeboat {version} is available (installed: {installed}).\n\n"
                    "{notes}\n\n"
                    "Yes = Install now (takes effect after restarting Fusion)\n"
                    "No = Later (asks again tomorrow)\n"
                    "Cancel = Skip this version",
                    version=version,
                    installed=installed_version(),
                    notes=notes,
                ),
                tr("Fusion Lifeboat update"),
                adsk.core.MessageBoxButtonTypes.YesNoCancelButtonType,
            )
            if answer == adsk.core.DialogResults.DialogCancel:
                settings = load_settings()
                settings["update_skip"] = version
                save_settings(settings)
            elif answer == adsk.core.DialogResults.DialogYes:
                install_release(version, info["assets"])
                ui.messageBox(
                    tr("Fusion Lifeboat {version} is installed. Restart Fusion to use it.",
                       version=version)
                )  # fmt: skip
        except Exception:
            ui.messageBox(tr("Update failed, nothing changed:") + "\n" + traceback.format_exc())


def is_addin_panel(panel_id):
    """Toolbar panels that hold Scripts and Add-Ins: one per workspace (Design, Drawing, ...),
    each with its own id, e.g. SolidScriptsAddinsPanel."""
    lower = panel_id.lower()
    return "scripts" in lower and "addin" in lower


def addin_panels(ui):
    panels = [p for p in items_of(ui.allToolbarPanels) if is_addin_panel(p.id)]
    try:  # record what this Fusion has, for bug reports
        with open(os.path.join(ADDIN_DIR, "panels.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(p.id for p in panels) + "\n")
    except OSError:
        pass
    return panels
