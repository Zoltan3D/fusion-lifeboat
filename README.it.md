# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Italiano** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

**Salva tutti i tuoi design di Autodesk Fusion sul tuo disco e conserva una copia che non
dipende dal tuo account Autodesk.** Archivio Fusion (`.f3d`), STEP, DXF degli schizzi, PDF dei
disegni, anteprime e un catalogo consultabile senza Fusion.

Realizzato da **[Zoltan3D](https://zoltan3d.fr)**, gratuito e open source (GPL-3.0).
**Non affiliato ad Autodesk, né approvato o supportato da Autodesk.** Autodesk e Fusion sono
marchi di Autodesk, Inc.

[![Scarica](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Scarica&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Sostieni su Ko-fi](https://img.shields.io/badge/Sostieni-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Dona-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="Il pannello Fusion Lifeboat in Fusion: inventario e selezione">
  <img src="docs/images/window-catalog.png" width="470" alt="Il catalogo: ogni design salvato con la sua anteprima, consultabile senza Fusion">
</p>

> ♥ **Fusion Lifeboat è gratuito.** Se ha salvato il tuo lavoro, puoi sostenerne lo sviluppo su
> **[Ko-fi](https://ko-fi.com/zoltan3d)** o **[PayPal](https://paypal.me/Zoltan3D)**. Grazie!

> **Stato: beta.** Windows, e macOS come **beta pochissimo testata** (vedi sotto). Usato davvero su un account con più di 1.000 design.
> Leggi una volta [Prima di iniziare](#prima-di-iniziare): durante un backup Fusion sembra
> bloccato, ed è normale.

> [!CAUTION]
> **📧 Autodesk ti invierà email per i design con design collegati. È normale: non è un bug, non è spam, ed è
> inevitabile.**
>
> I design semplici non inviano email. Ma per ogni design che
> **usa altri design** (parti collegate, attrezzatura, macchina), Autodesk prepara un `.f3z` nel suo cloud e
> **ti invia un'email**: circa 50 su un account di 1.100 file, forse centinaia se lavori soprattutto con
> assiemi o conservi le vecchie versioni. Fusion Lifeboat non può disattivare queste email: salva quindi
> prima tutto il resto, mostra il numero e inizia solo quando premi **Scarica i file .f3z**. I file
> arrivano da soli nel backup: lascia arrivare le email ed **eliminale tutte insieme alla fine** (Gmail,
> per esempio, le raggruppa in un'unica conversazione). Preferisci non vederle affatto? Filtra
> `from:noreply@autodesk.com "is ready to be downloaded"` (sintassi Gmail).
>
> **Solo il primo backup genera molte email.** I successivi ne inviano solo per i design con design collegati
> che hai modificato nel frattempo.
>
> **Fusion apre anche la propria finestra "Job Status"** mentre Autodesk prepara questi file. Fusion
> Lifeboat non può impedire neanche questo. Puoi chiuderla: il backup continua.

> ⚠️ **macOS: beta, pochissimo testata.** Un utente ha eseguito la 0.7.0 in un vero Fusion su Mac: il backup
> sembrava funzionare, e i due problemi di visualizzazione segnalati sono corretti nella 0.8.0. L'autore non ha
> un Mac, quindi queste correzioni non sono ancora confermate. Provala prima su pochi design e
> [raccontaci com'è andata](https://github.com/Zoltan3D/fusion-lifeboat/issues/1): cerchiamo tester!
> Guida: [docs/MACOS.md](docs/MACOS.md).

Le schermate sono in inglese; l'add-in è in italiano se lo è Fusion.

## Perché un altro add-in di backup?

Esistono altri esportatori per Fusion, e Fusion Lifeboat è partito da uno di essi
([fusion-export](https://github.com/nofuturekid/fusion-export), citato più sotto). Ma quando
contava davvero, su un account con più di 1.000 design e 11.000 versioni, quelli che abbiamo
provato non hanno fatto il lavoro:

- **Alcuni sono abbandonati** o non più aggiornati, e non funzionano con le versioni attuali di
  Fusion.
- **Altri vogliono esportare tutto in un colpo**: Fusion apre un design dopo l'altro, la sua
  memoria continua a crescere, il PC esaurisce la memoria e Fusion (a volte anche Windows) si
  blocca o va in crash. Si ricomincia da zero senza sapere cosa è stato salvato.
- **Non dicono cosa succede**: Fusion si blocca durante l'esportazione e non si distingue un
  Fusion occupato da uno morto.

Fusion Lifeboat è stato costruito proprio per questo caso: un file alla volta, in background,
con un registro che sopravvive ai crash, protezioni per memoria e dischi, una finestra che
continua a mostrare l'avanzamento fuori da Fusion e un backup consultabile senza Fusion né
account Autodesk.

## Cosa fa

I tuoi design vivono nel cloud di Autodesk. Se l'abbonamento finisce, la licenza cambia o
l'account viene chiuso, puoi perdere l'accesso ad anni di lavoro. Fusion sa esportare i design
uno per uno; Fusion Lifeboat li esporta **tutti**, nella struttura di cartelle che conosci, e
lavora per ore senza sorveglianza:

- **Prima l'inventario**: ogni hub, progetto e cartella con il numero di design e versioni,
  prima di esportare qualsiasi cosa. Spunta ciò che vuoi; scegli per progetto quante versioni
  tenere.
- **Un file alla volta**: aprire in background, esportare, chiudere, liberare memoria, file
  successivo. Ciò che è fatto resta fatto; un nuovo passaggio esporta solo le novità.
- **Sopravvive ai crash di Fusion**: un registro conosce lo stato di ogni file. Dopo un crash il
  backup riprende da solo; un file che manda in crash Fusion due volte viene messo da parte, e
  se Fusion si blocca su un formato gli altri vengono conservati.
- **Sorveglia il tuo PC**: va in pausa quando Fusion usa troppa memoria o un disco si riempie, e
  ti dice cosa fare.
- **Seguilo da fuori Fusion**: una piccola finestra continua a mostrare l'avanzamento mentre
  Fusion è occupato, e il suo catalogo mostra il backup come griglia di anteprime.

## Installazione

1. Scarica **`FusionLifeboat-x.y.z.zip`** dall'[ultima
   versione](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) (non dal pulsante
   verde "Code > Download ZIP": aggiunge un livello di cartelle in più).
   **Lo stesso zip vale per Windows e macOS.**
2. Estrailo. Ottieni una cartella chiamata **`FusionLifeboat`**.
3. Sposta la cartella nella cartella degli add-in di Fusion. Incolla questo nella barra degli
   indirizzi di Esplora risorse: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   Su Mac (beta pochissimo testata): nel Finder, **Vai > Vai alla cartella...**, incolla
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. In Fusion: **Utilità > Aggiunte > Script e aggiunte**, scheda **Aggiunte**, seleziona
   **FusionLifeboat**, fai clic su **Esegui** (spunta *Esegui all'avvio* per averlo sempre).

Il pulsante **Fusion Lifeboat** si trova poi in **Utilità > Aggiunte** e apre il pannello.

**Aggiornamento:** l'add-in avvisa quando esce una nuova versione e può installarla da solo. A
mano: sostituisci la cartella `FusionLifeboat`, poi ferma e riesegui l'add-in (o riavvia
Fusion). Impostazioni e backup vengono conservati.

Requisiti: Windows 10 o 11 (o macOS, beta pochissimo testata), un Fusion aggiornato (standard o Insider) e abbastanza spazio libero
sul disco di backup.

**Lingue:** inglese, francese, tedesco, italiano, spagnolo, portoghese (Brasile) e giapponese. Il pannello e la finestra seguono
la lingua di Fusion; il menu in cima al pannello (anche in *Impostazioni*) la cambia.

## Prima di iniziare

- **Fusion sembrerà bloccato** per secondi o minuti mentre apre ed esporta un design grande: la
  sua finestra e il pannello non si muovono, Windows può indicare "Non risponde". Sta lavorando.
  La **finestra Fusion Lifeboat** (fuori da Fusion) continua a mostrare cosa fa e se usa ancora
  il processore.
- **Non lavorare in Fusion durante un backup**; gli altri programmi restano utilizzabili.
- **La memoria di Fusion cresce** a ogni design aperto e solo un riavvio la libera. Il backup si
  ferma tra due file e chiede di riavviare Fusion quando è troppo alta, poi continua da solo.
- I tuoi design nel cloud **non vengono mai modificati**: ogni design viene chiuso senza
  salvare.

## Uso

1. **Cartella di destinazione**: dove va il backup (un disco locale con molto spazio).
2. **Fai l'inventario**: elenca ogni hub, progetto e cartella con il numero di design, disegni e
   versioni. Nulla viene aperto o scaricato.
3. **Spunta** cosa salvare (la prima volta è tutto selezionato). Scegli quante versioni tenere per tutti i progetti (*solo l'ultima*,
   *ultime N*, *tutte*) e cambialo per progetto nell'albero.

   <img src="docs/images/panel-selection.png" width="420" alt="Albero di selezione con le versioni per progetto">

4. **Cosa scrivere**: *Backup completo* (archivio, STEP, schizzi, PDF dei disegni, file
   caricati) o una tua scelta di formati.
5. **Avvia backup**. Pausa, Riprendi e Ferma restano in cima al pannello. I pulsanti
   **S M L XL** ingrandiscono il pannello.

Alla fine, l'elenco **Problemi** mostra i file che non è stato possibile salvare, con
**Riprova** e **Salta** per ciascuno:

<img src="docs/images/panel-problems.png" width="420" alt="Elenco dei problemi con Riprova e Salta">

- **Fallito**: Fusion ha segnalato un errore (spesso un design danneggiato). *Riprova* più tardi,
  o aprilo in Fusion per controllarlo.
- **In quarantena**: Fusion è andato in crash due volte aprendolo; è stato messo da parte perché
  il backup potesse continuare.
- **Parziale**: Fusion si è fermato (o l'hai chiuso) mentre scriveva un formato, per esempio uno
  STEP che non finisce mai. I formati già scritti sono conservati.
- **Salta**: non esportarlo mai più; *Annulla salto* lo ripristina.

### Se Fusion va in crash o si blocca

Riavvia Fusion: circa 20 secondi dopo il pannello si apre con un conto alla rovescia di 60 s,
poi il backup continua (**Non riprendere** lo annulla). Se un design tiene occupato Fusion
molto a lungo (la finestra lo segnala dopo 10 minuti) e la sua memoria continua a crescere,
chiudere Fusion in Gestione attività è sicuro: ciò che è scritto è conservato e il backup passa
al file successivo.

## Cosa ottieni

Ogni design e ogni disegno ha una propria cartella, nella stessa struttura del pannello dati:

```
<destinazione>/<hub>/<progetto>/<cartelle>/
    Bracket/
        Bracket.f3d             (o Bracket.f3z con riferimenti esterni)
        Bracket.step
        Sketches/               un DXF per schizzo
        Versions/v11/           versioni precedenti, se le tieni: Bracket v11.f3d, ...
    Disegno assieme/
        Disegno assieme.pdf
    istruzioni.pdf              file caricati, così come sono
```

| Formato | Cosa ottieni |
|---|---|
| Archivio Fusion | `Nome.f3d`, o `Nome.f3z` per i design con riferimenti esterni: il design completo con cronologia, schizzi e parametri |
| STEP | `Nome.step`: i corpi, per altri software CAD |
| DXF degli schizzi | `Sketches/<schizzo>.dxf`: ogni schizzo di ogni componente |
| PDF dei disegni | `Disegno.pdf`: tutti i fogli in un file |
| DWG dei disegni | `Disegno.dwg` (usa un'API in anteprima di Fusion) |
| File caricati | DXF, STEP, immagini e altri file caricati in Fusion, scaricati così come sono |

Un `.f3d`/`.f3z` conserva tutto ma si apre solo in Fusion (qualsiasi licenza, anche quella
personale gratuita). Uno STEP si apre ovunque ma non ha cronologia. Tieni entrambi.

**Aprire un `.f3z`:** non con *Apri dal mio computer*. Nel pannello dati di Fusion apri un progetto,
fai clic su **Carica (Upload)** e scegli il `.f3z`: il design e quelli che usa compaiono lì.
Autodesk prepara questi file nel suo cloud: richiedono più tempo e ricevi un'email per ciascuno
(ignorala).

## Fuori da Fusion: la finestra Fusion Lifeboat

### Scheda Backup

Quando Fusion esporta un design grande si blocca, pannello compreso. La **finestra Fusion
Lifeboat** si apre accanto a Fusion all'avvio del backup (o con **Monitor**): funziona fuori da
Fusion e la sua scheda *Backup* continua a mostrare il file in corso, da quanto tempo, se Fusion
usa ancora il processore e l'avanzamento. Legge soltanto.

<img src="docs/images/window-backup.png" width="620" alt="La scheda Backup mentre Fusion lavora su un design grande">

L'angolo in basso a destra della finestra è una grande maniglia: trascinala per
ridimensionare.

### Anteprime e scheda Catalogo (anche senza Fusion)

La cartella di ogni design riceve `preview.png`, l'immagine che Fusion mostra nel pannello dati,
ed Esplora risorse la mostra come icona della cartella (`folder.ico` + `desktop.ini`, nascosti;
un `desktop.ini` creato da te non viene mai toccato). Per i design salvati prima delle
anteprime, **Strumenti > Ripara le anteprime mancanti** scarica solo le immagini: nessun design
viene aperto, nulla viene riesportato. Richiede Fusion di novembre 2025 o successivo.

La scheda *Catalogo* della stessa finestra (pulsante **Catalogo**) mostra il backup come griglia
di anteprime con albero delle cartelle, ricerca e ordinamento per nome o data; il doppio clic
apre la cartella di un design, il clic destro apre il `.f3d` (in Fusion se installato) o il file
STEP. Rilegge ogni volta la cartella di backup, quindi compaiono anche i design aggiunti dopo o
copiati a mano.

<img src="docs/images/window-catalog.png" width="620" alt="La scheda Catalogo">

Una copia della finestra viene conservata in ogni backup (`.fusion-lifeboat/viewer/`) con
**Fusion Lifeboat Viewer.cmd** nella radice: fai doppio clic per sfogliare il backup su
qualsiasi PC Windows, senza Fusion, senza l'add-in né account Autodesk, anche dopo aver
spostato il backup su un altro disco. Un backup fatto su Mac riceve invece
**Fusion Lifeboat Viewer.command**, per i Mac.

## Strumenti e aiuto

<img src="docs/images/panel-tools-settings.png" width="420" alt="Problemi, Strumenti e Impostazioni nel pannello">

### Qualcosa è andato storto?

**Segnala un problema…** nel pannello crea un piccolo zip in `.fusion-lifeboat/reports/` e apre
il modulo di segnalazione su GitHub con le versioni compilate. Nulla viene inviato da solo:
descrivi cosa è successo e trascini lo zip nella pagina. Contiene la fine del registro, i
contatori, i dati di memoria e disco, le versioni e le impostazioni, mai i tuoi design o i file
esportati. Con **Nascondi i nomi** (predefinito) i nomi di hub, progetti, cartelle e file, la
cartella di destinazione e il tuo nome utente di Windows vengono sostituiti da codici.

I dettagli tecnici (file scritti, sviluppo) sono nel [README inglese](README.md#files-it-writes).

## Sostieni il progetto

Fusion Lifeboat è sviluppato da **Zoltan3D** ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) e distribuito gratuitamente. Se ha salvato i
tuoi design, un caffè aiuta a mantenerlo:

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (carta o PayPal, una tantum o mensile)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Anche segnalare bug, condividerlo con altri utenti di Fusion e mettere una stella al
repository aiuta.

## Crediti e licenza

Fusion Lifeboat è partito da [fusion-export](https://github.com/nofuturekid/fusion-export) di
Thomas Kroll (GPL-3.0-or-later), la cui cronologia completa è conservata in questo repository.
Licenza GPL-3.0-or-later, vedi [LICENSE](LICENSE), con la condizione di attribuzione aggiuntiva
in [NOTICE.md](NOTICE.md).
