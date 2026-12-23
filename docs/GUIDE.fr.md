# Fusion Lifeboat : le guide complet

[English](GUIDE.md) · **Français** · [Deutsch](GUIDE.de.md) · [Italiano](GUIDE.it.md) · [Español](GUIDE.es.md) · [Português (Brasil)](GUIDE.pt-BR.md) · [日本語](GUIDE.ja.md)

[Retour à la page principale](../README.fr.md)

L'essentiel est sur la [page principale](../README.fr.md). Voici tout le reste. Les captures sont en anglais ;
l'add-in est en français si Fusion l'est.

## Avant de commencer

- **Fusion va paraître figé** pendant des secondes ou des minutes quand il ouvre et exporte un
  gros design : sa fenêtre et le panneau ne bougent plus, Windows peut afficher « Ne répond
  pas ». Il travaille. La **fenêtre Fusion Lifeboat** (hors de Fusion) continue d'afficher ce
  qu'il fait et s'il utilise encore le processeur.
- **Ne travaillez pas dans Fusion pendant une sauvegarde** ; vos autres programmes restent
  utilisables.
- **La mémoire de Fusion grimpe** à chaque design ouvert et seul un redémarrage la libère. La
  sauvegarde s'arrête entre deux fichiers et vous demande de redémarrer Fusion quand elle est
  trop haute, puis continue toute seule.
- Vos designs dans le cloud ne sont **jamais modifiés** : chaque design est fermé sans
  enregistrer.

## Utilisation

1. **Dossier de destination** : où va la sauvegarde (un disque local avec beaucoup de place).
2. **Faire l'inventaire** : liste chaque hub, projet et dossier avec son nombre de designs, de
   mises en plan et de versions. Rien n'est ouvert ni téléchargé.
3. **Cochez** ce qu'il faut sauvegarder (la première fois, tout est coché). Choisissez combien de versions garder pour tous les
   projets (*dernière uniquement*, *N dernières*, *toutes*), et changez-le par projet dans
   l'arbre.

   <img src="images/panel-selection.png" width="420" alt="Arbre de sélection avec les versions par projet">

4. **Ce qu'il faut écrire** : *Sauvegarde complète* (archive, STEP, esquisses, PDF des mises en
   plan, fichiers téléversés) ou votre propre choix de formats.
5. **Lancer la sauvegarde**. Pause, Reprendre et Arrêter restent en haut du panneau. Les
   boutons **S M L XL** agrandissent le panneau.

À la fin, la liste des **Problèmes** montre les fichiers qui n'ont pas pu être sauvés, avec
**Réessayer** et **Ignorer** pour chacun :

<img src="images/panel-problems.png" width="420" alt="Liste des problèmes avec Réessayer et Ignorer">

- **Échec** : Fusion a signalé une erreur (souvent un design abîmé). *Réessayez* plus tard, ou
  ouvrez-le dans Fusion pour le vérifier.
- **Quarantaine** : Fusion a planté deux fois en l'ouvrant ; il a été mis de côté pour que la
  sauvegarde continue.
- **Partiel** : Fusion s'est arrêté (ou vous l'avez fermé) pendant l'écriture d'un format, par
  exemple un STEP qui ne finit jamais. Les formats déjà écrits sont gardés.
- **Ignorer** : ne plus jamais l'exporter ; *Annuler l'exclusion* le rétablit.

### Si Fusion plante ou se bloque

Relancez Fusion : environ 20 secondes plus tard, le panneau s'ouvre avec un compte à rebours de
60 s, puis la sauvegarde continue (**Ne pas reprendre** l'annule). Si un design occupe Fusion
très longtemps (la fenêtre le signale après 10 minutes) et que sa mémoire ne cesse de grimper,
fermer Fusion dans le Gestionnaire des tâches est sans risque : ce qui est écrit est gardé et la
sauvegarde passe au fichier suivant.

## Ce que vous obtenez

Chaque design et chaque mise en plan a son propre dossier, dans la même arborescence que le
panneau de données :

```
<destination>/<hub>/<projet>/<dossiers>/
    Bracket/
        Bracket.f3d             (ou Bracket.f3z avec des références externes)
        Bracket.step
        Sketches/               un DXF par esquisse
        Versions/v11/           versions plus anciennes, si vous les gardez : Bracket v11.f3d, ...
    Mise en plan assemblage/
        Mise en plan assemblage.pdf
    notice.pdf                  fichiers téléversés, tels quels
```

| Format | Ce que vous obtenez |
|---|---|
| Archive Fusion | `Nom.f3d`, ou `Nom.f3z` pour les designs avec références externes : le design complet avec l'historique, les esquisses et les paramètres |
| STEP | `Nom.step` : les corps, pour d'autres logiciels de CAO |
| DXF des esquisses | `Sketches/<esquisse>.dxf` : chaque esquisse de chaque composant |
| PDF des mises en plan | `Mise en plan.pdf` : toutes les feuilles dans un fichier |
| DWG des mises en plan | `Mise en plan.dwg` (utilise une API en préversion de Fusion) |
| Fichiers téléversés | DXF, STEP, images et autres fichiers téléversés dans Fusion, téléchargés tels quels |

Un `.f3d`/`.f3z` garde tout mais ne s'ouvre que dans Fusion (toute licence, y compris la licence
personnelle gratuite). Un STEP s'ouvre partout mais n'a pas d'historique. Gardez les deux.

