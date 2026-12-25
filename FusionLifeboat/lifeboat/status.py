# SPDX-License-Identifier: GPL-3.0-or-later
# Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
# Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.
"""status.json: what the export is doing, rewritten after every step so it can be read from
outside Fusion (by a person, or by the supervisor) even while Fusion is frozen or gone.

Also written: a small pointer file at a fixed place (%APPDATA%/FusionLifeboat/current.json on
Windows) that says where the current status.json is, so the supervisor finds it without being
told the target folder.

Process information comes from the system through ctypes: the Windows API, or libproc and
Mach on macOS. The executable Fusion runs from (the supervisor restarts exactly that one,
standard or Insider), and its memory use. On other systems these fields are None.
"""

import ctypes
import json
import os
import shutil
import sys
import time

from .i18n import tr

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
    base = os.environ.get("APPDATA")
    if not base:
        parts = ("Library", "Application Support") if sys.platform == "darwin" else (".config",)
        base = os.path.join(os.path.expanduser("~"), *parts)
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
        return str(tr("{days} d {hours} h", days=days, hours=hours))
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
    if sys.platform == "darwin":
        try:
            size = ctypes.c_uint32(4096)
            raw = ctypes.create_string_buffer(size.value)
            fn = ctypes.CDLL(None)._NSGetExecutablePath
            fn.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint32)]
            if fn(raw, ctypes.byref(size)) == 0:
                return os.path.realpath(os.fsdecode(raw.value)) or None
        except Exception:
            return None
    return None


class _RusageInfo(ctypes.Structure):
    """macOS rusage_info_v0 (sys/resource.h)."""

    _fields_ = [("ri_uuid", ctypes.c_uint8 * 16)] + [
        (name, ctypes.c_uint64)
        for name in (
            "ri_user_time", "ri_system_time", "ri_pkg_idle_wkups", "ri_interrupt_wkups",
            "ri_pageins", "ri_wired_size", "ri_resident_size", "ri_phys_footprint",
            "ri_proc_start_abstime", "ri_proc_exit_abstime",
        )
    ]  # fmt: skip


def _mac_process_memory():
    """private_mb is the "physical footprint", the figure Activity Monitor shows as Memory."""
    info = _RusageInfo()
    fn = ctypes.CDLL("/usr/lib/libproc.dylib").proc_pid_rusage
    fn.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    if fn(os.getpid(), 0, ctypes.byref(info)) != 0:
        return None
    return {
        "working_mb": round(info.ri_resident_size / 1048576),
        "private_mb": round(info.ri_phys_footprint / 1048576),
    }


def _mac_sysctl(name, ctype):
    value = ctype()
    size = ctypes.c_size_t(ctypes.sizeof(value))
    fn = ctypes.CDLL(None).sysctlbyname
    fn.argtypes = [
        ctypes.c_char_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p,
        ctypes.c_size_t,
    ]  # fmt: skip
    if fn(name.encode("ascii"), ctypes.byref(value), ctypes.byref(size), None, 0) != 0:
        return None
    return value.value


def _mac_system_memory():
    """macOS has no commit limit (its swap grows with the disk), but it says itself how short
    memory is: pressure 1 normal, 2 warning, 4 critical."""
    total = _mac_sysctl("hw.memsize", ctypes.c_uint64)
    if not total:
        return None
    return {
        "total_mb": round(total / 1048576),
        "pressure": _mac_sysctl("kern.memorystatus_vm_pressure_level", ctypes.c_int),
    }


