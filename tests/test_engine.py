"""The engine against a fake Fusion: inventory, selection, backup, a crash in the middle and
the restart that follows. Fusion's own exporters are replaced by a function that writes small
files, so these tests check the orchestration, not Fusion."""

import json
import os
import sys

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
    monkeypatch.setattr(fe, "reveal", lambda path: None)  # no Explorer or Finder windows
    monkeypatch.setattr(fe, "launch_monitor", lambda root=None, tab="": None)  # nor ours

    def fake_export(doc, folder, name, keys, status=lambda s: None):
        os.makedirs(folder, exist_ok=True)
        names = {v: k for k, v in fe.STEP_KEYS.items()}
        for key in keys:
            status(names[key])  # the real export shows "Fusion archive", "STEP"...
            ext = {"f3d": ".f3d", "step": ".step", "pdf": ".pdf", "dxf": " - Sketches"}[key]
            with open(os.path.join(folder, name + ext), "w") as f:
                f.write(f"v{doc.dataFile.versionNumber}")
        return list(keys), [f"{len(keys)} files"]

    monkeypatch.setattr(fe, "export_document", fake_export)
    target = tmp_path / "backup"
    target.mkdir()
    return app, str(target)


LAUNCH_MONITOR = fe.launch_monitor  # the real one: the env fixture replaces it
not_on_mac = pytest.mark.skipif(sys.platform == "darwin", reason="Windows files")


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
    everything = [n["id"] for n in engine.journal.tree()]
    engine.handle("check", {"ids": everything, "checked": False})  # each test ticks its own
    return engine


def test_the_first_inventory_ticks_everything_later_ones_keep_the_choice(env):
    app, root = env
    engine = new_engine(root)
    engine.start_scan()
    drive(engine)
    assert all(n["checked"] for n in engine.journal.tree())
    assert "Everything is ticked" in engine.outcome["text"]
    engine.handle("check", {"ids": ["fold-parts"], "checked": False})
    engine.start_scan()
    drive(engine)
    ticked = {n["id"]: n["checked"] for n in engine.journal.tree()}
    assert not ticked["fold-parts"] and ticked["p1"]


def test_the_panel_counts_what_start_would_do(env):
    app, root = env
    engine = scanned(root)
    todo = lambda: engine.status()["counts"]["todo"]  # noqa: E731
    assert todo() == 0
    engine.handle("check", {"ids": ["p1"], "checked": True})
    first = todo()
    assert first > 0 and engine.plan is None  # counted, not planned
    engine.handle("start", {})
    assert engine.journal.counts(engine.plan)["todo"] == first
    drive(engine)
    assert todo() == 0 and engine.status()["counts"]["done"] == first
    engine.handle("check", {"ids": ["fold-parts"], "checked": True})
    more = todo()
    assert more > 0  # before, it kept the numbers of the last backup
    engine.start_scan()
    drive(engine)
    assert f"{more} files to back up." in engine.outcome["text"]


def test_start_says_why_it_has_nothing_to_do(env):
    app, root = env
    engine = scanned(root)
    engine.handle("start", {})
    assert engine.outcome["kind"] == "unticked" and not engine.outcome["ok"]
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.handle("start", {})
    drive(engine)
    assert engine.outcome["kind"] == "run"
    engine.handle("start", {})
    assert engine.outcome["kind"] == "uptodate" and engine.outcome["ok"]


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
    assert engine.mode == "idle" and "already backed up" in engine.message
    assert len(app.opened) == opened


def test_panel_errors_are_reported_not_raised(env):
    app, root = env
    engine = fe.Engine()
    with pytest.raises(fe.UserError):
        engine.handle("scan", {})


def test_the_panel_gets_a_real_file_url_not_a_windows_path():
    # A bare path made Fusion show "This site can't be reached" (file:///C:/%5CUsers%5C...).
    url = fe.file_url(r"C:\Users\alex\Downloads\fusion-lifeboat-main\FusionLifeboat\palette.html")
    assert url == "file:///C:/Users/alex/Downloads/fusion-lifeboat-main/FusionLifeboat/palette.html"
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
    assert "mem +" not in ok["detail"]  # technical: in the log file only
    log = open(os.path.join(root, ".fusion-lifeboat", "export-log.txt"), encoding="utf-8").read()
    assert "mem +" in log and "open +100" in log and "STEP +100" in log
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

    def launch(root=None, tab=""):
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
    monkeypatch.setattr(fe, "launch_monitor", lambda root=None, tab="": launched.append(1))
    engine = scanned(root)
    engine.handle("settings", {"open_monitor": False})
    engine.handle("check", {"ids": ["p1"], "checked": True})
    engine.start_run()
    assert launched == []
    engine.handle("open_monitor", {})  # the button still works
    assert launched == [1]


