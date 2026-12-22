# Fusion Lifeboat on macOS (barely tested beta)

> ⚠️ **This version is barely tested.** One user has run 0.7.0 in a real Fusion on a Mac: the backup
> seemed to work, and the two display problems reported are fixed in 0.8.0, not confirmed yet. The author has no Mac. An
> automated Mac without Fusion checks that the window opens, that the catalog reads a backup and
> that memory is measured; the export itself was only tested on Windows. Start with a few designs,
> into an empty folder, and don't rely on it as your only backup until it is confirmed.

Your designs in the cloud are only opened and closed without saving, never changed.

[Français](#français)

## Install

1. Download `FusionLifeboat-x.y.z.zip` (0.7.0 or later) from the
   [latest release](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) and unzip it.
   It is the same zip as for Windows.
2. In the Finder: **Go > Go to Folder...**, paste
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
   and move the `FusionLifeboat` folder there.
3. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins**, tab **Add-Ins**, select
   **FusionLifeboat**, **Run**. The button is then in **Utilities > Add-Ins**.

macOS may ask whether Fusion (or Terminal) can access a folder or an external disk: allow it, or
nothing can be written or read there.

## Checklist

1. The panel opens and shows its texts (your language, version number at the top).
2. Choose an empty target folder. **Take inventory**: your hubs, projects and folders appear.
3. Tick a small project (3 to 5 designs, one with a drawing if you can). **Start backup**.
4. The Fusion Lifeboat window opens by itself and follows the progress, also while Fusion is
   busy.
5. In the target folder: one folder per design with `.f3d` or `.f3z`, `.step`, `preview.png`, and
   sketches as DXF.
6. Open one `.f3d` with **File > Open > Open from my computer**: is the design complete, with its
   timeline?
7. Quit Fusion, then double-click **Fusion Lifeboat Viewer.command** in the target folder: the
   catalog opens with the previews. Double-click a design: its folder opens in the Finder.
8. Optional: during a backup, Force Quit Fusion and start it again. The panel should open with a
   countdown and continue.

## What to send back

In [issue #1](https://github.com/Zoltan3D/fusion-lifeboat/issues/1): which steps worked, your
macOS version, Mac type (Apple Silicon or Intel) and Fusion version. If something failed:

- a screenshot, or the message in the panel;
- **Report a problem…** in the panel (makes a zip, names hidden);
- if the window does not open: the file
  `~/Library/Application Support/FusionLifeboat/window.log` (it can contain folder names).

## Not on macOS

Design previews as folder icons (a Windows Explorer feature), and the text-only monitor.

---

## Français

> ⚠️ **Cette version est très peu testée.** Un utilisateur a lancé la 0.7.0 dans un vrai Fusion sur Mac :
> la sauvegarde semblait fonctionner, et les deux problèmes d'affichage signalés sont corrigés dans la 0.8.0,
> sans confirmation pour l'instant. L'auteur n'a pas de Mac. Un
> Mac automatisé, sans Fusion, vérifie que la fenêtre s'ouvre, que le catalogue lit une sauvegarde
> et que la mémoire est mesurée ; l'export n'a été testé que sous Windows. Commencez par quelques
> designs, dans un dossier vide, et n'en faites pas votre seule sauvegarde pour l'instant.

Vos designs dans le cloud sont seulement ouverts puis fermés sans enregistrer, jamais modifiés.

**Installation**

1. Téléchargez `FusionLifeboat-x.y.z.zip` (0.7.0 ou plus) depuis la
   [dernière version](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) et
   décompressez-le. C'est le même zip que pour Windows.
2. Dans le Finder : **Aller > Aller au dossier...**, collez
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
   et déplacez-y le dossier `FusionLifeboat`.
3. Dans Fusion : **Utilitaires > Compléments > Scripts et compléments**, onglet **Compléments**,
   sélectionnez **FusionLifeboat**, **Exécuter**.

Si macOS demande l'autorisation d'accéder à un dossier ou à un disque externe, acceptez.

**À vérifier**

1. Le panneau s'ouvre avec ses textes.
2. Dossier de destination vide, puis **Faire l'inventaire** : vos projets apparaissent.
3. Cochez un petit projet (3 à 5 designs) et démarrez la sauvegarde.
4. La fenêtre Fusion Lifeboat s'ouvre toute seule et suit la progression.
5. Chaque design a son dossier avec `.f3d` ou `.f3z`, `.step`, `preview.png` et les esquisses DXF.
6. Rouvrez un `.f3d` dans Fusion : design complet, avec sa chronologie ?
7. Fusion fermé, double-cliquez sur **Fusion Lifeboat Viewer.command** : le catalogue s'ouvre.
8. En option : forcez Fusion à quitter pendant une sauvegarde, relancez-le ; elle doit reprendre.

**À renvoyer** dans l'[issue #1](https://github.com/Zoltan3D/fusion-lifeboat/issues/1) : ce qui a
marché ou non, version de macOS, type de Mac (Apple Silicon ou Intel), version de Fusion, et en cas
de souci une capture, le zip de **Signaler un problème…**, ou le fichier
`~/Library/Application Support/FusionLifeboat/window.log` si la fenêtre ne s'ouvre pas.
