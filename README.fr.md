# Fusion Lifeboat

[English](README.md) · **Français** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

### Tous vos designs Autodesk Fusion, sauvegardés sur votre propre disque.

Gratuit et open source, pour Windows et Mac.

[![Télécharger](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=T%C3%A9l%C3%A9charger&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Faire l'inventaire, lancer la sauvegarde, parcourir ses designs sans Fusion](docs/images/demo-fr.gif)

- 📁 **Garde vos dossiers** : mêmes hubs, projets et dossiers, avec un dossier par design
- 💾 **Sauve tout ce qui est utile** : archives Fusion (`.f3d`/`.f3z`), STEP, esquisses (DXF), mises en plan (PDF)
- 🔁 **Reprend où il s'est arrêté**, même si Fusion plante
- ⚡ **La fois suivante, seulement ce qui est nouveau ou modifié**
- 🖼️ **Un catalogue avec aperçus**, consultable sans Fusion
- 🔔 **Vous prévient des mises à jour** et les installe si vous dites oui

Il parle français, anglais, allemand, italien, espagnol, portugais (Brésil) et japonais.

> [!IMPORTANT]
> **Cette page est la seule source officielle, et Fusion Lifeboat est gratuit.** Les dons sont facultatifs, et passent uniquement par mes liens [Ko-fi](https://ko-fi.com/zoltan3d) et [PayPal](https://paypal.me/Zoltan3D). Si on vous demande de l'argent ailleurs, vous vous faites avoir.

## Pour commencer

1. **Téléchargez** `FusionLifeboat-x.y.z.zip` depuis la [dernière version](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) et décompressez-le. C'est
   le même fichier pour Windows et Mac. (Pas le bouton vert *Code*.)
2. **Déplacez le dossier `FusionLifeboat`** dans le dossier des compléments de Fusion :
   - Windows, dans la barre d'adresse de l'Explorateur :
     `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, dans le Finder avec *Aller > Aller au dossier* :
     `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **Dans Fusion**, ouvrez *Utilitaires > Compléments > Scripts et compléments*, onglet *Compléments*,
   sélectionnez **FusionLifeboat** et cliquez sur **Exécuter**. Cochez *Exécuter au démarrage* pour le garder.

Cliquez ensuite sur le bouton **Fusion Lifeboat** dans *Utilitaires > Compléments* : choisissez un dossier,
**Faire l'inventaire**, **Lancer la sauvegarde**. C'est tout.

## Bon à savoir avant de commencer

- **Fusion va paraître figé.** Il ne l'est pas : il ouvre et exporte vos designs un par un. Une petite
  fenêtre à côté montre la progression. N'utilisez pas Fusion pendant ce temps ; vos autres programmes, si.
- **La première sauvegarde est longue** : des heures si vous avez des centaines de designs. Vous pouvez la
  mettre en pause, l'arrêter et continuer plus tard.
- **Le Mac est en bêta.** Trois utilisateurs ont fait une sauvegarde complète sur le leur, mais je n'ai pas
  de Mac. [Dites-moi ce que ça donne](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), et lisez le
  [guide Mac](docs/MACOS.md#français).

> [!CAUTION]
> **Autodesk va vous envoyer des emails, et c'est normal.** Vous en recevez un pour chaque design qui
> utilise d'autres designs (pièces liées, montage, machine). L'add-in sauvegarde d'abord tout le reste, vous
> dit combien d'emails arriveront, et demande avant de commencer. Supprimez-les tous à la fin.

## Questions

**Mes dossiers sont-ils conservés ?**<br>
Oui, exactement comme dans Fusion : `Mon hub / Drone / Supports / Support caméra / Support caméra.f3d`.

**Est-ce que ça peut abîmer mes designs ?**<br>
Il ne les modifie jamais : chaque design est ouvert, exporté, puis fermé sans enregistrer.

**Se met-il à jour tout seul ?**<br>
Il vérifie au démarrage de Fusion, une fois par jour au maximum, et vous montre les nouveautés. Cliquez sur
*Oui*, puis redémarrez Fusion. Vos réglages et vos sauvegardes restent.

**C'est lent, ou c'est bloqué ?**<br>
Regardez la fenêtre Fusion Lifeboat : elle dit quand le dernier fichier a été sauvé et combien l'ont été
dans la dernière heure. Si rien ne bouge pendant longtemps, elle nomme le design et vous dit quoi faire.

**Fusion a planté. Je recommence de zéro ?**<br>
Non. Relancez Fusion : la sauvegarde continue toute seule au bout d'une minute.

**Comment remettre un design dans Fusion ?**<br>
Dans le panneau de données, ouvrez un projet, cliquez sur **Upload** et choisissez le `.f3d` ou le `.f3z`.
C'est un design à la fois : il n'y a pas de bouton « tout restaurer ».

**Pourquoi autant d'emails ?**<br>
Ces designs demandent un `.f3z`, que seul le cloud d'Autodesk sait préparer, et il vous écrit pour chacun.
Ça arrive la première fois, puis seulement pour ceux que vous modifiez. Fusion ouvre aussi sa propre fenêtre
*Job Status* : vous pouvez la fermer.

**Puis-je ouvrir ma sauvegarde dans un autre logiciel ?**<br>
Les fichiers STEP, oui, presque partout, mais sans l'historique. Les `.f3d` et `.f3z` gardent tout et ne
s'ouvrent que dans Fusion.

**Mon abonnement a expiré. Est-ce que ça marche ?**<br>
Seulement si Fusion vous laisse encore ouvrir vos designs, car l'add-in doit les ouvrir aussi. Autodesk dit
[garder vos fichiers 365 jours](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html) après la fin d'un abonnement. N'attendez donc pas.

Plus de détails : **[le guide complet](docs/GUIDE.fr.md)**.
Un souci ? *Outils > Signaler un problème* dans le panneau, ou
[ouvrez un signalement](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Pourquoi je l'ai fait

Je suis Zoltan, de [Zoltan3D](https://zoltan3d.fr). J'avais plus de 1 000 designs dans le cloud d'Autodesk et
aucune copie chez moi. Les add-ins d'export que j'ai essayés remplissaient la mémoire de mon PC jusqu'à faire
planter Fusion, et je devais recommencer sans savoir ce qui était sauvé. Alors j'ai fait celui qu'il me fallait.

Il est gratuit et il le reste. S'il a sauvé votre travail, vous pouvez m'offrir un café sur
**[Ko-fi](https://ko-fi.com/zoltan3d)** ou **[PayPal](https://paypal.me/Zoltan3D)**. Une ⭐ ou un mot à d'autres
utilisateurs de Fusion aide beaucoup aussi.

## Merci

À Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt et tous ceux qui testent et signalent des
problèmes : ce projet s'améliore grâce à vous.

Fusion Lifeboat est parti de [fusion-export](https://github.com/nofuturekid/fusion-export) de Thomas Kroll,
dont tout l'historique est conservé ici (voir [NOTICE.md](NOTICE.md)).

---

Licence : GPL-3.0-or-later, voir [LICENSE](LICENSE), avec la condition d'attribution de
[NOTICE.md](NOTICE.md). Non affilié à Autodesk, ni approuvé ni soutenu par Autodesk. Autodesk et Fusion sont
des marques d'Autodesk, Inc.