def test_the_add_in_opens_the_viewer_window():
    assert fe.MONITOR_SCRIPT.endswith("FusionLifeboat-Viewer.ps1")
    assert os.path.exists(fe.MONITOR_SCRIPT)  # shipped inside the add-in folder


def test_unblocking_the_monitor_files_never_fails(tmp_path, monkeypatch):
    (tmp_path / "x.ps1").write_text("x")
    monkeypatch.setattr(fe, "MONITOR_DIR", str(tmp_path))
    fe.unblock_monitor_files()  # no Zone.Identifier here: nothing happens, no error
    assert (tmp_path / "x.ps1").exists()


def test_report_from_the_panel_makes_a_zip_next_to_the_journal(env, monkeypatch):
    app, root = env
    engine = scanned(root)
    monkeypatch.setattr(fe, "open_in_system", lambda target: None)
    result = engine.handle("report", {"hide_names": True})
    assert result["path"].endswith(".zip") and os.path.exists(result["path"])
    assert ".fusion-lifeboat" in result["path"] and "github.com" in result["url"]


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
    assert "already backed up" in panel.message  # everything already saved is recognised


# --- previews -----------------------------------------------------------------------------


class Future:
    """DataFile.thumbnail: answers after `after` polls, or never (data None, failed)."""

    def __init__(self, data, after=1, failed=False):
        self.data, self.after, self.failed, self.polls = data, after, failed, 0
        self.state = 0

    @property
    def dataObject(self):  # noqa: N802
        self.polls += 1
        if self.failed:
            self.state = -1  # matches the stub's missing FailedFutureState
            return None
        return Blob(self.data) if self.polls > self.after else None


class Blob:
    def __init__(self, data):
        self.data = data

    def getAsBase64String(self):  # noqa: N802
        import base64

        return base64.b64encode(self.data).decode()


def give_thumbnails(app, failing=()):
    from test_thumbs import png

    for fid, f in app.data.files.items():
        f.thumbnail = Future(png(), failed=fid in failing)
        for v in f.versions:
            v.thumbnail = f.thumbnail


def drive_previews(engine, limit=200):
    for _ in range(limit):
        if engine.mode != "previews" and not engine.previews.pending:
            return
        engine.on_tick()
    raise AssertionError("previews did not finish")


@not_on_mac
def test_a_backup_saves_the_preview_and_folder_icon_of_each_design(env):
    app, root = env
    give_thumbnails(app)
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    drive_previews(engine)
    for rel in (
        os.path.join("My Hub", "Proj", "Top"),
        os.path.join("My Hub", "Proj", "Parts", "Bracket"),
    ):
        assert os.path.isfile(os.path.join(root, rel, "preview.png")), rel
        assert os.path.isfile(os.path.join(root, rel, "desktop.ini")), rel
    assert engine.previews.counts["saved"] >= 2


def test_fetch_previews_fills_in_what_an_older_backup_lacks_without_exporting(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)  # the fake Fusion of an older version: no thumbnails
    top = os.path.join(root, "My Hub", "Proj", "Top")
    assert not os.path.exists(os.path.join(top, "preview.png"))
    engine.previews.supported = True
    give_thumbnails(app, failing={"s"})
    opened = len(app.opened)
    engine.handle("previews", {})
    assert engine.mode == "previews"
    assert engine.status()["previews"]["total"] >= 2
    drive_previews(engine)
    assert engine.mode == "idle"
    assert len(app.opened) == opened  # no design opened
    assert os.path.isfile(os.path.join(top, "preview.png"))
    assert engine.outcome["kind"] == "previews"
    assert "1 without preview" in engine.outcome["text"]
    engine.handle("previews", {})  # nothing missing but the one the cloud has none for
    drive_previews(engine)
    assert engine.previews.counts == {"saved": 0, "none": 0}


