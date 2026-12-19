"""The engine against a fake Fusion: inventory, selection, backup, a crash in the middle and
the restart that follows. Fusion's own exporters are replaced by a function that writes small
files, so these tests check the orchestration, not Fusion."""

import json
import os

import pytest

import FusionLifeboat as fe


class Coll(list):
    @property
    def count(self):
        return len(self)

    def item(self, i):
        return self[i]

    def asArray(self):  # noqa: N802 - Fusion's name
        return list(self)


class File:
    def __init__(self, fid, name, ext, latest):
        self.id, self.name, self.fileExtension, self.versionNumber = fid, name, ext, latest
        self.versions = Coll(Version(self, v) for v in range(latest, 0, -1))

    def download(self, path, _):
        with open(path, "w") as f:
            f.write(self.name)
        return True


class Version(File):
    def __init__(self, parent, number):
        self.id, self.name, self.fileExtension = parent.id, parent.name, parent.fileExtension
        self.versionNumber = number


class Folder:
    def __init__(self, fid, name, files=(), folders=()):
        self.id, self.name = fid, name
        self.dataFiles, self.dataFolders = Coll(files), Coll(folders)


class Project:
    def __init__(self, pid, name, root):
        self.id, self.name, self.rootFolder = pid, name, root


class Hub:
    def __init__(self, hid, name, projects):
        self.id, self.name, self.dataProjects = hid, name, Coll(projects)


class Doc:
    def __init__(self, data_file, modified=False, visible=True):
        self.dataFile, self.isModified, self.closed = data_file, modified, False
        self.visible = visible

    def close(self, save):
        assert save is False  # the backup must never save into the user's cloud
        self.closed = True


class Documents(Coll):
    def __init__(self, app):
        super().__init__()
        self.app = app

    def open(self, data_file, visible):
        if data_file.id in self.app.crash_on:
            raise SystemExit("Fusion crashed")  # stands for the process dying
        doc = Doc(data_file, visible=visible)
        self.app.opened.append(doc)
        return doc


class Palette:
    isVisible = False

    def __init__(self):
        self.incomingFromHTML = Coll()
        self.incomingFromHTML.add = self.incomingFromHTML.append
        self.sent = []

    def sendInfoToHTML(self, action, data):  # noqa: N802
        self.sent.append((action, json.loads(data)))


class Palettes:
    def __init__(self):
        self.palette = None

    def itemById(self, _):  # noqa: N802
        return self.palette

    def add(self, *args):
        self.palette = Palette()
        return self.palette


class UI:
    def __init__(self):
        self.palettes = Palettes()


class Data:
    def __init__(self, hubs):
        self.dataHubs = Coll(hubs)
        self.files = {}

        def walk(folder):
            for f in folder.dataFiles:
                self.files[f.id] = f
            for sub in folder.dataFolders:
                walk(sub)

        for hub in hubs:
            for project in hub.dataProjects:
                walk(project.rootFolder)

    def findFileById(self, fid):  # noqa: N802
        return self.files.get(fid)


class App:
    version = "test"

    def __init__(self):
        self.userInterface = UI()
        bracket = File("b", "Bracket", "f3d", 3)
        sheet = File("s", "Sheet", "f2d", 1)
        top = File("t", "Top", "f3d", 1)
        lib = File("l", "Power", "flbr", 1)
        parts = Folder("fold-parts", "Parts", [bracket, sheet, lib])
        root = Folder("root-p1", "root", [top], [parts])
        other = Project("p2", "Other", Folder("root-p2", "root", [File("o", "Other", "f3d", 1)]))
        self.data = Data([Hub("h1", "My Hub", [Project("p1", "Proj", root), other])])
        self.documents = Documents(self)
        self.opened = []
        self.crash_on = set()

    def fireCustomEvent(self, *a):  # noqa: N802
        pass


