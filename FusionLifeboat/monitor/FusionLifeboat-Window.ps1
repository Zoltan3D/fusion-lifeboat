<#
  Fusion Lifeboat - monitor window (read only)
  SPDX-License-Identifier: GPL-3.0-or-later
  Fusion Lifeboat by xTremePower. Not affiliated with Autodesk.

  A small Windows window that shows the backup from OUTSIDE Fusion. While Fusion opens or
  exports a big design it freezes completely (its window and the add-in panel stop drawing);
  this window keeps telling which file it is on, for how long, and whether Fusion still uses
  the processor.

  It is part of the Fusion Lifeboat add-in. The add-in opens it when a backup starts and with
  the "Open monitor window" button. It only READS status.json (written by the add-in) and looks
  at the Fusion process; it never touches Fusion or your files. Closing it does not affect the
  backup.

  Start by hand:
    powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File FusionLifeboat-Window.ps1
  The console version (FusionLifeboat-Monitor.ps1 / Monitor.cmd) shows the same in text.

  Written for Windows PowerShell 5.1 (built into Windows 10/11); ASCII only on purpose.
#>
param([string]$Status = "")

$BusyWarnSeconds = 30
$FrozenWarnSeconds = 900

# Sharp text on high-DPI screens (e.g. 4K at 175 %): declare DPI awareness before any window.
try {
    Add-Type -Namespace LifeboatNative -Name Dpi -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();'
    [void][LifeboatNative.Dpi]::SetProcessDPIAware()
} catch {}

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

# ---------------------------------------------------------------- reading the status ----

function Get-NowEpoch { return [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() / 1000.0 }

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
    for ($i = 0; $i -lt 2; $i++) {
        try { return (Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json) }
        catch { Start-Sleep -Milliseconds 120 }
    }
    return $null
}

function Get-Count($counts, [string]$name) {
    if ($null -eq $counts) { return 0 }
    $v = $counts.$name
    if ($null -eq $v) { return 0 }
    return [int]$v
}

$script:LastCpu = $null
$script:LastCpuTime = $null
$script:LastPid = $null
$script:SeenFile = $null
$script:SeenSince = $null

function Get-CpuPercent($proc) {
    if ($null -eq $proc) { $script:LastCpu = $null; return $null }
    try { $cpu = $proc.TotalProcessorTime.TotalSeconds } catch { return $null }
    $now = Get-NowEpoch
    $result = $null
    if ($null -ne $script:LastCpu -and $script:LastPid -eq $proc.Id) {
        $dt = $now - $script:LastCpuTime
        if ($dt -gt 0) {
            $result = [Math]::Round(100.0 * ($cpu - $script:LastCpu) / ($dt * [Environment]::ProcessorCount), 0)
            if ($result -lt 0) { $result = 0 }
        }
    }
    $script:LastCpu = $cpu; $script:LastCpuTime = $now; $script:LastPid = $proc.Id
    return $result
}

# ---------------------------------------------------------------- the window ----

$green = [System.Drawing.Color]::FromArgb(230, 244, 234)
$blue = [System.Drawing.Color]::FromArgb(232, 240, 254)
$amber = [System.Drawing.Color]::FromArgb(255, 244, 224)
$red = [System.Drawing.Color]::FromArgb(253, 236, 234)
$grey = [System.Drawing.Color]::FromArgb(238, 241, 244)
$okText = [System.Drawing.Color]::FromArgb(26, 127, 55)
$badText = [System.Drawing.Color]::FromArgb(198, 40, 40)
$warnText = [System.Drawing.Color]::FromArgb(178, 107, 0)
$mutedText = [System.Drawing.Color]::FromArgb(104, 115, 133)

$form = New-Object System.Windows.Forms.Form
$form.Text = "Fusion Lifeboat monitor (read only)"
$form.AutoScaleDimensions = New-Object System.Drawing.SizeF(96, 96)
$form.AutoScaleMode = [System.Windows.Forms.AutoScaleMode]::Dpi
$form.ClientSize = New-Object System.Drawing.Size(560, 500)
$form.MinimumSize = New-Object System.Drawing.Size(480, 420)
$form.StartPosition = "Manual"
$form.Location = New-Object System.Drawing.Point(40, 40)
$form.BackColor = [System.Drawing.Color]::White
$form.Font = New-Object System.Drawing.Font("Segoe UI", 9)

