# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""The journal: one SQLite file in <target>/.fusion-lifeboat/ that holds the inventory, the
selection, the version policies and the state of every file version to export.

SQLite commits are atomic, so a crash of Fusion at any moment leaves the journal as it was
after the last finished step. The export marks a task `in_progress` and commits *before*
opening the document; a task still `in_progress` when the add-in starts again is the one that
was running when Fusion went down. It gets a crash counted and goes back to `todo`, or to
`quarantined` once it has crashed Fusion `max_crashes` times, so one bad design can never stop
the whole backup.

Task states: todo, in_progress, done, failed (an export error that Fusion survived; not
retried by a new run, only by retry()),
quarantined (crashed Fusion too often; only "retry" brings it back), skipped (no longer
selected).

Tree: hubs, projects and folders are nodes. A project node stands for its root folder too, so
files directly in a project have the project id as folder_id. `checked` is stored per node;
a file is selected when its folder (or project) node is checked.
"""

import json
import os
import sqlite3
import time

from . import policy as pol
from .i18n import again, tr

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS nodes (
    id TEXT PRIMARY KEY, parent_id TEXT, kind TEXT, name TEXT, rel_path TEXT,
    project_id TEXT, checked INTEGER DEFAULT 0, scan INTEGER, ord INTEGER
);
CREATE TABLE IF NOT EXISTS files (
    file_id TEXT PRIMARY KEY, folder_id TEXT, project_id TEXT, name TEXT, export_name TEXT,
    ext TEXT, latest INTEGER, scan INTEGER, ord INTEGER
);
CREATE TABLE IF NOT EXISTS policies (project_id TEXT PRIMARY KEY, mode TEXT, n INTEGER);
CREATE TABLE IF NOT EXISTS tasks (
    file_id TEXT, version INTEGER, latest INTEGER, rel_folder TEXT, export_name TEXT,
    ext TEXT, wanted TEXT, done TEXT DEFAULT '[]', state TEXT DEFAULT 'todo',
    crashes INTEGER DEFAULT 0, failures INTEGER DEFAULT 0, error TEXT,
    started REAL, finished REAL, seconds REAL, plan INTEGER, ord INTEGER,
    PRIMARY KEY (file_id, version)
);
CREATE INDEX IF NOT EXISTS tasks_plan_state ON tasks (plan, state);
"""

STATES = ("todo", "in_progress", "done", "failed", "quarantined", "skipped")
JOURNAL_FILE = "journal.sqlite"
# Columns added after the first release, created on journals that lack them:
#   step       format being written right now ('open' while opening): tells after a crash
#              what Fusion was doing
#   dropped    formats given up because Fusion stopped while writing them; the rest is kept
#   user_skip  1 = you chose Skip: never exported again, not listed as a problem
#   step_full  1 = the STEP file was written by 0.8.3 or later, hidden bodies included
MIGRATIONS = (
    ("step", "TEXT"),
    ("dropped", "TEXT DEFAULT '[]'"),
    ("user_skip", "INTEGER DEFAULT 0"),
    ("step_full", "INTEGER DEFAULT 0"),
)
CLOUD_STEP = "cloud"  # waiting for the .f3z Autodesk packs, the document is closed already
FORMAT_NAMES = {"f3d": "Fusion archive", "step": "STEP", "dxf": "sketch DXF", "pdf": "PDF",
                "dwg": "DWG", "orig": "download"}  # fmt: skip


def format_names(keys, translate=False):
    names = (FORMAT_NAMES.get(k, k) for k in keys)
    return ", ".join(tr(n) if translate else n for n in names)


def is_download_error(error):
    """Fusion could not fetch a file (error 3, whatever the language): most often its
    connection to the cloud, not the design. Trying again costs a few seconds."""
    error = str(error or "")
    return error.startswith("RuntimeError: 3 : ") or "the download failed" in error


def download_failed(row):
    nothing_written = not json.loads(row["done"] or "[]")
    return row["state"] == "failed" and nothing_written and is_download_error(row["error"])


