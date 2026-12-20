# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""Previews of the designs, kept next to the exports so they stay usable without Fusion.

In each design's folder:

    preview.png     the thumbnail Fusion shows in its data panel (a 256 x 256 PNG)
    folder.ico      the same picture as an icon (hidden)
    desktop.ini     tells Windows Explorer to show folder.ico as the folder's icon (hidden)

The icon is the standard Windows mechanism (the one the Pictures and Music folders use): the
folder gets the read-only attribute, which for a folder only means "read desktop.ini". A
desktop.ini that Fusion Lifeboat did not write is never touched.

Nothing here talks to Fusion; the add-in hands the PNG over.
"""

import os
import struct
import sys

PREVIEW = "preview.png"
ICON = "folder.ico"
DESKTOP_INI = "desktop.ini"
MARK = "; Fusion Lifeboat"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

FILE_ATTRIBUTE_READONLY = 0x01
FILE_ATTRIBUTE_HIDDEN = 0x02
FILE_ATTRIBUTE_SYSTEM = 0x04
FILE_ATTRIBUTE_NORMAL = 0x80


def png_size(data):
    """(width, height) of PNG bytes, or None if it is not a PNG."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def ico_from_png(data):
    """An .ico holding one PNG image (Windows Vista and later read PNG inside .ico).
    Sizes of 256 and more are written as 0, as the format wants."""
    size = png_size(data)
    if not size:
        raise ValueError("not a PNG image")
    w, h = (0 if v >= 256 else v for v in size)
    header = struct.pack("<HHH", 0, 1, 1)  # reserved, type 1 = icon, one image
    entry = struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(data), 6 + 16)
    return header + entry + data


def desktop_ini_text():
    return (
        f"{MARK}: shows the design's preview as this folder's icon. Safe to delete.\r\n"
        "[.ShellClassInfo]\r\n"
        f"IconResource={ICON},0\r\n"
        f"IconFile={ICON}\r\n"
        "IconIndex=0\r\n"
    )


def ours(ini_path):
    """True if there is no desktop.ini yet, or it is one Fusion Lifeboat wrote."""
    try:
        with open(ini_path, encoding="utf-8", errors="replace") as f:
            return f.read(len(MARK)) == MARK
    except FileNotFoundError:
        return True
    except OSError:
        return False


def _set_attributes(path, attributes):
    if sys.platform != "win32":
        return
    import ctypes

    ctypes.windll.kernel32.SetFileAttributesW(str(path), attributes)


def _write(path, data, attributes=FILE_ATTRIBUTE_NORMAL):
    """Write bytes, also over a hidden/system file (Windows refuses to open those for
    writing until their attributes are cleared)."""
    if os.path.exists(path):
        _set_attributes(path, FILE_ATTRIBUTE_NORMAL)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    if attributes != FILE_ATTRIBUTE_NORMAL:
        _set_attributes(path, attributes)


def save_preview(folder, data):
    """Write preview.png into a design's folder. Returns its path."""
    if not png_size(data):
        raise ValueError("the thumbnail is not a PNG image")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, PREVIEW)
    _write(path, data)
    return path


def set_folder_icon(folder):
    """Make Windows Explorer show preview.png as the folder's icon. Returns True if done,
    False if the folder has no preview or a desktop.ini of someone else."""
    preview = os.path.join(folder, PREVIEW)
    ini = os.path.join(folder, DESKTOP_INI)
    if not os.path.isfile(preview) or not ours(ini):
        return False
    with open(preview, "rb") as f:
        icon = ico_from_png(f.read())
    hidden = FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM
    _write(os.path.join(folder, ICON), icon, hidden)
    _write(ini, desktop_ini_text().encode("utf-8"), hidden)
    if sys.platform == "win32":
        import ctypes

        # Read-only on a folder = "has a desktop.ini to read". Contents stay writable.
        if not ctypes.windll.shlwapi.PathMakeSystemFolderW(str(folder)):
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(folder))
            if attrs != 0xFFFFFFFF:
                _set_attributes(folder, attrs | FILE_ATTRIBUTE_READONLY)
        shcne_updateitem, shcnf_pathw = 0x2000, 0x0005
        ctypes.windll.shell32.SHChangeNotify(shcne_updateitem, shcnf_pathw, str(folder), None)
    return True


def missing(root, folders):
    """The relative design folders (from the journal) that have no preview.png yet."""
    return [rel for rel in folders if not os.path.isfile(os.path.join(root, rel, PREVIEW))]
