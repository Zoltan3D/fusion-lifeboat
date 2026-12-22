#!/usr/bin/env python3
"""Build a zip for testers from the last commit: python3 scripts/test_zip.py 8 [folder].

Its version reads 0.8.0-test8, in Fusion's add-in list and in the panel, so two test builds can
be told apart. Same content as the release zip; the repository itself keeps the plain version."""

import io
import json
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "FusionLifeboat/FusionLifeboat.manifest"
TEXTS = ("README.md", "CHANGELOG.md", "LICENSE", "NOTICE.md")


def main(number, out="."):
    data = subprocess.run(
        ["git", "-C", str(ROOT), "archive", "HEAD", "FusionLifeboat", *TEXTS],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        files = {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}
    manifest = json.loads(files[MANIFEST])
    manifest["version"] += f"-test{int(number)}"
    files[MANIFEST] = json.dumps(manifest, indent=4, ensure_ascii=False).encode()
    path = Path(out) / f"FusionLifeboat-{manifest['version']}.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(files.items()):
            z.writestr(f"FusionLifeboat/{name}" if name in TEXTS else name, content)
    print(path)


if __name__ == "__main__":
    main(*sys.argv[1:])