**Ouvrir un `.f3z` :** pas avec *Ouvrir depuis mon ordinateur*. Dans le panneau de données de Fusion,
ouvrez un projet, cliquez sur **Upload** et choisissez le `.f3z` : le design et ceux
qu'il utilise y apparaissent. Autodesk prépare ces fichiers dans son cloud : ils prennent plus de
temps, et vous recevez un email pour chacun (à ignorer).

## Hors de Fusion : la fenêtre Fusion Lifeboat

### Onglet Sauvegarde

Quand Fusion exporte un gros design, il se fige, panneau compris. La **fenêtre Fusion
Lifeboat** s'ouvre à côté de Fusion au début de la sauvegarde (ou avec **Suivi**) : elle tourne
hors de Fusion et son onglet *Sauvegarde* continue d'afficher le fichier en cours, depuis
combien de temps, si Fusion utilise encore le processeur, et la progression. Elle ne fait que
lire.

<img src="images/window-backup.png" width="620" alt="L'onglet Sauvegarde pendant que Fusion travaille sur un gros design">

Le coin inférieur droit de la fenêtre est une grande poignée : faites-la glisser pour
redimensionner.

### Aperçus et onglet Catalogue (aussi sans Fusion)

Le dossier de chaque design reçoit `preview.png`, l'image que Fusion montre dans son panneau de
données, et l'Explorateur Windows l'affiche comme icône du dossier (`folder.ico` +
`desktop.ini`, cachés ; un `desktop.ini` fait par vous n'est jamais touché). Pour les designs
sauvés avant les aperçus, **Outils > Réparer les aperçus manquants** ne télécharge que les
images : aucun design n'est ouvert, rien n'est réexporté. Nécessite Fusion de novembre 2025 ou
plus récent.

L'onglet *Catalogue* de la même fenêtre (bouton **Catalogue**) montre la sauvegarde en grille
d'aperçus avec une arborescence, une recherche et un tri par nom ou par date ; un double-clic
ouvre le dossier d'un design, un clic droit ouvre le `.f3d` (dans Fusion s'il est installé) ou
le STEP. Il relit le dossier de sauvegarde à chaque fois : les designs ajoutés plus tard ou
copiés à la main apparaissent aussi.

<img src="images/window-catalog.png" width="620" alt="L'onglet Catalogue">

Une copie de la fenêtre est gardée dans chaque sauvegarde (`.fusion-lifeboat/viewer/`) avec
**Fusion Lifeboat Viewer.cmd** à sa racine : double-cliquez dessus pour parcourir la sauvegarde
sur n'importe quel PC Windows, sans Fusion, sans l'add-in ni compte Autodesk, même après avoir
déplacé la sauvegarde sur un autre disque. Une sauvegarde faite sur Mac reçoit à la place
**Fusion Lifeboat Viewer.command**, pour les Mac.

## Outils et aide

<img src="images/panel-tools-settings.png" width="420" alt="Problèmes, Outils et Réglages dans le panneau">

### Un problème ?

**Signaler un problème…** dans le panneau crée un petit zip dans `.fusion-lifeboat/reports/` et
ouvre le formulaire de bug sur GitHub avec les versions remplies. Rien n'est envoyé tout seul :
vous décrivez ce qui s'est passé et glissez le zip dans la page. Il contient la fin du journal,
les compteurs, les chiffres de mémoire et de disque, les versions et les réglages, jamais vos
designs ni les fichiers exportés. Avec **Masquer les noms** (par défaut), les noms des hubs,
projets, dossiers et fichiers, le dossier de destination et votre nom d'utilisateur Windows
sont remplacés par des codes.

## Mettre à jour à la main

L'add-in propose lui-même les nouvelles versions. À la main : remplacez le dossier `FusionLifeboat`, puis
arrêtez et relancez l'add-in (ou redémarrez Fusion). Vos réglages et vos sauvegardes sont conservés.

Configuration requise : Windows 10 ou 11, ou macOS (bêta) ; un Fusion à jour (standard ou Insider) ; assez
d'espace libre sur le disque de sauvegarde. Le panneau suit la langue de Fusion ; le menu en haut du panneau
permet de la changer.

Les détails techniques (fichiers écrits, développement) sont dans le
[guide anglais](GUIDE.md#files-it-writes).
