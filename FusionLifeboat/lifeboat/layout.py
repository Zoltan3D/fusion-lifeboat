# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Moving already exported files to where the current layout puts them, without exporting
anything again. Works only from what the journal knows (journal.layout_moves()); files it
does not know are never touched.

Moves stay on the same disk, so they are renames: fast, and nothing is copied.
"""

import os
import shutil

from .policy import CLASH_SUFFIX, SKETCHES_DIR, VERSIONS_DIR, VERSIONS_SUFFIX

# format key -> file extensions it may have on disk
EXTENSIONS = {"f3d": (".f3d", ".f3z"), "step": (".step",), "pdf": (".pdf",), "dwg": (".dwg",)}
LEGACY_SKETCHES_SUFFIX = " - Sketches"


def move_outputs(root, move):
    """Move one task's outputs from move["old"] to move["new"] (both (rel folder, name)).

    Returns (done, notes): the format keys whose output is at the new place afterwards (a
    missing one is dropped, so the next backup writes it again) and remarks for the log."""
    old_dir = os.path.join(root, move["old"][0])
    old_name = move["old"][1]
    new_dir = os.path.join(root, move["new"][0])
    new_name = move["new"][1]
    done, notes = [], []
    for key in move["done"]:
        if key in EXTENSIONS:
            found = False
            for ext in EXTENSIONS[key]:
                src = os.path.join(old_dir, old_name + ext)
                dst = os.path.join(new_dir, new_name + ext)
                found = _move(src, dst, notes) or found
            if found:
                done.append(key)
            else:
                notes.append(f"{key} not found, will be exported again")
        elif key == "dxf":
            src = os.path.join(old_dir, old_name + LEGACY_SKETCHES_SUFFIX)
            parent, last = os.path.split(old_dir)
            if last in (old_name, old_name + CLASH_SUFFIX) or (
                os.path.basename(parent) == VERSIONS_DIR
            ):
                src = os.path.join(old_dir, SKETCHES_DIR)  # it had a folder of its own
            dst = os.path.join(new_dir, SKETCHES_DIR)
            # No folder at all is normal: a design without sketches never had one.
            if _move(src, dst, notes) or not os.path.exists(src):
                done.append(key)
        else:
            done.append(key)  # uploaded files keep their place
    return done, notes


def _move(src, dst, notes):
    """Move a file or folder. True when dst exists afterwards."""
    if os.path.exists(dst):
        if os.path.exists(src):
            # Something else is there: not this design's file, so it is written again.
            notes.append(f"kept {os.path.basename(src)} where it was: the new place is taken")
            return False
        return True
    if not os.path.exists(src):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)
    return True


def remove_empty_legacy_dirs(root):
    """After a reorganization, delete the old ' - Sketches' and ' - versions' folders that are
    now empty. Folders with anything left in them stay."""
    removed = 0
    for path, _dirs, _files in os.walk(root, topdown=False):
        name = os.path.basename(path)
        if name.endswith((LEGACY_SKETCHES_SUFFIX, VERSIONS_SUFFIX)) and not os.listdir(path):
            os.rmdir(path)
            removed += 1
    return removed