class Journal:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA synchronous = FULL")
        self.db.executescript(SCHEMA)
        have = {r["name"] for r in self.db.execute("PRAGMA table_info(tasks)")}
        for name, kind in MIGRATIONS:
            if name not in have:
                self.db.execute(f"ALTER TABLE tasks ADD COLUMN {name} {kind}")
        self.db.commit()

    def close(self):
        self.db.close()

    # --- meta -------------------------------------------------------------------

    def get(self, key, default=None):
        row = self.db.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        if row is None:
            return default
        try:
            return json.loads(row["value"])
        except ValueError:
            return default

    def set(self, key, value):
        self.db.execute(
            "INSERT INTO meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, json.dumps(value)),
        )
        self.db.commit()

    # --- inventory --------------------------------------------------------------

    def begin_scan(self):
        """Start a new inventory pass; returns its number."""
        scan = int(self.get("scan", 0)) + 1
        self.set("scan", scan)
        self.set("scan_complete", False)
        return scan

    def add_node(self, node_id, parent_id, kind, name, rel_path, project_id, scan, ord_=0):
        """Insert or refresh a node. A node seen for the first time inherits the check mark
        of its parent, so a new subfolder of a ticked folder is backed up too."""
        row = self.db.execute("SELECT checked FROM nodes WHERE id = ?", (node_id,)).fetchone()
        if row is None:
            checked = 0
            if parent_id:
                parent = self.db.execute(
                    "SELECT checked FROM nodes WHERE id = ?", (parent_id,)
                ).fetchone()
                checked = parent["checked"] if parent else 0
            self.db.execute(
                "INSERT INTO nodes (id, parent_id, kind, name, rel_path, project_id, checked,"
                " scan, ord) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (node_id, parent_id, kind, name, rel_path, project_id, checked, scan, ord_),
            )
        else:
            self.db.execute(
                "UPDATE nodes SET parent_id = ?, kind = ?, name = ?, rel_path = ?,"
                " project_id = ?, scan = ?, ord = ? WHERE id = ?",
                (parent_id, kind, name, rel_path, project_id, scan, ord_, node_id),
            )

    def add_file(self, file_id, folder_id, project_id, name, export_name, ext, latest, scan, ord_):
        self.db.execute(
            "INSERT INTO files (file_id, folder_id, project_id, name, export_name, ext, latest,"
            " scan, ord) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(file_id) DO UPDATE SET"
            " folder_id = excluded.folder_id, project_id = excluded.project_id,"
            " name = excluded.name, export_name = excluded.export_name, ext = excluded.ext,"
            " latest = excluded.latest, scan = excluded.scan, ord = excluded.ord",
            (file_id, folder_id, project_id, name, export_name, ext, latest, scan, ord_),
        )

    def commit(self):
        self.db.commit()

    def end_scan(self, scan):
        """A complete pass: forget nodes and files the cloud no longer has. Tasks stay, so
        the history of what was exported is kept."""
        self.db.execute("DELETE FROM nodes WHERE scan < ?", (scan,))
        self.db.execute("DELETE FROM files WHERE scan < ?", (scan,))
        self.db.commit()
        self.set("scan_complete", True)
        self.set("scanned_at", time.strftime("%Y-%m-%d %H:%M"))

    def tree(self):
        """Nodes with their own file counts, for the selection tree."""
        counts = {}
        for row in self.db.execute(
            "SELECT folder_id, ext, COUNT(*) AS n, SUM(latest) AS v FROM files"
            " GROUP BY folder_id, ext"
        ):
            c = counts.setdefault(row["folder_id"], {"files": 0, "versions": 0, "by_ext": {}})
            c["files"] += row["n"]
            c["versions"] += row["v"] or 0
            c["by_ext"][row["ext"]] = row["n"]
        nodes = []
        for row in self.db.execute("SELECT * FROM nodes ORDER BY ord, name"):
            node = dict(row)
            node.update(counts.get(row["id"], {"files": 0, "versions": 0, "by_ext": {}}))
            nodes.append(node)
        return nodes

    def any_checked(self):
        return self.db.execute("SELECT 1 FROM nodes WHERE checked = 1").fetchone() is not None

    def tick_all_at_first(self):
        """Before anything was ever ticked or backed up, tick everything: people want all of
        it, and with nothing ticked Start has nothing to do. Returns True when it did."""
        used = self.db.execute("SELECT 1 FROM tasks").fetchone()
        if used or self.any_checked():
            return False
        count = self.db.execute("UPDATE nodes SET checked = 1").rowcount
        self.db.commit()
        return count > 0

    def set_checked(self, node_ids, checked):
        self.db.executemany(
            "UPDATE nodes SET checked = ? WHERE id = ?",
            [(1 if checked else 0, i) for i in node_ids],
        )
        self.db.commit()

    # --- version policies -------------------------------------------------------

    def global_policy(self):
        return pol.normalize(self.get("policy", pol.DEFAULT_POLICY))

    def set_global_policy(self, policy):
        self.set("policy", pol.normalize(policy))

    def overrides(self):
        return {
            r["project_id"]: {"mode": r["mode"], "n": r["n"]}
            for r in self.db.execute("SELECT * FROM policies")
        }

    def set_override(self, project_id, policy):
        """policy None removes the override, so the project follows the global policy."""
        if policy is None:
            self.db.execute("DELETE FROM policies WHERE project_id = ?", (project_id,))
        else:
            p = pol.normalize(policy)
            self.db.execute(
                "INSERT INTO policies (project_id, mode, n) VALUES (?, ?, ?) ON CONFLICT"
                "(project_id) DO UPDATE SET mode = excluded.mode, n = excluded.n",
                (project_id, p["mode"], p["n"]),
            )
        self.db.commit()

    # --- planning ---------------------------------------------------------------

    def plan(self, wanted_for, exists=None):
        """Build the task list of a new run from the inventory, the selection and the
        policies. Returns the plan number.

        wanted_for(ext) -> format keys to write for a file of that extension ([] = nothing).
        exists(rel_folder, name, key) -> whether a written output is still on disk; a task
        whose output was deleted is exported again.

        A task keeps what it already wrote as long as its target stays the same. When a new
        cloud version arrives, the former latest version moves to "<name> - versions", its
        target changes and it is written again there."""
        plan = int(self.get("plan", 0)) + 1
        order = 0
        for f, version, folder, name, keys in self._wanted(wanted_for):
            order += 1
            self._plan_task(f, version, folder, name, keys, plan, order, exists)
        self.db.execute(
            "UPDATE tasks SET state = 'skipped' WHERE (plan IS NULL OR plan < ?)"
            " AND state IN ('todo', 'failed', 'in_progress')",
            (plan,),
        )
        self.db.commit()
        self.set("plan", plan)
        return plan

    def expected(self, wanted_for):
        """Counts by state as if a run were planned now, without planning it: what the panel
        shows between two runs. (Files deleted from the disk only show up at Start.)"""
        rows = {
            (r["file_id"], r["version"]): r
            for r in self.db.execute(
                "SELECT file_id, version, state, error, done, dropped, user_skip FROM tasks"
            )
        }
        result = dict.fromkeys(STATES, 0)
        for f, version, _folder, _name, keys in self._wanted(wanted_for):
            row = rows.get((f["file_id"], version))
            done = json.loads(row["done"] or "[]") if row else []
            result[self._next_state(row, keys, done) if row else "todo"] += 1
        return result

    def _wanted(self, wanted_for):
        """(file, version, folder, name, format keys) of everything ticked, in order."""
        glob, overrides = self.global_policy(), self.overrides()
        files = self.db.execute(
            "SELECT f.*, n.rel_path FROM files f JOIN nodes n ON n.id = f.folder_id"
            " WHERE n.checked = 1 ORDER BY n.rel_path, f.ord"
        ).fetchall()
        siblings = self.sibling_folders()
        for f in files:
            keys = list(wanted_for(f["ext"]))
            if not keys:
                continue
            versions = pol.versions_to_export(
                f["latest"], pol.effective(glob, overrides, f["project_id"])
            )
            for version in versions:
                folder, name = self.target_for(f, version, siblings)
                yield f, version, folder, name, keys

    @staticmethod
    def _next_state(row, keys, done):
        """State of a known task in a new run, `done` being the formats still valid."""
        dropped = set(json.loads(row["dropped"] or "[]"))
        if row["user_skip"] and not done:
            return "skipped"  # you chose Skip: stays skipped
        if set(keys) - dropped <= set(done):
            return "done"  # also when Fusion stopped on a format: that one is given up
        if row["state"] in ("quarantined", "failed"):
            # NOT retried by a new run: one corrupt design made Fusion grow by 18 GB on every
            # attempt. Only "Retry" brings them back, except when only the download failed.
            return "todo" if download_failed(row) else row["state"]
        return "todo"

    def sibling_folders(self):
        """folder id -> lower-case names of its cloud subfolders (as written on disk)."""
        result = {}
        for row in self.db.execute("SELECT parent_id, rel_path FROM nodes WHERE kind = 'folder'"):
            last = os.path.basename((row["rel_path"] or "").replace("\\", "/"))
            result.setdefault(row["parent_id"], set()).add(last.lower())
        return result

    def target_for(self, f, version, siblings):
        """Where one version of an inventory file goes (layout 2)."""
        return pol.target(
            f["rel_path"], f["export_name"], version, f["latest"], f["ext"],
            siblings.get(f["folder_id"], set()),
        )  # fmt: skip

    # --- layout migration -------------------------------------------------------

    def layout_moves(self):
        """Already written outputs that are not where layout 2 puts them: list of dicts
        with file_id, version, ext, done, old (folder, name) and new (folder, name)."""
        siblings = self.sibling_folders()
        moves = []
        rows = self.db.execute(
            "SELECT t.file_id AS t_file, t.version AS t_version, t.rel_folder AS t_folder,"
            " t.export_name AS t_name, t.done AS t_done, f.folder_id, f.export_name, f.ext,"
            " f.latest, n.rel_path FROM tasks t JOIN files f ON f.file_id = t.file_id"
            " JOIN nodes n ON n.id = f.folder_id WHERE t.done IS NOT NULL AND t.done != '[]'"
        ).fetchall()
        for row in rows:
            new = tuple(self.target_for(row, row["t_version"], siblings))
            old = (row["t_folder"], row["t_name"])
            if new != old:
                moves.append({
                    "file_id": row["t_file"], "version": row["t_version"], "ext": row["ext"],
                    "done": json.loads(row["t_done"]), "old": old, "new": new,
                })  # fmt: skip
        return moves

    def retarget_pending(self):
        """Tasks with nothing written yet simply get their current-layout target (no file to
        move). Returns how many changed."""
        siblings = self.sibling_folders()
        rows = self.db.execute(
            "SELECT t.file_id AS t_file, t.version AS t_version, t.rel_folder AS t_folder,"
            " t.export_name AS t_name, f.folder_id, f.export_name, f.ext, f.latest, n.rel_path"
            " FROM tasks t JOIN files f ON f.file_id = t.file_id"
            " JOIN nodes n ON n.id = f.folder_id WHERE t.done IS NULL OR t.done = '[]'"
        ).fetchall()
        changed = 0
        for row in rows:
            new = tuple(self.target_for(row, row["t_version"], siblings))
            if new != (row["t_folder"], row["t_name"]):
                self.relocate(row["t_file"], row["t_version"], *new, [])
                changed += 1
        return changed

    def relocate(self, file_id, version, folder, name, done):
        """Record that a task's outputs now live at (folder, name)."""
        self.db.execute(
            "UPDATE tasks SET rel_folder = ?, export_name = ?, done = ? WHERE file_id = ?"
            " AND version = ?",
            (folder, name, json.dumps(sorted(done)), file_id, version),
        )

    def _plan_task(self, f, version, folder, name, keys, plan, order, exists):
        row = self.db.execute(
            "SELECT * FROM tasks WHERE file_id = ? AND version = ?", (f["file_id"], version)
        ).fetchone()
        wanted = json.dumps(sorted(keys))
        if row is None:
            self.db.execute(
                "INSERT INTO tasks (file_id, version, latest, rel_folder, export_name, ext,"
                " wanted, plan, ord) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (f["file_id"], version, f["latest"], folder, name, f["ext"], wanted, plan, order),
            )
            return
        done = json.loads(row["done"] or "[]")
        if row["rel_folder"] != folder or row["export_name"] != name:
            done = []  # the file moves: write it again at its new place
        if exists:
            done = [k for k in done if exists(folder, name, k)]
        state = self._next_state(row, keys, done)
        self.db.execute(
            "UPDATE tasks SET latest = ?, rel_folder = ?, export_name = ?, ext = ?, wanted = ?,"
            " done = ?, state = ?, plan = ?, ord = ?, error = CASE WHEN ? = 'todo' THEN NULL"
            " ELSE error END WHERE file_id = ? AND version = ?",
            (
                f["latest"], folder, name, f["ext"], wanted, json.dumps(sorted(done)), state,
                plan, order, state, f["file_id"], version,
            ),
        )  # fmt: skip

    # --- running ----------------------------------------------------------------

    def recover(self, max_crashes=2):
        """Call once when the add-in starts. Tasks left `in_progress` were running when Fusion
        went down: count the crash, quarantine those that reached max_crashes. Returns the
        rows that were quarantined now."""
        rows = self.db.execute("SELECT * FROM tasks WHERE state = 'in_progress'").fetchall()
        quarantined = []
        for row in rows:
            crashes = row["crashes"] + 1
            done = json.loads(row["done"] or "[]")
            step = row["step"]
            if step == CLOUD_STEP:
                # Closed by the exporter already, only waiting for Autodesk's package: not
                # this file's fault. Asked for again.
                self.db.execute(
                    "UPDATE tasks SET state = 'todo', step = NULL WHERE file_id = ?"
                    " AND version = ?",
                    (row["file_id"], row["version"]),
                )
                continue
            if done and step and step != "open":
                # Fusion stopped (or was closed) while writing one format, after others were
                # written: keep those, give up the rest, go on with the next file. Opening
                # it again would most likely hang in the same place.
                dropped = sorted(set(json.loads(row["wanted"] or "[]")) - set(done))
                error = (
                    f"Fusion stopped while writing {format_names([step])}. Kept: "
                    f"{format_names(done)}. Not written: {format_names(dropped)}."
                )
                self.db.execute(
                    "UPDATE tasks SET crashes = ?, state = 'done', dropped = ?, error = ?,"
                    " step = NULL WHERE file_id = ? AND version = ?",
                    (crashes, json.dumps(dropped), error, row["file_id"], row["version"]),
                )
                quarantined.append(dict(row) | {"crashes": crashes, "partial": error})
                continue
            state = "quarantined" if crashes >= max_crashes else "todo"
            self.db.execute(
                "UPDATE tasks SET crashes = ?, state = ?, error = ?, step = NULL WHERE file_id = ?"
                " AND version = ?",
                (crashes, state, f"Fusion stopped during this file ({crashes}x)",
                 row["file_id"], row["version"]),
            )  # fmt: skip
            if state == "quarantined":
                quarantined.append(dict(row) | {"crashes": crashes})
        self.db.commit()
        return quarantined

    def next_task(self, plan):
        """The next task: latest versions of every file first (so every design has at least
        one copy as early as possible), then older versions; in tree order within each."""
        row = self.db.execute(
            "SELECT * FROM tasks WHERE plan = ? AND state = 'todo'"
            " ORDER BY (version < latest), ord LIMIT 1",
            (plan,),
        ).fetchone()
        return dict(row) if row else None

    def start(self, task):
        """Mark a task in progress and commit before Fusion touches the document."""
        self.db.execute(
            "UPDATE tasks SET state = 'in_progress', step = 'open', started = ? WHERE file_id = ?"
            " AND version = ?",
            (time.time(), task["file_id"], task["version"]),
        )
        self.db.commit()

    def _done(self, task, written):
        """What is written for a task: the journal's own record (progress() may have added
        to it during the export) plus `written`."""
        row = self.db.execute(
            "SELECT done FROM tasks WHERE file_id = ? AND version = ?",
            (task["file_id"], task["version"]),
        ).fetchone()
        recorded = json.loads((row["done"] if row else None) or task.get("done") or "[]")
        return sorted(set(recorded) | set(written))

    def in_progress(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM tasks WHERE state = 'in_progress'")]

    def progress(self, task, written, step):
        """During an export: `written` formats are on disk, `step` is being written now.
        Committed, so a crash in the middle of a format keeps the ones before it."""
        self.db.execute(
            "UPDATE tasks SET done = ?, step = ? WHERE file_id = ? AND version = ?",
            (json.dumps(self._done(task, written)), step, task["file_id"], task["version"]),
        )
        self.db.commit()

    def finish(self, task, written):
        now = time.time()
        done = self._done(task, written)
        started = task.get("started") or now
        self.db.execute(
            "UPDATE tasks SET state = 'done', done = ?, finished = ?, seconds = ?, error = NULL,"
            " step = NULL WHERE file_id = ? AND version = ?",
            (json.dumps(done), now, now - started, task["file_id"], task["version"]),
        )
        self.db.commit()

    def release(self, task):
        """Back to todo, without counting a failure or a crash (Stop while waiting)."""
        self.db.execute(
            "UPDATE tasks SET state = 'todo', step = NULL WHERE file_id = ? AND version = ?"
            " AND state = 'in_progress'",
            (task["file_id"], task["version"]),
        )
        self.db.commit()

    def forget(self, task, key):
        """A format recorded as written turned out to be unusable."""
        done = [k for k in self._done(task, ()) if k != key]
        self.db.execute(
            "UPDATE tasks SET done = ? WHERE file_id = ? AND version = ?",
            (json.dumps(done), task["file_id"], task["version"]),
        )
        self.db.commit()

    def archives(self):
        """[{file_id, version, rel_folder, export_name}] of every Fusion archive written."""
        rows = self.db.execute(
            "SELECT file_id, version, rel_folder, export_name, done FROM tasks"
            " WHERE state = 'done' AND user_skip = 0 ORDER BY ord"
        )
        return [dict(r) for r in rows if "f3d" in json.loads(r["done"] or "[]")]

    def redo_archive(self, task):
        """The next Start writes this Fusion archive again; the other formats are kept."""
        self.forget(task, "f3d")
        self.db.execute(
            "UPDATE tasks SET state = 'todo', crashes = 0 WHERE file_id = ? AND version = ?",
            (task["file_id"], task["version"]),
        )
        self.db.commit()

    # --- STEP files written by 0.8.2 and older: Fusion left the hidden bodies out ---

    def mark_step_full(self, task):
        self.db.execute(
            "UPDATE tasks SET step_full = 1 WHERE file_id = ? AND version = ?",
            (task["file_id"], task["version"]),
        )
        self.db.commit()

    def old_steps(self, wanted_for):
        """[(file_id, version)] of what is ticked and has a STEP file that may lack hidden
        bodies. Those Fusion stopped on are left alone: only Retry brings them back."""
        rows = {
            (r["file_id"], r["version"])
            for r in self.db.execute(
                "SELECT file_id, version, done FROM tasks WHERE state = 'done' AND step_full = 0"
                " AND user_skip = 0 AND (COALESCE(dropped, '[]') = '[]' OR error = 'held')"
            )
            if "step" in json.loads(r["done"] or "[]")
        }
        if not rows:
            return []
        return [
            (f["file_id"], version)
            for f, version, _folder, _name, keys in self._wanted(wanted_for)
            if "step" in keys and (f["file_id"], version) in rows
        ]

    def redo_steps(self, wanted_for):
        """The next Start writes these STEP files again, and nothing else. Returns how many."""
        keys = self.old_steps(wanted_for)
        for file_id, version in keys:
            self.forget({"file_id": file_id, "version": version}, "step")
            self.db.execute(
                "UPDATE tasks SET state = 'todo', crashes = 0 WHERE file_id = ? AND version = ?",
                (file_id, version),
            )
        self.db.commit()
        return len(keys)

    def _step_only(self):
        """Tasks with nothing left to write but a STEP file: put back by redo_steps()."""
        rows = self.db.execute(
            "SELECT * FROM tasks WHERE state IN ('todo', 'skipped') AND user_skip = 0"
            " AND step_full = 0 AND done != '[]'"
        ).fetchall()
        for r in rows:
            missing = set(json.loads(r["wanted"] or "[]")) - set(json.loads(r["done"]))
            if missing - set(json.loads(r["dropped"] or "[]")) == {"step"}:
                yield r

    def pending_steps(self):
        return sum(1 for r in self._step_only() if r["state"] == "todo")

    def cancel_steps(self, exists):
        """The opposite of redo_steps(), for the files not written again yet."""
        count = 0
        for r in list(self._step_only()):
            if not exists(r["rel_folder"], r["export_name"]):
                continue
            held = "f3d" in json.loads(r["dropped"] or "[]")
            done = sorted({*json.loads(r["done"]), "step"})
            self.db.execute(
                "UPDATE tasks SET state = 'done', done = ?, error = ? WHERE file_id = ?"
                " AND version = ?",
                (json.dumps(done), "held" if held else None, r["file_id"], r["version"]),
            )
            count += 1
        self.db.commit()
        return count

    def retry_downloads(self, plan):
        rows = self.db.execute(
            "SELECT * FROM tasks WHERE plan = ? AND state = 'failed' AND user_skip = 0", (plan,)
        ).fetchall()
        keys = [(r["file_id"], r["version"]) for r in rows if download_failed(r)]
        for i in range(0, len(keys), 200):  # SQLite limits the length of a condition
            self.retry(plan, keys[i : i + 200])
        return len(keys)

    def failed_before(self, plan, started):
        """Failures of an earlier run that this one did not try again."""
        return self.db.execute(
            "SELECT COUNT(*) FROM tasks WHERE plan = ? AND state = 'failed' AND finished < ?",
            (plan, started),
        ).fetchone()[0]

    def fail(self, task, error, written=()):
        now = time.time()
        done = self._done(task, written)
        started = task.get("started") or now
        self.db.execute(
            "UPDATE tasks SET state = 'failed', failures = failures + 1, error = ?, done = ?,"
            " finished = ?, seconds = ?, step = NULL WHERE file_id = ? AND version = ?",
            (str(error)[:2000], json.dumps(done), now, now - started, task["file_id"],
             task["version"]),
        )  # fmt: skip
        self.db.commit()

    # A .f3z put aside until the user agrees (dropped = f3d, error = 'held') is no problem.
    PARTIAL = (
        "state = 'done' AND dropped IS NOT NULL AND dropped != '[]'"
        " AND COALESCE(error, '') != 'held'"
    )

    def hold(self, task, written):
        self.finish(task, written)
        dropped = sorted({*json.loads(task.get("dropped") or "[]"), "f3d"})
        self.db.execute(
            "UPDATE tasks SET dropped = ?, error = 'held' WHERE file_id = ? AND version = ?",
            (json.dumps(dropped), task["file_id"], task["version"]),
        )
        self.db.commit()

    def held(self):
        row = self.db.execute("SELECT COUNT(*) AS n FROM tasks WHERE error = 'held'").fetchone()
        return row["n"]

    def release_held(self):
        for r in self.db.execute("SELECT * FROM tasks WHERE error = 'held'").fetchall():
            dropped = [k for k in json.loads(r["dropped"]) if k != "f3d"]
            self.db.execute(
                "UPDATE tasks SET dropped = ?, error = NULL, state = 'todo' WHERE file_id = ?"
                " AND version = ?",
                (json.dumps(dropped), r["file_id"], r["version"]),
            )
        self.db.commit()

    # --- names --------------------------------------------------------------------

    def file_names(self, folder_id):
        """{file id: export name} of one cloud folder, as the last inventory gave them."""
        rows = self.db.execute(
            "SELECT file_id, export_name FROM files WHERE folder_id = ?", (folder_id,)
        )
        return {r["file_id"]: r["export_name"] for r in rows}

    def node_names(self, parent_id):
        rows = self.db.execute("SELECT id, rel_path FROM nodes WHERE parent_id IS ?", (parent_id,))
        return {r["id"]: os.path.basename(r["rel_path"]) for r in rows}

    def written_names(self):
        """{cloud folder path: [(export name, file id)]} of everything written."""
        result = {}
        for r in self.db.execute(
            "SELECT file_id, rel_folder, export_name, ext FROM tasks"
            " WHERE version = latest AND done IS NOT NULL AND done != '[]'"
        ):
            own = pol.own_folder(r["ext"])
            folder = os.path.dirname(r["rel_folder"]) if own else r["rel_folder"]
            result.setdefault(folder, []).append((r["export_name"], r["file_id"]))
        return result

    def file_list(self):
        return [dict(r) for r in self.db.execute("SELECT file_id, folder_id, name FROM files")]

    def redo_all(self, file_ids):
        """Every format of these files is written again. Returns how many files. Failed and
        quarantined ones stay so until Retry, but what they had written counts no more."""
        count = 0
        for fid in file_ids:
            count += bool(self.db.execute(
                "UPDATE tasks SET done = '[]', dropped = '[]',"
                " error = CASE WHEN state = 'done' THEN NULL ELSE error END,"
                " state = CASE WHEN state = 'done' THEN 'todo' ELSE state END"
                " WHERE file_id = ? AND user_skip = 0 AND done IS NOT NULL AND done != '[]'",
                (fid,),
            ).rowcount)  # fmt: skip
        self.db.commit()
        return count

    def _where_keys(self, keys):
        """SQL and parameters for a list of (file_id, version), or all when keys is None."""
        if keys is None:
            return "1", ()
        if not keys:
            return "0", ()
        parts = " OR ".join("(file_id = ? AND version = ?)" for _ in keys)
        return f"({parts})", tuple(v for k in keys for v in (k[0], int(k[1])))

    def retry(self, plan, keys=None):
        """Back to todo: failed and quarantined tasks (crash count reset), and partial ones
        (formats given up after Fusion stopped: they are tried again). keys = only these
        (file_id, version); None = all. Files you skipped are left alone."""
        where, params = self._where_keys(keys)
        self.db.execute(
            "UPDATE tasks SET state = 'todo', crashes = 0, dropped = '[]' WHERE plan = ?"
            f" AND user_skip = 0 AND (state IN ('failed', 'quarantined') OR ({self.PARTIAL}))"
            f" AND {where}",
            (plan, *params),
        )
        self.db.commit()

    def skip(self, keys):
        """You chose Skip: never exported again, and not listed as a problem. What is already
        written stays (and counts as done)."""
        where, params = self._where_keys(keys)
        for row in self.db.execute(f"SELECT * FROM tasks WHERE {where}", params).fetchall():
            done = json.loads(row["done"] or "[]")
            wanted = json.loads(row["wanted"] or "[]")
            self.db.execute(
                "UPDATE tasks SET user_skip = 1, state = ?, dropped = ?, step = NULL"
                " WHERE file_id = ? AND version = ?",
                (
                    "done" if done else "skipped", json.dumps(sorted(set(wanted) - set(done))),
                    row["file_id"], row["version"],
                ),
            )  # fmt: skip
        self.db.commit()

    def unskip(self, keys):
        """Undo Skip: the file is exported again by the next Start (or Resume)."""
        where, params = self._where_keys(keys)
        self.db.execute(
            "UPDATE tasks SET user_skip = 0, crashes = 0, dropped = '[]', state = 'todo'"
            f" WHERE user_skip = 1 AND {where}",
            params,
        )
        self.db.commit()

    def counts(self, plan):
        result = dict.fromkeys(STATES, 0)
        for row in self.db.execute(
            "SELECT state, COUNT(*) AS n FROM tasks WHERE plan = ? GROUP BY state", (plan,)
        ):
            result[row["state"]] = row["n"]
        return result

    def pace(self, since):
        """(when the last file was saved, how many in the last hour), in the run started at
        `since`: tells slow from stuck."""
        row = self.db.execute(
            "SELECT MAX(finished) AS last, SUM(finished > ?) AS n FROM tasks"
            " WHERE state = 'done' AND finished >= ?",
            (time.time() - 3600, since or 0),
        ).fetchone()
        return row["last"], row["n"] or 0

    def seconds_per_task(self, plan, since=None):
        """Average duration of finished tasks of a plan, for the time-left estimate."""
        sql = "SELECT AVG(seconds) AS s FROM tasks WHERE plan = ? AND state = 'done'"
        args = [plan]
        if since:
            sql += " AND finished >= ?"
            args.append(since)
        row = self.db.execute(sql, args).fetchone()
        return row["s"] if row and row["s"] else None

    def problems(self, plan, limit=200):
        """Failed, quarantined and partial files (kind 'partial': Fusion stopped on one
        format, the others are kept), then the ones you skipped (kind 'skipped')."""
        result = []
        for r in self.db.execute(
            "SELECT file_id, version, rel_folder, export_name, ext, state, crashes, failures,"
            " error, done, dropped, user_skip FROM tasks WHERE plan = ? AND ("
            f" (user_skip = 0 AND (state IN ('failed', 'quarantined') OR ({self.PARTIAL})))"
            " OR user_skip = 1) ORDER BY user_skip, ord LIMIT ?",
            (plan, limit),
        ):
            p = dict(r)
            kept = json.loads(p["done"] or "[]")
            if p.pop("user_skip"):
                p["kind"] = "skipped"
                p["error"] = tr("Skipped by you.") + (
                    " " + tr("Kept: {formats}.", formats=format_names(kept, True)) if kept else ""
                )
            elif p["state"] == "done":
                p["kind"] = "partial"
                lost = json.loads(p["dropped"] or "[]")
                p["error"] = tr(
                    "Fusion stopped while writing one format. Kept: {kept}. Not written: {lost}.",
                    kept=format_names(kept, True),
                    lost=format_names(lost, True),
                )
            else:
                p["kind"] = p["state"]
                if (p["error"] or "").startswith("Fusion stopped during this file"):
                    p["error"] = tr("Fusion stopped during this file ({n}x)", n=p["crashes"])
                else:
                    p["error"] = again(p["error"])
            result.append(p)
        return result

    def preview_targets(self):
        """[{file_id, rel_folder, export_name}] for every design or drawing whose latest
        version is backed up: their folders can hold a preview. One entry per folder."""
        marks = ",".join("?" for _ in pol.OWN_FOLDER_EXTENSIONS)
        seen, result = set(), []
        for r in self.db.execute(
            "SELECT file_id, rel_folder, export_name FROM tasks WHERE state = 'done'"
            f" AND version = latest AND lower(ext) IN ({marks}) ORDER BY ord",
            pol.OWN_FOLDER_EXTENSIONS,
        ):
            if r["rel_folder"] not in seen:
                seen.add(r["rel_folder"])
                result.append(dict(r))
        return result
