<#
  Fusion Lifeboat Viewer (read only)
  SPDX-License-Identifier: GPL-3.0-or-later
  Fusion Lifeboat by Zoltan3D (xTremePower). Not affiliated with Autodesk.
  Additional terms (GPL-3.0 section 7) apply: see NOTICE.md.

  A small Windows window with two tabs:

  Backup   follows a backup from OUTSIDE Fusion. While Fusion opens or exports a big design it
           freezes completely (its window and the add-in panel stop drawing); this tab keeps
           telling which file it is on, for how long, and whether Fusion still uses the
           processor.
  Catalog  browses the backup folder with the design previews (preview.png in each design's
           folder). It reads the folder itself each time, so it works WITHOUT Fusion, without
           the add-in and without an Autodesk account, and shows designs added later too.

  The add-in opens it when a backup starts, and with the Monitor and Catalog buttons. A copy is
  kept in every backup (.fusion-lifeboat\viewer\) with "Fusion Lifeboat Viewer.cmd" at the
  backup's root: double-click that to browse the backup, on any Windows PC.

  It only READS: status.json (written by the add-in), the Fusion process, and the backup
  folder. It never changes Fusion or your files. Closing it does not affect a backup.

  Start by hand:
    powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File FusionLifeboat-Viewer.ps1 [-Root <backup folder>] [-Tab catalog]
  The console version (FusionLifeboat-Monitor.ps1 / Monitor.cmd) shows the backup in text.

  Written for Windows PowerShell 5.1 (built into Windows 10/11); ASCII only on purpose.
#>
param([string]$Status = "", [string]$Root = "", [string]$Tab = "")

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
    return (T "{days} d {hours} h" @{ days = [Math]::Floor($s / 86400); hours = [Math]::Floor(($s % 86400) / 3600) })
}

