# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by xTremePower. Not affiliated with Autodesk.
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


class Journal:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA synchronous = FULL")
        self.db.executescript(SCHEMA)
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
        glob, overrides = self.global_policy(), self.overrides()
        files = self.db.execute(
            "SELECT f.*, n.rel_path FROM files f JOIN nodes n ON n.id = f.folder_id"
            " WHERE n.checked = 1 ORDER BY n.rel_path, f.ord"
        ).fetchall()
        order = 0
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
        state = row["state"]
        if set(keys) <= set(done):
            state = "done"
        elif state not in ("quarantined", "failed"):
            # Failed and quarantined files are NOT retried by a new run: one corrupt design
            # made Fusion grow by 18 GB on every attempt. Only "Retry" brings them back.
            state = "todo"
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
            state = "quarantined" if crashes >= max_crashes else "todo"
            self.db.execute(
                "UPDATE tasks SET crashes = ?, state = ?, error = ? WHERE file_id = ?"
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
            "UPDATE tasks SET state = 'in_progress', started = ? WHERE file_id = ? AND version = ?",
            (time.time(), task["file_id"], task["version"]),
        )
        self.db.commit()

    def finish(self, task, written):
        now = time.time()
        done = sorted(set(json.loads(task.get("done") or "[]")) | set(written))
        started = task.get("started") or now
        self.db.execute(
            "UPDATE tasks SET state = 'done', done = ?, finished = ?, seconds = ?, error = NULL"
            " WHERE file_id = ? AND version = ?",
            (json.dumps(done), now, now - started, task["file_id"], task["version"]),
        )
        self.db.commit()

    def fail(self, task, error, written=()):
        now = time.time()
        done = sorted(set(json.loads(task.get("done") or "[]")) | set(written))
        started = task.get("started") or now
        self.db.execute(
            "UPDATE tasks SET state = 'failed', failures = failures + 1, error = ?, done = ?,"
            " finished = ?, seconds = ? WHERE file_id = ? AND version = ?",
            (str(error)[:2000], json.dumps(done), now, now - started, task["file_id"],
             task["version"]),
        )  # fmt: skip
        self.db.commit()

    def retry(self, plan, states=("failed", "quarantined")):
        """Put failed or quarantined tasks of a plan back to todo (crash count reset)."""
        marks = ",".join("?" for _ in states)
        self.db.execute(
            f"UPDATE tasks SET state = 'todo', crashes = 0 WHERE plan = ? AND state IN ({marks})",
            (plan, *states),
        )
        self.db.commit()

    def counts(self, plan):
        result = dict.fromkeys(STATES, 0)
        for row in self.db.execute(
            "SELECT state, COUNT(*) AS n FROM tasks WHERE plan = ? GROUP BY state", (plan,)
        ):
            result[row["state"]] = row["n"]
        return result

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
        return [
            dict(r)
            for r in self.db.execute(
                "SELECT file_id, version, rel_folder, export_name, ext, state, crashes,"
                " failures, error FROM tasks WHERE plan = ? AND state IN ('failed',"
                " 'quarantined') ORDER BY ord LIMIT ?",
                (plan, limit),
            )
        ]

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