@pytest.fixture
def env(tmp_path, monkeypatch):
    app = App()
    monkeypatch.setattr(fe.adsk.core.Application, "get", staticmethod(lambda: app), raising=False)
    monkeypatch.setattr(fe, "SETTINGS", str(tmp_path / "appdata" / "FusionLifeboat" / "s.json"))
    monkeypatch.setattr(fe, "OLD_SETTINGS", str(tmp_path / "addin" / "settings.json"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))
    monkeypatch.setattr(fe, "fire_later", lambda delay, event_id: None)

    def fake_export(doc, folder, name, keys, status=lambda s: None):
        os.makedirs(folder, exist_ok=True)
        for key in keys:
            status(key)
            ext = {"f3d": ".f3d", "step": ".step", "pdf": ".pdf", "dxf": " - Sketches"}[key]
            with open(os.path.join(folder, name + ext), "w") as f:
                f.write(f"v{doc.dataFile.versionNumber}")
        return list(keys), [f"{len(keys)} files"]

    monkeypatch.setattr(fe, "export_document", fake_export)
    target = tmp_path / "backup"
    target.mkdir()
    return app, str(target)


def drive(engine, limit=500):
    """Process ticks until the engine is idle or paused."""
    for _ in range(limit):
        if engine.mode not in ("scanning", "running"):
            return
        engine.on_tick()
    raise AssertionError("engine did not finish")


def finish_countdown(engine):
    """After a restart the backup waits for a countdown; let it run out."""
    assert engine.mode == "countdown"
    engine.countdown_until = 0
    engine.on_tick()


def new_engine(root):
    engine = fe.Engine()
    engine.open_root(root)
    return engine


def scanned(root):
    engine = new_engine(root)
    engine.start_scan()
    drive(engine)
    return engine


def test_inventory_builds_the_tree_without_opening_anything(env):
    app, root = env
    engine = scanned(root)
    nodes = {n["id"]: n for n in engine.journal.tree()}
    assert nodes["fold-parts"]["rel_path"] == os.path.join("My Hub", "Proj", "Parts")
    assert nodes["fold-parts"]["files"] == 3 and nodes["p1"]["files"] == 1
    assert app.opened == []
    assert engine.journal.get("scan_complete") is True


def test_backup_keeps_the_cloud_tree_and_closes_every_document(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    base = os.path.join(root, "My Hub", "Proj")
    # one folder per design or drawing, inside the cloud tree
    assert os.path.exists(os.path.join(base, "Top", "Top.f3d"))
    assert os.path.exists(os.path.join(base, "Parts", "Bracket", "Bracket.step"))
    assert os.path.exists(os.path.join(base, "Parts", "Sheet", "Sheet.pdf"))
    assert not os.path.exists(os.path.join(root, "My Hub", "Other"))  # not ticked
    assert app.opened and all(d.closed for d in app.opened)
    counts = engine.journal.counts(engine.plan)
    assert counts["done"] == 3 and counts["failed"] == 0
    status = json.load(open(os.path.join(root, ".fusion-lifeboat", "status.json")))
    assert status["phase"] == "idle" and status["counts"]["done"] == 3


def test_older_versions_follow_the_project_policy(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["fold-parts"], "checked": True})
    engine.handle("policy", {"project_id": "p1", "policy": {"mode": "all"}})
    engine.start_run()
    drive(engine)
    design = os.path.join(root, "My Hub", "Proj", "Parts", "Bracket")
    assert sorted(os.listdir(os.path.join(design, "Versions"))) == ["v1", "v2"]
    v1 = os.path.join(design, "Versions", "v1")
    assert {"Bracket v1.f3d", "Bracket v1.step"} <= set(os.listdir(v1))
    with open(os.path.join(v1, "Bracket v1.f3d")) as f:
        assert f.read() == "v1"  # the old version itself, not the latest one copied
    assert os.path.exists(os.path.join(design, "Bracket.f3d"))  # latest at the top


