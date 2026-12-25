import json
import os
import sys

import pytest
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


GB = 1024


def test_fusion_above_its_memory_limit_asks_for_a_restart():
    # First full backup: Fusion grew to 50+ GB and the whole PC became unstable.
    verdict = status.guard(fusion={"private_mb": 30 * GB}, system={"total_mb": 64 * GB})
    assert verdict and verdict[0] == "restart" and "start it again" in verdict[1]


def test_the_automatic_limit_is_40_percent_of_ram_so_small_pcs_are_protected_too():
    small_pc = {"total_mb": 16 * GB}
    assert status.guard(fusion={"private_mb": 6 * GB}, system=small_pc) is None
    assert status.guard(fusion={"private_mb": 7 * GB}, system=small_pc)[0] == "restart"
    assert status.guard(fusion={"private_mb": 30 * GB}, system={"total_mb": 64 * GB},
                        max_fusion_gb=40) is None  # fmt: skip


def test_a_pc_almost_out_of_commit_memory_asks_for_a_restart_when_fusion_holds_it():
    nearly_full = {"total_mb": 64 * GB, "commit_limit_mb": 113 * GB, "commit_used_mb": 112 * GB}
    assert status.guard(fusion={"private_mb": 30 * GB}, system=nearly_full,
                        max_fusion_gb=40)[0] == "restart"  # fmt: skip


def test_a_pc_full_because_of_other_programs_pauses_and_says_so():
    # Live case: 97.5 of 115 GB committed while Fusion held only 5.8 GB.
    full = {"total_mb": 64 * GB, "commit_limit_mb": 115 * GB, "commit_used_mb": 98 * GB}
    action, message = status.guard(fusion={"private_mb": 6 * GB}, system=full)
    assert action == "pause" and "other programs" in message


def test_low_disk_space_pauses_on_the_backup_disk_and_on_the_windows_disk():
    assert status.guard(target_free_gb=2.0)[0] == "pause"
    message = status.guard(target_free_gb=200, system_free_gb=1.5)[1]
    assert "Windows disk" in message or "startup disk" in message  # the second on a Mac
    assert status.guard(target_free_gb=200, system_free_gb=50) is None


def test_no_measurements_means_no_guard_rather_than_a_false_alarm():
    assert status.guard() is None


def test_a_mac_under_critical_memory_pressure_stops_the_backup():
    mac = {"total_mb": 16 * GB, "pressure": 4}
    assert status.guard(fusion={"private_mb": 5 * GB}, system=mac)[0] == "restart"
    action, message = status.guard(fusion={"private_mb": 1 * GB}, system=mac)
    assert action == "pause" and "restart the Mac" in message
    for level in (1, 2, None):
        calm = {**mac, "pressure": level}
        assert status.guard(fusion={"private_mb": 5 * GB}, system=calm) is None


def test_a_running_process_is_seen_and_a_missing_one_is_not():
    assert status.pid_alive(os.getpid())
    assert not status.pid_alive(0) and not status.pid_alive(-1)


@pytest.mark.skipif(sys.platform != "darwin", reason="needs a real Mac")
def test_the_measurements_work_on_a_real_mac():
    memory = status.process_memory()
    assert 1 < memory["private_mb"] < 4000 and memory["working_mb"] > 1
    system = status.system_memory()
    assert system["total_mb"] > 2000 and system["pressure"] in (1, 2, 4)
    assert os.path.exists(status.process_exe())
    assert status.disk_free_gb(status.system_drive()) > 0


def test_restarting_fusion_is_advised_when_it_frees_enough():
    # Live case: 96.8 of 112.5 GB committed, 18.9 by Fusion. Without it, 69 %: a restart helps.
    pc = {"total_mb": 65172, "commit_limit_mb": 115172, "commit_used_mb": 99113}
    assert status.guard(fusion={"private_mb": 19324}, system=pc)[0] == "restart"
