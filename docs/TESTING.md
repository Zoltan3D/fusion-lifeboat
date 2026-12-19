# First tests on a real Fusion

Phase 1 is tested against a simulated Fusion only. These steps check it on a real account,
from the least to the most risky. Nothing here modifies your cloud data: documents are opened
and closed without saving.

## Install

1. Download the repository (Code > Download ZIP) and unpack it.
2. Copy the `FusionLifeboat` folder into
   `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`
3. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (Shift+S), tab **Add-Ins**, select
   **FusionLifeboat**, **Run**. Tick **Run on Startup** only after test 3.
4. Click **Fusion Lifeboat** in **Utilities > Add-Ins**: the panel opens.

Standard and Insider: note in which one you installed it, and whether the add-in shows up in
the other one too (do both use the same AddIns folder?).

## Test 1 – Panel and inventory (reads only)

- Choose an empty target folder on a disk with space.
- **Take inventory**. Watch the panel: folders and files counted while it runs; Fusion should
  stay usable.
- Check the tree: hubs, projects, folders, counts. Compare one project with the Data Panel.
- Note how long the inventory took for how many folders (last `SCAN` line in
  `.fusion-lifeboat/export-log.txt`).

## Test 2 – Small backup

- Tick one small project, "Latest only", profile "Complete backup". **Start backup**.
- Check the target folder: same tree as the Data Panel, `.f3d`/`.f3z`, `.step`, sketch DXF,
  drawing PDF.
- Open one `.f3d` with File > Open > Open from my computer: timeline complete?
- Open `.fusion-lifeboat/status.json` in a text editor while it runs: it changes after each file.

## Test 3 – Crash and resume

- Tick a project with several heavy designs and start.
- While a design is being exported, kill Fusion in the Task Manager.
- Start Fusion again (the same edition). After about 20 seconds the panel opens and the backup
  continues. The design that was running is retried.
- Kill Fusion on the same design a second time: after the restart it is in quarantine and the
  backup goes on with the next file.

## Test 4 – Versions

- On a project with a few versions, choose "Last N" = 3 for that project only.
- Check `<design> - versions/v<N>.f3d` and that opening one shows the old version.

## Test 5 – Free personal license (if available)

- Repeat test 2 with a personal-use account. Watch for messages about the active document
  limit.

## What to send back

- `.fusion-lifeboat/export-log.txt` and `status.json`
- the panel's error line or any Fusion message box (screenshot)
- Fusion version and edition (standard or Insider)
