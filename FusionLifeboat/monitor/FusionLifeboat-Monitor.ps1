<#
  Fusion Lifeboat - live monitor (read only)
  SPDX-License-Identifier: GPL-3.0-or-later
  Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
  Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.

  Shows what the backup is doing, from OUTSIDE Fusion: while Fusion opens or exports a big
  design it freezes completely (its own window and the add-in panel stop drawing), but this
  window keeps telling you which file it is on, for how long, and whether Fusion is still
  using the processor.

  It only READS: status.json written by the add-in, and the Fusion process (alive, responding,
  memory, CPU). It never touches Fusion or your files.

  Start: the "Open monitor window" button in the Fusion Lifeboat panel (it also opens by itself
  when a backup starts), double-click Monitor.cmd next to this file, or:
    powershell -NoProfile -ExecutionPolicy Bypass -File FusionLifeboat-Monitor.ps1
  Options: -Status "D:\Backup\.fusion-lifeboat\status.json"   (default: found automatically)
           -Interval 1                                          (seconds between refreshes)
  Stop: Ctrl+C or close the window.

  Written for Windows PowerShell 5.1 (built into Windows 10/11); ASCII only on purpose.
#>
param(
    [string]$Status = "",
    [double]$Interval = 1
)

$BusyWarnSeconds = 30       # no news for this long: Fusion is busy with one operation
$FrozenWarnSeconds = 900    # no news for 15 min: maybe really frozen

try { $Host.UI.RawUI.WindowTitle = "Fusion Lifeboat monitor" } catch {}