# The backup folder: given by -Root (the add-in and the launcher pass it), else the folder this
# script sits in when it is the copy inside a backup (<backup>\.fusion-lifeboat\viewer\), else
# the last backup the add-in wrote to (pointer in %APPDATA%).
function Find-Root {
    if ($Root) {
        try {
            $full = [System.IO.Path]::GetFullPath($Root.Trim('"')).TrimEnd('\')
            if ($full.EndsWith(":")) { $full += "\" }  # a whole drive: "D:\", not "D:"
            return $full
        } catch { return $Root }
    }
    $here = $PSScriptRoot
    if ($here -and (Split-Path -Leaf $here) -eq "viewer") {
        $meta = Split-Path -Parent $here
        if ((Split-Path -Leaf $meta) -eq ".fusion-lifeboat") { return (Split-Path -Parent $meta) }
    }
    $pointer = Join-Path $env:APPDATA "FusionLifeboat\current.json"
    if (Test-Path -LiteralPath $pointer) {
        try {
            $p = Get-Content -LiteralPath $pointer -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($p.root) { return [string]$p.root }
        } catch {}
    }
    return $null
}
$script:BackupRoot = Find-Root

function Find-StatusPath {
    if ($Status) { return $Status }
    if ($script:BackupRoot) {
        # This backup's own status only: never another backup's.
        return (Join-Path $script:BackupRoot ".fusion-lifeboat\status.json")
    }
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

# ---------------------------------------------------------------- language ----
# The same catalogs as the add-in (i18n\<code>.json, English text -> translation). Language:
# the one the add-in last used (status.json), else its setting, else Windows' language.
$script:Str = New-Object 'System.Collections.Generic.Dictionary[string,string]'

function T([string]$text, $values = $null) {
    $out = $text
    if ($script:Str.ContainsKey($text) -and $script:Str[$text]) { $out = $script:Str[$text] }
    if ($values) { foreach ($k in $values.Keys) { $out = $out.Replace("{" + $k + "}", [string]$values[$k]) } }
    return $out
}

function Load-Language {
    $code = $null
    $sp = Find-StatusPath
    if ($sp -and (Test-Path -LiteralPath $sp)) {
        $st0 = Read-Status $sp
        if ($st0 -and $st0.language) { $code = [string]$st0.language }
    }
    if (-not $code) {
        $settings = Join-Path $env:APPDATA "FusionLifeboat\settings.json"
        if (Test-Path -LiteralPath $settings) {
            try {
                $set = Get-Content -LiteralPath $settings -Raw -Encoding UTF8 | ConvertFrom-Json
                if ($set.language -and $set.language -ne "auto") { $code = [string]$set.language }
            } catch {}
        }
    }
    if (-not $code) { $code = [System.Globalization.CultureInfo]::CurrentUICulture.TwoLetterISOLanguageName }
    if (-not $code -or $code -eq "en") { return }
    foreach ($dir in @((Join-Path $PSScriptRoot "i18n"), (Join-Path (Split-Path -Parent $PSScriptRoot) "i18n"))) {
        $file = Join-Path $dir ($code + ".json")
        if (Test-Path -LiteralPath $file) {
            try {
                # Not ConvertFrom-Json: it refuses a file where two texts differ only by a
                # capital ("Saved" and "saved"), and the window then stayed in English.
                Add-Type -AssemblyName System.Web.Extensions
                $reader = New-Object System.Web.Script.Serialization.JavaScriptSerializer
                $reader.MaxJsonLength = 20MB
                $json = $reader.DeserializeObject([System.IO.File]::ReadAllText($file, [System.Text.Encoding]::UTF8))
                foreach ($entry in $json.GetEnumerator()) {
                    if (-not $entry.Key.StartsWith("_")) { $script:Str[$entry.Key] = [string]$entry.Value }
                }
            } catch {}
            return
        }
    }
}
try { Load-Language } catch {}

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
$form.Text = "Fusion Lifeboat"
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

$tabs = New-Object System.Windows.Forms.TabControl
$tabs.Dock = "Fill"
$tabs.Font = New-Font 9.5
$pageB = New-Object System.Windows.Forms.TabPage
$pageB.Text = (T "Backup")
$pageB.BackColor = [System.Drawing.Color]::White
$pageC = New-Object System.Windows.Forms.TabPage
$pageC.Text = (T "Catalog")
$pageC.BackColor = [System.Drawing.Color]::White
$tabs.TabPages.Add($pageB)
$tabs.TabPages.Add($pageC)
$form.Controls.Add($tabs)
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
$pageB.Controls.Add($banner)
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
    $l = Add-Label $pageB $Pad $script:y $InnerWidth $h $font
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
$pageB.Controls.Add($bar)
$y += (Px 20) + (Px 6)
$progressLabel = Next-Row $fBody 1 6

$quarter = [int]($InnerWidth / 4)
$countH = Get-LineHeight $fCount
$countsSaved = Add-Label $pageB $Pad $y $quarter $countH $fCount
$countsTodo = Add-Label $pageB ($Pad + $quarter) $y $quarter $countH $fCount
$countsFailed = Add-Label $pageB ($Pad + 2 * $quarter) $y $quarter $countH $fCount
$countsQuar = Add-Label $pageB ($Pad + 3 * $quarter) $y $quarter $countH $fCount
foreach ($l in @($countsSaved, $countsTodo, $countsFailed, $countsQuar)) { $l.Anchor = "Top, Left" }
$y += $countH + (Px 10)

$fusionLabel = Next-Row $fBody
$alive = Next-Row $fBody
$pcLabel = Next-Row $fBody
$diskLabel = Next-Row $fBody
$newsLabel = Next-Row $fBody 1 8
foreach ($l in @($alive, $newsLabel, $diskLabel)) { $l.ForeColor = $mutedText }

$recentTitle = Next-Row $fBold 1 2
$recentTitle.Text = (T "Recent")
$recent = New-Object System.Windows.Forms.ListBox
$recent.Location = New-Object System.Drawing.Point($Pad, $y)
$recentHeight = 7 * (Get-LineHeight $fMono)
$recent.Size = New-Object System.Drawing.Size($InnerWidth, $recentHeight)
$recent.Anchor = "Top, Bottom, Left, Right"
$recent.Font = $fMono
$recent.IntegralHeight = $false
$recent.HorizontalScrollbar = $true
$pageB.Controls.Add($recent)
$y += $recentHeight + (Px 8)

# --- bottom row ---
$topMost = New-Object System.Windows.Forms.CheckBox
$topMost.Text = (T "Always on top")
$topMost.Font = $fBody
$topMost.AutoSize = $true
$topMost.Location = New-Object System.Drawing.Point($Pad, $y)
$topMost.Anchor = "Bottom, Left"
$topMost.Checked = ($Tab -ne "catalog")
$topMost.Add_CheckedChanged({ $form.TopMost = ($topMost.Checked -and $tabs.SelectedTab -eq $pageB) })
$pageB.Controls.Add($topMost)
$y += [Math]::Max($topMost.PreferredSize.Height, (Get-LineHeight $fBody)) + (Px 2)

$footer = Add-Label $pageB $Pad $y $InnerWidth (Get-LineHeight $fSmall) $fSmall
$footer.Anchor = "Bottom, Left, Right"
$footer.ForeColor = $mutedText
$footer.Text = "Fusion Lifeboat by Zoltan3D (zoltan3d.fr). " + (T "Only reads; closing it does not affect the backup.")
$y += (Get-LineHeight $fSmall) + (Px 10)

$TabHeader = (Get-LineHeight $tabs.Font) + (Px 12)
$form.ClientSize = New-Object System.Drawing.Size(($FormWidth + (Px 10)), ($y + $TabHeader + (Px 6)))
$form.MinimumSize = New-Object System.Drawing.Size((Px 460), [int]($form.Height * 0.85))
$script:BackupSize = $form.Size

function Set-Banner($color, [string]$t, [string]$d) {
    $banner.BackColor = $color
    $title.Text = $t
    $detail.Text = $d
    $form.Text = "Fusion Lifeboat - " + $t
    $pageB.Text = (T "Backup") + ": " + $t
}

# ---------------------------------------------------------------- refresh ----

function Update-Window {
    $path = Find-StatusPath
    if (-not $path -or -not (Test-Path -LiteralPath $path)) {
        Set-Banner $grey (T "No backup status here") (T "Nothing is running. The Catalog tab shows what this backup holds.")
        return
    }
    $st = Read-Status $path
    if ($null -eq $st) { return }

    $now = Get-NowEpoch
    $phase = [string]$st.phase
    $working = ($phase -eq "running" -or $phase -eq "scanning" -or $phase -eq "previews")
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
    $stuck = T "Fusion may be frozen. If its CPU stays at 0 %, close it in the Task Manager and start it again."
    if ($file) { $stuck = T "Probably stuck on {file}. If nothing changes within the hour, close Fusion in the Task Manager and start it again: what is saved stays saved, and the backup continues." @{ file = ($file -split '[\\/]')[-1] } }
    $stale = ($null -ne $age -and $age -gt 3600 -and $null -eq $proc)
    if ($stale) {
        $when = ""
        if ($st.heartbeat_text) { $when = [string]$st.heartbeat_text }
        $what = [string]$st.message
        if ($st.outcome -and $st.outcome.text) { $what = [string]$st.outcome.text }
        Set-Banner $grey (T "No backup running") ((T "Last news from the add-in: {when}." @{ when = $when }) + " " + $what)
    } elseif ($working -and $null -eq $proc) {
        Set-Banner $red (T "Fusion is not running") (T "It crashed or was closed. Start Fusion again: the panel opens with a countdown and the backup continues.")
    } elseif ($working -and $null -ne $age -and $age -gt $FrozenWarnSeconds) {
        Set-Banner $red (T "No progress for {time}" @{ time = (Format-Duration $age) }) $stuck
    } elseif ($working -and $null -ne $age -and $age -gt $BusyWarnSeconds) {
        $d = T "Normal for big designs: Fusion and its panel freeze until the export is done."
        if ($null -ne $cpu -and $cpu -gt 0) { $d = (T "Fusion is using the processor ({cpu} %): it is working, not dead." @{ cpu = $cpu }) + " " + $d }
        $stepNow = ""
        if ($st.current -and $st.current.step) { $stepNow = [string]$st.current.step }
        if ($age -gt 600 -and $stepNow -and $stepNow -ne "opening") {
            $d = T "If it never ends, closing Fusion in the Task Manager is safe: what is written is kept, {step} is given up for this file, and the backup goes on after Fusion restarts." @{ step = (T $stepNow) }
        }
        Set-Banner $amber (T "Fusion is busy for {time}" @{ time = (Format-Duration $age) }) $d
    } elseif ($phase -eq "running") {
        Set-Banner $blue ((T "Backing up") + "  " + $finished + " / " + $total) ([string]$st.message)
    } elseif ($phase -eq "previews") {
        $pv = ""
        if ($st.previews) { $pv = T "{done} of {total} - small pictures only, no design is opened." @{ done = ($st.previews.saved + $st.previews.none); total = $st.previews.total } }
        Set-Banner $blue (T "Fetching previews") $pv
    } elseif ($phase -eq "scanning") {
        $sc = ""
        if ($st.scan) { $sc = T "{folders} folders, {files} files found so far" @{ folders = $st.scan.folders; files = $st.scan.files } }
        Set-Banner $blue (T "Taking inventory") $sc
    } elseif ($phase -eq "countdown") {
        $left = ""
        if ($st.countdown_until) { $left = ": " + (Format-Duration ([double]$st.countdown_until - $now)) }
        Set-Banner $amber ((T "Backup resumes") + $left) (T "Fusion was restarted during a backup. In the Fusion Lifeboat panel: Resume now, or Don't resume.")
    } elseif ($phase -eq "restart") {
        Set-Banner $red (T "Restart Fusion now") ([string]$st.message)
    } elseif ($phase -eq "paused") {
        Set-Banner $amber (T "Paused") ([string]$st.message)
    } elseif ($st.outcome) {
        $c = $green
        if (-not $st.outcome.ok) { $c = $amber }
        Set-Banner $c (T "Done at {time}" @{ time = $st.outcome.time }) ([string]$st.outcome.text)
    } else {
        Set-Banner $grey (T "Idle") (T "Nothing running.")
    }

    # --- current file ---
    if ($working -and $file) {
        $nowLabel.Text = (T "Now:") + "  " + $file
        $t = (T "Step:") + " " + (T $step)
        if ($since) { $t += "      (" + (Format-Duration ($now - $since)) + ")" }
        $stepLabel.Text = $t
    } else {
        $nowLabel.Text = ""
        $stepLabel.Text = ""
    }

    # --- progress ---
    if ($total -gt 0) {
        $bar.Value = [int][Math]::Min(1000, [Math]::Round(1000.0 * $finished / $total))
        $p = ("{0:0.0} %  " -f (100.0 * $finished / $total)) + (T "({done} of {total} file versions)" @{ done = $finished; total = $total })
        if ($phase -eq "running" -and $st.started) { $p += "   " + (T "running for {time}" @{ time = (Format-Duration ($now - [double]$st.started)) }) }
        if ($phase -eq "running" -and $st.eta_text) { $p += "   " + (T "about {time} left" @{ time = [string]$st.eta_text }) }
        $progressLabel.Text = $p
    } else {
        $bar.Value = 0
        $progressLabel.Text = ""
    }
    $c = $st.counts
    $countsSaved.Text = (T "Saved") + " " + (Get-Count $c "done");          $countsSaved.ForeColor = $okText
    $countsTodo.Text = (T "To do") + " " + ((Get-Count $c "todo") + (Get-Count $c "in_progress"))
    $countsFailed.Text = (T "Failed") + " " + (Get-Count $c "failed");       $countsFailed.ForeColor = $badText
    $countsQuar.Text = (T "Quarantine") + " " + (Get-Count $c "quarantined"); $countsQuar.ForeColor = $warnText

    # --- machine ---
    if ($null -ne $proc) {
        $mem = [Math]::Round($proc.PrivateMemorySize64 / 1GB, 1)
        $resp = T "responding"
        try { if (-not $proc.Responding) { $resp = T "not responding (busy)" } } catch {}
        $cpuText = "..."
        if ($null -ne $cpu) { $cpuText = "$cpu %" }
        $ed = ""
        if ($st.fusion.edition) { $ed = " (" + $st.fusion.edition + ")" }
        $fusionLabel.Text = "Fusion" + $ed + ":  CPU " + $cpuText + "    " + (T "memory") + " " + (T "{n} GB" @{ n = $mem }) + "    " + (T "window") + " " + $resp
    } else {
        $fusionLabel.Text = "Fusion: " + (T "not running")
    }
    if ($working -and $null -ne $cpu -and $cpu -gt 0) { $alive.Text = T "Fusion is using the processor: it is working." }
    else { $alive.Text = "" }
    if ($st.system -and $st.system.commit_limit_mb) {
        $pct = [Math]::Round(100.0 * $st.system.commit_used_mb / $st.system.commit_limit_mb)
        $pcLabel.Text = T "PC memory in use (RAM + page file): {pct} %" @{ pct = $pct }
        if ($pct -ge 85) { $pcLabel.ForeColor = $badText } elseif ($pct -ge 70) { $pcLabel.ForeColor = $warnText } else { $pcLabel.ForeColor = [System.Drawing.Color]::Black }
    } else {
        $pcLabel.Text = ""
    }
    $dl = @()
    if ($null -ne $st.disk_free_gb) { $dl += T "backup disk {n} GB free" @{ n = $st.disk_free_gb } }
    if ($null -ne $st.system_disk_free_gb) { $dl += T "Windows disk {n} GB free" @{ n = $st.system_disk_free_gb } }
    $diskLabel.Text = ($dl -join "    ")
    if ($phase -eq "running" -and $st.last_saved) {
        $idle = $now - [double]$st.last_saved
        $pace = T "Last file saved {time} ago" @{ time = (Format-Duration $idle) }
        if ($idle -lt 3600) { $pace += " - " + (T "{n} saved in the last hour" @{ n = [int]$st.saved_hour }) }
        $newsLabel.Text = $pace
    } elseif ($null -ne $age) { $newsLabel.Text = T "Last news from the add-in: {time} ago" @{ time = (Format-Duration $age) } }
    $ver = ""
    if ($st.addin_version) { $ver = " v" + $st.addin_version }
    $footer.Text = "Fusion Lifeboat$ver by Zoltan3D (zoltan3d.fr). " + (T "Only reads; closing it does not affect the backup.")

    # --- recent ---
    $recent.BeginUpdate()
    $recent.Items.Clear()
    if ($st.recent) {
        foreach ($r in $st.recent) {
            [void]$recent.Items.Add(("{0}  {1,-12} {2}  {3}" -f $r.time, $(if ($r.label) { $r.label } else { $r.tag }), $r.what, $r.detail))
        }
    }
    $recent.EndUpdate()
}

# ---------------------------------------------------------------- catalog ----
# Reads the backup folder itself, every time: a folder is a design when it holds preview.png
# or a file named like the folder (.f3d, .f3z, .step, .f2d, .pdf ...). Designs copied in by
# hand, or added by later backups, show up too. Nothing is written anywhere.

$DesignExtensions = @("f3d", "f3z", "f2d", "step", "stp", "pdf", "dwg")
$ClashSuffix = " (design)"
$script:All = New-Object System.Collections.Generic.List[object]
$script:Shown = @()
$script:Scanned = $false
$script:NodePrefix = ""

$ThumbSize = [Math]::Min(256, (Px 120))
$images = New-Object System.Windows.Forms.ImageList
$images.ColorDepth = [System.Windows.Forms.ColorDepth]::Depth32Bit
$images.ImageSize = New-Object System.Drawing.Size($ThumbSize, $ThumbSize)

function New-Placeholder {
    $bmp = New-Object System.Drawing.Bitmap($ThumbSize, $ThumbSize)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb(244, 246, 248))
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(200, 207, 216), [float](Px 2))
    $m = [int]($ThumbSize * 0.32)
    $g.DrawRectangle($pen, $m, ($m - (Px 6)), ($ThumbSize - 2 * $m), ($ThumbSize - 2 * $m))
    $brush = New-Object System.Drawing.SolidBrush($mutedText)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Far
    $rect = New-Object System.Drawing.RectangleF(0, 0, $ThumbSize, ($ThumbSize - (Px 6)))
    $g.DrawString((T "no preview"), $fSmall, $brush, $rect, $sf)
    $pen.Dispose(); $brush.Dispose(); $g.Dispose()
    return $bmp
}

function Reset-Images {
    $images.Images.Clear()
    $ph = New-Placeholder
    $images.Images.Add($ph)
    $ph.Dispose()
}

# Pictures are loaded only when their item is drawn, so thousands of designs stay fast.
function Get-ImageIndex($d) {
    if ($d.Image -ge 0) { return $d.Image }
    $d.Image = 0
    if ($d.Preview) {
        try {
            $bytes = [System.IO.File]::ReadAllBytes($d.Preview)
            $ms = New-Object System.IO.MemoryStream(, $bytes)
            $src = [System.Drawing.Image]::FromStream($ms)
            $bmp = New-Object System.Drawing.Bitmap($ThumbSize, $ThumbSize)
            $g = [System.Drawing.Graphics]::FromImage($bmp)
            $g.Clear([System.Drawing.Color]::White)
            $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $g.DrawImage($src, 0, 0, $ThumbSize, $ThumbSize)
            $g.Dispose(); $src.Dispose(); $ms.Dispose()
            $images.Images.Add($bmp)
            $bmp.Dispose()
            $d.Image = $images.Images.Count - 1
        } catch {}
    }
    return $d.Image
}

function Get-BaseName([string]$name) {
    if ($name.EndsWith($ClashSuffix)) { return $name.Substring(0, $name.Length - $ClashSuffix.Length) }
    return $name
}

function Test-DesignFolder([string]$dir, [string]$name) {
    if ([System.IO.File]::Exists([System.IO.Path]::Combine($dir, "preview.png"))) { return $true }
    $base = Get-BaseName $name
    foreach ($e in $DesignExtensions) {
        if ([System.IO.File]::Exists([System.IO.Path]::Combine($dir, $base + "." + $e))) { return $true }
    }
    return $false
}

function New-Design([string]$dir, [string]$name, [string]$rel) {
    $base = Get-BaseName $name
    $found = @{}
    foreach ($e in $DesignExtensions) {
        $f = [System.IO.Path]::Combine($dir, $base + "." + $e)
        if ([System.IO.File]::Exists($f)) { $found[$e] = $f }
    }
    $main = $null
    foreach ($e in @("f3d", "f3z", "f2d", "step", "stp", "pdf", "dwg")) {
        if ($found.ContainsKey($e)) { $main = $found[$e]; break }
    }
    $native = $null
    if ($found.ContainsKey("f3d")) { $native = $found["f3d"] } elseif ($found.ContainsKey("f3z")) { $native = $found["f3z"] }
    $step = $null
    if ($found.ContainsKey("step")) { $step = $found["step"] } elseif ($found.ContainsKey("stp")) { $step = $found["stp"] }
    $formats = @()
    foreach ($e in @("f3d", "f3z", "f2d", "step", "stp", "pdf", "dwg")) {
        if ($found.ContainsKey($e)) { $formats += $e.ToUpperInvariant() }
    }
    $sketches = [System.IO.Path]::Combine($dir, "Sketches")
    if ([System.IO.Directory]::Exists($sketches)) {
        $n = 0
        try { $n = [System.IO.Directory]::GetFiles($sketches, "*.dxf").Length } catch {}
        if ($n -gt 0) { $formats += (T "{n} sketch DXF" @{ n = $n }) }
    }
    $older = 0
    $versions = [System.IO.Path]::Combine($dir, "Versions")
    if ([System.IO.Directory]::Exists($versions)) {
        try { $older = [System.IO.Directory]::GetDirectories($versions).Length } catch {}
    }
    if ($main) { $date = [System.IO.File]::GetLastWriteTime($main) } else { $date = [System.IO.Directory]::GetLastWriteTime($dir) }
    $preview = [System.IO.Path]::Combine($dir, "preview.png")
    if (-not [System.IO.File]::Exists($preview)) { $preview = $null }
    return [pscustomobject]@{
        Name = $base; Key = $base.ToLowerInvariant(); Dir = $dir; Rel = $rel
        Preview = $preview; Native = $native; Step = $step; Main = $main
        Formats = ($formats -join " - "); Older = $older; Date = $date; Image = -1
    }
}

function Read-Folder([string]$dir, [string]$rel, [int]$depth) {
    if ($depth -gt 40) { return }
    $subs = @()
    try { $subs = [System.IO.Directory]::GetDirectories($dir) } catch { return }
    foreach ($sub in @($subs | Sort-Object)) {
        $name = [System.IO.Path]::GetFileName($sub)
        if ($name.StartsWith(".") -or $name.StartsWith('$') -or $name -eq "System Volume Information") { continue }
        if (Test-DesignFolder $sub $name) {
            $script:All.Add((New-Design $sub $name $rel))
            if (($script:All.Count % 100) -eq 0) {
                $catCount.Text = T "Reading the backup... {n} designs so far" @{ n = $script:All.Count }
                $catCount.Refresh()
            }
        } else {
            $child = $name
            if ($rel) { $child = $rel + "\" + $name }
            Read-Folder $sub $child ($depth + 1)
        }
    }
}

# --- the tab ---
$catTop = New-Object System.Windows.Forms.FlowLayoutPanel
$catTop.Dock = "Top"
$catTop.AutoSize = $true
$catTop.WrapContents = $true
$catTop.Padding = New-Object System.Windows.Forms.Padding((Px 6), (Px 6), (Px 6), (Px 2))

function New-TopLabel([string]$text) {
    $l = New-Object System.Windows.Forms.Label
    $l.Text = $text
    $l.AutoSize = $true
    $l.Font = $fBody
    $l.Margin = New-Object System.Windows.Forms.Padding((Px 4), (Px 8), (Px 2), 0)
    return $l
}
$catTop.Controls.Add((New-TopLabel (T "Search:")))
$search = New-Object System.Windows.Forms.TextBox
$search.Font = $fBody
$search.Width = Px 220
$catTop.Controls.Add($search)
$catTop.Controls.Add((New-TopLabel (T "Sort:")))
$sort = New-Object System.Windows.Forms.ComboBox
$sort.DropDownStyle = "DropDownList"
$sort.Font = $fBody
$sort.Width = Px 130
[void]$sort.Items.Add((T "Name"))
[void]$sort.Items.Add((T "Newest first"))
$sort.SelectedIndex = 0
$catTop.Controls.Add($sort)
$btnRefresh = New-Object System.Windows.Forms.Button
$btnRefresh.Text = (T "Refresh")
$btnRefresh.Font = $fBody
$btnRefresh.AutoSize = $true
$catTop.Controls.Add($btnRefresh)
$btnRootFolder = New-Object System.Windows.Forms.Button
$btnRootFolder.Text = (T "Open backup folder")
$btnRootFolder.Font = $fBody
$btnRootFolder.AutoSize = $true
$catTop.Controls.Add($btnRootFolder)
$catCount = New-TopLabel ""
$catCount.ForeColor = $mutedText
$catTop.Controls.Add($catCount)

$info = New-Object System.Windows.Forms.Label
$info.Dock = "Bottom"
$info.Height = 2 * (Get-LineHeight $fBody) + (Px 8)
$info.Font = $fBody
$info.AutoEllipsis = $true
$info.Padding = New-Object System.Windows.Forms.Padding((Px 8), (Px 4), (Px 8), (Px 4))
$info.BackColor = $grey
$DefaultInfo = (T "Double-click a design to open its folder; right-click for more. Works without Fusion.") + " Fusion Lifeboat by Zoltan3D (zoltan3d.fr) - " + (T "free software (GPL-3.0), not affiliated with Autodesk.")
$info.Text = $DefaultInfo

$split = New-Object System.Windows.Forms.SplitContainer
$split.Dock = "Fill"
$tree = New-Object System.Windows.Forms.TreeView
$tree.Dock = "Fill"
$tree.Font = $fBody
$tree.HideSelection = $false
$split.Panel1.Controls.Add($tree)
$view = New-Object System.Windows.Forms.ListView
$view.Dock = "Fill"
$view.View = [System.Windows.Forms.View]::LargeIcon
$view.LargeImageList = $images
$view.VirtualMode = $true
$view.MultiSelect = $false
$view.HideSelection = $false
$view.ShowItemToolTips = $true
$view.Font = $fBody
$view.BackColor = [System.Drawing.Color]::White
$split.Panel2.Controls.Add($view)

$pageC.Controls.Add($catTop)
$pageC.Controls.Add($info)
$pageC.Controls.Add($split)
$split.BringToFront()  # docked last: fills what Top and Bottom leave

function Get-Selected {
    if ($view.SelectedIndices.Count -gt 0) {
        $i = $view.SelectedIndices[0]
        if ($i -lt $script:Shown.Count) { return $script:Shown[$i] }
    }
    return $null
}

function Open-Path([string]$path, [string]$what) {
    if (-not $path) { return }
    try { [void][System.Diagnostics.Process]::Start($path) }
    catch {
        [void][System.Windows.Forms.MessageBox]::Show((T "No program on this PC opens {what} files." @{ what = $what }) + "`n`n" + $path, "Fusion Lifeboat")
    }
}

function Open-Folder([string]$path) {
    if ($path) { [void][System.Diagnostics.Process]::Start("explorer.exe", '"' + $path + '"') }
}

function Apply-Filter {
    $q = $search.Text.Trim().ToLowerInvariant()
    $prefix = $script:NodePrefix
    $list = New-Object System.Collections.Generic.List[object]
    foreach ($d in $script:All) {
        if ($prefix -and -not ($d.Rel -eq $prefix -or $d.Rel.StartsWith($prefix + "\"))) { continue }
        if ($q -and $d.Key.IndexOf($q) -lt 0 -and $d.Rel.ToLowerInvariant().IndexOf($q) -lt 0) { continue }
        $list.Add($d)
    }
    if ($sort.SelectedIndex -eq 1) {
        $script:Shown = @($list | Sort-Object -Property Date -Descending)
    } else {
        $script:Shown = @($list | Sort-Object -Property Key)
    }
    $view.SelectedIndices.Clear()
    $view.VirtualListSize = $script:Shown.Count
    $view.Invalidate()
    $info.Text = $DefaultInfo
    $total = $script:All.Count
    $withPreview = @($script:All | Where-Object { $_.Preview }).Count
    $t = T "{shown} shown of {total} designs" @{ shown = $script:Shown.Count; total = $total }
    if ($total -gt $withPreview) {
        $t += " - " + (T "{n} without preview (Fusion Lifeboat panel: Tools > Repair missing previews)" @{ n = ($total - $withPreview) })
    }
    $catCount.Text = $t
}

function Build-Tree {
    $tree.BeginUpdate()
    $tree.Nodes.Clear()
    $counts = @{}
    foreach ($d in $script:All) {
        if (-not $d.Rel) { continue }
        $acc = ""
        foreach ($part in $d.Rel.Split("\")) {
            if ($acc) { $acc = $acc + "\" + $part } else { $acc = $part }
            $counts[$acc] = 1 + [int]$counts[$acc]
        }
    }
    $top = $tree.Nodes.Add((T "All designs") + " (" + $script:All.Count + ")")
    $top.Tag = ""
    $nodes = @{}
    foreach ($key in ($counts.Keys | Sort-Object)) {
        $parentNode = $top
        $leaf = $key
        $cut = $key.LastIndexOf("\")
        if ($cut -ge 0) {
            $leaf = $key.Substring($cut + 1)
            $p = $nodes[$key.Substring(0, $cut)]
            if ($null -ne $p) { $parentNode = $p }
        }
        $n = $parentNode.Nodes.Add($leaf + " (" + $counts[$key] + ")")
        $n.Tag = $key
        $nodes[$key] = $n
    }
    $top.Expand()
    foreach ($n in $top.Nodes) { $n.Expand() }
    $tree.EndUpdate()
    $script:NodePrefix = ""
    $tree.SelectedNode = $top
}

function Load-Catalog {
    $root = $script:BackupRoot
    $script:All.Clear()
    Reset-Images
    if (-not $root -or -not [System.IO.Directory]::Exists($root)) {
        Build-Tree
        Apply-Filter
        $where = T "no backup folder known"
        if ($root) { $where = T "{path} not found (moved, renamed, or a disk not plugged in?)" @{ path = $root } }
        $catCount.Text = (T "Backup folder:") + " " + $where + ". " + (T "Use the 'Fusion Lifeboat Viewer.cmd' inside the backup.")
        return
    }
    $form.Cursor = [System.Windows.Forms.Cursors]::WaitCursor
    $catCount.Text = T "Reading the backup..."
    $catCount.Refresh()
    try { Read-Folder $root "" 0 } finally { $form.Cursor = [System.Windows.Forms.Cursors]::Default }
    Build-Tree
    Apply-Filter
    $script:Scanned = $true
}

$view.Add_RetrieveVirtualItem({
    param($sender, $e)
    $d = $script:Shown[$e.ItemIndex]
    $item = New-Object System.Windows.Forms.ListViewItem([string]$d.Name)
    $item.ImageIndex = Get-ImageIndex $d
    $item.ToolTipText = $d.Name + "`n" + $d.Rel + "`n" + $d.Formats
    $e.Item = $item
})
$view.Add_SelectedIndexChanged({
    $d = Get-Selected
    if (-not $d) { $info.Text = $DefaultInfo; return }
    $t = $d.Name + "      " + $d.Dir + "`n" + $d.Formats
    if ($d.Older -gt 0) { $t += " - " + (T "{n} older versions" @{ n = $d.Older }) }
    $t += " - " + $d.Date.ToString("yyyy-MM-dd HH:mm")
    $info.Text = $t
})
$view.Add_DoubleClick({ $d = Get-Selected; if ($d) { Open-Folder $d.Dir } })
$view.Add_KeyDown({
    param($sender, $e)
    if ($e.KeyCode -eq [System.Windows.Forms.Keys]::Enter) { $d = Get-Selected; if ($d) { Open-Folder $d.Dir } }
})

$menu = New-Object System.Windows.Forms.ContextMenuStrip
$miFolder = $menu.Items.Add((T "Open folder"))
$miNative = $menu.Items.Add((T "Open the design (.f3d) - in Fusion if installed"))
$miStep = $menu.Items.Add((T "Open the STEP file"))
$miCopy = $menu.Items.Add((T "Copy folder path"))
$menu.Add_Opening({
    param($sender, $e)
    $d = Get-Selected
    if (-not $d) { $e.Cancel = $true; return }
    $miNative.Enabled = [bool]$d.Native
    $miStep.Enabled = [bool]$d.Step
})
$miFolder.Add_Click({ $d = Get-Selected; if ($d) { Open-Folder $d.Dir } })
$miNative.Add_Click({ $d = Get-Selected; if ($d) { Open-Path $d.Native ".f3d" } })
$miStep.Add_Click({ $d = Get-Selected; if ($d) { Open-Path $d.Step "STEP" } })
$miCopy.Add_Click({ $d = Get-Selected; if ($d) { [System.Windows.Forms.Clipboard]::SetText($d.Dir) } })
$view.ContextMenuStrip = $menu

$tree.Add_AfterSelect({
    param($sender, $e)
    $script:NodePrefix = [string]$e.Node.Tag
    Apply-Filter
})
$search.Add_TextChanged({ Apply-Filter })
$sort.Add_SelectedIndexChanged({ if ($script:Scanned) { Apply-Filter } })
$btnRefresh.Add_Click({ Load-Catalog })
$btnRootFolder.Add_Click({ if ($script:BackupRoot) { Open-Folder $script:BackupRoot } })

function Grow-ForCatalog {
    $wa = [System.Windows.Forms.Screen]::FromControl($form).WorkingArea
    $w = [Math]::Min($wa.Width - (Px 40), [Math]::Max($form.Width, (Px 1000)))
    $h = [Math]::Min($wa.Height - (Px 40), [Math]::Max($form.Height, (Px 700)))
    $form.Size = New-Object System.Drawing.Size($w, $h)
    if ($form.Right -gt $wa.Right) { $form.Left = [Math]::Max($wa.Left, $wa.Right - $w) }
    if ($form.Bottom -gt $wa.Bottom) { $form.Top = [Math]::Max($wa.Top, $wa.Bottom - $h) }
    $split.SplitterDistance = [Math]::Min((Px 240), [int]($split.Width / 3))
}

$tabs.Add_SelectedIndexChanged({
    if ($tabs.SelectedTab -eq $pageC) {
        $form.TopMost = $false
        Grow-ForCatalog
        if (-not $script:Scanned) { Load-Catalog }
    } else {
        $form.TopMost = $topMost.Checked
    }
})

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
    try { Update-Window } catch { $detail.Text = (T "Monitor error:") + " " + $_.Exception.Message }
})
# ---------------------------------------------------------------- resize grip ----
# Windows' own window border is only a few pixels wide at high DPI: a big grip in the
# bottom-right corner resizes width and height at once (drag it, like the window corner).
try {
    Add-Type -Namespace LifeboatNative -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool ReleaseCapture();
[DllImport("user32.dll")] public static extern System.IntPtr SendMessage(System.IntPtr hWnd, int msg, System.IntPtr wParam, System.IntPtr lParam);
'@
    $GripSize = Px 26
    $grip = New-Object System.Windows.Forms.Panel
    $grip.Size = New-Object System.Drawing.Size($GripSize, $GripSize)
    $grip.Location = New-Object System.Drawing.Point(($form.ClientSize.Width - $GripSize), ($form.ClientSize.Height - $GripSize))
    $grip.Anchor = "Bottom, Right"
    $grip.Cursor = [System.Windows.Forms.Cursors]::SizeNWSE
    $grip.BackColor = [System.Drawing.Color]::FromArgb(236, 239, 243)
    $grip.Add_Paint({
        param($sender, $e)
        $b = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(120, 128, 140))
        $d = [Math]::Max(2, [int]($GripSize / 9))
        $step = [int]($GripSize / 4)
        for ($row = 1; $row -le 3; $row++) {
            for ($col = 4 - $row; $col -le 3; $col++) {
                $e.Graphics.FillRectangle($b, ($col * $step - $d), ($row * $step - $d), $d, $d)
            }
        }
        $b.Dispose()
    })
    $grip.Add_MouseDown({
        param($sender, $e)
        if ($e.Button -eq [System.Windows.Forms.MouseButtons]::Left) {
            [void][LifeboatNative.Win]::ReleaseCapture()
            # WM_NCLBUTTONDOWN on HTBOTTOMRIGHT: Windows resizes as from the window's corner
            [void][LifeboatNative.Win]::SendMessage($form.Handle, 0xA1, [System.IntPtr]17, [System.IntPtr]::Zero)
        }
    })
    $form.Controls.Add($grip)
    $grip.BringToFront()
} catch {}
$form.SizeGripStyle = [System.Windows.Forms.SizeGripStyle]::Show

$form.Add_Shown({
    try { Update-Window } catch {}
    $timer.Start()
    if ($Tab -eq "catalog") { $tabs.SelectedTab = $pageC } else { $form.TopMost = $topMost.Checked }
})
$form.Add_FormClosed({
    $timer.Stop()
    try {
        if ((Get-Content -LiteralPath $PidFile -ErrorAction Stop) -eq "$PID") {
            Remove-Item -LiteralPath $PidFile -ErrorAction SilentlyContinue
        }
    } catch {}
})

# For the automatic test only (scripts/win_smoke.py): show both tabs, write every text and a
# picture of each next to this file, and close.
if ($env:LIFEBOAT_TEST_FILE) {
    function Get-Texts($control) {
        if ($control.Text) { $control.Text }
        if ($control -is [System.Windows.Forms.ListBox] -or $control -is [System.Windows.Forms.ComboBox]) { foreach ($i in $control.Items) { [string]$i } }
        if ($control -is [System.Windows.Forms.TreeView]) { foreach ($n in $control.Nodes) { $n.Text } }
        foreach ($c in $control.Controls) { Get-Texts $c }
    }
    function Save-Tab([string]$name) {
        [System.Windows.Forms.Application]::DoEvents()
        $pic = New-Object System.Drawing.Bitmap($form.Width, $form.Height)
        $form.DrawToBitmap($pic, (New-Object System.Drawing.Rectangle(0, 0, $form.Width, $form.Height)))
        $pic.Save($env:LIFEBOAT_TEST_FILE + "." + $name + ".png")
        $texts = @(Get-Texts $form) + @($menu.Items | ForEach-Object { $_.Text })
        [System.IO.File]::WriteAllLines($env:LIFEBOAT_TEST_FILE + "." + $name + ".txt", [string[]]$texts)
    }
    $testTimer = New-Object System.Windows.Forms.Timer
    $testTimer.Interval = 5000
    $script:TestStep = 0
    $testTimer.Add_Tick({
        $script:TestStep++
        if ($script:TestStep -eq 1) { Save-Tab "backup"; $tabs.SelectedTab = $pageC }
        elseif ($script:TestStep -eq 3) { Save-Tab "catalog"; $form.Close() }
    })
    $testTimer.Start()
}

[void][System.Windows.Forms.Application]::Run($form)