def test_stop_ends_fetching_previews(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    drive(engine)
    engine.previews.supported = True
    give_thumbnails(app)
    engine.handle("previews", {})
    engine.handle("stop", {})
    assert engine.mode == "idle"
    assert engine.outcome["text"].startswith("Stopped.")


@not_on_mac
def test_the_viewer_is_copied_into_the_backup_with_a_launcher(env, monkeypatch):
    app, root = env
    fe.install_viewer(root)
    script = os.path.join(root, ".fusion-lifeboat", "viewer", fe.VIEWER_NAME)
    launcher = os.path.join(root, fe.VIEWER_LAUNCHER)
    assert open(script, "rb").read() == open(fe.MONITOR_SCRIPT, "rb").read()
    text = open(launcher, encoding="ascii", newline="").read()
    assert "\r\n" in text and "%~dp0.fusion-lifeboat\\viewer\\" + fe.VIEWER_NAME in text
    assert "-Root" in text and "-Tab catalog" in text
    before = os.path.getmtime(script)
    fe.install_viewer(root)  # unchanged: not rewritten
    assert os.path.getmtime(script) == before


def test_previews_can_be_fetched_while_a_backup_is_paused_and_it_stays_paused(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    engine.on_tick()  # one file exported, without previews (older Fusion)
    engine.pause()
    engine.previews.supported = True
    give_thumbnails(app)
    engine.handle("previews", {})
    assert engine.mode == "previews"
    drive_previews(engine)
    assert engine.mode == "paused"
    assert "still paused" in engine.message
    engine.resume()
    drive(engine)
    assert engine.mode == "idle"


def test_each_written_format_is_recorded_while_exporting(env):
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    seen = []
    real = engine.journal.progress
    engine.journal.progress = lambda task, written, step: (seen.append((list(written), step)),
                                                           real(task, written, step))  # fmt: skip
    engine.on_tick()
    assert seen[:3] == [([], "dxf"), (["dxf"], "f3d"), (["dxf", "f3d"], "step")]


def test_a_hang_on_step_under_0_5_0_keeps_the_archive_after_fusion_is_closed(env):
    # The real case: 0.5.0 recorded nothing during an export, Fusion hung on STEP and was
    # ended in the Task Manager. The last status.json tells where it was.
    app, root = env
    engine = scanned(root)
    engine.handle("check", {"ids": ["p1", "fold-parts"], "checked": True})
    engine.start_run()
    task = engine.journal.next_task(engine.plan)
    engine.journal.start(task)
    engine.journal.db.execute("UPDATE tasks SET step = NULL, started = 0")  # as 0.5.0 left it
    engine.journal.db.commit()
    folder = os.path.join(root, task["rel_folder"])
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, task["export_name"] + ".f3d"), "w").close()
    with open(os.path.join(root, ".fusion-lifeboat", "status.json"), "w") as f:
        json.dump({"current": {"step": "STEP"}}, f)
    engine.journal.close()
    after = new_engine(root)
    row = after.journal.db.execute(
        "SELECT state, done, dropped FROM tasks WHERE file_id = ? AND version = ?",
        (task["file_id"], task["version"]),
    ).fetchone()
    assert (row["state"], json.loads(row["done"])) == ("done", ["f3d"])
    assert "step" in json.loads(row["dropped"])
    assert [p["kind"] for p in after.journal.problems(after.plan)] == ["partial"]


def test_panel_size_buttons_resize_the_panel_and_are_remembered(env):
    app, root = env
    engine = new_engine(root)
    engine.show_palette()
    engine.handle("panel_size", {"size": "large"})
    palette = app.userInterface.palettes.itemById(fe.PALETTE_ID)
    assert (palette.width, palette.height) == fe.PANEL_SIZES["large"]
    assert engine.settings()["panel_size"] == "large"
    with pytest.raises(fe.UserError):
        engine.resize_panel("huge")


def test_the_panel_opens_only_its_own_links(env, monkeypatch):
    app, root = env
    engine = new_engine(root)
    opened = []
    monkeypatch.setattr("webbrowser.open", lambda url: opened.append(url))
    monkeypatch.setattr(fe.sys, "platform", "linux")
    engine.handle("open_link", {"link": "kofi"})
    assert opened == ["https://ko-fi.com/zoltan3d"]
    with pytest.raises(fe.UserError):
        engine.handle("open_link", {"link": "https://example.com"})


def test_the_language_setting_translates_the_panel_and_messages(env):
    app, root = env
    engine = new_engine(root)
    try:
        snap = engine.handle("settings", {"language": "de"})
        assert snap["language"] == "de" and snap["strings"]["Pause"] == "Pause"
        assert snap["strings"]["Start backup"] == "Sicherung starten"
        assert snap["profiles"][0][1].startswith("Komplette Sicherung")
        with pytest.raises(fe.UserError) as e:
            engine.handle("retry", {})
        assert "Sicherung" in str(e.value)
        snap = engine.handle("settings", {"language": "auto"})
        assert snap["language"] == "en"  # the fake Fusion has no language preference
    finally:
        engine.handle("settings", {"language": "auto"})


def test_the_viewer_copy_carries_the_translations(env):
    app, root = env
    fe.install_viewer(root)
    folder = os.path.join(root, ".fusion-lifeboat", "viewer", "i18n")
    assert sorted(os.listdir(folder)) == [
        "de.json",
        "es.json",
        "fr.json",
        "it.json",
        "ja.json",
        "mac.json",
        "pt.json",
    ]


# --- macOS (run on Linux with the platform faked; scripts/mac_smoke.py runs on a real Mac) ---


