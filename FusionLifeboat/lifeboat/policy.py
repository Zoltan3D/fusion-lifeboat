# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Which versions of a file to export, and where each one goes.

A policy is a dict {"mode": "latest" | "last" | "all", "n": int}. The global policy applies to
every project without its own override.

Layout (version 2): every design and drawing gets a folder of its own, so a project folder
lists one entry per design instead of a heap of files:

    Bracket/
        Bracket.f3d
        Bracket.step
        Sketches/            sketch DXF
        Versions/
            v11/
                Bracket v11.f3d
                Bracket v11.step
                Sketches/
    notice.pdf               uploaded files stay next to the designs, as they are

If a cloud subfolder has the same name as a design, the design's folder is "Bracket (design)".
Layout 1 (before 2026-12-19) put everything flat in the project folder; legacy_target() gives
it, so an existing backup can be reorganized without exporting anything again.
"""

import os

MODES = ("latest", "last", "all")
DEFAULT_POLICY = {"mode": "latest", "n": 1}
VERSIONS_SUFFIX = " - versions"


def normalize(policy):
    """A valid policy from user input: unknown modes become "latest", n is at least 1."""
    if not isinstance(policy, dict):
        return dict(DEFAULT_POLICY)
    mode = policy.get("mode") if policy.get("mode") in MODES else "latest"
    try:
        n = max(1, int(policy.get("n", 1)))
    except (TypeError, ValueError):
        n = 1
    return {"mode": mode, "n": n}


def effective(global_policy, overrides, project_id):
    """The policy of a project: its override if it has one, else the global policy."""
    own = (overrides or {}).get(project_id)
    return normalize(own if own else global_policy)


def versions_to_export(latest, policy):
    """Version numbers to export for a file whose newest version is `latest`, newest first.

    Fusion numbers versions 1..latest. "last" with n=3 on version 12 gives [12, 11, 10]."""
    policy = normalize(policy)
    latest = int(latest)
    if latest < 1:
        return []
    if policy["mode"] == "latest":
        count = 1
    elif policy["mode"] == "last":
        count = policy["n"]
    else:
        count = latest
    return list(range(latest, max(0, latest - count), -1))


LAYOUT = 2
OWN_FOLDER_EXTENSIONS = ("f3d", "f3z", "f2d")  # designs and drawings get a folder each
SKETCHES_DIR = "Sketches"
VERSIONS_DIR = "Versions"
CLASH_SUFFIX = " (design)"


def own_folder(ext):
    return (ext or "").lower() in OWN_FOLDER_EXTENSIONS


def target(folder, name, version, latest, ext=None, sibling_folders=()):
    """(folder, base name) to export one version to.

    Designs and drawings (ext f3d, f3z, f2d) get <folder>/<name>/; older versions go to
    <name>/Versions/v<N>/ as "<name> v<N>". sibling_folders: lower-case names of the cloud
    subfolders next to the file, to avoid mixing a design's folder with one of them. Uploaded
    files (and calls without ext) keep the flat layout."""
    if ext is None or not own_folder(ext):
        return legacy_target(folder, name, version, latest)
    dir_name = name + CLASH_SUFFIX if name.lower() in sibling_folders else name
    own = os.path.join(folder, dir_name)
    if int(version) == int(latest):
        return own, name
    return os.path.join(own, VERSIONS_DIR, f"v{int(version)}"), f"{name} v{int(version)}"


def legacy_target(folder, name, version, latest):
    """Layout 1: the latest version flat in the folder, older ones in '<name> - versions'."""
    if int(version) == int(latest):
        return folder, name
    return os.path.join(folder, name + VERSIONS_SUFFIX), f"v{int(version)}"
