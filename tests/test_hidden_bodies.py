"""STEP files must hold the hidden bodies; those written by 0.8.2 and older are redone on demand."""

import os

import pytest
from test_archive import Cloud, first_design, names_on_disk
from test_engine import drive, env, new_engine, scanned  # noqa: F401

import FusionLifeboat as fe


class Options:  # like Fusion's: properties of the class
    def __init__(self):
        self.set = {}

    def _get(self):
        raise RuntimeError("3 : not available")  # some Fusion versions refuse to read them

    isIncludingInvisibleBodies = property(_get, lambda s, v: s.set.update(b=v))  # noqa: N815
    isIncludingInvisibleComponents = property(_get, lambda s, v: s.set.update(c=v))  # noqa: N815


def test_the_step_options_ask_for_hidden_bodies_when_fusion_has_them():
    opts = Options()
    assert fe.include_hidden(opts) and opts.set == {"b": True, "c": True}


def test_an_older_fusion_without_the_options_is_told_apart():
    class Old:
        pass

    assert fe.include_hidden(Old()) is False


def as_written_by_0_8_2(engine):
    engine.journal.db.execute("UPDATE tasks SET step_full = 0")
    engine.journal.db.commit()


def backed_up(root):
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    return engine


def test_a_new_backup_has_nothing_to_redo(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    assert engine.status()["old_steps"] == 0
    with pytest.raises(fe.UserError):
        engine.handle("redo_steps", {})


def test_only_the_old_step_files_are_written_again(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    assert engine.status()["old_steps"] == 2  # two designs; the drawing has no STEP file
    written = []
    export = fe.export_document

    def spy(doc, folder, name, keys, *more):
        written.append(keys)
        return export(doc, folder, name, keys, *more)

    monkeypatch.setattr(fe, "export_document", spy)
    engine.start_run()  # a normal backup does not redo them: the user decides
    assert engine.outcome["kind"] == "uptodate" and written == []
    engine.handle("redo_steps", {})
    drive(engine)
    assert written == [["step"], ["step"]]
    assert engine.status()["old_steps"] == 0 and engine.outcome["ok"]


def test_stopping_in_the_middle_continues_later(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    engine.handle("redo_steps", {})
    engine.on_tick()
    engine.handle("stop", {})
    engine.journal.close()
    engine = new_engine(root)
    engine.start_run()
    drive(engine)
    assert engine.status()["old_steps"] == 0
    assert engine.journal.counts(engine.plan)["done"] == 3


def test_later_hides_the_box_but_not_the_tool(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    engine.handle("steps_later", {})
    status = engine.status()
    assert status["steps_later"] and status["old_steps"] == 2


def test_a_design_waiting_for_the_ok_keeps_waiting(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    name = first_design(engine)
    cloud = Cloud(app, monkeypatch, linked=name)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    as_written_by_0_8_2(engine)
    engine.handle("redo_steps", {})
    drive(engine)
    assert cloud.asked == [] and engine.status()["held"] == 1  # still no email
    assert engine.status()["old_steps"] == 0
    assert name + ".step" in names_on_disk(root)


def test_a_format_fusion_hung_on_is_not_tried_again(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    engine.journal.db.execute(
        """UPDATE tasks SET dropped = '["f3d"]', error = 'x', done = '["step"]'"""
    )
    assert engine.status()["old_steps"] == 0


def test_the_inventory_message_is_translated(env):  # noqa: F811
    _, root = env
    engine = new_engine(root)
    engine.save(language="fr")
    engine.apply_language()
    try:
        engine.start_scan()
        assert "trouvés pour l'instant" in engine.status()["message"]
    finally:
        engine.save(language="en")
        engine.apply_language()
    assert os.path.isdir(root)


def test_redoing_the_step_files_can_be_cancelled(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    engine.handle("redo_steps", {})
    engine.on_tick()  # one of the two is written
    engine.handle("pause", {})
    assert engine.status()["steps_pending"] == 1
    engine.handle("cancel_steps", {})
    assert engine.mode == "idle" and engine.status()["steps_pending"] == 0
    engine.start_run()
    assert engine.outcome["kind"] == "uptodate"  # nothing opened again
    assert engine.status()["old_steps"] == 1  # and it can still be done later


def test_cancelling_keeps_a_design_waiting_for_the_ok(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = scanned(root)
    Cloud(app, monkeypatch, linked=first_design(engine))
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    as_written_by_0_8_2(engine)
    engine.handle("redo_steps", {})
    engine.handle("pause", {})
    engine.handle("cancel_steps", {})
    assert engine.status()["held"] == 1


def test_a_step_file_that_is_gone_is_not_called_saved(env):  # noqa: F811
    _, root = env
    engine = backed_up(root)
    as_written_by_0_8_2(engine)
    engine.handle("redo_steps", {})
    engine.handle("pause", {})
    for folder, _, files in os.walk(root):
        for name in files:
            if name.endswith(".step"):
                os.remove(os.path.join(folder, name))
    engine.handle("cancel_steps", {})
    assert engine.status()["steps_pending"] == 2
