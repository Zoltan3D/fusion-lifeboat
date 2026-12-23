# Fusion Lifeboat

**English** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

### All your Autodesk Fusion designs, backed up on your own disk.

Free and open source, for Windows and Mac.

[![Download](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Download&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Take the inventory, start the backup, browse your designs without Fusion](docs/images/demo-en.gif)

- 📁 **Keeps your folders**: same hubs, projects and folders, with one folder per design
- 💾 **Saves everything useful**: Fusion archives (`.f3d`/`.f3z`), STEP, sketches (DXF), drawings (PDF)
- 🔁 **Picks up where it stopped**, even if Fusion crashes
- ⚡ **Next time, only what's new or changed**
- 🖼️ **A catalog with previews** that you can browse without Fusion
- 🔔 **Tells you when an update is out** and installs it if you say yes

It speaks English, French, German, Italian, Spanish, Portuguese (Brazil) and Japanese.

> [!IMPORTANT]
> **This page is the only official source, and Fusion Lifeboat is free.** Donations are optional, and only through my [Ko-fi](https://ko-fi.com/zoltan3d) and [PayPal](https://paypal.me/Zoltan3D) links. If anyone asks you for money for it anywhere else, you're being ripped off.

## Get started

1. **Download** `FusionLifeboat-x.y.z.zip` from the [latest release](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) and unzip it. It's the same
   file for Windows and Mac. (Not the green *Code* button.)
2. **Move the `FusionLifeboat` folder** into Fusion's add-in folder:
   - Windows, in the Explorer address bar: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, in the Finder with *Go > Go to Folder*:
     `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **In Fusion**, open *Utilities > Add-Ins > Scripts and Add-Ins*, tab *Add-Ins*, select
   **FusionLifeboat** and click **Run**. Tick *Run on Startup* to keep it.

Then click the **Fusion Lifeboat** button in *Utilities > Add-Ins*: choose a folder, **Take inventory**,
**Start backup**. That's it.

## Good to know before you start

- **Fusion will look frozen.** It isn't: it opens and exports your designs one by one. A small window
  next to it shows the progress. Don't use Fusion meanwhile; your other programs are fine.
- **The first backup is long**: hours if you have hundreds of designs. You can pause it, stop it and
  continue later.
- **Mac is a beta.** Three users have made a full backup on theirs, but I don't have a Mac.
  [Tell me how it goes](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), and see the
  [Mac guide](docs/MACOS.md).

> [!CAUTION]
> **Autodesk will send you emails, and that's normal.** You get one for each design that uses other
> designs (linked parts, fixture, machine). The add-in saves everything else first, tells you how many
> emails to expect, and asks before it starts. Delete them all at the end.

## Questions

**Are my folders kept?**<br>
Yes, exactly as in Fusion: `My Hub / Drone / Mounts / Camera mount / Camera mount.f3d`.

**Can it damage my designs?**<br>
It never changes them: each design is opened, exported and closed without saving.

**Does it update itself?**<br>
It checks when Fusion starts, once a day at most, and shows you what's new. Click *Yes*, then restart
Fusion. Your settings and backups stay.

**Is it slow, or is it stuck?**<br>
Look at the Fusion Lifeboat window: it says when the last file was saved and how many were saved in the
last hour. If nothing moves for a long time, it names the design and tells you what to do.

**Fusion crashed. Do I start again from zero?**<br>
No. Start Fusion again: the backup continues by itself after a minute.

**How do I put a design back into Fusion?**<br>
In the Data Panel, open a project, click **Upload** and choose the `.f3d` or `.f3z`. It's one design at a
time: there is no "restore everything" button.

**Why so many emails?**<br>
Those designs need a `.f3z`, which only Autodesk's cloud can prepare, and it emails you for each one. It
happens the first time, then only for the ones you edit. Fusion also opens its own *Job Status* window:
you can close it.

**Can I open my backup in other software?**<br>
The STEP files, yes, almost anywhere, but without the history. The `.f3d` and `.f3z` files keep
everything and only open in Fusion.

**My subscription has expired. Will it work?**<br>
Only if Fusion still lets you open your designs, because the add-in has to open them too. Autodesk says it
[keeps your files for 365 days](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html) after a subscription ends. So don't wait.

More details: **[the full guide](docs/GUIDE.md)**.
Something wrong? *Tools > Report a problem* in the panel, or
[open an issue](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Why I made it

I'm Zoltan, from [Zoltan3D](https://zoltan3d.fr). I had more than 1,000 designs in Autodesk's cloud and no
copy at home. The export add-ins I tried filled the memory of my PC until Fusion crashed, and I had to start
over without knowing what was saved. So I built the one I needed.

It's free and it stays free. If it saved your work, you can buy me a coffee on
**[Ko-fi](https://ko-fi.com/zoltan3d)** or **[PayPal](https://paypal.me/Zoltan3D)**. A ⭐ or a word to
other Fusion users helps a lot too.

## Thank you

To Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt and everyone who tests it and reports
problems: this project gets better because of you.

Fusion Lifeboat started from [fusion-export](https://github.com/nofuturekid/fusion-export) by Thomas Kroll,
whose full history is kept here (see [NOTICE.md](NOTICE.md)).

---

License: GPL-3.0-or-later, see [LICENSE](LICENSE), with the attribution term in [NOTICE.md](NOTICE.md).
Not affiliated with, endorsed by or supported by Autodesk. Autodesk and Fusion are trademarks of
Autodesk, Inc.
