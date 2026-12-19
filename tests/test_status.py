import json

from lifeboat import status


def test_status_is_written_atomically_and_readable(tmp_path):
    path = tmp_path / "meta" / "status.json"
    data = status.build(phase="running", root=str(tmp_path), counts={"todo": 3, "done": 1})
    status.write_atomic(str(path), data)
    loaded = json.loads(path.read_text())
    assert loaded["phase"] == "running" and loaded["total"] == 4 and loaded["finished"] == 1
    assert not list(path.parent.glob("*.tmp"))  # no leftovers a reader could pick up


def test_eta_counts_remaining_tasks_and_the_pause():
    assert status.eta_seconds({"todo": 9, "in_progress": 1}, 10.0, 2.0) == 120
    assert status.eta_seconds({"todo": 5}, None, 2.0) is None


def test_durations_are_human_readable():
    assert status.format_duration(3 * 86400 + 5 * 3600) == "3 d 5 h"
    assert status.format_duration(3700) == "1 h 01 min"
    assert status.format_duration(None) == "unknown"


def test_edition_comes_from_the_webdeploy_stream():
    # The supervisor must restart the same Fusion: standard (production) or Insider.
    prod = r"C:\Users\z\AppData\Local\Autodesk\webdeploy\production\abc123\Fusion360.exe"
    insider = r"C:\Users\z\AppData\Local\Autodesk\webdeploy\insider\def456\Fusion360.exe"
    assert status.edition_of(prod) == "production"
    assert status.edition_of(insider) == "insider"
    assert status.edition_of(r"D:\Fusion\Fusion360.exe") is None
