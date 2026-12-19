# Supervisor (Windows)

## Monitor (available now, read only)

The monitor ships inside the add-in, in `FusionLifeboat/monitor/`. The panel opens it when a
backup starts (setting *Open the monitor window when a backup starts*) and with the button
**Open monitor window**; it never opens a second one. `Monitor.cmd` opens a console window that shows the backup live, from **outside** Fusion.
While Fusion opens or exports a big design it freezes completely, its own window and the
add-in panel included; this window keeps showing:

- what is happening (backup running, Fusion busy, paused, done, Fusion not running)
- the current file, its step and **for how long** it has been on it
- progress, counters, time left
- the Fusion process: CPU use (above 0 % = still working), memory, whether Windows sees the
  window as responding
- the last files saved or failed

It finds the backup by itself through `%APPDATA%\FusionLifeboat\current.json`, written by the
add-in. It only **reads** `status.json` and looks at the Fusion process: it never touches
Fusion or your files, so it is safe to start or close at any time.

Start it yourself: double-click `FusionLifeboat\monitor\Monitor.cmd` (Windows may ask to
confirm a file from the internet), or

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File FusionLifeboat-Monitor.ps1
```

Options: `-Status <path to status.json>` and `-Interval <seconds>`.

## Coming (phase 2)

Restart the right Fusion (standard or Insider, see docs/PLAN.md) after a crash or a freeze,
preventive restarts when memory grows, pause when the disk is full.
