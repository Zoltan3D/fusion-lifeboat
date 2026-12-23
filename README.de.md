# Fusion Lifeboat

[English](README.md) · [Français](README.fr.md) · **Deutsch** · [Italiano](README.it.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [日本語](README.ja.md)

### Alle Ihre Autodesk-Fusion-Designs, gesichert auf Ihrem eigenen Datenträger.

Kostenlos und Open Source, für Windows und Mac.

[![Herunterladen](https://img.shields.io/github/v/release/Zoltan3D/fusion-lifeboat?label=Herunterladen&style=for-the-badge&logo=github&color=1f6feb)](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/zoltan3d)

![Bestandsaufnahme starten, Sicherung starten, Designs ohne Fusion durchsehen](docs/images/demo-de.gif)

- 📁 **Behält Ihre Ordner**: dieselben Hubs, Projekte und Ordner, mit einem Ordner pro Design
- 💾 **Sichert alles Nützliche**: Fusion-Archive (`.f3d`/`.f3z`), STEP, Skizzen (DXF), Zeichnungen (PDF)
- 🔁 **Macht dort weiter, wo es aufgehört hat**, auch wenn Fusion abstürzt
- ⚡ **Beim nächsten Mal nur Neues und Geändertes**
- 🖼️ **Ein Katalog mit Vorschauen**, den Sie ohne Fusion durchsehen können
- 🔔 **Meldet Updates** und installiert sie, wenn Sie zustimmen

Es spricht Deutsch, Englisch, Französisch, Italienisch, Spanisch, Portugiesisch (Brasilien) und Japanisch.

> [!IMPORTANT]
> **Diese Seite ist die einzige offizielle Quelle, und Fusion Lifeboat ist kostenlos.** Spenden sind freiwillig und laufen nur über meine Links zu [Ko-fi](https://ko-fi.com/zoltan3d) und [PayPal](https://paypal.me/Zoltan3D). Wenn jemand anderswo Geld dafür verlangt, werden Sie abgezockt.

## Erste Schritte

1. **Laden Sie** `FusionLifeboat-x.y.z.zip` aus der [neuesten Version](https://github.com/Zoltan3D/fusion-lifeboat/releases/latest) herunter und entpacken Sie die Datei. Sie gilt für Windows und Mac. (Nicht die grüne Schaltfläche *Code*.)
2. **Verschieben Sie den Ordner `FusionLifeboat`** in den Add-in-Ordner von Fusion:
   - Windows, in der Adressleiste des Explorers: `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`
   - Mac, im Finder mit *Gehe zu > Gehe zum Ordner*: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
3. **Öffnen Sie in Fusion** *Dienstprogramme > Zusatzmodule > Skripte und Zusatzmodule*, Registerkarte *Zusatzmodule*, wählen Sie **FusionLifeboat** und klicken Sie auf **Ausführen**. Haken Sie *Beim Start ausführen* an, um es zu behalten.

Klicken Sie dann auf die Schaltfläche **Fusion Lifeboat** unter *Dienstprogramme > Zusatzmodule*: Ordner wählen, **Bestandsaufnahme starten**, **Sicherung starten**. Das ist alles.

## Gut zu wissen, bevor Sie beginnen

- **Fusion wird eingefroren wirken.** Das ist es nicht: Es öffnet und exportiert Ihre Designs eines nach dem anderen. Ein kleines Fenster daneben zeigt den Fortschritt. Benutzen Sie Fusion so lange nicht; Ihre anderen Programme schon.
- **Die erste Sicherung dauert lange**: Stunden bei Hunderten von Designs. Sie können sie pausieren, anhalten und später fortsetzen.
- **Der Mac ist noch Beta.** Drei Nutzer haben auf ihrem eine vollständige Sicherung gemacht, aber ich habe keinen Mac. [Sagen Sie mir, wie es läuft](https://github.com/Zoltan3D/fusion-lifeboat/issues/1), und lesen Sie die [Mac-Anleitung](docs/MACOS.md) (Englisch).

> [!CAUTION]
> **Autodesk wird Ihnen E-Mails senden, und das ist normal.** Sie erhalten eine für jedes Design, das andere Designs verwendet (verknüpfte Teile, Spannmittel, Maschine). Das Add-in sichert zuerst alles andere, sagt Ihnen, wie viele E-Mails kommen, und fragt vor dem Start. Löschen Sie am Ende alle auf einmal.

## Fragen

**Bleiben meine Ordner erhalten?**<br>
Ja, genau wie in Fusion: `Mein Hub / Drohne / Halter / Kamerahalter / Kamerahalter.f3d`.

**Kann es meine Designs beschädigen?**<br>
Es ändert sie nie: Jedes Design wird geöffnet, exportiert und ohne Speichern geschlossen.

**Aktualisiert es sich selbst?**<br>
Es prüft beim Start von Fusion, höchstens einmal am Tag, und zeigt Ihnen die Neuerungen. Klicken Sie auf *Ja* und starten Sie Fusion neu. Einstellungen und Sicherungen bleiben erhalten.

**Ist es langsam, oder hängt es?**<br>
Schauen Sie in das Fusion-Lifeboat-Fenster: Es zeigt, wann die letzte Datei gesichert wurde und wie viele es in der letzten Stunde waren. Bewegt sich lange nichts, nennt es das Design und sagt Ihnen, was zu tun ist.

**Fusion ist abgestürzt. Fange ich von vorne an?**<br>
Nein. Starten Sie Fusion neu: Die Sicherung geht nach einer Minute von selbst weiter.

**Wie bringe ich ein Design zurück in Fusion?**<br>
Öffnen Sie im Datenbereich ein Projekt, klicken Sie auf **Hochladen (Upload)** und wählen Sie die `.f3d` oder `.f3z`. Immer ein Design auf einmal: Es gibt keine Schaltfläche „Alles wiederherstellen“.

**Warum so viele E-Mails?**<br>
Diese Designs brauchen eine `.f3z`, die nur die Autodesk-Cloud erstellen kann, und Autodesk schreibt Ihnen für jede. Das passiert beim ersten Mal, danach nur für die, die Sie bearbeiten. Fusion öffnet auch sein eigenes Fenster *Job Status*: Sie können es schließen.

**Kann ich meine Sicherung in anderer Software öffnen?**<br>
Die STEP-Dateien ja, fast überall, aber ohne Historie. Die `.f3d` und `.f3z` behalten alles und lassen sich nur in Fusion öffnen.

**Mein Abonnement ist abgelaufen. Funktioniert es noch?**<br>
Nur wenn Fusion Ihre Designs noch öffnen lässt, denn das Add-in muss sie ebenfalls öffnen. Autodesk gibt an, Ihre Dateien nach Ablauf eines Abonnements [365 Tage aufzubewahren](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/FAQ-for-Fusion-Content-Storage-Standard.html). Warten Sie also nicht.

Mehr Details: **[die vollständige Anleitung](docs/GUIDE.de.md)**. Ein Problem? *Werkzeuge > Problem melden* im Panel, oder [öffnen Sie ein Issue](https://github.com/Zoltan3D/fusion-lifeboat/issues).

## Warum ich es gemacht habe

Ich bin Zoltan, von [Zoltan3D](https://zoltan3d.fr). Ich hatte mehr als 1.000 Designs in der Autodesk-Cloud und keine Kopie zu Hause. Die Export-Add-ins, die ich ausprobiert habe, füllten den Speicher meines PCs, bis Fusion abstürzte, und ich musste von vorne anfangen, ohne zu wissen, was gesichert war. Also habe ich das gebaut, das ich brauchte.

Es ist kostenlos und bleibt es. Wenn es Ihre Arbeit gerettet hat, können Sie mir auf **[Ko-fi](https://ko-fi.com/zoltan3d)** oder **[PayPal](https://paypal.me/Zoltan3D)** einen Kaffee ausgeben. Ein ⭐ oder ein Wort an andere Fusion-Nutzer hilft auch sehr.

## Danke

An Atran Machining, charlie-x, DangerousBroccoli679, Nali01, b_bentt und alle, die testen und Probleme melden: Dank Ihnen wird dieses Projekt besser.

Fusion Lifeboat ist aus [fusion-export](https://github.com/nofuturekid/fusion-export) von Thomas Kroll entstanden, dessen gesamte Historie hier erhalten ist (siehe [NOTICE.md](NOTICE.md)).

---

Lizenz: GPL-3.0-or-later, siehe [LICENSE](LICENSE), mit der Namensnennungsklausel in [NOTICE.md](NOTICE.md). Nicht mit Autodesk verbunden und von Autodesk weder gebilligt noch unterstützt. Autodesk und Fusion sind Marken von Autodesk, Inc.
