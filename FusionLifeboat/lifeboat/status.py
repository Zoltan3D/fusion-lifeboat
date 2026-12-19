# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by xTremePower. Not affiliated with Autodesk.
"""status.json: what the export is doing, rewritten after every step so it can be read from
outside Fusion (by a person, or by the supervisor) even while Fusion is frozen or gone.

Also written: a small pointer file at a fixed place (%APPDATA%/FusionLifeboat/current.json on
Windows) that says where the current status.json is, so the supervisor finds it without being
told the target folder.

Process information comes from the Windows API through ctypes: the executable Fusion runs
from (the supervisor restarts exactly that one, standard or Insider), and its memory use.
On other systems these fields are None.
"""

import ctypes
import json
import os
import shutil
import sys
import time

STATUS_FILE = "status.json"
SCHEMA_VERSION = 1


def write_atomic(path, data):
    """Write JSON so a reader never sees half a file: temp file, then rename."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def pointer_path():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "FusionLifeboat", "current.json")


def eta_seconds(counts, seconds_per_task, pause):
    """Time left: tasks still to do times the average duration plus the pause between files.
    None while there is no average yet."""
    if not seconds_per_task:
        return None
    left = counts.get("todo", 0) + counts.get("in_progress", 0)
    return int(left * (seconds_per_task + pause))


def format_duration(seconds):
    if seconds is None:
        return "unknown"
    seconds = int(seconds)
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes = rest // 60
    if days:
        return f"{days} d {hours} h"
    if hours:
        return f"{hours} h {minutes:02d} min"
    return f"{minutes} min"


def format_elapsed(seconds):
    """Short running time: 45 s, 3 min 05 s, 2 h 10 min, 1 d 4 h."""
    seconds = int(max(0, seconds))
    if seconds < 60:
        return f"{seconds} s"
    if seconds < 3600:
        return f"{seconds // 60} min {seconds % 60:02d} s"
    return format_duration(seconds)


def edition_of(exe_path):
    """'insider', 'production', ... from the webdeploy stream folder in the executable path
    (...\\webdeploy\\<stream>\\<hash>\\Fusion360.exe); None when the path has no such part."""
    if not exe_path:
        return None
    parts = [p.lower() for p in exe_path.replace("\\", "/").split("/")]
    if "webdeploy" in parts:
        i = parts.index("webdeploy")
        if i + 1 < len(parts) - 1:
            return parts[i + 1]
    return None


def process_exe():
    """Path of the running executable (Fusion's own .exe, not Python's)."""
    if sys.platform == "win32":
        try:
            buf = ctypes.create_unicode_buffer(32768)
            ctypes.windll.kernel32.GetModuleFileNameW(None, buf, len(buf))
            return buf.value or None
        except Exception:
            return None
    return None


def process_memory_mb():
    """Working set of this process (Fusion) in MB, Windows only."""
    if sys.platform != "win32":
        return None
    try:
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        kernel32 = ctypes.windll.kernel32
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        fn = kernel32.K32GetProcessMemoryInfo
        fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        if fn(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            return round(counters.WorkingSetSize / 1048576)
    except Exception:
        return None
    return None


def disk_free_gb(path):
    try:
        return round(shutil.disk_usage(path).free / 1073741824, 1)
    except OSError:
        return None


def build(
    *,
    phase,
    root,
    counts=None,
    current=None,
    message="",
    seconds_per_task=None,
    pause=0.0,
    started=None,
    fusion_version=None,
    recent=None,
    outcome=None,
    scan=None,
):
    """The status dict. phase: idle, scanning, running, paused.

    outcome: the result of the last finished inventory or backup ({"kind", "ok", "text",
    "time"}), shown until something new starts, so "idle" never hides what just happened.
    scan: folders and files counted so far during an inventory."""
    counts = counts or {}
    total = sum(v for k, v in counts.items() if k != "skipped")
    exe = process_exe()
    eta = eta_seconds(counts, seconds_per_task, pause) if phase == "running" else None
    return {
        "schema": SCHEMA_VERSION,
        "app": "Fusion Lifeboat",
        "phase": phase,
        "message": message,
        "heartbeat": time.time(),
        "heartbeat_text": time.strftime("%Y-%m-%d %H:%M:%S"),
        "root": root,
        "counts": counts,
        "total": total,
        "finished": counts.get("done", 0) + counts.get("failed", 0) + counts.get("quarantined", 0),
        "current": current,
        "eta_seconds": eta,
        "eta_text": format_duration(eta) if eta is not None else None,
        "started": started,
        "elapsed_text": format_elapsed(time.time() - started) if started else None,
        "outcome": outcome,
        "scan": scan,
        "recent": recent or [],
        "fusion": {
            "pid": os.getpid(),
            "exe": exe,
            "edition": edition_of(exe),
            "version": fusion_version,
            "memory_mb": process_memory_mb(),
        },
        "disk_free_gb": disk_free_gb(root) if root else None,
    }
