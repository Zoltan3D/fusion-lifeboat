"""Opens the macOS window on a real Mac, with a made-up backup, and checks what it shows.

    python scripts/mac_smoke.py OUT_DIR

Run by the CI on a macOS machine. Fusion itself is not there: this checks the window, its
launcher and the reading of the backup, not the export."""

import json
import os
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(REPO, "tests"), os.path.join(REPO, "FusionLifeboat")]

import conftest  # noqa: E402,F401,I001  (the adsk stub, before the add-in)
import FusionLifeboat as fe  # noqa: E402,I001
from test_thumbs import png  # noqa: E402,I001

SECONDS = 15


def write(path, data=b"x"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def demo_backup(root):
    """Three designs: accents, quotes, sketches and versions in the names and folders."""
    ws = os.path.join(root, "My hub", "Atelier d'été")
    for name in ("Pièce n°1", 'Clamp & "jig" 50%'.replace('"', "'"), "Support #2"):
        write(os.path.join(ws, name, name + ".f3d"))
        write(os.path.join(ws, name, name + ".step"))
        write(os.path.join(ws, name, "preview.png"), png())
    first = os.path.join(ws, "Pièce n°1")
    write(os.path.join(first, "Sketches", "Sketch1.dxf"))
    write(os.path.join(first, "Versions", "v1", "Pièce n°1.f3d"))
    write(os.path.join(ws, "notes.pdf"))  # an uploaded file, not a design


def status(root):
    data = fe.lbstatus.build(
        phase="running",
        root=root,
        counts={"done": 41, "todo": 12, "failed": 1, "in_progress": 1},
        current={"file": "Pièce n°1", "step": "STEP", "since": time.time() - 12},
        message="Backup running",
        started=time.time() - 600,
        recent=[{"time": "10:00:01", "tag": "OK", "what": "Clamp", "detail": "f3d, step"}],
        addin_version=fe.installed_version(),
    )
    data["language"] = "fr"
    fe.lbstatus.write_atomic(os.path.join(root, fe.META_DIR, "status.json"), data)
    return data


def show(start, root, out, name):
    """Start the window, take a picture of the screen, return the report it leaves."""
    report = os.path.join(out, name + ".json")
    os.environ.update(LIFEBOAT_TEST_FILE=report, LIFEBOAT_TEST_SECONDS=str(SECONDS))
    start()
    running = False
    for second in range(120):  # the first start on a fresh machine can be slow
        status(root)  # the add-in's news keep coming, as in a real backup
        time.sleep(1)
        if not running and fe.monitor_running():
            running, shot = True, second + SECONDS - 5
        if running and second == shot:
            subprocess.run(["screencapture", "-x", os.path.join(out, name + ".png")], check=False)
        if os.path.exists(report):
            break
    with open(fe.mac_window_log(), encoding="utf-8", errors="replace") as f:
        print(name, "window.log:", f.read())
    assert running, "the window did not write its process id"
    with open(report, encoding="utf-8") as f:
        data = json.load(f)
    data["page"] = json.loads(data["page"])
    print(name, json.dumps(data, ensure_ascii=False, indent=1))
    time.sleep(2)
    assert not fe.monitor_running(), "the window did not close"
    return data


def main(out):
    os.makedirs(out, exist_ok=True)
    root = os.path.join(tempfile.mkdtemp(), "Sauvegarde d'été")
    demo_backup(root)
    print("status", json.dumps(status(root), ensure_ascii=False))
    fe.install_viewer(root)

    backup = show(lambda: fe.launch_monitor(root), root, out, "backup")
    assert "42 / 55" in backup["title"], backup["title"]

    launcher = os.path.join(root, fe.MAC_VIEWER_LAUNCHER)
    catalog = show(lambda: subprocess.run([launcher], check=True), root, out, "catalog")
    assert "3" in catalog["page"]["count"] and catalog["page"]["pictures"] == 3, catalog["page"]
    print("the macOS window works")


if __name__ == "__main__":
    main(sys.argv[1])