def test_a_design_that_crashes_fusion_is_quarantined_and_the_rest_is_saved(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    app.crash_on.add("b")
    for _attempt in range(2):  # Fusion dies twice on Bracket and is restarted each time
        with pytest.raises(SystemExit):
            drive(engine)
        engine.journal.close()
        engine = fe.Engine()
        engine.resume_after_restart()
        finish_countdown(engine)
    assert engine.mode == "running"
    drive(engine)
    counts = engine.journal.counts(engine.plan)
    assert counts["quarantined"] == 1 and counts["done"] == 2
    assert [p["export_name"] for p in engine.journal.problems(engine.plan)] == ["Bracket"]
    assert any(r["tag"] == "QUARANTINE" for r in engine.recent)
    assert app.userInterface.palettes.palette is not None  # the panel opened by itself


def test_a_document_the_user_has_open_with_changes_is_left_alone(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    mine = Doc(app.data.files["t"], modified=True)
    app.documents.append(mine)
    engine.start_run()
    drive(engine)
    assert not mine.closed
    assert engine.journal.counts(engine.plan)["failed"] == 1


def test_many_failures_in_a_row_pause_instead_of_burning_through_the_list(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts", "p2"], "checked": True})
    engine.save(max_failures_in_a_row=2)
    engine.start_run()
    app.data.files.clear()  # offline: nothing can be found any more
    drive(engine)
    assert engine.mode == "paused"
    assert engine.journal.counts(engine.plan)["todo"] >= 1


def test_a_second_run_only_does_what_is_new(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    opened = len(app.opened)
    engine.start_run()
    assert engine.mode == "idle" and "Nothing to do" in engine.message
    assert len(app.opened) == opened


def test_panel_errors_are_reported_not_raised(env):
    app, root = env
    engine = fe.Engine()
    with pytest.raises(fe.UserError):
        engine.handle("scan", {})


def test_the_panel_gets_a_real_file_url_not_a_windows_path():
    # A bare path made Fusion show "This site can't be reached" (file:///C:/%5CUsers%5C...).
    url = fe.file_url(r"C:\Users\alex\Downloads\fusion-lifeboat-main\FusionLifeboat\palette.html")
    assert (
        url == "file:///C:/Users/alex/Downloads/fusion-lifeboat-main/FusionLifeboat/palette.html"
    )
    assert fe.file_url(r"D:\My Add-ins\palette.html") == "file:///D:/My%20Add-ins/palette.html"
    assert fe.file_url("/Users/z/palette.html") == "file:///Users/z/palette.html"


def test_a_big_folder_is_read_in_small_steps_so_fusion_stays_responsive(env, monkeypatch):
    # A real folder had 499 files: read in one step, Fusion froze for a long time.
    app, root = env
    big = [File(f"x{i}", "Same" if i % 7 == 0 else f"Part {i}", "f3d", 1) for i in range(60)]
    app.data.dataHubs[0].dataProjects[1].rootFolder.dataFiles = Coll(big)
    reads = []
    original = Engine_scan_job = fe.Engine.scan_job

    def counting(self, job):
        before = self.scan_counts["files"]
        Engine_scan_job(self, job)
        reads.append(self.scan_counts["files"] - before)

    monkeypatch.setattr(fe.Engine, "scan_job", counting)
    engine = scanned(root)
    assert max(reads) <= fe.SCAN_CHUNK
    names = [
        r["export_name"]
        for r in engine.journal.db.execute(
            "SELECT export_name FROM files WHERE folder_id = 'p2' ORDER BY ord"
        )
    ]
    assert len(names) == 60 and names[:2] == ["Same", "Part 1"]
    assert names.count("Same") == 1 and "Same_2" in names  # duplicates still get _2, _3
    assert original is not None


def test_the_panel_says_what_just_finished_instead_of_only_idle(env):
    # "idle" alone left the user guessing whether the inventory had ended or crashed.
    app, root = env
    engine = scanned(root)
    status = engine.status()
    assert status["phase"] == "idle"
    assert status["outcome"]["kind"] == "scan" and status["outcome"]["ok"]
    assert "folders" in status["outcome"]["text"] and "files" in status["outcome"]["text"]
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    assert engine.status()["outcome"] is None  # a new activity replaces the old result
    drive(engine)
    assert engine.status()["outcome"]["kind"] == "run"
    reopened = new_engine(root)  # the panel or Fusion restarted: the result is still there
    assert reopened.status()["outcome"]["kind"] == "run"


def test_inventory_status_shows_live_counts_and_running_time(env):
    app, root = env
    engine = new_engine(root)
    engine.start_scan()
    engine.on_tick()
    engine.on_tick()
    status = engine.status()
    assert status["phase"] == "scanning" and status["scan"]["files"] >= 0
    assert status["started"] and status["elapsed_text"].endswith("s")


def test_settings_survive_replacing_the_add_in_folder(env, tmp_path):
    # Users update by replacing the whole add-in folder; the running backup must still resume.
    old = tmp_path / "addin" / "settings.json"
    old.parent.mkdir()
    old.write_text('{"root": "D:/Backup", "active_root": "D:/Backup", "pause": 5}')
    assert fe.load_settings()["pause"] == 5  # moved from the old place on first read
    old.unlink()  # the add-in folder is replaced by a new download
    assert fe.load_settings()["active_root"] == "D:/Backup"
    assert "FusionLifeboat" in fe.SETTINGS and "addin" not in fe.SETTINGS


def test_status_says_since_when_the_current_file_is_running(env, monkeypatch):
    # The outside monitor shows "busy on this file for 3 min" while Fusion is frozen.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    seen = []
    real = fe.export_document

    def spy(doc, folder, name, keys, status=lambda s: None):
        seen.append(dict(engine.status()["current"]))
        return real(doc, folder, name, keys, status)

    monkeypatch.setattr(fe, "export_document", spy)
    engine.start_run()
    drive(engine)
    assert seen and seen[0]["since"] <= __import__("time").time()
    assert seen[0]["file"].endswith("Top.f3d")


def test_memory_guard_stops_between_files_and_the_restart_continues(env, monkeypatch):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    usage = {"mb": 4 * 1024}
    monkeypatch.setattr(fe.lbstatus, "process_memory", lambda: {"private_mb": usage["mb"]})
    monkeypatch.setattr(fe.lbstatus, "system_memory", lambda: {"total_mb": 64 * 1024})
    engine.start_run()
    engine.on_tick()  # one file at normal memory
    usage["mb"] = 40 * 1024  # Fusion has grown
    engine.on_tick()
    assert engine.mode == "restart" and "start it again" in engine.message
    assert engine.journal.counts(engine.plan)["in_progress"] == 0  # stopped between files
    done_before = engine.journal.counts(engine.plan)["done"]
    engine.journal.close()
    usage["mb"] = 3 * 1024  # Fusion restarted: memory is back to normal
    restarted = fe.Engine()
    restarted.resume_after_restart()
    finish_countdown(restarted)
    assert restarted.mode == "running"
    drive(restarted)
    assert restarted.journal.counts(restarted.plan)["done"] == 3 > done_before


def test_continue_anyway_is_possible_from_the_restart_state(env, monkeypatch):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    monkeypatch.setattr(fe.lbstatus, "process_memory", lambda: {"private_mb": 50 * 1024})
    monkeypatch.setattr(fe.lbstatus, "system_memory", lambda: {"total_mb": 64 * 1024})
    engine.files_this_session = 40  # Fusion grew while exporting in this session
    engine.start_run()
    engine.on_tick()
    assert engine.mode == "restart"
    engine.handle("settings", {"max_fusion_gb": 60})
    engine.handle("resume", {})
    drive(engine)
    assert engine.journal.counts(engine.plan)["done"] == 1


def test_designs_open_in_the_background_and_drawings_with_a_window(env):
    # A window means a tab, a 3D display and graphics memory: not needed to export a design.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    by_name = {d.dataFile.name: d.visible for d in app.opened}
    assert by_name["Bracket"] is False and by_name["Top"] is False
    assert by_name["Sheet"] is True  # drawings are exported as the active document


def test_a_design_that_fails_in_the_background_is_retried_with_a_window(env, monkeypatch):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    real = fe.export_document

    def picky(doc, folder, name, keys, status=lambda s: None):
        if not doc.visible:
            raise RuntimeError("needs a window")
        return real(doc, folder, name, keys, status)

    monkeypatch.setattr(fe, "export_document", picky)
    engine.start_run()
    drive(engine)
    assert engine.journal.counts(engine.plan)["done"] == 1
    assert [d.visible for d in app.opened] == [False, True] and all(d.closed for d in app.opened)
    assert "(with window)" in engine.recent[1]["detail"]


def test_memory_growth_is_measured_per_step(env, monkeypatch):
    # To find out what makes Fusion grow: open, archive, STEP, sketch DXF or close.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    memory = iter(range(1000, 100000, 100))
    monkeypatch.setattr(fe.lbstatus, "process_memory", lambda: {"private_mb": next(memory)})
    engine.start_run()
    drive(engine)
    ok = next(r for r in engine.recent if r["tag"] == "OK")
    assert "mem +" in ok["detail"] and "open +100" in ok["detail"] and "step +100" in ok["detail"]
    by_step = engine.status()["memory_by_step"]
    assert by_step["open"]["files"] == 1 and by_step["close"]["mb"] == 100


def test_memory_already_full_before_any_export_pauses_instead_of_asking_restarts(env, monkeypatch):
    # Windows itself was at 112/113 GB: asking for Fusion restarts only looped.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    monkeypatch.setattr(fe.lbstatus, "process_memory", lambda: {"private_mb": 3000})
    monkeypatch.setattr(
        fe.lbstatus,
        "system_memory",
        lambda: {"total_mb": 64 * 1024, "commit_limit_mb": 115000, "commit_used_mb": 112000},
    )
    engine.start_run()
    engine.on_tick()
    assert engine.mode == "paused" and "Windows" in engine.message
    assert engine.journal.get("run")["state"] == "paused"  # no automatic resume loop


def test_a_design_that_made_fusion_grow_a_lot_is_not_opened_a_second_time(env, monkeypatch):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    usage = {"mb": 3000}
    monkeypatch.setattr(fe.lbstatus, "process_memory", lambda: {"private_mb": usage["mb"]})

    def corrupt(doc, folder, name, keys, status=lambda s: None):
        usage["mb"] += 18000  # like the corrupt Bottle design
        raise RuntimeError("failed to find product")

    monkeypatch.setattr(fe, "export_document", corrupt)
    engine.start_run()
    engine.on_tick()
    assert len(app.opened) == 1  # no second, visible attempt
    assert engine.journal.counts(engine.plan)["failed"] == 1


def start_and_crash(root, app):
    """Start the backup and let Fusion die on the first file."""
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    app.crash_on.update({"t", "b", "s"})
    with pytest.raises(SystemExit):
        drive(engine)
    engine.journal.close()


def test_after_a_restart_the_backup_waits_and_can_be_cancelled_from_the_panel(env):
    # Resuming at once froze a Fusion that had barely started, with no way out.
    app, root = env
    start_and_crash(root, app)
    app.crash_on.clear()
    engine = fe.Engine()
    engine.resume_after_restart()
    assert engine.mode == "countdown" and app.opened == []  # nothing opened yet
    engine.on_tick()
    assert engine.mode == "countdown"  # still waiting: Fusion stays usable
    engine.handle("dont_resume", {})
    assert engine.mode == "paused" and engine.journal.get("run")["state"] == "paused"
    engine.journal.close()
    again = fe.Engine()
    again.resume_after_restart()
    assert again.mode == "idle"  # a cancelled backup does not come back by itself


def test_resume_now_skips_the_countdown(env):
    app, root = env
    start_and_crash(root, app)
    app.crash_on.clear()
    engine = fe.Engine()
    engine.resume_after_restart()
    engine.handle("resume", {})
    assert engine.mode == "running"


def test_fusion_dying_right_after_each_resume_stops_the_automatic_resumes(env):
    app, root = env
    start_and_crash(root, app)  # crashes on every file, every time
    for _ in range(fe.MAX_AUTO_RESUMES):
        engine = fe.Engine()
        engine.resume_after_restart()
        finish_countdown(engine)
        with pytest.raises(SystemExit):
            drive(engine)
        engine.journal.close()
    engine = fe.Engine()
    engine.resume_after_restart()
    assert engine.mode == "paused" and "in a row" in engine.message


def test_dont_show_again_for_the_start_warning_is_remembered(env):
    app, root = env
    engine = new_engine(root)
    assert engine.snapshot()["settings"]["hide_start_warning"] is False  # shown by default
    engine.handle("settings", {"hide_start_warning": True})
    assert fe.Engine().snapshot()["settings"]["hide_start_warning"] is True


def test_the_monitor_opens_by_itself_when_a_backup_starts_and_never_twice(env, monkeypatch):
    app, root = env
    launched = []
    open_now = {"yes": False}
    monkeypatch.setattr(fe, "monitor_running", lambda: open_now["yes"])

    def launch():
        launched.append(1)
        open_now["yes"] = True

    monkeypatch.setattr(fe, "launch_monitor", launch)
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    assert launched == [1]
    engine.handle("open_monitor", {})  # already open: nothing more
    assert launched == [1]
    drive(engine)


def test_the_monitor_does_not_open_by_itself_when_switched_off(env, monkeypatch):
    app, root = env
    launched = []
    monkeypatch.setattr(fe, "monitor_running", lambda: False)
    monkeypatch.setattr(fe, "launch_monitor", lambda: launched.append(1))
    engine = scanned(root)
    engine.handle("settings", {"open_monitor": False})
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    assert launched == []
    engine.handle("open_monitor", {})  # the button still works
    assert launched == [1]


def test_the_add_in_opens_the_window_version_of_the_monitor():
    assert fe.MONITOR_SCRIPT.endswith("FusionLifeboat-Window.ps1")
    assert os.path.exists(fe.MONITOR_SCRIPT)  # shipped inside the add-in folder


def test_unblocking_the_monitor_files_never_fails(tmp_path, monkeypatch):
    (tmp_path / "x.ps1").write_text("x")
    monkeypatch.setattr(fe, "MONITOR_DIR", str(tmp_path))
    fe.unblock_monitor_files()  # no Zone.Identifier here: nothing happens, no error
    assert (tmp_path / "x.ps1").exists()


def test_report_from_the_panel_makes_a_zip_next_to_the_journal(env):
    app, root = env
    engine = scanned(root)
    result = engine.handle("report", {"hide_names": True})
    assert result["path"].endswith(".zip") and os.path.exists(result["path"])
    assert ".fusion-lifeboat" in result["path"] and "github.com" in result["url"]


def test_a_backup_in_the_old_layout_must_be_reorganized_before_continuing(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    task = engine.journal.db.execute("SELECT * FROM tasks WHERE file_id='t'").fetchone()
    # make it look like the old version wrote it flat
    base = os.path.join(root, task["rel_folder"], task["export_name"])
    flat = os.path.join(root, "My Hub", "Proj", "Top")
    os.replace(base + ".f3d", flat + ".f3d")
    engine.journal.relocate("t", task["version"], os.path.join("My Hub", "Proj"), "Top",
                            ["f3d"])  # fmt: skip
    engine.journal.set("layout", 1)
    engine.journal.commit()
    reopened = new_engine(root)
    assert reopened.snapshot()["layout_pending"] == 1
    with pytest.raises(fe.UserError):
        reopened.start_run()
    reopened.handle("reorganize", {})
    assert os.path.exists(os.path.join(root, "My Hub", "Proj", "Top", "Top.f3d"))
    assert reopened.snapshot()["layout_pending"] == 0
    assert "Nothing was exported again" in reopened.message


def test_resume_is_refused_until_the_old_layout_is_reorganized(env):
    # Found live: the banner showed "Paused" and Resume would have mixed both layouts.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    engine.on_tick()  # one file written
    engine.pause()
    done = engine.journal.db.execute("SELECT * FROM tasks WHERE state='done'").fetchone()
    flat = os.path.join(root, "My Hub", "Proj", done["export_name"])
    os.replace(os.path.join(root, done["rel_folder"], done["export_name"] + ".f3d"), flat + ".f3d")
    engine.journal.relocate(done["file_id"], done["version"], os.path.join("My Hub", "Proj"),
                            done["export_name"], ["f3d"])  # fmt: skip
    pending = engine.journal.db.execute("SELECT * FROM tasks WHERE state='todo'").fetchone()
    engine.journal.relocate(pending["file_id"], pending["version"], "old/flat/place",
                            pending["export_name"], [])  # fmt: skip
    engine.journal.set("layout", 1)
    engine.journal.commit()
    engine.layout_pending = 0
    with pytest.raises(fe.UserError):
        engine.resume()
    engine.handle("reorganize", {})
    row = engine.journal.db.execute(
        "SELECT rel_folder FROM tasks WHERE file_id=? AND version=?",
        (pending["file_id"], pending["version"]),
    ).fetchone()
    assert row["rel_folder"] != "old/flat/place"  # not yet exported: points to the new layout
    engine.resume()
    drive(engine)
    assert engine.journal.counts(engine.plan)["done"] == 3


def test_a_moved_backup_folder_is_reported_and_continues_from_its_new_place(env, tmp_path):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    drive(engine)
    engine.journal.close()
    moved = str(tmp_path / "other disk" / "backup")
    os.makedirs(os.path.dirname(moved))
    os.replace(root, moved)  # the user moves the whole folder
    panel = fe.Engine()
    snap = panel.handle("ready", {})
    assert snap["root"] is None and snap["missing_root"] == root
    panel.open_root(moved)  # what "Choose..." does with the new place
    panel.start_run()
    assert "Nothing to do" in panel.message  # everything already saved is recognised
