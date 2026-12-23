# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · **Deutsch** · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

**Sichern Sie alle Ihre Autodesk-Fusion-Designs auf Ihrer eigenen Festplatte und behalten Sie
eine Kopie, die nicht von Ihrem Autodesk-Konto abhängt.** Fusion-Archiv (`.f3d`), STEP,
Skizzen-DXF, Zeichnungs-PDF, Vorschauen und ein Katalog, den Sie ohne Fusion durchsuchen können.

Entwickelt von **[Zoltan3D](https://zoltan3d.fr)**, kostenlos und Open Source (GPL-3.0).
**Nicht mit Autodesk verbunden, nicht von Autodesk unterstützt oder empfohlen.** Autodesk und
Fusion sind Marken von Autodesk, Inc.

[![Download](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Download&logo=github)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Auf Ko-fi unterstützen](https://img.shields.io/badge/Unterst%C3%BCtzen-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)
[![PayPal](https://img.shields.io/badge/Spenden-PayPal-0070BA?logo=paypal&logoColor=white)](https://paypal.me/Zoltan3D)
[![Zoltan3D](https://img.shields.io/badge/Zoltan3D-zoltan3d.fr-222222)](https://zoltan3d.fr)
[![Facebook](https://img.shields.io/badge/Facebook-Zoltan3D-1877F2?logo=facebook&logoColor=white)](https://www.facebook.com/Zoltan3D/)

<p align="center">
  <img src="docs/images/fusion-panel.png" width="360" alt="Das Fusion-Lifeboat-Panel in Fusion: Bestandsaufnahme und Auswahl">
  <img src="docs/images/window-catalog.png" width="470" alt="Der Katalog: jedes gesicherte Design mit seiner Vorschau, ohne Fusion durchsuchbar">
</p>

> ♥ **Fusion Lifeboat ist kostenlos.** Wenn es Ihre Arbeit gerettet hat, können Sie die
> Entwicklung auf **[Ko-fi](https://ko-fi.com/zoltan3d)** oder **[PayPal](https://paypal.me/Zoltan3D)** unterstützen. Danke!

> **Status: Beta.** Windows sowie macOS als **kaum getestete Beta** (siehe unten). Im echten Einsatz auf einem Konto mit mehr als 1.000
> Designs. Lesen Sie einmal [Bevor Sie beginnen](#bevor-sie-beginnen): Während einer Sicherung
> wirkt Fusion eingefroren, und das ist normal.

> [!CAUTION]
> **📧 Autodesk sendet Ihnen E-Mails für Designs mit verknüpften Designs. Das ist normal: kein Fehler, kein
> Spam, und es lässt sich nicht vermeiden.**
>
> Einfache Designs lösen keine E-Mail aus. Für jedes Design,
> das **andere Designs verwendet** (verknüpfte Teile, Spannmittel, Maschine), erstellt Autodesk aber eine
> `.f3z` in seiner Cloud und **sendet Ihnen eine E-Mail**: rund 50 bei einem Konto mit 1.100 Dateien,
> möglicherweise Hunderte, wenn Sie viel mit Baugruppen arbeiten oder alte Versionen behalten. Fusion
> Lifeboat kann diese E-Mails nicht abschalten. Es sichert daher zuerst alles andere, zeigt die Anzahl und
> beginnt erst, wenn Sie auf **Die .f3z-Dateien holen** klicken. Die Dateien
> kommen von selbst in Ihre Sicherung: Lassen Sie die E-Mails kommen und **löschen Sie am Ende alle auf
> einmal** (Gmail zum Beispiel fasst sie zu einer Konversation zusammen). Sie möchten sie gar nicht sehen?
> Filtern Sie `from:noreply@autodesk.com "is ready to be downloaded"` (Gmail-Syntax).
>
> **Nur die erste Sicherung löst viele E-Mails aus.** Spätere senden nur für Designs mit verknüpften Designs
> eine E-Mail, die Sie inzwischen bearbeitet haben.
>
> **Fusion öffnet außerdem sein eigenes Fenster „Job Status“**, während Autodesk diese Dateien erstellt.
> Auch das kann Fusion Lifeboat nicht verhindern. Sie können es schließen: Die Sicherung läuft weiter.

> ⚠️ **macOS: Beta, kaum getestet.** Ein Nutzer hat 0.7.0 in einem echten Fusion auf dem Mac ausgeführt:
> Die Sicherung schien zu funktionieren, und die zwei gemeldeten Anzeigeprobleme sind in 0.8.0 behoben. Der
> Autor hat keinen Mac, diese Korrekturen sind also noch nicht bestätigt. Probieren Sie es zuerst mit wenigen
> Designs und [berichten Sie uns](https://github.com/Zoltan3D/fusion-lifeboat/issues/1): Tester gesucht!
> Anleitung: [docs/MACOS.md](docs/MACOS.md).

Die Bildschirmfotos sind auf Englisch; das Add-in ist auf Deutsch, wenn Fusion es ist.

## Warum noch ein Sicherungs-Add-in?

Es gibt andere Exporter für Fusion, und Fusion Lifeboat basiert auf einem davon
([fusion-export](https://github.com/nofuturekid/fusion-export), siehe unten). Aber als es
wirklich darauf ankam, auf einem Konto mit mehr als 1.000 Designs und 11.000 Versionen, haben
die getesteten ihre Aufgabe nicht erfüllt:

- **Manche sind aufgegeben** oder werden nicht mehr gepflegt und funktionieren mit aktuellen
  Fusion-Versionen nicht mehr.
- **Andere wollen alles auf einmal exportieren**: Fusion öffnet ein Design nach dem anderen,
  sein Speicher wächst ständig, dem PC geht der Speicher aus, und Fusion (manchmal auch Windows)
  friert ein oder stürzt ab. Man beginnt wieder bei null, ohne zu wissen, was gesichert ist.
- **Sie sagen nicht, was passiert**: Fusion friert beim Export ein, und man kann ein
  beschäftigtes Fusion nicht von einem abgestürzten unterscheiden.

Fusion Lifeboat wurde genau für diesen Fall gebaut: eine Datei nach der anderen, im
Hintergrund, mit einem Journal, das Abstürze übersteht, Schutz für Speicher und Datenträger,
einem Fenster, das den Fortschritt außerhalb von Fusion zeigt, und einer Sicherung, die Sie
ohne Fusion oder Autodesk-Konto durchsuchen können.

## Was es tut

Ihre Designs liegen in der Cloud von Autodesk. Endet Ihr Abonnement, ändert sich Ihre Lizenz
oder wird Ihr Konto geschlossen, können Sie den Zugriff auf Jahre an Arbeit verlieren. Fusion
kann Designs einzeln exportieren; Fusion Lifeboat exportiert **alle**, in der Ordnerstruktur,
die Sie kennen, und läuft stundenlang ohne Aufsicht:

- **Erst die Bestandsaufnahme**: jeder Hub, jedes Projekt und jeder Ordner mit der Zahl seiner
  Designs und Versionen, bevor etwas exportiert wird. Haken Sie an, was Sie möchten; wählen Sie
  pro Projekt, wie viele Versionen behalten werden.
- **Eine Datei nach der anderen**: im Hintergrund öffnen, exportieren, schließen, Speicher
  freigeben, nächste Datei. Was fertig ist, bleibt fertig; ein neuer Lauf exportiert nur Neues.
- **Übersteht Fusion-Abstürze**: Ein Journal kennt den Zustand jeder Datei. Nach einem Absturz
  geht die Sicherung von selbst weiter; eine Datei, die Fusion zweimal abstürzen lässt, wird
  beiseitegelegt, und hängt Fusion bei einem Format, bleiben die anderen erhalten.
- **Überwacht Ihren PC**: hält an, wenn Fusion zu viel Speicher belegt oder ein Datenträger voll
  wird, und sagt Ihnen, was zu tun ist.
- **Verfolgen außerhalb von Fusion**: Ein kleines Fenster zeigt den Fortschritt weiter, während
  Fusion beschäftigt ist, und sein Katalog zeigt Ihre Sicherung als Raster aus Vorschauen.

## Installation

1. Laden Sie **`FusionLifeboat-x.y.z.zip`** aus der
   [neuesten Version](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) herunter
   (nicht über die grüne Schaltfläche „Code > Download ZIP“: Sie fügt eine zusätzliche
   Ordnerebene hinzu).
   **Dieselbe ZIP-Datei gilt für Windows und macOS.**
2. Entpacken Sie sie. Sie erhalten einen Ordner namens **`FusionLifeboat`**.
3. Verschieben Sie diesen Ordner in den Add-in-Ordner von Fusion. Fügen Sie dies in die
   Adressleiste des Explorers ein: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`

   Auf dem Mac (kaum getestete Beta): im Finder **Gehe zu > Gehe zum Ordner...**, einfügen:
   `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
4. In Fusion: **Dienstprogramme > Zusatzmodule > Skripte und Zusatzmodule**, Registerkarte
   **Zusatzmodule**, **FusionLifeboat** wählen, **Ausführen** klicken (*Beim Start ausführen*
   anhaken, um es jedes Mal zu haben).

Die Schaltfläche **Fusion Lifeboat** befindet sich dann unter **Dienstprogramme >
Zusatzmodule** und öffnet das Panel.

**Update:** Das Add-in meldet neue Versionen und kann sie selbst installieren. Von Hand:
Ordner `FusionLifeboat` ersetzen, dann das Add-in stoppen und erneut ausführen (oder Fusion neu
starten). Ihre Einstellungen und Sicherungen bleiben erhalten.

Voraussetzungen: Windows 10 oder 11 (oder macOS, kaum getestete Beta), ein aktuelles Fusion (Standard oder Insider) und genug
freier Platz auf dem Sicherungsdatenträger.

**Sprachen:** Englisch, Französisch, Deutsch, Italienisch, Spanisch, Portugiesisch (Brasilien) und Japanisch. Panel und Fenster
folgen der Sprache von Fusion; das Menü oben im Panel (auch unter *Einstellungen*) ändert sie.

## Bevor Sie beginnen

- **Fusion wird eingefroren wirken**, sekunden- oder minutenlang, während es ein großes Design
  öffnet und exportiert: Sein Fenster und das Panel bewegen sich nicht, Windows zeigt eventuell
  „Keine Rückmeldung“. Es arbeitet. Das **Fusion-Lifeboat-Fenster** (außerhalb von Fusion)
  zeigt weiter, was es tut und ob es noch den Prozessor nutzt.
- **Arbeiten Sie während einer Sicherung nicht in Fusion**; Ihre anderen Programme bleiben
  benutzbar.
- **Der Speicher von Fusion wächst** mit jedem geöffneten Design, und nur ein Neustart gibt ihn
  frei. Die Sicherung hält zwischen zwei Dateien an und bittet um einen Neustart von Fusion,
  wenn er zu hoch wird, und geht danach von selbst weiter.
- Ihre Designs in der Cloud werden **nie verändert**: Jedes Design wird ohne Speichern
  geschlossen.

## Verwendung

1. **Zielordner**: wohin die Sicherung geht (ein lokaler Datenträger mit viel Platz).
2. **Bestandsaufnahme starten**: listet jeden Hub, jedes Projekt und jeden Ordner mit der Zahl
   der Designs, Zeichnungen und Versionen. Nichts wird geöffnet oder heruntergeladen.
3. **Haken Sie an**, was gesichert werden soll (beim ersten Mal ist alles angehakt). Wählen Sie, wie viele Versionen für alle Projekte
   behalten werden (*nur die neueste*, *die letzten N*, *alle*), und ändern Sie es pro Projekt im
   Baum.

   <img src="docs/images/panel-selection.png" width="420" alt="Auswahlbaum mit Versionen pro Projekt">

4. **Was geschrieben wird**: *Komplette Sicherung* (Archiv, STEP, Skizzen, Zeichnungs-PDF,
   hochgeladene Dateien) oder Ihre eigene Auswahl an Formaten.
5. **Sicherung starten**. Pause, Fortsetzen und Stopp bleiben oben im Panel. Die Schaltflächen
   **S M L XL** vergrößern das Panel.

Am Ende zeigt die Liste **Probleme** die Dateien, die nicht gesichert werden konnten, mit
**Wiederholen** und **Überspringen** für jede:

<img src="docs/images/panel-problems.png" width="420" alt="Problemliste mit Wiederholen und Überspringen">

- **Fehlgeschlagen**: Fusion hat einen Fehler gemeldet (oft ein beschädigtes Design). Später
  *wiederholen* oder in Fusion öffnen, um es zu prüfen.
- **Quarantäne**: Fusion ist beim Öffnen zweimal abgestürzt; die Datei wurde beiseitegelegt,
  damit die Sicherung weiterlaufen kann.
- **Teilweise**: Fusion ist beim Schreiben eines Formats abgestürzt (oder Sie haben es
  geschlossen), zum Beispiel bei einem STEP, das nie fertig wird. Bereits geschriebene Formate
  bleiben erhalten.
- **Überspringen**: nie wieder exportieren; *Überspringen rückgängig* holt die Datei zurück.

### Wenn Fusion abstürzt oder hängt

Starten Sie Fusion neu: Etwa 20 Sekunden später öffnet sich das Panel mit einem
60-s-Countdown, dann geht die Sicherung weiter (**Nicht fortsetzen** bricht ab). Beschäftigt
ein Design Fusion sehr lange (das Fenster meldet es nach 10 Minuten) und wächst sein Speicher
weiter, ist das Schließen von Fusion im Task-Manager sicher: Was geschrieben ist, bleibt
erhalten, und die Sicherung macht mit der nächsten Datei weiter.

## Was Sie erhalten

Jedes Design und jede Zeichnung erhält einen eigenen Ordner, in derselben Struktur wie im
Datenpanel:

```
<Ziel>/<Hub>/<Projekt>/<Ordner>/
    Bracket/
        Bracket.f3d             (oder Bracket.f3z mit externen Referenzen)
        Bracket.step
        Sketches/               ein DXF pro Skizze
        Versions/v11/           ältere Versionen, falls behalten: Bracket v11.f3d, ...
    Baugruppenzeichnung/
        Baugruppenzeichnung.pdf
    anleitung.pdf               hochgeladene Dateien, unverändert
```

| Format | Was Sie erhalten |
|---|---|
| Fusion-Archiv | `Name.f3d`, oder `Name.f3z` bei Designs mit externen Referenzen: das komplette Design mit Zeitachse, Skizzen und Parametern |
| STEP | `Name.step`: die Körper, für andere CAD-Programme |
| Skizzen-DXF | `Sketches/<Skizze>.dxf`: jede Skizze jeder Komponente |
| Zeichnungs-PDF | `Zeichnung.pdf`: alle Blätter in einer Datei |
| Zeichnungs-DWG | `Zeichnung.dwg` (nutzt eine Vorschau-API von Fusion) |
| Hochgeladene Dateien | DXF, STEP, Bilder und andere in Fusion hochgeladene Dateien, unverändert heruntergeladen |

Eine `.f3d`/`.f3z` enthält alles, öffnet sich aber nur in Fusion (jede Lizenz, auch die
kostenlose private). Ein STEP öffnet sich überall, hat aber keine Historie. Behalten Sie beides.

**Eine `.f3z` öffnen:** nicht über *Vom Computer öffnen*. Öffnen Sie in der Datengruppe von Fusion ein
Projekt, klicken Sie auf **Hochladen (Upload)** und wählen Sie die `.f3z`: Das Design und die
verwendeten Designs erscheinen dort. Autodesk packt diese Dateien in seiner Cloud: Sie dauern
länger, und Sie erhalten dazu je eine E-Mail (ignorieren).

## Außerhalb von Fusion: das Fusion-Lifeboat-Fenster

### Registerkarte Sicherung

Beim Export eines großen Designs friert Fusion ein, das Panel eingeschlossen. Das
**Fusion-Lifeboat-Fenster** öffnet sich neben Fusion, wenn die Sicherung startet (oder mit
**Monitor**): Es läuft außerhalb von Fusion und zeigt auf der Registerkarte *Sicherung* weiter
die aktuelle Datei, wie lange schon, ob Fusion noch den Prozessor nutzt, und den Fortschritt. Es
liest nur.

<img src="docs/images/window-backup.png" width="620" alt="Die Registerkarte Sicherung, während Fusion an einem großen Design arbeitet">

Die untere rechte Ecke des Fensters ist ein großer Griff: Ziehen Sie daran, um die Größe zu
ändern.

### Vorschauen und Registerkarte Katalog (auch ohne Fusion)

Der Ordner jedes Designs erhält `preview.png`, das Bild, das Fusion im Datenpanel zeigt, und
der Windows-Explorer zeigt es als Ordnersymbol (`folder.ico` + `desktop.ini`, versteckt; eine
`desktop.ini`, die Sie selbst angelegt haben, wird nie angefasst). Für Designs, die vor den
Vorschauen gesichert wurden, lädt **Werkzeuge > Fehlende Vorschauen reparieren** nur die Bilder
herunter: Kein Design wird geöffnet, nichts wird erneut exportiert. Benötigt Fusion ab November
2025.

Die Registerkarte *Katalog* desselben Fensters (Schaltfläche **Katalog**) zeigt die Sicherung
als Raster aus Vorschauen mit Ordnerbaum, Suche und Sortierung nach Name oder Datum; ein
Doppelklick öffnet den Ordner eines Designs, ein Rechtsklick öffnet die `.f3d` (in Fusion, falls
installiert) oder die STEP-Datei. Er liest den Sicherungsordner jedes Mal neu, sodass später
hinzugefügte oder von Hand kopierte Designs ebenfalls erscheinen.

<img src="docs/images/window-catalog.png" width="620" alt="Die Registerkarte Katalog">

Eine Kopie des Fensters liegt in jeder Sicherung (`.fusion-lifeboat/viewer/`) mit
**Fusion Lifeboat Viewer.cmd** im Stammordner: Doppelklicken Sie darauf, um die Sicherung auf
jedem Windows-PC zu durchsuchen, ohne Fusion, ohne das Add-in und ohne Autodesk-Konto, auch nach
dem Verschieben der Sicherung auf einen anderen Datenträger. Eine auf dem Mac erstellte Sicherung
erhält stattdessen **Fusion Lifeboat Viewer.command** für Macs.

## Werkzeuge und Hilfe

<img src="docs/images/panel-tools-settings.png" width="420" alt="Probleme, Werkzeuge und Einstellungen im Panel">

### Etwas ist schiefgelaufen?

**Problem melden…** im Panel erstellt eine kleine ZIP-Datei in `.fusion-lifeboat/reports/` und
öffnet das Fehlerformular auf GitHub mit ausgefüllten Versionen. Nichts wird von selbst
gesendet: Sie beschreiben, was passiert ist, und ziehen die ZIP-Datei in die Seite. Sie enthält
das Ende des Protokolls, die Zähler, Speicher- und Datenträgerwerte, Versionen und
Einstellungen, nie Ihre Designs oder exportierten Dateien. Mit **Namen ausblenden** (Standard)
werden die Namen von Hubs, Projekten, Ordnern und Dateien, der Zielordner und Ihr
Windows-Benutzername durch Codes ersetzt.

Technische Details (geschriebene Dateien, Entwicklung) stehen in der
[englischen README](README.md#files-it-writes).

## Das Projekt unterstützen

Fusion Lifeboat wird von **Zoltan3D** entwickelt ([zoltan3d.fr](https://zoltan3d.fr),
[Facebook](https://www.facebook.com/Zoltan3D/)) und kostenlos weitergegeben. Wenn es Ihre
Designs gerettet hat, hilft ein Kaffee, es weiter zu pflegen:

- **[ko-fi.com/zoltan3d](https://ko-fi.com/zoltan3d)** (Karte oder PayPal, einmalig oder monatlich)
- **[paypal.me/Zoltan3D](https://paypal.me/Zoltan3D)**

Fehler melden, es mit anderen Fusion-Nutzern teilen und dem Repository einen Stern geben hilft
ebenfalls.

## Danksagung und Lizenz

Fusion Lifeboat basiert auf [fusion-export](https://github.com/nofuturekid/fusion-export) von
Thomas Kroll (GPL-3.0-or-later), dessen vollständige Historie in diesem Repository erhalten ist.
Lizenz GPL-3.0-or-later, siehe [LICENSE](LICENSE), mit der zusätzlichen Namensnennungsbedingung
in [NOTICE.md](NOTICE.md).