@pytest.fixture
def mac(monkeypatch):
    calls = []

    class Popen:
        def __init__(self, args, **kwargs):
            calls.append((args, kwargs))

        def poll(self):
            return 0

    monkeypatch.setattr(fe.sys, "platform", "darwin")
    monkeypatch.setattr("subprocess.Popen", Popen)
    return calls


def test_on_a_mac_the_backup_gets_the_mac_viewer_and_an_executable_launcher(env, mac):
    app, root = env
    fe.install_viewer(root)
    folder = os.path.join(root, ".fusion-lifeboat", "viewer")
    assert sorted(os.listdir(folder)) == [fe.MAC_VIEWER_PAGE, fe.MAC_VIEWER_NAME, "i18n"]
    launcher = os.path.join(root, "Fusion Lifeboat Viewer.command")
    text = open(launcher, encoding="utf-8", newline="").read()
    assert text.startswith("#!/bin/sh\n") and "\r" not in text
    assert os.access(launcher, os.X_OK)
    assert not os.path.exists(os.path.join(root, fe.VIEWER_LAUNCHER))


def test_on_a_mac_the_window_starts_with_osascript_in_its_own_session(env, mac, monkeypatch):
    app, root = env
    monkeypatch.setenv("DYLD_LIBRARY_PATH", "/Fusion/libs")
    assert LAUNCH_MONITOR(root, "catalog") is None
    args, kwargs = mac[0]
    assert args[:3] == ["/usr/bin/osascript", "-l", "JavaScript"]
    assert args[-2:] == [root, "catalog"] and os.path.exists(args[3])
    assert kwargs["start_new_session"] and "DYLD_LIBRARY_PATH" not in kwargs["env"]


def test_on_a_mac_links_and_folders_open_with_open(env, mac):
    app, root = env
    engine = scanned(root)
    engine.handle("open_link", {"link": "kofi"})
    engine.handle("open_root", {})
    assert [c[0] for c in mac] == [
        ["/usr/bin/open", "https://ko-fi.com/zoltan3d"],
        ["/usr/bin/open", root],
    ]


def test_on_a_mac_no_windows_folder_icon_is_written_and_the_texts_are_for_mac(env, mac):
    from test_thumbs import png

    app, root = env
    engine = scanned(root)
    folder = os.path.join(root, "Design")
    engine.previews.save(folder, Blob(png()))
    assert os.listdir(folder) == ["preview.png"]
    snap = engine.snapshot()
    assert snap["mac"] and any("Option+Cmd+Esc" in v for v in snap["strings"].values())


class MacPalette(Palette):
    """A palette as reported from macOS: a maximum width of its own, places on a screen."""

    left, top, width, height = 900, -300, 520, 760

    def __init__(self, widest=600):
        super().__init__()
        self.widest, self.asked = widest, []

    def setMaximumSize(self, width, height):  # noqa: N802
        raise RuntimeError("3 : not allowed")

    def setSize(self, width, height):  # noqa: N802
        self.asked.append((width, height))
        if width > self.widest:
            raise RuntimeError("3 : The width cannot be less that miminum width or greater ...")
        self.width, self.height = width, height

    def setPosition(self, left, top):  # noqa: N802
        self.left, self.top = left, top


SCREEN = {"left": 0, "top": 38, "width": 1512, "height": 880}


def test_on_a_mac_a_size_fusion_refuses_gives_the_largest_it_accepts(env, mac):
    app, root = env
    engine = new_engine(root)
    app.userInterface.palettes.palette = palette = MacPalette()
    engine.handle("panel_size", {"size": "large", "screen": SCREEN})
    assert (palette.width, palette.height) == (600, 820)
    assert engine.settings()["panel_size"] == "large"
    # taller than the screen and above it: brought back below the menu bar
    assert palette.top == 38 and palette.top + palette.height <= 38 + 880
    app.activeViewport = type("V", (), {"height": 2400})()  # physical pixels
    engine.handle("panel_size", {"size": "tall", "screen": SCREEN})
    assert palette.height == 820


def test_on_a_mac_the_toolbar_button_brings_a_lost_panel_back(env, mac):
    app, root = env
    engine = new_engine(root)
    app.userInterface.palettes.palette = palette = MacPalette()
    engine.show_palette()
    assert palette.top == -300  # the screen is not known yet
    engine.save(screen=SCREEN)
    engine.show_palette()
    assert (palette.left, palette.top) == (900, 38)


def test_the_screen_is_ignored_on_windows(env, monkeypatch):
    app, root = env
    monkeypatch.setattr(fe.sys, "platform", "win32")
    engine = fe.Engine.__new__(fe.Engine)
    engine.app = app
    fe.save_settings({"screen": SCREEN})
    assert engine.screen_area() is None
