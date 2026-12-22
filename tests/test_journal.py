"""The journal is what makes a multi-day export safe: these tests pin down crash recovery,
quarantine, resume and the planning rules."""

import json
import time

import pytest
from lifeboat.journal import Journal


def wanted(ext):
    return {"f3d": ["f3d", "step"], "f2d": ["pdf"]}.get(ext, [])


@pytest.fixture
def j(tmp_path):
    journal = Journal(str(tmp_path / "j.sqlite"))
    scan = journal.begin_scan()
    journal.add_node("hub", None, "hub", "Hub", "Hub", None, scan, 0)
    journal.add_node("p1", "hub", "project", "Proj", "Hub/Proj", "p1", scan, 0)
    journal.add_node("f1", "p1", "folder", "Parts", "Hub/Proj/Parts", "p1", scan, 0)
    journal.add_file("a", "p1", "p1", "Top", "Top", "f3d", 3, scan, 0)
    journal.add_file("b", "f1", "p1", "Bracket", "Bracket", "f3d", 12, scan, 0)
    journal.add_file("c", "f1", "p1", "Sheet", "Sheet", "f2d", 1, scan, 1)
    journal.add_file("d", "f1", "p1", "lib", "lib", "flbr", 1, scan, 2)
    journal.end_scan(scan)
    yield journal
    journal.close()


def run_all(j, plan):
    while (t := j.next_task(plan)) is not None:
        j.start(t)
        j.finish(t, json.loads(t["wanted"]))


def test_nothing_is_planned_until_something_is_ticked(j):
    plan = j.plan(wanted)
    assert j.next_task(plan) is None


