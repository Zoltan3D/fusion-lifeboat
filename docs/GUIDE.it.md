# Fusion Lifeboat: la guida completa

[English](GUIDE.md) · [Français](GUIDE.fr.md) · [Deutsch](GUIDE.de.md) · **Italiano** · [Español](GUIDE.es.md) · [Português (Brasil)](GUIDE.pt-BR.md) · [日本語](GUIDE.ja.md)

[Torna alla pagina principale](../README.it.md)

L'essenziale è nella [pagina principale](../README.it.md). Qui c'è tutto il resto. Le schermate sono in inglese; l'add-in è in italiano se lo è Fusion.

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

   <img src="images/panel-selection.png" width="420" alt="Albero di selezione con le versioni per progetto">

4. **Cosa scrivere**: *Backup completo* (archivio, STEP, schizzi, PDF dei disegni, file
   caricati) o una tua scelta di formati.
5. **Avvia backup**. Pausa, Riprendi e Ferma restano in cima al pannello. I pulsanti
   **S M L XL** ingrandiscono il pannello.

Alla fine, l'elenco **Problemi** mostra i file che non è stato possibile salvare, con
**Riprova** e **Salta** per ciascuno:

<img src="images/panel-problems.png" width="420" alt="Elenco dei problemi con Riprova e Salta">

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

<img src="images/window-backup.png" width="620" alt="La scheda Backup mentre Fusion lavora su un design grande">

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

<img src="images/window-catalog.png" width="620" alt="La scheda Catalogo">

Una copia della finestra viene conservata in ogni backup (`.fusion-lifeboat/viewer/`) con
**Fusion Lifeboat Viewer.cmd** nella radice: fai doppio clic per sfogliare il backup su
qualsiasi PC Windows, senza Fusion, senza l'add-in né account Autodesk, anche dopo aver
spostato il backup su un altro disco. Un backup fatto su Mac riceve invece
**Fusion Lifeboat Viewer.command**, per i Mac.

## Strumenti e aiuto

<img src="images/panel-tools-settings.png" width="420" alt="Problemi, Strumenti e Impostazioni nel pannello">

### Qualcosa è andato storto?

**Segnala un problema…** nel pannello crea un piccolo zip in `.fusion-lifeboat/reports/` e apre
il modulo di segnalazione su GitHub con le versioni compilate. Nulla viene inviato da solo:
descrivi cosa è successo e trascini lo zip nella pagina. Contiene la fine del registro, i
contatori, i dati di memoria e disco, le versioni e le impostazioni, mai i tuoi design o i file
esportati. Con **Nascondi i nomi** (predefinito) i nomi di hub, progetti, cartelle e file, la
cartella di destinazione e il tuo nome utente di Windows vengono sostituiti da codici.

## Aggiornare a mano

L'add-in propone da solo le nuove versioni. A mano: sostituisci la cartella `FusionLifeboat`, poi ferma e riavvia l'add-in (o riavvia Fusion). Impostazioni e backup vengono mantenuti.

Requisiti: Windows 10 o 11, o macOS (beta); un Fusion aggiornato (standard o Insider); spazio libero sufficiente sul disco di backup. Il pannello segue la lingua di Fusion; il menu in alto la cambia.

I dettagli tecnici (file scritti, sviluppo) sono nella [guida inglese](GUIDE.md#files-it-writes).
