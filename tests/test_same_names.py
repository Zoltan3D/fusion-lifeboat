"""Designs with the same name in one folder keep their own folder on disk."""

import os

import pytest
from test_engine import Coll, File, drive, env, scanned  # noqa: F401  (env is a fixture)

import FusionLifeboat as fe


def root_folder(app):
    return app.data.dataHubs.item(0).dataProjects.item(0).rootFolder


@pytest.fixture
def twins(env, monkeypatch):  # noqa: F811
    app, root = env

    def export(doc, folder, name, keys, status=lambda s: None):
        os.makedirs(folder, exist_ok=True)
        for key in keys:
            if key != "dxf":
                with open(os.path.join(folder, f"{name}.{key}"), "w") as f:
                    f.write(doc.dataFile.id)
        return list(keys), []

    monkeypatch.setattr(fe, "export_document", export)
    monkeypatch.setattr(fe.lbarchive, "check", lambda path: "ok")
    files = [File(i, "Gear", "f3d", 1) for i in ("g1", "g2", "g3")]
    root_folder(app).dataFiles = Coll(files)
    app.data.files.update({f.id: f for f in files})
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    assert engine.journal.problems(engine.plan) == []
    return app, root, engine, files


def rescan(engine, app, files):
    root_folder(app).dataFiles = Coll(files)
    app.data.files.update({f.id: f for f in files})
    engine.start_scan()
    drive(engine)


def owners(root):
    """{folder: id of the design whose archive it holds}"""
    base = os.path.join(root, "My Hub", "Proj")
    result = {}
    for d in os.listdir(base):
        path = os.path.join(base, d, d + ".f3d")
        if os.path.exists(path):
            with open(path) as f:
                result[d] = f.read()
    return result


FIRST = {"Gear": "g1", "Gear_2": "g2", "Gear_3": "g3"}


def test_another_cloud_order_changes_nothing(twins):
    app, root, engine, files = twins
    assert owners(root) == FIRST
    opened = len(app.opened)
    rescan(engine, app, files[::-1])
    assert engine.journal.layout_moves() == []
    engine.start_run()
    drive(engine)
    assert owners(root) == FIRST and len(app.opened) == opened


def test_the_folder_of_a_deleted_design_is_not_given_to_another(twins):
    app, root, engine, files = twins
    rescan(engine, app, files[1:])
    rescan(engine, app, [File("g4", "Gear", "f3d", 1), *files[1:]])
    engine.start_run()
    drive(engine)
    assert owners(root) == {**FIRST, "Gear_4": "g4"}


def test_a_backup_mixed_up_by_an_older_version_is_written_again_once(twins):
    app, root, engine, files = twins
    # as 0.7 left it: the journal points g1 and g2 at each other's folder
    db = engine.journal.db
    for fid, name in (("g1", "Gear_2"), ("g2", "Gear")):
        folder = os.path.join("My Hub", "Proj", name)
        db.execute("UPDATE files SET export_name = ? WHERE file_id = ?", (name, fid))
        db.execute(
            "UPDATE tasks SET export_name = ?, rel_folder = ? WHERE file_id = ?",
            (name, folder, fid),
        )
    db.commit()
    engine.journal.set("names_checked", None)
    opened = len(app.opened)
    engine.handle("ready", {})
    while engine.audit is not None:
        engine.on_tick()
    assert engine.outcome["text"].startswith("3 designs have the same name")
    engine.start_run()
    drive(engine)
    assert owners(root) == {"Gear": "g2", "Gear_2": "g1", "Gear_3": "g3"}
    assert len(app.opened) == opened + 3
    engine.start_run()
    assert engine.mode == "idle" and len(app.opened) == opened + 3


def test_designs_that_swap_names_in_the_cloud_do_not_swap_contents(twins):
    app, root, engine, files = twins
    files[0].name, files[1].name = "Cog", "Gear"
    rescan(engine, app, files)
    engine.start_run()
    drive(engine)
    assert owners(root) == {"Cog": "g1", "Gear_2": "g2", "Gear_3": "g3"}
    files[0].name, files[2].name = "Gear_3", "Cog"
    rescan(engine, app, files)
    engine.start_run()
    drive(engine)
    held = owners(root)
    assert held["Gear_3"] == "g1" and held["Cog"] == "g3" and held["Gear_2"] == "g2"
