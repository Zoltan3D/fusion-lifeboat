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
$form.AutoScaleMode = [System.Windows.Forms.AutoScaleMode]::None
$form.BackColor = [System.Drawing.Color]::White
$form.StartPosition = "Manual"
$form.Location = New-Object System.Drawing.Point(40, 40)

# Layout from the real size of the text on this screen (4K at 175 % included): every row is
# placed below the previous one using the font's pixel height, so nothing overlaps.
$gfx = $form.CreateGraphics()
$Dpi = $gfx.DpiX
$gfx.Dispose()
$S = $Dpi / 96.0
function Px([double]$v) { return [int][Math]::Round($v * $S) }
function New-Font([float]$size, [string]$style = "Regular", [string]$family = "Segoe UI") {
    return New-Object System.Drawing.Font($family, $size, [System.Drawing.FontStyle]$style)
}
function Get-LineHeight($font) { return [int][Math]::Ceiling($font.GetHeight($Dpi)) + (Px 3) }

$FormWidth = Px 600
$Pad = Px 14
$InnerWidth = $FormWidth - 2 * $Pad
$form.Font = New-Font 9
$fBody = New-Font 9
$fBold = New-Font 9.5 "Bold"
$fTitle = New-Font 13 "Bold"
$fCount = New-Font 10 "Bold"
$fSmall = New-Font 8
$fMono = New-Font 8.5 "Regular" "Consolas"

function Add-Label($parent, [int]$x, [int]$y, [int]$w, [int]$h, $font) {
    $l = New-Object System.Windows.Forms.Label
    $l.Location = New-Object System.Drawing.Point($x, $y)
    $l.Size = New-Object System.Drawing.Size($w, $h)
    $l.Font = $font
    $l.AutoEllipsis = $true
    $l.Anchor = "Top, Left, Right"
    $l.BackColor = [System.Drawing.Color]::Transparent
    $parent.Controls.Add($l)
    return $l
}

# --- banner ---
$banner = New-Object System.Windows.Forms.Panel
$banner.Location = New-Object System.Drawing.Point(0, 0)
$banner.Anchor = "Top, Left, Right"
$banner.BackColor = $grey
$form.Controls.Add($banner)
$by = Px 10
$title = Add-Label $banner $Pad $by $InnerWidth (Get-LineHeight $fTitle) $fTitle
$by += (Get-LineHeight $fTitle)
$detail = Add-Label $banner $Pad $by $InnerWidth (2 * (Get-LineHeight $fBody)) $fBody
$by += 2 * (Get-LineHeight $fBody) + (Px 8)
$banner.Size = New-Object System.Drawing.Size($FormWidth, $by)

# --- body rows ---
$y = $by + (Px 10)
function Next-Row($font, [int]$lines = 1, [int]$gap = 2) {
    $h = $lines * (Get-LineHeight $font)
    $l = Add-Label $form $Pad $script:y $InnerWidth $h $font
    $script:y += $h + (Px $gap)
    return $l
}
$nowLabel = Next-Row $fBold
$stepLabel = Next-Row $fBody 1 8

$bar = New-Object System.Windows.Forms.ProgressBar
$bar.Location = New-Object System.Drawing.Point($Pad, $y)
$bar.Size = New-Object System.Drawing.Size($InnerWidth, (Px 20))
$bar.Anchor = "Top, Left, Right"
$bar.Minimum = 0
$bar.Maximum = 1000
$form.Controls.Add($bar)
$y += (Px 20) + (Px 6)
$progressLabel = Next-Row $fBody 1 6

$quarter = [int]($InnerWidth / 4)
$countH = Get-LineHeight $fCount
$countsSaved = Add-Label $form $Pad $y $quarter $countH $fCount
$countsTodo = Add-Label $form ($Pad + $quarter) $y $quarter $countH $fCount
$countsFailed = Add-Label $form ($Pad + 2 * $quarter) $y $quarter $countH $fCount
$countsQuar = Add-Label $form ($Pad + 3 * $quarter) $y $quarter $countH $fCount
foreach ($l in @($countsSaved, $countsTodo, $countsFailed, $countsQuar)) { $l.Anchor = "Top, Left" }
$y += $countH + (Px 10)

$fusionLabel = Next-Row $fBody
$alive = Next-Row $fBody
$pcLabel = Next-Row $fBody
$diskLabel = Next-Row $fBody
$newsLabel = Next-Row $fBody 1 8
foreach ($l in @($alive, $newsLabel, $diskLabel)) { $l.ForeColor = $mutedText }

$recentTitle = Next-Row $fBold 1 2
$recentTitle.Text = "Recent"
$recent = New-Object System.Windows.Forms.ListBox
$recent.Location = New-Object System.Drawing.Point($Pad, $y)
$recentHeight = 7 * (Get-LineHeight $fMono)
$recent.Size = New-Object System.Drawing.Size($InnerWidth, $recentHeight)
$recent.Anchor = "Top, Bottom, Left, Right"
$recent.Font = $fMono
$recent.IntegralHeight = $false
$recent.HorizontalScrollbar = $true
$form.Controls.Add($recent)
$y += $recentHeight + (Px 8)

# --- bottom row ---
$topMost = New-Object System.Windows.Forms.CheckBox
$topMost.Text = "Always on top"
$topMost.Font = $fBody
$topMost.AutoSize = $true
$topMost.Location = New-Object System.Drawing.Point($Pad, $y)
$topMost.Anchor = "Bottom, Left"
$topMost.Checked = $true
$form.TopMost = $true
$topMost.Add_CheckedChanged({ $form.TopMost = $topMost.Checked })
$form.Controls.Add($topMost)
$y += [Math]::Max($topMost.PreferredSize.Height, (Get-LineHeight $fBody)) + (Px 2)

$footer = Add-Label $form $Pad $y $InnerWidth (Get-LineHeight $fSmall) $fSmall
$footer.Anchor = "Bottom, Left, Right"
$footer.ForeColor = $mutedText
$footer.Text = "Part of the Fusion Lifeboat add-in. Only reads; closing it does not affect the backup."
$y += (Get-LineHeight $fSmall) + (Px 10)

$form.ClientSize = New-Object System.Drawing.Size($FormWidth, $y)
$form.MinimumSize = New-Object System.Drawing.Size((Px 460), [int]($form.Height * 0.85))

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
    $ver = ""
    if ($st.addin_version) { $ver = " v" + $st.addin_version }
    $footer.Text = "Fusion Lifeboat$ver - part of the add-in. Only reads; closing it does not affect the backup."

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
