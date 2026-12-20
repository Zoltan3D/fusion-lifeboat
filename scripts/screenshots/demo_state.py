"""Builds the panel's data from a made-up Fusion account, with the real engine and the fake
Fusion of the tests, for the screenshots in docs/images. No real names anywhere.

    python scripts/screenshots/demo_state.py OUT_DIR
writes snapshot.json (what the panel gets when it opens) and status-*.json."""

import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "tests"), os.path.join(REPO, "FusionLifeboat")]

import conftest  # noqa: E402,F401,I001  (the adsk stub, before the add-in)
import FusionLifeboat as fe  # noqa: E402,I001
from test_engine import App, Data, File, Folder, Hub, Project  # noqa: E402,I001

ROOT_SHOWN = "D:\\Fusion Backup"


def demo_app():
    app = App()
    n = iter(range(1000))

    def f(name, ext="f3d", versions=1):
        return File(f"f{next(n)}", name, ext, versions)

    drone = Folder(
        "r-drone",
        "root",
        [f("Frame 250", versions=14), f("Arm", versions=6)],
        [
            Folder(
                "d-mounts",
                "Mounts",
                [
                    f("Camera mount", versions=9),
                    f("GPS mast", versions=3),
                    f("Battery strap", versions=2),
                ],
            ),
            Folder("d-draw", "Drawings", [f("Frame 250 drawing", "f2d", 2)]),
        ],
    )
    workshop = Folder(
        "r-ws",
        "root",
        [
            f("Router jig", versions=5),
            f("Clamp", versions=4),
            f("Saw fence", versions=7),
            f("Wall panel", versions=3),
        ],
    )
    printer = Folder(
        "r-pr",
        "root",
        [f("Hotend fan duct", versions=22), f("Spool holder", versions=4)],
        [
            Folder(
                "p-elec",
                "Electronics",
                [f("Controller board", "fbrd", 3), f("Enclosure", versions=8)],
            )
        ],
    )
    garden = Folder(
        "r-gd",
        "root",
        [f("Planter", versions=2), f("Hose reel", versions=5), f("Bird house", versions=3)],
    )
    app.data = Data([Hub("h", "Demo Hub", [
        Project("p-drone", "Drone", drone), Project("p-ws", "Workshop jigs", workshop),
        Project("p-pr", "3D printer upgrades", printer), Project("p-gd", "Garden", garden),
    ])])  # fmt: skip
    return app


def main(out):
    tmp = tempfile.mkdtemp()
    os.environ["APPDATA"] = os.path.join(tmp, "appdata")
    fe.SETTINGS = os.path.join(tmp, "appdata", "FusionLifeboat", "s.json")
    fe.OLD_SETTINGS = os.path.join(tmp, "addin", "settings.json")
    fe.fire_later = lambda delay, event_id: None
    app = demo_app()
    fe.adsk.core.Application.get = staticmethod(lambda: app)

    def fake_export(doc, folder, name, keys, status=lambda s: None):
        os.makedirs(folder, exist_ok=True)
        for key in keys:
            with open(os.path.join(folder, f"{name}.{key}"), "w") as fh:
                fh.write("demo")
        return list(keys), []

    fe.export_document = fake_export
    root = os.path.join(tmp, "backup")
    os.makedirs(root)
    engine = fe.Engine()
    engine.open_root(root)
    engine.save(hide_start_warning=True)
    engine.start_scan()
    while engine.mode == "scanning":
        engine.on_tick()
    engine.handle("check", {"ids": [n["id"] for n in engine.journal.tree()], "checked": True})
    engine.handle("policy", {"project_id": "p-pr", "policy": {"mode": "last", "n": 3}})
    engine.start_run()
    for _ in range(9):
        engine.on_tick()
    # one failure, one partial, one skipped, for the problems list
    tasks = list(
        engine.journal.db.execute(
            "SELECT * FROM tasks WHERE state = 'todo' AND version = latest ORDER BY ord DESC"
        )
    )
    a, b, c = (dict(tasks[i]) for i in (0, 1, 2))
    engine.journal.start(a)
    engine.journal.fail(a, "RuntimeError: 2 : InternalValidationError : doc")
    engine.journal.start(b)
    engine.journal.progress(b, ["f3d"], "step")
    engine.journal.recover()
    engine.journal.start(c)
    engine.journal.fail(c, "RuntimeError: 3 : An unexpected error occurred while downloading")
    engine.journal.skip([[c["file_id"], c["version"]]])

    def clean(obj):
        text = json.dumps(obj).replace(json.dumps(root)[1:-1], json.dumps(ROOT_SHOWN)[1:-1])
        return json.loads(text)

    now = time.time()
    snap = engine.snapshot()
    st = snap["status"]
    current = engine.journal.next_task(engine.plan)
    label = os.path.join(current["rel_folder"], current["export_name"]).replace("/", "\\")
    st.update(
        phase="running", heartbeat=now - 2, started=now - 26 * 60,
        message=f"{label}.f3d: writing STEP",
        current={"file": f"{label}.f3d", "version": current["version"], "step": "STEP",
                 "since": now - 4},
        fusion={"pid": 1, "edition": "production", "version": "2.0.21000", "memory_mb": 5320,
                "private_mb": 6100},
        system={"total_mb": 32768, "avail_mb": 17300, "commit_limit_mb": 50000,
                "commit_used_mb": 21500},
        eta_text="3 min", disk_free_gb=812.4, system_disk_free_gb=143.0,
        memory_by_step={"open": {"mb": 420, "files": 31}, "Fusion archive": {"mb": 96, "files": 31},
                        "STEP": {"mb": 38, "files": 31}, "close": {"mb": -480, "files": 31}},
    )  # fmt: skip
    for p in st.get("problems", []):
        p["rel_folder"] = p["rel_folder"].replace("/", "\\")
    snap["status"] = st
    snap["root"] = ROOT_SHOWN
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "snapshot.json"), "w") as fh:
        json.dump(clean(snap), fh)
    done = dict(st, phase="idle", current=None, message="", total=15, finished=15,
                counts={"todo": 0, "in_progress": 0, "done": 13, "failed": 1,
                        "quarantined": 0, "skipped": 1},
                outcome={"kind": "run", "ok": False, "time": "14:02",
                         "text": "Backup finished in 41 min: 13 saved, 1 failed, 0 in quarantine. "
                                 "1 saved only in part (Fusion stopped on one format). See the "
                                 "list of problems below: Retry or Skip each."})  # fmt: skip
    with open(os.path.join(out, "status-finished.json"), "w") as fh:
        json.dump(clean(done), fh)
    print("ok", len(snap["tree"]), "nodes;", st["counts"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/shots")
