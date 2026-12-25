"""Fusion archives that can really be opened again: designs that use other designs."""

import os
import zipfile

import pytest
from lifeboat import archive
from test_engine import drive, env, scanned  # noqa: F401  (env is a fixture)

import FusionLifeboat as fe


def write_archive(path, links=False, inner=()):
    with zipfile.ZipFile(path, "w") as z:
        if inner:
            for name in inner:
                z.writestr(name, b"PK")
            return
        z.writestr("FusionAssetName[Active]/Design1/BulkStream.dat", b"x")
        text = "FusionDocType" + ("linkedAssetGUID" if links else "")
        z.writestr("Manifest.dat", text.encode("utf-16-le"))


def test_an_archive_is_checked_for_links_and_for_being_whole(tmp_path):
    plain, linked, package, cut = (tmp_path / n for n in ("a.f3d", "b.f3d", "c.f3z", "d.f3d"))
    write_archive(plain)
    write_archive(linked, links=True)
    write_archive(package, inner=["Main.f3d", "Part.f3d"])
    cut.write_bytes(plain.read_bytes()[:60])
    empty = tmp_path / "e.f3d"
    with zipfile.ZipFile(empty, "w") as z:
        z.writestr("FusionAssetName[Active]/", b"")
    checks = [archive.check(str(p)) for p in (plain, linked, package, cut, empty)]
    assert checks == ["ok", "links", "ok", "broken", "broken"]
    assert archive.check(str(tmp_path / "none.f3d")) == "broken"


class Cloud:
    """Fusion with one design that uses another one, and Autodesk's packing."""

    def __init__(self, app, monkeypatch, linked="d1", tell=True):
        self.app, self.linked, self.tell, self.asked = app, linked, tell, []
        self.active = None
        self.monkeypatch = monkeypatch
        cloud = self
        from test_engine import Doc

        monkeypatch.setattr(
            Doc, "activate", lambda d: setattr(app, "activeDocument", d), raising=False
        )
        monkeypatch.setattr(
            Doc,
            "documentReferences",
            property(lambda d: type("R", (), {"count": int(cloud.is_linked(d))})),
            raising=False,
        )

        def text_command(command):
            assert app.activeDocument.visible, "only the active document can be packed"
            self.asked.append(command.split('"')[1])

        app.executeTextCommand = text_command

        def export(doc, folder, name, keys, status=lambda s: None):
            os.makedirs(folder, exist_ok=True)
            for key in keys:
                path = os.path.join(folder, f"{name}.{key}")
                if key == "f3d":
                    write_archive(path, links=doc.dataFile.name == self.linked)
                else:
                    open(path, "w").close()
            return list(keys), []

        monkeypatch.setattr(fe, "export_document", export)

    def is_linked(self, doc):
        return self.tell and doc.dataFile.name == self.linked

    def deliver(self):
        for folder in self.asked:
            if os.path.isdir(folder):
                write_archive(os.path.join(folder, "x.f3z"), inner=["Main.f3d", "Part.f3d"])


def names_on_disk(root):
    return sorted(
        f for d, _, fs in os.walk(root) if ".fusion-lifeboat" not in d for f in fs
        if f.endswith((".f3d", ".f3z", ".step"))
    )  # fmt: skip


def first_design(engine):
    return engine.journal.db.execute(
        "SELECT name FROM files WHERE ext = 'f3d' ORDER BY ord LIMIT 1"
    ).fetchone()["name"]


@pytest.mark.parametrize("tell", [True, False])
def test_a_design_that_uses_others_gets_a_real_f3z(env, monkeypatch, tell):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    name = first_design(engine)
    cloud = Cloud(app, monkeypatch, linked=name, tell=tell)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    for _ in range(12):
        engine.on_tick()
    assert engine.mode == "running" and len(engine.cloud) == 1  # everything else is done
    assert "Waiting for 1" in engine.message
    assert all(d.closed for d in app.opened)
    cloud.deliver()
    drive(engine)
    files = names_on_disk(root)
    assert name + ".f3z" in files and name + ".f3d" not in files and name + ".step" in files
    counts = engine.journal.counts(engine.plan)
    assert not counts["failed"] and not counts["in_progress"] and engine.mode == "idle"
    assert not os.listdir(os.path.join(root, ".fusion-lifeboat", "incoming"))
    asked = len(cloud.asked)
    engine.start_run()  # nothing to do again
    assert engine.mode == "idle" and len(cloud.asked) == asked


