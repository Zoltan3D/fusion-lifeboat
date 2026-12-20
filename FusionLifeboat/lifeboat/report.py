# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Problem reports: a zip with what is needed to understand a problem, made on the user's own
disk and sent only by the user (attached to a GitHub issue).

What goes in: the end of export-log.txt, status.json, a summary of the journal (counts per
state, failed and quarantined files with their error, memory per step), versions and settings.
What never goes in: designs, exported files, the journal itself, anything from the cloud.

With hide_names (the default), every hub, project, folder and file name, the target folder
and the Windows user name are replaced by codes such as Project_7f3a12. The same name always
gets the same code, so a report still shows that one file failed twice without saying what
it is called. Only names are concerned: the report never holds design content either way.
"""

import hashlib
import io
import json
import os
import re
import time
import zipfile
from urllib.parse import urlencode

LOG_TAIL_LINES = 600
KIND_PREFIX = {"hub": "Hub", "project": "Project", "folder": "Folder", "file": "File"}
# Characters that may sit right before or after a name in logs and JSON.
_EDGE_BEFORE = r"(?:^|(?<=[\t\\/ \"'\[(:,]))"
_EDGE_AFTER = r"(?=$|[\t\\/ \"'\]).,:]|\.\w{1,5}\b| - )"


def code_for(kind, name):
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:6]  # noqa: S324 - not security
    return f"{KIND_PREFIX.get(kind, 'Name')}_{digest}"


class Anonymizer:
    """Replaces known names by stable codes in any text."""

    def __init__(self, names, root=None, user=None):
        # names: iterable of (kind, name). Longest first, so "Bracket v2" wins over "Bracket".
        self.map = {}
        for kind, name in names:
            name = (name or "").strip()
            if len(name) >= 2 and name not in self.map:
                self.map[name] = code_for(kind, name)
        self.fixed = []
        if root:
            for form in {root, root.replace("/", "\\"), root.replace("\\", "/")}:
                self.fixed.append((form, "<target folder>"))
        if user and len(user) >= 2:
            self.fixed.append((user, "<user>"))
        ordered = sorted(self.map, key=len, reverse=True)
        self.patterns = [
            (re.compile(_EDGE_BEFORE + re.escape(n) + _EDGE_AFTER, re.M), self.map[n])
            for n in ordered
        ]

    def __call__(self, text):
        if not text:
            return text
        for old, new in self.fixed:
            text = text.replace(old, new)
            text = text.replace(old.replace("\\", "\\\\"), new)  # as written inside JSON
        for pattern, code in self.patterns:
            text = pattern.sub(code, text)
        return text


def journal_names(journal):
    """(kind, name) of everything the journal knows, including the export names on disk."""
    names = []
    for row in journal.db.execute("SELECT kind, name, rel_path FROM nodes"):
        names.append((row["kind"], row["name"]))
        last = os.path.basename((row["rel_path"] or "").replace("\\", "/"))
        names.append((row["kind"], last))
    for row in journal.db.execute("SELECT name, export_name FROM files"):
        names.append(("file", row["name"]))
        names.append(("file", row["export_name"]))
    for row in journal.db.execute("SELECT export_name FROM tasks"):
        names.append(("file", row["export_name"]))
    return names


def journal_summary(journal, plan):
    counts = journal.counts(plan) if plan else {}
    problems = journal.problems(plan, limit=500) if plan else []
    scans = {k: journal.get(k) for k in ("scan", "scan_complete", "scanned_at", "plan", "run")}
    totals = journal.db.execute(
        "SELECT COUNT(*) AS files, SUM(latest) AS versions FROM files"
    ).fetchone()
    return {
        "counts": counts,
        "problems": problems,
        "inventory": {"files": totals["files"], "versions": totals["versions"], **scans},
        "policy": journal.global_policy(),
        "overrides": len(journal.overrides()),
    }


def tail(path, lines):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-lines:])
    except OSError:
        return "(no log)"


def build(*, meta_dir, journal, plan, info, settings, status, hide_names, user=None):
    """Write the report zip into <meta_dir>/reports and return (path, summary for the issue)."""
    root = os.path.dirname(meta_dir)
    anon = Anonymizer(journal_names(journal), root=root, user=user) if hide_names else None

    def clean(text):
        return anon(text) if anon else text

    summary = journal_summary(journal, plan)
    readme = [
        "Fusion Lifeboat problem report",
        f"Created: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Names hidden: {'yes' if hide_names else 'no'}",
        "",
        "Contains: the end of export-log.txt, status.json, a summary of the journal, versions",
        "and settings. Never: designs, exported files, the journal itself, cloud data.",
        "",
        json.dumps(info, indent=1),
    ]
    files = {
        "README.txt": "\n".join(readme) + "\n",
        "export-log-tail.txt": tail(os.path.join(meta_dir, "export-log.txt"), LOG_TAIL_LINES),
        "status.json": json.dumps(status, indent=1, default=str),
        "journal-summary.json": json.dumps(summary, indent=1, default=str),
        "settings.json": json.dumps(settings, indent=1, default=str),
    }
    reports = os.path.join(meta_dir, "reports")
    os.makedirs(reports, exist_ok=True)
    path = os.path.join(reports, time.strftime("lifeboat-report-%Y%m%d-%H%M%S.zip"))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(name, clean(text))
    with open(path, "wb") as f:
        f.write(buf.getvalue())

    last_error = ""
    if summary["problems"]:
        p = summary["problems"][-1]
        last_error = f"{p['rel_folder']}/{p['export_name']}.{p['ext']}: {p['error']}"
    issue = {
        "phase": status.get("phase"),
        "message": clean(status.get("message") or ""),
        "counts": summary["counts"],
        "last_error": clean(last_error),
    }
    return path, issue


def issue_url(repo, info, issue, zip_name):
    """GitHub 'new issue' page with the bug form pre-filled. Fields: see bug.yml."""
    versions = (
        f"Fusion Lifeboat {info.get('addin_version')}, Fusion {info.get('fusion_version')} "
        f"({info.get('fusion_edition')}), {info.get('os')}"
    )
    details = "\n".join(
        [
            f"Phase: {issue.get('phase')}",
            f"Message: {issue.get('message')}",
            f"Counts: {json.dumps(issue.get('counts'))}",
            f"Last error: {issue.get('last_error') or '-'}",
            f"PC: {info.get('ram_gb')} GB RAM",
            "",
            f"Report file to attach: {zip_name}",
        ]
    )
    query = urlencode(
        {"template": "bug.yml", "title": "[Bug] ", "versions": versions, "details": details}
    )
    return f"https://github.com/{repo}/issues/new?{query}"
