# Fusion Lifeboat

[English](README.md) · **Français** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

**Sauvegardez tous vos designs Autodesk Fusion sur votre propre disque, et gardez une copie qui
ne dépend pas de votre compte Autodesk.** Archive Fusion (`.f3d`), STEP, DXF des esquisses, PDF
des mises en plan, aperçus, et un catalogue consultable sans Fusion.

Réalisé par **[Zoltan3D](https://zoltan3d.fr)**, gratuit et open source (GPL-3.0).
**Non affilié à Autodesk, ni approuvé ni soutenu par Autodesk.** Autodesk et Fusion sont des
marques d'Autodesk, Inc.

[![Télécharger](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=T%C3%A9l%C3%A9charger&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Soutenir sur Ko-fi](https://img.shields.io/badge/Soutenir-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Don-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="Le panneau Fusion Lifeboat dans Fusion : inventaire et sélection">
  <img src="docs/images/window-catalog.png" width="470" alt="Le catalogue : chaque design sauvegardé avec son aperçu, consultable sans Fusion">
</p>

> ♥ **Fusion Lifeboat est gratuit.** S'il a sauvé votre travail, vous pouvez soutenir son
> développement sur **[Ko-fi](https://ko-fi.com/zoltan3d)** ou **[PayPal](https://paypal.me/Zoltan3D)**. Merci !

> **Statut : bêta.** Windows, et macOS en **bêta très peu testée** (voir plus bas). Utilisé pour de vrai sur un compte de
> plus de 1 000 designs. Lisez une fois [Avant de commencer](#avant-de-commencer) : pendant une
> sauvegarde, Fusion paraît figé, et c'est normal.

> [!CAUTION]
> **📧 Autodesk va vous envoyer des emails pour les designs avec designs liés. C'est normal : ce n'est ni un
> bug, ni du spam, et c'est inévitable.**
>
> Les designs simples n'envoient aucun email. Mais pour
> chaque design qui **utilise d'autres designs** (pièces liées, montage, machine), Autodesk prépare un
> `.f3z` dans son cloud et **vous envoie un email** : une cinquantaine sur un compte de 1 100 fichiers,
> peut-être des centaines si vous travaillez surtout en assemblages ou gardez les anciennes versions.
> Fusion Lifeboat ne peut pas désactiver ces emails : il sauvegarde donc d'abord tout le reste, affiche
> le nombre, et ne commence que si vous cliquez sur **Récupérer les fichiers .f3z**. Les fichiers
> arrivent tout seuls dans votre sauvegarde : laissez venir les emails et **supprimez-les d'un coup à la
> fin** (Gmail, par exemple, les regroupe en une seule conversation). Vous préférez ne pas les voir du
> tout ? Filtrez `from:noreply@autodesk.com "is ready to be downloaded"` (syntaxe Gmail).
>
> **Seule la première sauvegarde envoie beaucoup d'emails.** Les suivantes n'en envoient que pour les designs
> avec designs liés que vous avez modifiés entre-temps.
>
> **Fusion ouvre aussi sa propre fenêtre « Job Status »** pendant qu'Autodesk prépare ces fichiers. Fusion
> Lifeboat ne peut pas l'empêcher non plus. Vous pouvez la fermer : la sauvegarde continue.

> ⚠️ **macOS : bêta, très peu testée.** Un utilisateur a lancé la 0.7.0 dans un vrai Fusion sur Mac : la
> sauvegarde semblait fonctionner, et les deux problèmes d'affichage signalés sont corrigés dans la 0.8.0.
> L'auteur n'a pas de Mac : ces corrections ne sont pas encore confirmées. Essayez d'abord sur quelques
> designs et [dites-nous ce que ça donne](https://github.com/Zoltan3D/fusion-lifeboat/issues/1) : testeurs recherchés !
> Guide : [docs/MACOS.md](docs/MACOS.md#français).

Les captures d'écran sont en anglais ; l'add-on est en français si Fusion l'est.

## Pourquoi un add-on de plus ?

D'autres exporteurs pour Fusion existent, et Fusion Lifeboat est parti de l'un d'eux
([fusion-export](https://github.com/nofuturekid/fusion-export), crédité plus bas). Mais quand
ça comptait vraiment, sur un compte de plus de 1 000 designs et 11 000 versions, ceux que nous
avons essayés n'ont pas fait le travail :

- **Certains sont abandonnés** ou plus mis à jour, et ne marchent plus avec les versions
  actuelles de Fusion.
- **D'autres veulent tout exporter d'un coup** : Fusion ouvre design après design, sa mémoire
  ne cesse de grimper, le PC sature, et Fusion (parfois Windows aussi) se fige ou plante. On
  recommence de zéro sans savoir ce qui a été sauvé.
- **Ils ne disent pas ce qui se passe** : Fusion se fige pendant l'export, et on ne distingue
  pas un Fusion occupé d'un Fusion planté.

Fusion Lifeboat a été conçu pour exactement ce cas : un fichier à la fois, en arrière-plan, un
journal qui survit aux plantages, des garde-fous pour la mémoire et les disques, une fenêtre
qui continue d'afficher la progression hors de Fusion, et une sauvegarde consultable sans
Fusion ni compte Autodesk.

## Ce qu'il fait

Vos designs vivent dans le cloud d'Autodesk. Si votre abonnement s'arrête, si votre licence
change ou si votre compte est fermé, vous pouvez perdre l'accès à des années de travail. Fusion
sait exporter les designs un par un ; Fusion Lifeboat les exporte **tous**, dans l'arborescence
que vous connaissez, et tourne pendant des heures sans surveillance :

- **L'inventaire d'abord** : chaque hub, projet et dossier avec son nombre de designs et de
  versions, avant d'exporter quoi que ce soit. Cochez ce que vous voulez ; choisissez par projet
  combien de versions garder.
- **Un fichier à la fois** : ouvrir en arrière-plan, exporter, fermer, libérer la mémoire,
  fichier suivant. Ce qui est fait reste fait ; une nouvelle passe n'exporte que le nouveau.
- **Survit aux plantages de Fusion** : un journal connaît l'état de chaque fichier. Après un
  plantage, la sauvegarde reprend toute seule ; un fichier qui fait planter Fusion deux fois est
  mis de côté, et si Fusion bloque sur un format, les autres sont gardés.
- **Surveille votre PC** : se met en pause quand Fusion prend trop de mémoire ou qu'un disque se
  remplit, et vous dit quoi faire.
- **Suivi hors de Fusion** : une petite fenêtre continue d'afficher la progression pendant que
  Fusion est occupé, et son catalogue montre votre sauvegarde sous forme de grille d'aperçus.

## Installation

1. Téléchargez **`FusionLifeboat-x.y.z.zip`** depuis la
   [dernière version](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) (pas le
   bouton vert « Code > Download ZIP » : il ajoute un niveau de dossier en trop).
   **Le même zip sert pour Windows et macOS.**
2. Décompressez-le. Vous obtenez un dossier nommé **`FusionLifeboat`**.
3. Déplacez ce dossier dans le dossier des add-ons de Fusion. Collez ceci dans la barre
   d'adresse de l'Explorateur : `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   Sur Mac (bêta très peu testée) : dans le Finder, **Aller > Aller au dossier...**, collez
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. Dans Fusion : **Utilitaires > Compléments > Scripts et compléments**, onglet
   **Compléments**, sélectionnez **FusionLifeboat**, cliquez sur **Exécuter** (cochez
   *Exécuter au démarrage* pour l'avoir à chaque fois).

Le bouton **Fusion Lifeboat** se trouve ensuite dans **Utilitaires > Compléments** et ouvre le
panneau.

**Mise à jour :** l'add-on vous prévient quand une nouvelle version sort et peut l'installer
lui-même. À la main : remplacez le dossier `FusionLifeboat`, puis arrêtez et relancez l'add-on
(ou redémarrez Fusion). Vos réglages et vos sauvegardes sont conservés.

Configuration requise : Windows 10 ou 11 (ou macOS, bêta très peu testée), un Fusion à jour (standard ou Insider), et assez
d'espace libre sur le disque de sauvegarde.

**Langues :** anglais, français, allemand, italien, espagnol, portugais (Brésil) et japonais. Le panneau et la fenêtre suivent
la langue de Fusion ; le menu en haut du panneau (aussi dans *Réglages*) permet de la changer.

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

   <img src="docs/images/panel-selection.png" width="420" alt="Arbre de sélection avec les versions par projet">

4. **Ce qu'il faut écrire** : *Sauvegarde complète* (archive, STEP, esquisses, PDF des mises en
   plan, fichiers téléversés) ou votre propre choix de formats.
5. **Lancer la sauvegarde**. Pause, Reprendre et Arrêter restent en haut du panneau. Les
   boutons **S M L XL** agrandissent le panneau.

À la fin, la liste des **Problèmes** montre les fichiers qui n'ont pas pu être sauvés, avec
**Réessayer** et **Ignorer** pour chacun :

<img src="docs/images/panel-problems.png" width="420" alt="Liste des problèmes avec Réessayer et Ignorer">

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
ouvrez un projet, cliquez sur **Télécharger (Upload)** et choisissez le `.f3z` : le design et ceux
qu'il utilise y apparaissent. Autodesk prépare ces fichiers dans son cloud : ils prennent plus de
temps, et vous recevez un email pour chacun (à ignorer).

## Hors de Fusion : la fenêtre Fusion Lifeboat

### Onglet Sauvegarde

Quand Fusion exporte un gros design, il se fige, panneau compris. La **fenêtre Fusion
Lifeboat** s'ouvre à côté de Fusion au début de la sauvegarde (ou avec **Suivi**) : elle tourne
hors de Fusion et son onglet *Sauvegarde* continue d'afficher le fichier en cours, depuis
combien de temps, si Fusion utilise encore le processeur, et la progression. Elle ne fait que
lire.

<img src="docs/images/window-backup.png" width="620" alt="L'onglet Sauvegarde pendant que Fusion travaille sur un gros design">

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

<img src="docs/images/window-catalog.png" width="620" alt="L'onglet Catalogue">

Une copie de la fenêtre est gardée dans chaque sauvegarde (`.fusion-lifeboat/viewer/`) avec
**Fusion Lifeboat Viewer.cmd** à sa racine : double-cliquez dessus pour parcourir la sauvegarde
sur n'importe quel PC Windows, sans Fusion, sans l'add-on ni compte Autodesk, même après avoir
déplacé la sauvegarde sur un autre disque. Une sauvegarde faite sur Mac reçoit à la place
**Fusion Lifeboat Viewer.command**, pour les Mac.

## Outils et aide

<img src="docs/images/panel-tools-settings.png" width="420" alt="Problèmes, Outils et Réglages dans le panneau">

### Un problème ?

**Signaler un problème…** dans le panneau crée un petit zip dans `.fusion-lifeboat/reports/` et
ouvre le formulaire de bug sur GitHub avec les versions remplies. Rien n'est envoyé tout seul :
vous décrivez ce qui s'est passé et glissez le zip dans la page. Il contient la fin du journal,
les compteurs, les chiffres de mémoire et de disque, les versions et les réglages, jamais vos
designs ni les fichiers exportés. Avec **Masquer les noms** (par défaut), les noms des hubs,
projets, dossiers et fichiers, le dossier de destination et votre nom d'utilisateur Windows
sont remplacés par des codes.

Les détails techniques (fichiers écrits, développement) sont dans le
[README anglais](README.md#files-it-writes).

## Soutenir le projet

Fusion Lifeboat est développé par **Zoltan3D** ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) et distribué gratuitement. S'il a sauvé vos
designs, un café aide à le maintenir :

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (carte ou PayPal, ponctuel ou mensuel)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Signaler des bugs, le partager avec d'autres utilisateurs de Fusion et mettre une étoile au
dépôt aident aussi.

## Crédits et licence

Fusion Lifeboat est parti de [fusion-export](https://github.com/nofuturekid/fusion-export) de
Thomas Kroll (GPL-3.0-or-later), dont tout l'historique est conservé dans ce dépôt. Licence
GPL-3.0-or-later, voir [LICENSE](LICENSE), avec la condition d'attribution supplémentaire de
[NOTICE.md](NOTICE.md).