function New-Label([int]$x, [int]$y, [int]$w, [int]$h, [float]$size = 9, [string]$style = "Regular") {
    $l = New-Object System.Windows.Forms.Label
    $l.Location = New-Object System.Drawing.Point($x, $y)
    $l.Size = New-Object System.Drawing.Size($w, $h)
    $l.Font = New-Object System.Drawing.Font("Segoe UI", $size, [System.Drawing.FontStyle]$style)
    $l.AutoEllipsis = $true
    $l.Anchor = "Top, Left, Right"
    $form.Controls.Add($l)
    return $l
}

$banner = New-Object System.Windows.Forms.Panel
$banner.Location = New-Object System.Drawing.Point(0, 0)
$banner.Size = New-Object System.Drawing.Size(560, 74)
$banner.Anchor = "Top, Left, Right"
$banner.BackColor = $grey
$form.Controls.Add($banner)

$title = New-Object System.Windows.Forms.Label
$title.Location = New-Object System.Drawing.Point(14, 10)
$title.Size = New-Object System.Drawing.Size(530, 26)
$title.Anchor = "Top, Left, Right"
$title.Font = New-Object System.Drawing.Font("Segoe UI", 13, [System.Drawing.FontStyle]::Bold)
$title.AutoEllipsis = $true
$banner.Controls.Add($title)

$detail = New-Object System.Windows.Forms.Label
$detail.Location = New-Object System.Drawing.Point(14, 38)
$detail.Size = New-Object System.Drawing.Size(530, 32)
$detail.Anchor = "Top, Left, Right"
$detail.AutoEllipsis = $true
$banner.Controls.Add($detail)

$nowLabel = New-Label 14 84 530 20 9.5 "Bold"
$stepLabel = New-Label 14 104 530 20

$bar = New-Object System.Windows.Forms.ProgressBar
$bar.Location = New-Object System.Drawing.Point(14, 132)
$bar.Size = New-Object System.Drawing.Size(530, 22)
$bar.Anchor = "Top, Left, Right"
$bar.Minimum = 0
$bar.Maximum = 1000
$form.Controls.Add($bar)

$progressLabel = New-Label 14 158 530 20
$countsSaved = New-Label 14 184 120 22 10 "Bold"
$countsTodo = New-Label 140 184 120 22 10 "Bold"
$countsFailed = New-Label 266 184 120 22 10 "Bold"
$countsQuar = New-Label 392 184 150 22 10 "Bold"
foreach ($l in @($countsSaved, $countsTodo, $countsFailed, $countsQuar)) { $l.Anchor = "Top, Left" }

$fusionLabel = New-Label 14 218 530 20
$alive = New-Label 14 238 530 20
$pcLabel = New-Label 14 258 530 20
$diskLabel = New-Label 14 278 530 20
$newsLabel = New-Label 14 298 530 20
foreach ($l in @($alive, $newsLabel, $diskLabel)) { $l.ForeColor = $mutedText }

$recentTitle = New-Label 14 324 530 18 9 "Bold"
$recentTitle.Text = "Recent"
$recent = New-Object System.Windows.Forms.ListBox
$recent.Location = New-Object System.Drawing.Point(14, 344)
$recent.Size = New-Object System.Drawing.Size(530, 110)
$recent.Anchor = "Top, Bottom, Left, Right"
$recent.Font = New-Object System.Drawing.Font("Consolas", 8.5)
$recent.IntegralHeight = $false
$form.Controls.Add($recent)

$topMost = New-Object System.Windows.Forms.CheckBox
$topMost.Text = "Always on top"
$topMost.Location = New-Object System.Drawing.Point(14, 466)
$topMost.Size = New-Object System.Drawing.Size(130, 22)
$topMost.Anchor = "Bottom, Left"
$topMost.Checked = $true
$form.TopMost = $true
$topMost.Add_CheckedChanged({ $form.TopMost = $topMost.Checked })
$form.Controls.Add($topMost)

$footer = New-Object System.Windows.Forms.Label
$footer.Text = "Part of the Fusion Lifeboat add-in. Only reads; closing it does not affect the backup."
$footer.Location = New-Object System.Drawing.Point(150, 469)
$footer.Size = New-Object System.Drawing.Size(400, 20)
$footer.Anchor = "Bottom, Left, Right"
$footer.ForeColor = $mutedText
$footer.Font = New-Object System.Drawing.Font("Segoe UI", 8)
$footer.AutoEllipsis = $true
$form.Controls.Add($footer)