def test_a_f3z_that_never_comes_is_a_failure_and_the_rest_is_kept(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    name = first_design(engine)
    cloud = Cloud(app, monkeypatch, linked=name)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    for _ in range(12):
        engine.on_tick()
    engine.cloud[0]["since"] -= fe.CLOUD_TIMEOUT + 1
    for _ in range(3):
        engine.on_tick()
    assert len(cloud.asked) == 2  # a second try, alone, the document left open
    again = app.opened[-1]
    assert not again.closed and cloud.asked[1] != cloud.asked[0]
    engine.cloud[0]["since"] -= fe.CLOUD_TIMEOUT + 1
    drive(engine)
    assert again.closed and not os.path.exists(cloud.asked[1])
    assert engine.journal.counts(engine.plan)["failed"] == 1
    assert "did not deliver" in engine.journal.problems(engine.plan)[0]["error"]
    assert name + ".step" in names_on_disk(root)


def test_stopping_fusion_while_waiting_is_not_counted_as_a_crash(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    Cloud(app, monkeypatch, linked=first_design(engine))
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    for _ in range(12):
        engine.on_tick()
    engine.journal.recover()
    row = engine.journal.db.execute("SELECT * FROM tasks WHERE state = 'todo'").fetchone()
    assert row["crashes"] == 0 and "step" in row["done"] and "f3d" not in row["done"]


def test_an_older_backup_is_checked_once_and_only_bad_archives_are_redone(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    cloud = Cloud(app, monkeypatch, linked="")
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    opened = len(app.opened)
    # as 0.7.2 left it: a .f3z that holds only links
    name = first_design(engine)
    path = next(
        os.path.join(d, name) for d, _, fs in os.walk(root) if name + ".f3d" in fs
    )  # fmt: skip
    os.remove(path + ".f3d")
    write_archive(path + ".f3z", links=True)
    engine.journal.set("archives_checked", None)
    cloud.linked = name
    engine.handle("ready", {})
    while engine.audit is not None:
        engine.on_tick()
    assert engine.outcome["kind"] == "archives" and engine.outcome["text"].startswith("1 Fusion")
    engine.start_run()
    for _ in range(4):
        engine.on_tick()
    cloud.deliver()
    drive(engine)
    assert len(app.opened) == opened + 2 or len(app.opened) == opened + 1  # only that one
    assert archive.check(path + ".f3z") == "ok"


@pytest.mark.parametrize("tell", [True, False])
def test_autodesk_is_not_asked_before_the_user_agrees(env, monkeypatch, tell):  # noqa: F811
    app, root = env
    engine = scanned(root)
    name = first_design(engine)
    cloud = Cloud(app, monkeypatch, linked=name, tell=tell)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    assert cloud.asked == [] and engine.status()["held"] == 1
    files = names_on_disk(root)
    assert name + ".step" in files and name + ".f3d" not in files
    assert engine.journal.problems(engine.plan) == []
    opened = len(app.opened)
    engine.start_run()  # a later backup neither asks nor opens it again
    drive(engine)
    assert cloud.asked == [] and len(app.opened) == opened and engine.status()["held"] == 1
    engine.handle("fetch_linked", {})
    for _ in range(6):
        engine.on_tick()
    assert len(cloud.asked) == 1
    cloud.deliver()
    drive(engine)
    assert name + ".f3z" in names_on_disk(root) and engine.status()["held"] == 0


def test_the_second_try_can_work_and_closes_the_document(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    name = first_design(engine)
    cloud = Cloud(app, monkeypatch, linked=name)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    for _ in range(12):
        engine.on_tick()
    engine.cloud[0]["since"] -= fe.CLOUD_TIMEOUT + 1
    for _ in range(3):
        engine.on_tick()
    cloud.deliver()
    drive(engine)
    assert name + ".f3z" in names_on_disk(root) and all(d.closed for d in app.opened)
    assert engine.journal.counts(engine.plan)["failed"] == 0


def test_stop_during_the_second_try_closes_the_document(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    engine.save(linked_f3z=True)
    Cloud(app, monkeypatch, linked=first_design(engine))
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    for _ in range(12):
        engine.on_tick()
    engine.cloud[0]["since"] -= fe.CLOUD_TIMEOUT + 1
    for _ in range(3):
        engine.on_tick()
    engine.handle("stop", {})
    assert all(d.closed for d in app.opened)