def test_ticking_a_folder_plans_its_exportable_files_only(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    assert j.counts(plan)["todo"] == 2  # Bracket and Sheet; the electronics library is skipped


def test_a_new_subfolder_of_a_ticked_folder_is_ticked_too(j):
    j.set_checked(["f1"], True)
    scan = j.begin_scan()
    j.add_node("f2", "f1", "folder", "New", "Hub/Proj/Parts/New", "p1", scan, 0)
    nodes = {n["id"]: n for n in j.tree()}
    assert nodes["f2"]["checked"] == 1


def test_latest_versions_of_all_files_come_before_older_versions(j):
    # Every design gets one safe copy first; history comes afterwards.
    j.set_checked(["p1", "f1"], True)
    j.set_global_policy({"mode": "last", "n": 2})
    plan = j.plan(wanted)
    order = []
    while (t := j.next_task(plan)) is not None:
        j.start(t)
        j.finish(t, [])
        order.append((t["file_id"], t["version"]))
    latest_part = order[:3]
    assert all(v == {"a": 3, "b": 12, "c": 1}[f] for f, v in latest_part)
    assert ("b", 11) in order[3:] and ("a", 2) in order[3:]


def test_a_project_override_changes_only_that_project(j):
    j.set_checked(["f1"], True)
    j.set_override("p1", {"mode": "all"})
    plan = j.plan(wanted)
    assert j.counts(plan)["todo"] == 12 + 1  # every version of Bracket, plus Sheet
    j.set_override("p1", None)
    plan = j.plan(wanted)
    assert j.counts(plan)["todo"] == 2


def test_older_versions_are_planned_in_the_versions_folder(j):
    j.set_checked(["f1"], True)
    j.set_global_policy({"mode": "last", "n": 2})
    plan = j.plan(wanted)
    rows = {(t["file_id"], t["version"]): t for t in [j.next_task(plan)]}
    run_all(j, plan)
    old = j.db.execute("SELECT * FROM tasks WHERE file_id='b' AND version=11").fetchone()
    assert old["rel_folder"].replace("\\", "/").endswith("Parts/Bracket/Versions/v11")
    assert old["export_name"] == "Bracket v11"
    assert rows


def test_a_task_running_when_fusion_died_is_retried_then_quarantined(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)  # Fusion crashes here
    assert j.recover(max_crashes=2) == []
    assert j.counts(plan)["todo"] == 2
    t2 = j.next_task(plan)
    assert (t2["file_id"], t2["version"]) == (t["file_id"], t["version"])
    j.start(t2)  # and crashes again on the same file
    quarantined = j.recover(max_crashes=2)
    assert [q["file_id"] for q in quarantined] == [t["file_id"]]
    # the export goes on with the next file instead of crashing forever
    nxt = j.next_task(plan)
    assert nxt is not None and nxt["file_id"] != t["file_id"]


def test_resume_after_restart_continues_where_it_stopped(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.finish(t, ["f3d", "step"])
    path = j.path
    j.close()
    again = Journal(path)
    assert again.recover() == []
    assert again.counts(plan) == {**again.counts(plan), "done": 1, "todo": 1}
    again.close()


def test_a_new_run_skips_what_is_done_and_does_not_reopen_failures(j):
    # A corrupt design made Fusion grow by 18 GB on every attempt: only Retry reopens it.
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.finish(t, json.loads(t["wanted"]))
    t = j.next_task(plan)
    j.start(t)
    j.fail(t, "boom")
    plan2 = j.plan(wanted)
    assert j.counts(plan2)["done"] == 1
    assert j.counts(plan2)["failed"] == 1 and j.counts(plan2)["todo"] == 0
    j.retry(plan2)
    assert j.counts(plan2)["todo"] == 1


def test_a_new_cloud_version_moves_the_old_latest_and_exports_both(j):
    j.set_checked(["f1"], True)
    j.set_global_policy({"mode": "last", "n": 2})
    run_all(j, j.plan(wanted))
    scan = j.begin_scan()
    j.add_node("hub", None, "hub", "Hub", "Hub", None, scan, 0)
    j.add_node("p1", "hub", "project", "Proj", "Hub/Proj", "p1", scan, 0)
    j.add_node("f1", "p1", "folder", "Parts", "Hub/Proj/Parts", "p1", scan, 0)
    j.add_file("b", "f1", "p1", "Bracket", "Bracket", "f3d", 13, scan, 0)
    j.add_file("c", "f1", "p1", "Sheet", "Sheet", "f2d", 1, scan, 1)
    j.end_scan(scan)
    plan = j.plan(wanted)
    todo = j.db.execute(
        "SELECT version FROM tasks WHERE plan=? AND state='todo' ORDER BY version", (plan,)
    ).fetchall()
    # v13 is new at the plain name, v12 must now be written into the versions folder
    assert [r["version"] for r in todo] == [12, 13]


def test_a_deleted_output_is_exported_again(j):
    j.set_checked(["f1"], True)
    run_all(j, j.plan(wanted))
    plan = j.plan(wanted, exists=lambda folder, name, key: name != "Bracket")
    assert j.counts(plan)["todo"] == 1


def test_retry_brings_back_quarantined_tasks(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    for _ in range(2):
        t = j.next_task(plan)
        j.start(t)
        j.recover(max_crashes=2)
    assert j.counts(plan)["quarantined"] == 1
    j.retry(plan)
    assert j.counts(plan)["quarantined"] == 0


def test_unticking_a_folder_skips_its_pending_tasks(j):
    j.set_checked(["f1"], True)
    j.plan(wanted)
    j.set_checked(["f1"], False)
    plan = j.plan(wanted)
    assert j.next_task(plan) is None


def test_tree_counts_files_per_folder(j):
    nodes = {n["id"]: n for n in j.tree()}
    assert nodes["f1"]["files"] == 3 and nodes["p1"]["files"] == 1
    assert nodes["f1"]["versions"] == 14


def key(t):
    return [t["file_id"], t["version"]]


def test_fusion_dying_while_writing_step_keeps_the_archive_and_goes_on(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.progress(t, [], "f3d")
    j.progress(t, ["f3d"], "step")  # Fusion hangs here and is closed in the Task Manager
    found = j.recover(max_crashes=2)
    assert found[0]["partial"].startswith("Fusion stopped while writing STEP. Kept: Fusion archive")
    row = j.db.execute("SELECT * FROM tasks WHERE file_id = ?", (t["file_id"],)).fetchone()
    assert row["state"] == "done" and json.loads(row["done"]) == ["f3d"]
    assert json.loads(row["dropped"]) == ["step"]
    assert j.next_task(plan)["file_id"] != t["file_id"]
    problems = j.problems(plan)
    assert [p["kind"] for p in problems] == ["partial"]
    # a new run does not open it again for the given-up STEP
    plan2 = j.plan(wanted)
    assert (
        j.db.execute("SELECT state FROM tasks WHERE file_id = ?", (t["file_id"],)).fetchone()[
            "state"
        ]
        == "done"
    )
    # Retry on that file tries the STEP again
    j.retry(plan2, [key(t)])
    t2 = j.next_task(plan2)
    assert t2["file_id"] == t["file_id"] and json.loads(t2["done"]) == ["f3d"]


def test_dying_while_opening_still_means_retry_then_quarantine(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.progress(t, [], "f3d")  # nothing written yet
    assert j.recover(max_crashes=2) == []
    assert j.next_task(plan)["file_id"] == t["file_id"]


def test_a_failure_keeps_formats_written_before_it(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.progress(t, ["f3d"], "step")
    j.fail(t, "STEP export returned False")
    row = j.db.execute("SELECT done FROM tasks WHERE file_id = ?", (t["file_id"],)).fetchone()
    assert json.loads(row["done"]) == ["f3d"]


def test_skip_removes_a_file_for_good_and_undo_brings_it_back(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    t = j.next_task(plan)
    j.start(t)
    j.fail(t, "InternalValidationError")
    j.skip([key(t)])
    assert [p["kind"] for p in j.problems(plan)] == ["skipped"]
    j.retry(plan)  # Retry all leaves skipped files alone
    assert (
        j.db.execute("SELECT state FROM tasks WHERE file_id = ?", (t["file_id"],)).fetchone()[
            "state"
        ]
        == "skipped"
    )
    plan2 = j.plan(wanted)  # and so does a new run
    run_all(j, plan2)
    assert (
        j.db.execute("SELECT state FROM tasks WHERE file_id = ?", (t["file_id"],)).fetchone()[
            "state"
        ]
        == "skipped"
    )
    j.unskip([key(t)])
    assert j.problems(plan2) == []
    plan3 = j.plan(wanted)
    assert j.next_task(plan3)["file_id"] == t["file_id"]


def test_old_journals_get_the_new_columns(tmp_path):
    import sqlite3

    path = str(tmp_path / "old.sqlite")
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE tasks (file_id TEXT, version INTEGER, latest INTEGER, rel_folder TEXT,"
        " export_name TEXT, ext TEXT, wanted TEXT, done TEXT DEFAULT '[]', state TEXT DEFAULT"
        " 'todo', crashes INTEGER DEFAULT 0, failures INTEGER DEFAULT 0, error TEXT, started"
        " REAL, finished REAL, seconds REAL, plan INTEGER, ord INTEGER,"
        " PRIMARY KEY (file_id, version))"
    )
    db.execute("INSERT INTO tasks (file_id, version, state) VALUES ('x', 1, 'done')")
    db.commit()
    db.close()
    j = Journal(path)
    row = j.db.execute("SELECT step, dropped, user_skip FROM tasks").fetchone()
    assert (row["step"], row["dropped"], row["user_skip"]) == (None, "[]", 0)
    j.close()


def test_pace_tells_slow_from_stuck(j):
    j.set_checked(["f1"], True)
    plan = j.plan(wanted)
    start = time.time()
    assert j.pace(start) == (None, 0)
    run_all(j, plan)
    last, hour = j.pace(start)
    assert last >= start and hour == 2
    j.db.execute("UPDATE tasks SET finished = finished - 4000")
    assert j.pace(start - 9000)[1] == 0  # nothing in the last hour
    assert j.pace(start) == (None, 0)  # an earlier run does not count