function Set-Banner($color, [string]$t, [string]$d) {
    $banner.BackColor = $color
    $title.Text = $t
    $detail.Text = $d
    $form.Text = "Fusion Lifeboat - " + $t
}

# ---------------------------------------------------------------- refresh ----

function Update-Window {
    $path = Find-StatusPath
    if (-not $path -or -not (Test-Path -LiteralPath $path)) {
        Set-Banner $grey "Waiting for Fusion Lifeboat" "Open the Fusion Lifeboat panel in Fusion and choose a target folder."
        return
    }
    $st = Read-Status $path
    if ($null -eq $st) { return }

    $now = Get-NowEpoch
    $phase = [string]$st.phase
    $working = ($phase -eq "running" -or $phase -eq "scanning")
    $age = $null
    if ($st.heartbeat) { $age = $now - [double]$st.heartbeat }

    $proc = $null
    if ($st.fusion -and $st.fusion.pid) {
        try { $proc = Get-Process -Id ([int]$st.fusion.pid) -ErrorAction Stop } catch { $proc = $null }
    }
    $cpu = Get-CpuPercent $proc

    $file = $null; $step = ""; $since = $null
    if ($st.current) {
        $file = [string]$st.current.file
        $step = [string]$st.current.step
        if ($st.current.since) { $since = [double]$st.current.since }
    }
    if ($file -and -not $since) {
        if ($script:SeenFile -ne $file) { $script:SeenFile = $file; $script:SeenSince = $now }
        $since = $script:SeenSince
    }

    $total = 0; if ($st.total) { $total = [int]$st.total }
    $finished = 0; if ($st.finished) { $finished = [int]$st.finished }

    # --- banner ---
    if ($working -and $null -eq $proc) {
        Set-Banner $red "Fusion is not running" "It crashed or was closed. Start Fusion again: the panel opens with a countdown and the backup continues."
    } elseif ($working -and $null -ne $age -and $age -gt $FrozenWarnSeconds) {
        Set-Banner $red ("No progress for " + (Format-Duration $age)) "Fusion may be frozen. If its CPU stays at 0 %, close it in the Task Manager and start it again."
    } elseif ($working -and $null -ne $age -and $age -gt $BusyWarnSeconds) {
        $d = "Normal for big designs: Fusion and its panel freeze until the export is done."
        if ($null -ne $cpu -and $cpu -gt 0) { $d = "Fusion is using the processor ($cpu %): it is working, not dead. " + $d }
        Set-Banner $amber ("Fusion is busy for " + (Format-Duration $age)) $d
    } elseif ($phase -eq "running") {
        Set-Banner $blue ("Backing up  " + $finished + " / " + $total) ([string]$st.message)
    } elseif ($phase -eq "scanning") {
        $sc = ""
        if ($st.scan) { $sc = "" + $st.scan.folders + " folders, " + $st.scan.files + " files found so far" }
        Set-Banner $blue "Taking inventory" $sc
    } elseif ($phase -eq "countdown") {
        $left = ""
        if ($st.countdown_until) { $left = " in " + (Format-Duration ([double]$st.countdown_until - $now)) }
        Set-Banner $amber ("Backup resumes" + $left) "Fusion was restarted during a backup. In the Fusion Lifeboat panel: Resume now, or Don't resume."
    } elseif ($phase -eq "restart") {
        Set-Banner $red "Restart Fusion now" ([string]$st.message)
    } elseif ($phase -eq "paused") {
        Set-Banner $amber "Paused" ([string]$st.message)
    } elseif ($st.outcome) {
        $c = $green
        if (-not $st.outcome.ok) { $c = $amber }
        Set-Banner $c ("Done at " + $st.outcome.time) ([string]$st.outcome.text)
    } else {
        Set-Banner $grey "Idle" "Nothing running."
    }

    # --- current file ---
    if ($working -and $file) {
        $nowLabel.Text = "Now:  " + $file
        $t = "Step: " + $step
        if ($since) { $t += "      for " + (Format-Duration ($now - $since)) }
        $stepLabel.Text = $t
    } else {
        $nowLabel.Text = ""
        $stepLabel.Text = ""
    }

    # --- progress ---
    if ($total -gt 0) {
        $bar.Value = [int][Math]::Min(1000, [Math]::Round(1000.0 * $finished / $total))
        $p = "{0:0.0} %  ({1} of {2} file versions)" -f (100.0 * $finished / $total), $finished, $total
        if ($phase -eq "running" -and $st.started) { $p += "   running for " + (Format-Duration ($now - [double]$st.started)) }
        if ($phase -eq "running" -and $st.eta_text) { $p += "   about " + $st.eta_text + " left" }
        $progressLabel.Text = $p
    } else {
        $bar.Value = 0
        $progressLabel.Text = ""
    }
    $c = $st.counts
    $countsSaved.Text = "Saved " + (Get-Count $c "done");          $countsSaved.ForeColor = $okText
    $countsTodo.Text = "To do " + ((Get-Count $c "todo") + (Get-Count $c "in_progress"))
    $countsFailed.Text = "Failed " + (Get-Count $c "failed");       $countsFailed.ForeColor = $badText
    $countsQuar.Text = "Quarantine " + (Get-Count $c "quarantined"); $countsQuar.ForeColor = $warnText

    # --- machine ---
    if ($null -ne $proc) {
        $mem = [Math]::Round($proc.PrivateMemorySize64 / 1GB, 1)
        $resp = "responding"
        try { if (-not $proc.Responding) { $resp = "not responding (busy)" } } catch {}
        $cpuText = "..."
        if ($null -ne $cpu) { $cpuText = "$cpu %" }
        $ed = ""
        if ($st.fusion.edition) { $ed = " (" + $st.fusion.edition + ")" }
        $fusionLabel.Text = "Fusion" + $ed + ":  CPU " + $cpuText + "    memory " + $mem + " GB    window " + $resp
    } else {
        $fusionLabel.Text = "Fusion: not running"
    }
    if ($working -and $null -ne $cpu -and $cpu -gt 0) { $alive.Text = "Fusion is using the processor: it is working." }
    else { $alive.Text = "" }
    if ($st.system -and $st.system.commit_limit_mb) {
        $pct = [Math]::Round(100.0 * $st.system.commit_used_mb / $st.system.commit_limit_mb)
        $pcLabel.Text = "PC memory in use (RAM + page file): $pct %"
        if ($pct -ge 85) { $pcLabel.ForeColor = $badText } elseif ($pct -ge 70) { $pcLabel.ForeColor = $warnText } else { $pcLabel.ForeColor = [System.Drawing.Color]::Black }
    } else {
        $pcLabel.Text = ""
    }
    $dl = @()
    if ($null -ne $st.disk_free_gb) { $dl += "backup disk " + $st.disk_free_gb + " GB free" }
    if ($null -ne $st.system_disk_free_gb) { $dl += "Windows disk " + $st.system_disk_free_gb + " GB free" }
    $diskLabel.Text = ($dl -join "    ")
    if ($null -ne $age) { $newsLabel.Text = "Last news from the add-in: " + (Format-Duration $age) + " ago" }

    # --- recent ---
    $recent.BeginUpdate()
    $recent.Items.Clear()
    if ($st.recent) {
        foreach ($r in $st.recent) {
            [void]$recent.Items.Add(("{0}  {1,-10} {2}  {3}" -f $r.time, $r.tag, $r.what, $r.detail))
        }
    }
    $recent.EndUpdate()
}

# ---------------------------------------------------------------- run ----

# The add-in reads this file to know a monitor is already open and not start a second one.
$PidFile = Join-Path $env:APPDATA "FusionLifeboat\monitor.pid"
try {
    New-Item -ItemType Directory -Force -Path (Split-Path $PidFile) | Out-Null
    Set-Content -LiteralPath $PidFile -Value $PID -Encoding ASCII
} catch {}

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 1000
$timer.Add_Tick({
    try { Update-Window } catch { $detail.Text = "Monitor error: " + $_.Exception.Message }
})
$form.Add_Shown({ try { Update-Window } catch {}; $timer.Start() })
$form.Add_FormClosed({
    $timer.Stop()
    try {
        if ((Get-Content -LiteralPath $PidFile -ErrorAction Stop) -eq "$PID") {
            Remove-Item -LiteralPath $PidFile -ErrorAction SilentlyContinue
        }
    } catch {}
})

[void][System.Windows.Forms.Application]::Run($form)
