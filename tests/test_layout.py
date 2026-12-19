"""Reorganizing a backup made with the old flat layout: files move into one folder per design,
the journal follows, nothing is exported again and unknown files are left alone."""

import json
import os

import pytest
from lifeboat import layout
from lifeboat import policy as pol
from lifeboat.journal import Journal


def write(path, text="x"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def wanted(ext):
    return {"f3d": ["dxf", "f3d", "step"], "f2d": ["pdf"], "pdf": ["orig"]}.get(ext, [])


@pytest.fixture
def legacy(tmp_path):
    """A backup as the old version wrote it: flat files, ' - Sketches', ' - versions'."""
    root = str(tmp_path / "backup")
    j = Journal(os.path.join(root, ".fusion-lifeboat", "journal.sqlite"))
    scan = j.begin_scan()
    j.add_node("p", None, "project", "Demo", "Hub/Demo", "p", scan, 0)
    j.add_node("sub", "p", "folder", "Parts", "Hub/Demo/Parts", "p", scan, 0)
    j.add_file("a", "p", "p", "pompe", "pompe", "f3d", 3, scan, 0)
    j.add_file("b", "p", "p", "Parts", "Parts", "f3d", 1, scan, 1)  # same name as subfolder
    j.add_file("c", "p", "p", "plan", "plan", "f2d", 1, scan, 2)
    j.add_file("d", "p", "p", "notice", "notice", "pdf", 1, scan, 3)
    j.end_scan(scan)
    j.set_checked(["p"], True)
    j.set_global_policy({"mode": "last", "n": 2})
    plan = j.plan(wanted)
    while (t := j.next_task(plan)) is not None:  # pretend the old version exported them
        j.start(t)
        f = j.db.execute("SELECT * FROM files WHERE file_id=?", (t["file_id"],)).fetchone()
        folder, name = pol.legacy_target("Hub/Demo", f["export_name"], t["version"], 3
                                         if t["file_id"] == "a" else 1)  # fmt: skip
        j.relocate(t["file_id"], t["version"], folder, name, json.loads(t["wanted"]))
        j.db.execute("UPDATE tasks SET state='done' WHERE file_id=? AND version=?",
                     (t["file_id"], t["version"]))  # fmt: skip
        base = os.path.join(root, folder, name)
        if f["ext"] == "f3d":
            write(base + ".f3d", f"v{t['version']}")
            write(base + ".step")
            write(os.path.join(root, folder, name + " - Sketches", "Sketch1.dxf"))
        elif f["ext"] == "f2d":
            write(base + ".pdf")
        else:
            write(base + ".pdf", "uploaded")
    j.commit()
    j.set("layout", 1)
    write(os.path.join(root, "Hub", "Demo", "my own notes.txt"))  # not from the add-in
    yield root, j
    j.close()


def reorganize(root, j):
    for move in j.layout_moves():
        done, _ = layout.move_outputs(root, move)
        j.relocate(move["file_id"], move["version"], *move["new"], done)
    j.commit()
    return layout.remove_empty_legacy_dirs(root)


def test_everything_moves_into_one_folder_per_design(legacy):
    root, j = legacy
    reorganize(root, j)
    n = os.path.join(root, "Hub", "Demo")
    assert sorted(os.listdir(os.path.join(n, "pompe"))) == [
        "Sketches", "Versions", "pompe.f3d", "pompe.step"]  # fmt: skip
    v2 = os.path.join(n, "pompe", "Versions", "v2")
    assert sorted(os.listdir(v2)) == ["Sketches", "pompe v2.f3d", "pompe v2.step"]
    with open(os.path.join(v2, "pompe v2.f3d")) as f:
        assert f.read() == "v2"  # the right version went to the right place
    assert os.path.exists(os.path.join(n, "Parts (design)", "Parts.f3d"))  # no clash
    assert os.path.exists(os.path.join(n, "plan", "plan.pdf"))
    assert os.path.exists(os.path.join(n, "notice.pdf"))  # uploads stay where they were
    assert os.path.exists(os.path.join(n, "my own notes.txt"))  # unknown files untouched


def test_old_folders_are_removed_and_nothing_is_flat_any_more(legacy):
    root, j = legacy
    removed = reorganize(root, j)
    n = os.path.join(root, "Hub", "Demo")
    left = sorted(os.listdir(n))
    assert left == ["Parts (design)", "my own notes.txt", "notice.pdf", "plan", "pompe"]
    assert removed >= 1  # sketch folders moved whole; "pompe - versions" was left empty
    leftovers = [
        d
        for _, dirs, _ in os.walk(root)
        for d in dirs
        if d.endswith((" - Sketches", " - versions"))
    ]
    assert leftovers == []


def test_after_reorganizing_nothing_is_exported_again(legacy):
    root, j = legacy
    reorganize(root, j)
    assert j.layout_moves() == []
    plan = j.plan(wanted)
    assert j.counts(plan)["todo"] == 0 and j.counts(plan)["done"] == 5


def test_a_file_deleted_by_the_user_is_exported_again_instead_of_lost(legacy):
    root, j = legacy
    os.remove(os.path.join(root, "Hub", "Demo", "pompe.step"))
    reorganize(root, j)
    plan = j.plan(wanted)
    todo = j.db.execute("SELECT done FROM tasks WHERE file_id='a' AND version=3").fetchone()
    assert "step" not in json.loads(todo["done"]) and j.counts(plan)["todo"] == 1


def test_a_design_without_sketches_is_not_reopened_for_them(legacy):
    # 14 real designs had no sketch folder because they have no sketch at all.
    root, j = legacy
    import shutil

    shutil.rmtree(os.path.join(root, "Hub", "Demo", "pompe - Sketches"))
    reorganize(root, j)
    plan = j.plan(wanted)
    assert j.counts(plan)["todo"] == 0


def test_reorganizing_twice_changes_nothing(legacy):
    root, j = legacy
    reorganize(root, j)
    before = sorted(os.walk(root))
    assert reorganize(root, j) == 0 and sorted(os.walk(root)) == before
