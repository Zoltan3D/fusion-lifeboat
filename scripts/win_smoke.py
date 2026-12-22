"""Opens the Windows window with a made-up backup in every language, in the PowerShell 5.1 that
every Windows has, and checks that it is translated.

    python scripts/win_smoke.py OUT_DIR

Run by the CI on a Windows machine, without Fusion."""

import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mac_smoke import demo_backup, fe, status  # noqa: E402  (same made-up backup)

i18n = fe.lifeboat.i18n
# Not ours to translate: product and file names, and what the made-up backup holds.
NAMES = (
    "Fusion", "Lifeboat", "Zoltan3D", "zoltan3d", "CPU", "STEP", "DXF", "production", "Pi\u00e8ce",
    "Clamp", "Support", "jig", "Atelier", "My hub", "Backup running", "f3d", "step", "GPL", "min",
)  # fmt: skip


def show(root, out, code, tab_file):
    """Run the copy of the window kept in the backup; return the texts of both tabs."""
    data = status(root)
    data["language"] = code
    path = os.path.join(root, fe.META_DIR, "status.json")
    fe.lbstatus.write_atomic(path, data)
    base = os.path.join(out, tab_file)
    script = os.path.join(root, fe.META_DIR, fe.VIEWER_DIR, fe.VIEWER_NAME)
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", script],
        env={**os.environ, "LIFEBOAT_TEST_FILE": base}, timeout=120, check=True,
    )  # fmt: skip
    texts = []
    for tab in ("backup", "catalog"):
        with open(f"{base}.{tab}.txt", encoding="utf-8") as f:
            texts += f.read().splitlines()
    return texts


def main(out):
    sys.stdout.reconfigure(encoding="utf-8")
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    root = os.path.join(tempfile.mkdtemp(), "Sauvegarde d'\u00e9t\u00e9")
    demo_backup(root)
    problems = []
    for code in i18n.LANGUAGES:
        fe.install_viewer(root)
        texts = show(root, out, code, code)
        for key in ("Catalog", "Refresh", "Recent", "Always on top", "Copy folder path"):
            wanted = i18n.catalog(code).get(key, key)
            if wanted not in texts:
                problems.append(f"{code}: {wanted!r} is not in the window")
        if code == "fr":
            print("\n".join(texts))

    # Every text that goes through T gets brackets: what has none was forgotten.
    fake = {key: f"\u27e6{key}\u27e7" for key in i18n.catalog("fr")}
    folder = os.path.join(root, fe.META_DIR, fe.VIEWER_DIR, "i18n")
    with open(os.path.join(folder, "fr.json"), "w", encoding="utf-8") as f:
        json.dump(fake, f, ensure_ascii=False)
    for text in show(root, out, "fr", "brackets"):
        rest = text
        while "\u27e6" in rest:
            shorter = re.sub("\u27e6[^\u27e6\u27e7]*\u27e7", "", rest)
            if shorter == rest:
                break
            rest = shorter
        for name in NAMES:
            rest = rest.replace(name, "")
        if re.search("[A-Za-z]{3}", rest):
            problems.append(f"not translated: {text!r}")
    print("\n".join(problems) or "the window is translated in every language")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
