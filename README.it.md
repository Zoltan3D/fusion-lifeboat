# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Italiano** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

### Tutti i tuoi design di Autodesk Fusion, salvati sul tuo disco.

Gratuito e open source, per Windows e Mac.

[![Scarica](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Scarica&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Fare l'inventario, avviare il backup, sfogliare i design senza Fusion](docs/images/demo-it.gif)

- 📁 **Mantiene le tue cartelle**: stessi hub, progetti e cartelle, con una cartella per design
- 💾 **Salva tutto ciò che serve**: archivi Fusion (`.f3d`/`.f3z`), STEP, schizzi (DXF), disegni (PDF)
- 🔁 **Riprende da dove si era fermato**, anche se Fusion va in crash
- ⚡ **La volta dopo, solo ciò che è nuovo o modificato**
- 🖼️ **Un catalogo con anteprime** che puoi sfogliare senza Fusion
- 🔔 **Ti avvisa degli aggiornamenti** e li installa se dici di sì

Parla italiano, inglese, francese, tedesco, spagnolo, portoghese (Brasile) e giapponese.

> [!IMPORTANT]
> **Questa pagina è l'unica fonte ufficiale, e Fusion Lifeboat è gratuito.** Le donazioni sono facoltative e passano solo dai miei link [Ko-fi](https://ko-fi.com/zoltan3d) e [PayPal](https://paypal.me/Zoltan3D). Se qualcuno ti chiede soldi altrove, ti sta fregando.

## Per iniziare

1. **Scarica** `FusionLifeboat-x.y.z.zip` dall'[ultima versione](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) ed estrailo. È lo stesso file per Windows e Mac. (Non il pulsante verde *Code*.)
2. **Sposta la cartella `FusionLifeboat`** nella cartella degli add-in di Fusion:
   - Windows, nella barra degli indirizzi di Esplora risorse: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, nel Finder con *Vai > Vai alla cartella*: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **In Fusion**, apri *Utilità > Aggiunte > Script e aggiunte*, scheda *Aggiunte*, seleziona **FusionLifeboat** e fai clic su **Esegui**. Spunta *Esegui all'avvio* per averlo sempre.

Poi fai clic sul pulsante **Fusion Lifeboat** in *Utilità > Aggiunte*: scegli una cartella, **Fai l'inventario**, **Avvia backup**. Tutto qui.

## Da sapere prima di iniziare

- **Fusion sembrerà bloccato.** Non lo è: apre ed esporta i tuoi design uno alla volta. Una piccola finestra accanto mostra l'avanzamento. Nel frattempo non usare Fusion; gli altri programmi sì.
- **Il primo backup è lungo**: ore se hai centinaia di design. Puoi metterlo in pausa, fermarlo e continuare più tardi.
- **Il Mac è in beta.** Tre utenti hanno fatto un backup completo sul loro, ma io non ho un Mac. [Raccontami com'è andata](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), e leggi la [guida per Mac](docs/MACOS.md) (in inglese).

> [!CAUTION]
> **Autodesk ti invierà delle email, ed è normale.** Ne ricevi una per ogni design che usa altri design (parti collegate, attrezzatura, macchina). L'add-in salva prima tutto il resto, ti dice quante email arriveranno e chiede prima di iniziare. Eliminale tutte alla fine.

## Domande

**Le mie cartelle vengono mantenute?**<br>
Sì, esattamente come in Fusion: `Il mio hub / Drone / Supporti / Supporto camera / Supporto camera.f3d`.

**Può danneggiare i miei design?**<br>
Non li modifica mai: ogni design viene aperto, esportato e chiuso senza salvare.

**Si aggiorna da solo?**<br>
Controlla all'avvio di Fusion, al massimo una volta al giorno, e ti mostra le novità. Fai clic su *Sì*, poi riavvia Fusion. Impostazioni e backup restano.

**È lento o è bloccato?**<br>
Guarda la finestra di Fusion Lifeboat: dice quando è stato salvato l'ultimo file e quanti nell'ultima ora. Se nulla si muove per molto tempo, indica il design e ti dice cosa fare.

**Fusion è andato in crash. Ricomincio da zero?**<br>
No. Riavvia Fusion: il backup continua da solo dopo un minuto.

**Come rimetto un design in Fusion?**<br>
Nel pannello dati, apri un progetto, fai clic su **Carica (Upload)** e scegli il `.f3d` o il `.f3z`. Un design alla volta: non c'è un pulsante «ripristina tutto».

**Perché così tante email?**<br>
Quei design richiedono un `.f3z`, che solo il cloud di Autodesk può preparare, e Autodesk ti scrive per ciascuno. Succede la prima volta, poi solo per quelli che modifichi. Fusion apre anche la propria finestra *Job Status*: puoi chiuderla.

**Posso aprire il backup in altri software?**<br>
I file STEP sì, quasi ovunque, ma senza cronologia. I `.f3d` e `.f3z` conservano tutto e si aprono solo in Fusion.

**Il mio abbonamento è scaduto. Funziona?**<br>
Solo se Fusion ti lascia ancora aprire i design, perché anche l'add-in deve aprirli. Autodesk dice di [conservare i tuoi file per 365 giorni](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html) dopo la fine di un abbonamento. Quindi non aspettare.

Più dettagli: **[la guida completa](docs/GUIDE.it.md)**. Qualcosa non va? *Strumenti > Segnala un problema* nel pannello, o [apri una segnalazione](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Perché l'ho fatto

Sono Zoltan, di [Zoltan3D](https://zoltan3d.fr). Avevo più di 1.000 design nel cloud di Autodesk e nessuna copia a casa. Gli add-in di esportazione che ho provato riempivano la memoria del mio PC finché Fusion andava in crash, e dovevo ricominciare senza sapere cosa era stato salvato. Così ho creato quello che mi serviva.

È gratuito e lo resterà. Se ha salvato il tuo lavoro, puoi offrirmi un caffè su **[Ko-fi](https://ko-fi.com/zoltan3d)** o **[PayPal](https://paypal.me/Zoltan3D)**. Anche una ⭐ o una parola ad altri utenti di Fusion aiuta molto.

## Grazie

Ad Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt e a tutti quelli che provano e segnalano problemi: questo progetto migliora grazie a voi.

Fusion Lifeboat è nato da [fusion-export](https://github.com/nofuturekid/fusion-export) di Thomas Kroll, la cui cronologia completa è conservata qui (vedi [NOTICE.md](NOTICE.md)).

---

Licenza: GPL-3.0-or-later, vedi [LICENSE](LICENSE), con la clausola di attribuzione in [NOTICE.md](NOTICE.md). Non affiliato ad Autodesk, né approvato o supportato da Autodesk. Autodesk e Fusion sono marchi di Autodesk, Inc.
