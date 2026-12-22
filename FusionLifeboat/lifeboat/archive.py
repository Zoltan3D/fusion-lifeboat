# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Can a written Fusion archive be opened again?

A .f3d is a zip. For a design that uses other designs (linked parts, a fixture, a machine) it
holds only links to them, and Fusion refuses to open it: "New design cannot be created from a
local file containing external references". Those need a real .f3z: a zip with the .f3d of the
design and of everything it uses. Fusion's API cannot write one: given a .f3z name it writes
the same single .f3d, which Fusion Lifeboat took for a complete archive up to 0.7.2."""

import struct
import zipfile
import zlib

OK, LINKS, BROKEN = "ok", "links", "broken"
MANIFEST = "Manifest.dat"
LINK_MARKS = tuple(m for t in ("linkedAssetGUID", "LineageUrn") for m in (
    t.encode("ascii"), t.encode("utf-16-le")))  # fmt: skip
# When the manifest cannot be decompressed (zstd, before Python 3.14): measured on 1104
# archives, 571 to 801 bytes without links and 1965 or more with one link.
LINKED_MANIFEST_SIZE = 1500


def check(path):
    """OK, LINKS (only links to the designs it uses) or BROKEN (empty or cut short)."""
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            if any(n.lower().endswith(".f3d") for n in names):
                return OK  # a package with its designs inside
            if MANIFEST not in names:
                return BROKEN
            info = z.getinfo(MANIFEST)
        data = _content(path, info)
    except (OSError, ValueError, zipfile.BadZipFile, struct.error, zlib.error):
        return BROKEN
    if data is None:
        return LINKS if info.file_size > LINKED_MANIFEST_SIZE else OK
    return LINKS if any(mark in data for mark in LINK_MARKS) else OK


def _content(path, info):
    """One entry's bytes, or None when this Python cannot decompress it."""
    if info.compress_type not in (0, 8, 93):
        return None
    with open(path, "rb") as f:
        f.seek(info.header_offset)
        header = f.read(30)
        name, extra = struct.unpack("<HH", header[26:30])
        f.seek(name + extra, 1)
        raw = f.read(info.compress_size)
    if info.compress_type == 0:
        return raw
    if info.compress_type == 8:
        return zlib.decompress(raw, -15)
    try:
        from compression import zstd
    except ImportError:
        return None
    try:
        return zstd.decompress(raw)
    except zstd.ZstdError:
        return None
