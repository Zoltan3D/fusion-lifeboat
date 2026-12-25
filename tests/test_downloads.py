"""Fusion sometimes loses its connection to the cloud and every file fails to download."""

import time

from test_engine import drive, env, new_engine, scanned  # noqa: F401

OFFLINE = "3 : \u00c9chec du t\u00e9l\u00e9chargement du fichier."


def offline(app, monkeypatch, ids):
    """documents.open fails for these files, as Fusion does (in the user's language)."""
    real = type(app.documents).open
    ids = set(ids)

    def opening(self, data_file, visible):
        if data_file.id in ids:
            raise RuntimeError(OFFLINE)
        return real(self, data_file, visible)

    monkeypatch.setattr(type(app.documents), "open", opening)
    return ids


def ticked(root):
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    return engine


def test_a_failed_download_is_tried_again_before_the_end(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = ticked(root)
    down = offline(app, monkeypatch, ["b"])
    engine.start_run()
    while engine.journal.counts(engine.plan)["failed"] == 0:
        engine.on_tick()
    down.clear()
    drive(engine)
    assert engine.outcome["ok"] and engine.journal.counts(engine.plan)["done"] == 3


def test_it_is_tried_only_twice_per_run_and_again_at_the_next_start(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = ticked(root)
    down = offline(app, monkeypatch, ["b"])
    engine.start_run()
    drive(engine)
    row = engine.journal.db.execute("SELECT * FROM tasks WHERE file_id = 'b'").fetchone()
    assert row["state"] == "failed" and row["failures"] == 2
    down.clear()
    engine.journal.close()
    engine = new_engine(root)
    engine.start_run()  # no need to press Retry
    drive(engine)
    assert engine.outcome["ok"]


def test_many_failed_downloads_ask_for_a_fusion_restart(env, monkeypatch):  # noqa: F811
    app, root = env
    engine = ticked(root)
    engine.save(max_failures_in_a_row=2)
    down = offline(app, monkeypatch, ["t", "b", "s"])
    engine.start_run()
    drive(engine)
    assert engine.mode == "restart" and "connection to Autodesk" in engine.message
    down.clear()  # Fusion is started again
    engine.journal.close()
    engine = new_engine(root)
    engine.resume_after_restart()
    assert engine.mode == "countdown"
    engine.countdown_until = 0
    engine.on_tick()
    drive(engine)
    assert engine.outcome["ok"] and engine.journal.counts(engine.plan)["done"] == 3


def test_another_failure_still_waits_for_retry_and_is_counted_apart(env):  # noqa: F811
    app, root = env
    engine = ticked(root)
    engine.start_run()
    drive(engine)
    engine.journal.db.execute(
        "UPDATE tasks SET state = 'failed', done = '[]', error = 'RuntimeError: 2 : occ',"
        " finished = ? WHERE file_id = 'b'",
        (time.time() - 3600,),
    )
    engine.handle("check", {"ids": ["p2"], "checked": True})
    engine.start_run()
    drive(engine)
    text = engine.outcome["text"]
    assert "0 failed" in text and "1 had already failed before" in text