def process_memory():
    """Memory of this process (Fusion), Windows and macOS: {"working_mb", "private_mb"}.

    private_mb is what Fusion has committed (RAM + page file); it is the number that grew
    without limit during the first real backup ((the working set showed only part of it)."""
    if sys.platform == "darwin":
        try:
            return _mac_process_memory()
        except Exception:
            return None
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
                ("PrivateUsage", ctypes.c_size_t),
            ]

        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        kernel32 = ctypes.windll.kernel32
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        fn = kernel32.K32GetProcessMemoryInfo
        fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        if fn(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            return {
                "working_mb": round(counters.WorkingSetSize / 1048576),
                "private_mb": round(counters.PrivateUsage / 1048576),
            }
    except Exception:
        return None
    return None


def process_memory_mb():
    """Working set of this process in MB (kept for older readers of status.json)."""
    mem = process_memory()
    return mem["working_mb"] if mem else None


def system_memory():
    """The whole computer: on Windows physical RAM and commit (RAM + page file) in MB, on
    macOS physical RAM and the system's own memory pressure level.

    When commit_used reaches commit_limit, Windows can no longer give memory to any program:
    browsers, drivers and Fusion itself start failing. That is what happened on the first
    full backup (112 of 113 GB committed)."""
    if sys.platform == "darwin":
        try:
            return _mac_system_memory()
        except Exception:
            return None
    if sys.platform != "win32":
        return None
    try:
        from ctypes import wintypes

        class Status(ctypes.Structure):
            _fields_ = [
                ("dwLength", wintypes.DWORD),
                ("dwMemoryLoad", wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        st = Status()
        st.dwLength = ctypes.sizeof(Status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
            mb = 1048576
            return {
                "total_mb": round(st.ullTotalPhys / mb),
                "avail_mb": round(st.ullAvailPhys / mb),
                "commit_limit_mb": round(st.ullTotalPageFile / mb),
                "commit_used_mb": round((st.ullTotalPageFile - st.ullAvailPageFile) / mb),
            }
    except Exception:
        return None
    return None


def system_drive():
    """The Windows drive (C:\\ on most PCs) or the Mac's startup disk: page file or swap and
    Fusion's cache live there."""
    if sys.platform == "darwin":
        return "/"
    drive = os.environ.get("SystemDrive")
    return drive + os.sep if drive else None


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
    memory_by_step=None,
    countdown_until=None,
    addin_version=None,
):
    """The status dict. phase: idle, scanning, running, paused, countdown (resumes by itself at
    countdown_until unless the user cancels), restart (Fusion should be
    restarted to free its memory; the backup continues by itself afterwards).

    outcome: the result of the last finished inventory or backup ({"kind", "ok", "text",
    "time"}), shown until something new starts, so "idle" never hides what just happened.
    scan: folders and files counted so far during an inventory."""
    counts = counts or {}
    proc = process_memory()
    sysmem = system_memory()
    total = sum(v for k, v in counts.items() if k != "skipped")
    exe = process_exe()
    eta = eta_seconds(counts, seconds_per_task, pause) if phase == "running" else None
    return {
        "schema": SCHEMA_VERSION,
        "app": "Fusion Lifeboat",
        "addin_version": addin_version,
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
        "memory_by_step": memory_by_step,
        "countdown_until": countdown_until,
        "recent": recent or [],
        "fusion": {
            "pid": os.getpid(),
            "exe": exe,
            "edition": edition_of(exe),
            "version": fusion_version,
            "memory_mb": proc.get("working_mb") if proc else None,
            "private_mb": proc.get("private_mb") if proc else None,
        },
        "system": sysmem,
        "disk_free_gb": disk_free_gb(root) if root else None,
        "system_drive": system_drive(),
        "system_disk_free_gb": disk_free_gb(system_drive()) if system_drive() else None,
    }


def guard(
    *,
    fusion=None,
    system=None,
    target_free_gb=None,
    system_free_gb=None,
    max_fusion_gb=0.0,
    min_free_gb=5.0,
    max_commit_pct=85.0,
):
    """What the backup must do now, from the measurements. Returns None (go on) or
    (action, message) with action "restart" (restart Fusion to free memory, then continue
    by itself) or "pause" (the user has to free disk space first).

    max_fusion_gb 0 means automatic: 40 % of the PC's RAM, at least 6 GB. Fusion's own memory
    keeps growing during a backup and only a restart gives it back."""
    total_mb = (system or {}).get("total_mb")
    limit_gb = float(max_fusion_gb or 0)
    if limit_gb <= 0:
        limit_gb = max(6.0, 0.4 * total_mb / 1024) if total_mb else 0
    private_mb = (fusion or {}).get("private_mb")
    if limit_gb and private_mb and private_mb > limit_gb * 1024:
        return (
            "restart",
            tr(
                "Fusion now uses {used:.1f} GB of memory (limit {limit:.0f} GB). Close Fusion "
                "(File > Exit) and start it again to free it: the backup continues by itself "
                "after the restart.",
                used=private_mb / 1024,
                limit=limit_gb,
            ),
        )
    if system and system.get("commit_limit_mb"):
        pct = 100.0 * system["commit_used_mb"] / system["commit_limit_mb"]
        if pct > max_commit_pct:
            others_gb = (system["commit_used_mb"] - (private_mb or 0)) / 1024
            without = system["commit_used_mb"] - (private_mb or 0)
            enough = 100.0 * without / system["commit_limit_mb"] < max_commit_pct - 10
            if private_mb and private_mb < 0.25 * system["commit_used_mb"] and not enough:
                # Fusion holds little of it: restarting Fusion would not help.
                return (
                    "pause",
                    tr(
                        "The PC is almost out of memory ({pct:.0f} % of RAM and page file in "
                        "use), but Fusion holds only {fusion:.1f} GB of it; other programs hold "
                        "about {others:.0f} GB. Close them or restart Windows, then Resume.",
                        pct=pct,
                        fusion=private_mb / 1024,
                        others=others_gb,
                    ),
                )
            return (
                "restart",
                tr(
                    "The PC is almost out of memory ({pct:.0f} % of RAM and page file in use). "
                    "Close Fusion (File > Exit) and start it again: the backup continues by "
                    "itself.",
                    pct=pct,
                ),
            )
    if system and (system.get("pressure") or 0) >= 4:  # macOS: critical
        if private_mb and total_mb and private_mb < 0.25 * total_mb:
            return (
                "pause",
                tr(
                    "The Mac is almost out of memory, but Fusion holds only {fusion:.1f} GB of "
                    "it. Close other apps or restart the Mac, then Resume.",
                    fusion=private_mb / 1024,
                ),
            )
        return (
            "restart",
            tr(
                "The Mac is almost out of memory. Quit Fusion (Cmd+Q) and start it again: the "
                "backup continues by itself."
            ),
        )
    if target_free_gb is not None and target_free_gb < min_free_gb:
        text = tr(
            "Only {free:.1f} GB free on the backup disk. Free some space or choose another "
            "target folder, then Resume.",
            free=target_free_gb,
        )
        return ("pause", text)
    if system_free_gb is not None and system_free_gb < min_free_gb:
        text = tr(
            "Only {free:.1f} GB free on the Windows disk (page file and Fusion cache live "
            "there). Free some space, then Resume.",
            free=system_free_gb,
        )
        return ("pause", text)
    return None


def pid_alive(pid):
    """Whether a process with this id is still running."""
    if not pid or int(pid) <= 0:
        return False
    if sys.platform != "win32":
        try:
            os.kill(int(pid), 0)  # signal 0 only asks; never done on Windows, where it kills
            return True
        except PermissionError:
            return True
        except OSError:
            return False
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, int(pid))  # QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return code.value == 259  # STILL_ACTIVE
            return False
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return False
