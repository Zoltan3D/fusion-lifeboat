# Fusion Lifeboat: die vollständige Anleitung

[English](GUIDE.md) · [Français](GUIDE.fr.md) · **Deutsch** · [Italiano](GUIDE.it.md) · [Español](GUIDE.es.md) · [Português (Brasil)](GUIDE.pt-BR.md) · [日本語](GUIDE.ja.md)

[Zurück zur Hauptseite](../README.de.md)

Das Wichtigste steht auf der [Hauptseite](../README.de.md). Hier ist alles Weitere. Die Bildschirmfotos sind auf Englisch; das Add-in ist auf Deutsch, wenn Fusion es ist.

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

   <img src="images/panel-selection.png" width="420" alt="Auswahlbaum mit Versionen pro Projekt">

4. **Was geschrieben wird**: *Komplette Sicherung* (Archiv, STEP, Skizzen, Zeichnungs-PDF,
   hochgeladene Dateien) oder Ihre eigene Auswahl an Formaten.
5. **Sicherung starten**. Pause, Fortsetzen und Stopp bleiben oben im Panel. Die Schaltflächen
   **S M L XL** vergrößern das Panel.

Am Ende zeigt die Liste **Probleme** die Dateien, die nicht gesichert werden konnten, mit
**Wiederholen** und **Überspringen** für jede:

<img src="images/panel-problems.png" width="420" alt="Problemliste mit Wiederholen und Überspringen">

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

<img src="images/window-backup.png" width="620" alt="Die Registerkarte Sicherung, während Fusion an einem großen Design arbeitet">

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

<img src="images/window-catalog.png" width="620" alt="Die Registerkarte Katalog">

Eine Kopie des Fensters liegt in jeder Sicherung (`.fusion-lifeboat/viewer/`) mit
**Fusion Lifeboat Viewer.cmd** im Stammordner: Doppelklicken Sie darauf, um die Sicherung auf
jedem Windows-PC zu durchsuchen, ohne Fusion, ohne das Add-in und ohne Autodesk-Konto, auch nach
dem Verschieben der Sicherung auf einen anderen Datenträger. Eine auf dem Mac erstellte Sicherung
erhält stattdessen **Fusion Lifeboat Viewer.command** für Macs.

## Werkzeuge und Hilfe

<img src="images/panel-tools-settings.png" width="420" alt="Probleme, Werkzeuge und Einstellungen im Panel">

### Etwas ist schiefgelaufen?

**Problem melden…** im Panel erstellt eine kleine ZIP-Datei in `.fusion-lifeboat/reports/` und
öffnet das Fehlerformular auf GitHub mit ausgefüllten Versionen. Nichts wird von selbst
gesendet: Sie beschreiben, was passiert ist, und ziehen die ZIP-Datei in die Seite. Sie enthält
das Ende des Protokolls, die Zähler, Speicher- und Datenträgerwerte, Versionen und
Einstellungen, nie Ihre Designs oder exportierten Dateien. Mit **Namen ausblenden** (Standard)
werden die Namen von Hubs, Projekten, Ordnern und Dateien, der Zielordner und Ihr
Windows-Benutzername durch Codes ersetzt.

## Von Hand aktualisieren

Das Add-in bietet neue Versionen selbst an. Von Hand: Ersetzen Sie den Ordner `FusionLifeboat`, dann das Add-in anhalten und neu starten (oder Fusion neu starten). Einstellungen und Sicherungen bleiben erhalten.

Voraussetzungen: Windows 10 oder 11, oder macOS (Beta); ein aktuelles Fusion (Standard oder Insider); genug freier Platz auf dem Sicherungsdatenträger. Das Panel folgt der Sprache von Fusion; das Menü oben im Panel ändert sie.

Technische Details (geschriebene Dateien, Entwicklung) stehen in der [englischen Anleitung](GUIDE.md#files-it-writes).
