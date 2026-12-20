"""Problem reports: what goes into the zip, and that hidden names really are hidden."""

import json
import zipfile
from urllib.parse import parse_qs, urlparse

import pytest
from lifeboat import report
from lifeboat.journal import Journal

SECRET = ["Acme Hub", "Client Project", "Load Cells", "Load Cell 50kg", "alex", "FusionBackup"]


@pytest.fixture
def setup(tmp_path):
    root = tmp_path / "FusionBackup"
    meta = root / ".fusion-lifeboat"
    meta.mkdir(parents=True)
    j = Journal(str(meta / "journal.sqlite"))
    scan = j.begin_scan()
    j.add_node("h", None, "hub", "Acme Hub", "Acme Hub", None, scan, 0)
    j.add_node("p", "h", "project", "Client Project", "Acme Hub/Client Project", "p", scan, 0)
    j.add_node("f", "p", "folder", "Load Cells", "Acme Hub/Client Project/Load Cells", "p", scan, 0)
    j.add_file("x", "f", "p", "Load Cell 50kg", "Load Cell 50kg", "f3d", 4, scan, 0)
    j.end_scan(scan)
    j.set_checked(["f"], True)
    plan = j.plan(lambda ext: ["f3d", "step"])
    t = j.next_task(plan)
    j.start(t)
    j.fail(t, "RuntimeError: STEP export of 'Load Cell 50kg' returned False")
    (meta / "export-log.txt").write_text(
        "2026-12-19 21:00:00\tOK\tAcme Hub\\Client Project\\Load Cells\\Load Cell 50kg.f3d\t.f3d\n"
        "2026-12-19 21:00:05\tFAIL\t"
        "Acme Hub\\Client Project\\Load Cells\\Load Cell 50kg.f3d\tboom\n",
        encoding="utf-8",
    )
    status = {
        "phase": "running",
        "root": str(root),
        "message": "Acme Hub\\Client Project\\Load Cells\\Load Cell 50kg.f3d: writing STEP",
        "fusion": {"exe": "C:\\Users\\alex\\AppData\\Local\\Autodesk\\Fusion360.exe"},
    }
    info = {"addin_version": "0.3.0", "fusion_version": "2707.1.38", "os": "Windows-11"}
    yield j, plan, str(meta), str(root), status, info
    j.close()


def read_zip(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n).decode("utf-8") for n in z.namelist()}


def test_the_report_holds_logs_and_counters_but_no_design(setup):
    j, plan, meta, root, status, info = setup
    path, _ = report.build(meta_dir=meta, journal=j, plan=plan, info=info, settings={},
                           status=status, hide_names=False, user="alex")  # fmt: skip
    files = read_zip(path)
    assert set(files) == {"README.txt", "export-log-tail.txt", "status.json",
                          "journal-summary.json", "settings.json"}  # fmt: skip
    assert not any(n.endswith((".f3d", ".step", ".sqlite")) for n in files)
    assert json.loads(files["journal-summary.json"])["counts"]["failed"] == 1


def test_hidden_names_leave_no_name_anywhere_in_the_report(setup):
    j, plan, meta, root, status, info = setup
    settings = {"root": root, "active_root": root}
    path, issue = report.build(meta_dir=meta, journal=j, plan=plan, info=info,
                               settings=settings, status=status, hide_names=True,
                               user="alex")  # fmt: skip
    everything = "\n".join(read_zip(path).values()) + json.dumps(issue)
    for secret in SECRET:
        assert secret not in everything, secret
    assert "File_" in everything and "Project_" in everything
    assert "<target folder>" in everything and "<user>" in everything


def test_the_same_name_always_gets_the_same_code(setup):
    a = report.code_for("file", "Load Cell 50kg")
    assert (
        a == report.code_for("file", "Load Cell 50kg") != report.code_for("file", "Load Cell 5kg")
    )
    anon = report.Anonymizer([("file", "Load Cell 50kg")])
    line = anon("OK\tA\\Load Cell 50kg.f3d\nFAIL\tA\\Load Cell 50kg.f3d")
    assert line.count(a) == 2


def test_names_inside_other_words_are_left_alone():
    anon = report.Anonymizer([("folder", "Perso")])
    assert anon("Personal\tPerso\\x") == f"Personal\t{report.code_for('folder', 'Perso')}\\x"


def test_the_github_form_is_prefilled(setup):
    j, plan, meta, root, status, info = setup
    path, issue = report.build(meta_dir=meta, journal=j, plan=plan, info=info, settings={},
                               status=status, hide_names=True, user="alex")  # fmt: skip
    url = report.issue_url("xTremePower/fusion-lifeboat", info, issue, "r.zip")
    q = parse_qs(urlparse(url).query)
    assert q["template"] == ["bug.yml"] and "2707.1.38" in q["versions"][0]
    assert "r.zip" in q["details"][0] and "Load Cell" not in q["details"][0]