function Get-NowEpoch {
    return [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() / 1000.0
}

function Format-Duration([double]$seconds) {
    if ($seconds -lt 0) { $seconds = 0 }
    $s = [int][Math]::Floor($seconds)
    if ($s -lt 60) { return "$s s" }
    if ($s -lt 3600) { return ("{0} min {1:00} s" -f [Math]::Floor($s / 60), ($s % 60)) }
    if ($s -lt 86400) { return ("{0} h {1:00} min" -f [Math]::Floor($s / 3600), [Math]::Floor(($s % 3600) / 60)) }
    return ("{0} d {1} h" -f [Math]::Floor($s / 86400), [Math]::Floor(($s % 86400) / 3600))
}

function Find-StatusPath {
    if ($Status) { return $Status }
    $pointer = Join-Path $env:APPDATA "FusionLifeboat\current.json"
    if (Test-Path -LiteralPath $pointer) {
        try {
            $p = Get-Content -LiteralPath $pointer -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($p.status) { return [string]$p.status }
        } catch {}
    }
    return $null
}

function Read-Status([string]$path) {
    # The add-in replaces the file in one step, but retry once in case Windows had it locked.
    for ($i = 0; $i -lt 2; $i++) {
        try {
            return (Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json)
        } catch {
            Start-Sleep -Milliseconds 150
        }
    }
    return $null
}

function Get-Count($counts, [string]$name) {
    if ($null -eq $counts) { return 0 }
    $v = $counts.$name
    if ($null -eq $v) { return 0 }
    return [int]$v
}

function Get-Bar([double]$fraction, [int]$width) {
    if ($width -lt 10) { $width = 10 }
    if ($fraction -lt 0) { $fraction = 0 }
    if ($fraction -gt 1) { $fraction = 1 }
    $full = [int][Math]::Round($fraction * $width)
    return "[" + ("#" * $full) + ("-" * ($width - $full)) + "]"
}

function Shorten([string]$text, [int]$max) {
    if ($null -eq $text) { return "" }
    if ($text.Length -le $max) { return $text }
    if ($max -le 3) { return $text.Substring(0, $max) }
    return "..." + $text.Substring($text.Length - ($max - 3))
}

# CPU use of the Fusion process, measured between two refreshes.
$script:LastCpu = $null
$script:LastCpuTime = $null
$script:LastPid = $null
# When the monitor first saw the current file (if the add-in is older and gives no "since").
$script:SeenFile = $null
$script:SeenSince = $null

function Get-FusionProcess($fusionPid) {
    if (-not $fusionPid) { return $null }
    try { return Get-Process -Id ([int]$fusionPid) -ErrorAction Stop } catch { return $null }
}

function Get-CpuPercent($proc) {
    if ($null -eq $proc) { $script:LastCpu = $null; return $null }
    try { $cpu = $proc.TotalProcessorTime.TotalSeconds } catch { return $null }
    $now = Get-NowEpoch
    $result = $null
    if ($null -ne $script:LastCpu -and $script:LastPid -eq $proc.Id) {
        $dt = $now - $script:LastCpuTime
        if ($dt -gt 0) {
            $cores = [Environment]::ProcessorCount
            $result = [Math]::Round(100.0 * ($cpu - $script:LastCpu) / ($dt * $cores), 0)
            if ($result -lt 0) { $result = 0 }
        }
    }
    $script:LastCpu = $cpu
    $script:LastCpuTime = $now
    $script:LastPid = $proc.Id
    return $result
}

function Build-Screen {
    $lines = New-Object System.Collections.ArrayList
    function Add-Line([string]$text, [string]$color = "Gray") {
        [void]$lines.Add(@{ Text = $text; Color = $color })
    }

    $width = 100
    try { $width = [Math]::Max(60, $Host.UI.RawUI.WindowSize.Width - 1) } catch {}

    Add-Line "FUSION LIFEBOAT - live monitor (read only)       $(Get-Date -Format 'HH:mm:ss')" "White"
    Add-Line ("=" * [Math]::Min($width, 78)) "DarkGray"

    $path = Find-StatusPath
    if (-not $path -or -not (Test-Path -LiteralPath $path)) {
        Add-Line ""
        Add-Line "Waiting for Fusion Lifeboat..." "Yellow"
        Add-Line "No status yet. Open the Fusion Lifeboat panel in Fusion and choose a target folder."
        Add-Line "(looking for %APPDATA%\FusionLifeboat\current.json)" "DarkGray"
        return ,$lines  # the comma keeps the list a list (no unrolling)
    }

    $st = Read-Status $path
    if ($null -eq $st) {
        Add-Line ""
        Add-Line "Could not read $path (retrying)." "Yellow"
        return ,$lines  # the comma keeps the list a list (no unrolling)
    }

    $now = Get-NowEpoch
    $phase = [string]$st.phase
    $age = $null
    if ($st.heartbeat) { $age = $now - [double]$st.heartbeat }
    $working = ($phase -eq "running" -or $phase -eq "scanning")

    $fusionPid = $null
    if ($st.fusion) { $fusionPid = $st.fusion.pid }
    $proc = Get-FusionProcess $fusionPid
    $cpu = Get-CpuPercent $proc

    # Current file and how long it has been running.
    $file = $null; $step = $null; $since = $null
    if ($st.current) {
        $file = [string]$st.current.file
        $step = [string]$st.current.step
        if ($st.current.since) { $since = [double]$st.current.since }
    }
    if ($file -and -not $since) {
        if ($script:SeenFile -ne $file) { $script:SeenFile = $file; $script:SeenSince = $now }
        $since = $script:SeenSince
    }

    # --- the big line: what is going on ---
    Add-Line ""
    if ($working -and $null -eq $proc) {
        Add-Line "!! FUSION IS NOT RUNNING (crashed or closed)" "Red"
        Add-Line "   Start Fusion again: the backup resumes by itself after about 20 seconds."
        if ($file) { Add-Line ("   It was working on: " + (Shorten $file ($width - 22))) }
    } elseif ($working -and $null -ne $age -and $age -gt $FrozenWarnSeconds) {
        Add-Line ("!! NO PROGRESS FOR " + (Format-Duration $age).ToUpper()) "Red"
        Add-Line "   Fusion may be frozen. If the CPU below stays at 0 %, close Fusion in the Task Manager"
        Add-Line "   and start it again: the backup resumes and this file is retried, then quarantined."
    } elseif ($working -and $null -ne $age -and $age -gt $BusyWarnSeconds) {
        $what = "an operation"
        if ($file) { $what = "this file" }
        Add-Line ("FUSION IS BUSY with $what for " + (Format-Duration $age)) "Yellow"
        Add-Line "   Normal for big designs: Fusion and its panel freeze until the export is done."
    } elseif ($phase -eq "running") {
        Add-Line "BACKUP RUNNING" "Green"
    } elseif ($phase -eq "scanning") {
        Add-Line "TAKING INVENTORY" "Green"
    } elseif ($phase -eq "countdown") {
        $left = ""
        if ($st.countdown_until) { $left = " in " + (Format-Duration ([double]$st.countdown_until - $now)) }
        Add-Line ("BACKUP RESUMES$left") "Yellow"
        Add-Line "   Fusion was restarted during a backup. In the Fusion Lifeboat panel:"
        Add-Line "   'Resume now' or 'Don't resume'."
    } elseif ($phase -eq "restart") {
        Add-Line "RESTART FUSION NOW (to free its memory)" "Red"
        if ($st.message) { Add-Line ("   " + $st.message) }
        Add-Line "   File > Exit in Fusion, then start Fusion again: the backup continues by itself."
    } elseif ($phase -eq "paused") {
        Add-Line "PAUSED" "Yellow"
        if ($st.message) { Add-Line ("   " + $st.message) }
    } else {
        if ($st.outcome) {
            $color = "Green"
            if (-not $st.outcome.ok) { $color = "Yellow" }
            Add-Line ("DONE at " + $st.outcome.time + ": " + $st.outcome.text) $color
        } else {
            Add-Line "IDLE - nothing running" "Gray"
        }
    }

    # --- current file ---
    if ($working -and $file) {
        Add-Line ""
        Add-Line ("Now:      " + (Shorten $file ($width - 10))) "Cyan"
        $info = "          step: $step"
        if ($since) { $info += "   for " + (Format-Duration ($now - $since)) }
        Add-Line $info
    } elseif ($phase -eq "scanning" -and $st.scan) {
        Add-Line ""
        Add-Line ("Found:    " + $st.scan.folders + " folders, " + $st.scan.files + " files") "Cyan"
        if ($st.message) { Add-Line ("          " + (Shorten ([string]$st.message) ($width - 10))) }
    }

    # --- progress ---
    $c = $st.counts
    $done = Get-Count $c "done"
    $todo = (Get-Count $c "todo") + (Get-Count $c "in_progress")
    $failed = Get-Count $c "failed"
    $quar = Get-Count $c "quarantined"
    $total = 0; if ($st.total) { $total = [int]$st.total }
    $finished = 0; if ($st.finished) { $finished = [int]$st.finished }
    if ($total -gt 0) {
        Add-Line ""
        $fraction = $finished / [double]$total
        $barWidth = [Math]::Min(50, $width - 25)
        Add-Line ((Get-Bar $fraction $barWidth) + ("  {0:0.0} %  ({1} / {2})" -f (100 * $fraction), $finished, $total)) "White"
        Add-Line ("saved {0}   to do {1}   failed {2}   quarantine {3}" -f $done, $todo, $failed, $quar)
        $times = @()
        if ($st.started -and $working) { $times += "running for " + (Format-Duration ($now - [double]$st.started)) }
        if ($st.eta_text -and $phase -eq "running") { $times += "about " + $st.eta_text + " left" }
        if ($times.Count -gt 0) { Add-Line ($times -join "   ") }
    }

    # --- machine ---
    Add-Line ""
    if ($null -ne $proc) {
        $mem = [Math]::Round($proc.WorkingSet64 / 1MB)
        $resp = "responding"
        try { if (-not $proc.Responding) { $resp = "NOT responding (busy)" } } catch {}
        $cpuText = "measuring..."
        if ($null -ne $cpu) { $cpuText = "$cpu %" }
        $edition = ""
        if ($st.fusion.edition) { $edition = " (" + $st.fusion.edition + ")" }
        Add-Line ("Fusion$edition  pid $($proc.Id)   CPU $cpuText   memory $mem MB   window $resp")
        if ($working -and $null -ne $cpu -and $cpu -gt 0 -and $null -ne $age -and $age -gt $BusyWarnSeconds) {
            Add-Line "   Fusion is using the processor: it is working, not dead." "Green"
        }
    } elseif ($fusionPid) {
        Add-Line ("Fusion process $fusionPid not found.") "DarkGray"
    }
    if ($null -ne $age) { Add-Line ("Last news from the add-in: " + (Format-Duration $age) + " ago") "DarkGray" }
    if ($st.system -and $st.system.commit_limit_mb) {
        $pct = [Math]::Round(100.0 * $st.system.commit_used_mb / $st.system.commit_limit_mb)
        $color = "DarkGray"
        if ($pct -ge 85) { $color = "Red" } elseif ($pct -ge 70) { $color = "Yellow" }
        Add-Line ("PC memory in use (RAM + page file): $pct %") $color
    }
    if ($null -ne $st.disk_free_gb) { Add-Line ("Free space on the backup disk: " + $st.disk_free_gb + " GB   (" + $st.root + ")") "DarkGray" }
    if ($null -ne $st.system_disk_free_gb) { Add-Line ("Free space on the Windows disk: " + $st.system_disk_free_gb + " GB") "DarkGray" }

    # --- recent activity ---
    if ($st.recent -and $st.recent.Count -gt 0) {
        Add-Line ""
        Add-Line "Recent:" "White"
        $n = [Math]::Min(8, $st.recent.Count)
        for ($i = 0; $i -lt $n; $i++) {
            $r = $st.recent[$i]
            $color = "Gray"
            if ($r.tag -eq "OK") { $color = "DarkGreen" }
            elseif ($r.tag -eq "FAIL" -or $r.tag -eq "ERROR") { $color = "Red" }
            elseif ($r.tag -eq "QUARANTINE" -or $r.tag -eq "WARN") { $color = "Yellow" }
            $text = ("  {0} {1,-10} {2} {3}" -f $r.time, $r.tag, $r.what, $r.detail)
            Add-Line (Shorten $text $width) $color
        }
    }

    Add-Line ""
    Add-Line "Read only: this window never touches Fusion or your files.  Ctrl+C to close." "DarkGray"
    return ,$lines
}

# --- main loop: redraw in place, without flicker ---
# The add-in reads this file to know a monitor is already open and not start a second one.
$PidFile = Join-Path $env:APPDATA "FusionLifeboat\monitor.pid"
try {
    New-Item -ItemType Directory -Force -Path (Split-Path $PidFile) | Out-Null
    Set-Content -LiteralPath $PidFile -Value $PID -Encoding ASCII
} catch {}
try { [Console]::CursorVisible = $false } catch {}
try { Clear-Host } catch {}
$lastCount = 0
try {
    while ($true) {
        $lines = Build-Screen
        $width = 100
        try { $width = [Math]::Max(60, $Host.UI.RawUI.WindowSize.Width - 1) } catch {}
        try { [Console]::SetCursorPosition(0, 0) } catch { Clear-Host }
        foreach ($line in $lines) {
            $text = [string]$line.Text
            if ($text.Length -gt $width) { $text = $text.Substring(0, $width) }
            Write-Host ($text.PadRight($width)) -ForegroundColor $line.Color
        }
        for ($i = $lines.Count; $i -lt $lastCount; $i++) { Write-Host (" " * $width) }
        $lastCount = $lines.Count
        Start-Sleep -Milliseconds ([int]($Interval * 1000))
    }
} finally {
    try { [Console]::CursorVisible = $true } catch {}
    try {
        if ((Get-Content -LiteralPath $PidFile -ErrorAction Stop) -eq "$PID") {
            Remove-Item -LiteralPath $PidFile -ErrorAction SilentlyContinue
        }
    } catch {}
}
