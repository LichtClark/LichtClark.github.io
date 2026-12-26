---
titel: DNB Forge: Drum and Bass zum Anklicken
datum: 2026-07
geaendert: 2026-12-26
tags: Musik, Strudel
bild: bilder/2026-07-dnb-forge-oberflaeche.png
bildtext: DNB Forge mit acht Spuren links und dem erzeugten Strudel-Code rechts
---
Strudel ist eine Umgebung, in der man Musik im Browser live programmiert. DNB Forge ist ein
Baukasten dafür, der auch ohne eine Zeile Code funktioniert: Drum and Bass, Psytrance, Cyber und
Phonk per Klick. Der Code entsteht trotzdem, sichtbar und zum Weiterbearbeiten.

<!-- mehr -->

## Die Idee

Ich wollte die Klangmaschine von Strudel nutzen, ohne jedes Muster selbst zu tippen. Den Code wollte
ich aber sehen und notfalls ändern können. Daraus wurde eine Seite mit acht Spuren: Drums, Percussion,
Sub-Bass, Bass/Reese, Akkorde, Lead, Vocals und Atmosphäre. Jede Spur hat eine Reihe von Bausteinen
wie „Two-Step“, „Amen“ oder „Reese“, einen Lautstärkeregler, vier Drehknöpfe für Filter, Hall, Delay
und Drive sowie sechs Schalter für Effekte wie Phaser oder Bitcrusher. Ein Schloss schützt eine Spur
vor dem Zufall.

Oben sitzen die Genre-Knöpfe. Jeder würfelt eine zum Genre passende Besetzung, der Zufalls-Remix
mischt alles neu. Über „Part“ wählt man Breakdown, Build oder Drop als Schleife. „Auto-Drop“ spielt
8 Takte Breakdown, 8 Takte Build und 16 Takte Drop. „Full Track“ komponiert einen ganzen Ablauf von
Intro bis Outro.

## Wie es funktioniert

![Ablauf vom Klick bis zur Strudel-Engine](bilder/2026-07-dnb-forge-ablauf.png "Jeder Klick erzeugt neuen Strudel-Code; der Filter-Knob ist exponentiell abgebildet")

Die Strudel-Engine läuft als versteckter Editor im Hintergrund. Jeder Klick ändert nur den Zustand
der Seite. Daraus baut ein Skript den Code, zum Beispiel `setcpm(174/4)` und darunter ein `stack(…)`
mit einer Zeile je aktiver Spur. Der Code landet in einem Textfeld rechts. Dort kann man ihn
bearbeiten und mit Strg+Enter übernehmen. Wer mehr will, kopiert ihn und baut auf strudel.cc weiter.
Die reinen Synthesizer-Teile laufen dort ohne Änderung.

Für den Drum and Bass nutzt DNB Forge echte Samples aus drei Sample-Paketen, gut 250 WAV-Dateien:
Kicks, Snares, 31 Breaks, Bass- und Percussion-Loops, Riser. Loops laufen per `.fit()` immer im
Tempo des Stücks. Phonk ist bewusst ein eigener Modus: 808-Beat, verzerrter 808-Bass und eine Melodie
aus der umgestimmten 808-Cowbell, bei 140 bis 150 BPM und ohne Sidechain. Mit Drum and Bass gemischt
klang das nur nach Durcheinander.

## Was knifflig war

- **Ruckler beim Drehen.** Jede Änderung am Knopf löste eine neue Auswertung aus, und Strudel kompiliert
  dabei neu. Beim Ziehen eines Knopfes stotterte die Musik. Jetzt wartet die Seite 150 ms, bis sich
  nichts mehr ändert, und übergibt dann einmal.
- **Samples registrieren.** Die Sample-Liste über den Editor einzuspielen brachte Fehler im
  Syntax-Hervorheber, weil die Dateipfade Prozentzeichen enthalten. Die Pfade sind je Segment kodiert,
  denn die Paketnamen haben Leerzeichen. Registriert wird deshalb global an der Engine vorbei.
- **Nur über einen Server.** Direkt als Datei geöffnet lädt der Browser keine Samples. Ein Startskript
  startet einen kleinen lokalen Webserver und öffnet die Seite.
- **Zu viel Zufall.** Frei gewürfelte Kombinationen klangen wirr. Eine kleine Regel räumt danach auf:
  Lead und Vocals spielen nie zusammen, ein Bass-Loop ersetzt den Sub, zu einem echten Break fällt die
  Percussion meist weg. Akkorde sind standardmäßig aus.
- **Erst testen, dann einbauen.** Strudel-Funktionen und Sample-Namen habe ich jedes Mal gegen die echte
  Engine geprüft. Ein falscher Name im erzeugten Code lässt sonst die ganze Auswertung scheitern, und das fällt erst beim Hören auf.

## Starten und nachbauen

Das Startskript besteht im Kern aus drei Zeilen: in den eigenen Ordner wechseln, Browser öffnen,
Webserver starten.

```
cd /d "%~dp0"
start "" http://localhost:8000
python -m http.server 8000
```

Das Fenster muss offen bleiben, solange man spielt. Ohne den Server lädt der Browser die Seite zwar,
aber keine Samples.

Wer ohne den Baukasten anfangen möchte, kann auf strudel.cc direkt etwas eintippen. Dieses Beispiel
ist absichtlich klein und nutzt nur Klänge, die Strudel mitbringt:

```
setcpm(174/4)
stack(
  s("bd ~ ~ ~ ~ bd ~ ~"),
  s("~ ~ sd ~ ~ ~ sd ~"),
  s("hh*8").gain(.4),
  note("c1 ~ ~ eb1 ~ ~ g1 ~").s("sawtooth").lpf(300).gain(.7)
)
```

Zeile für Zeile:

- `setcpm(174/4)` stellt das Tempo ein. Strudel zählt Zyklen pro Minute, und ein Zyklus ist hier ein
  Takt mit vier Schlägen. Aus 174 Schlägen pro Minute werden so 43,5 Zyklen.
- `stack(…)` spielt alles darin gleichzeitig.
- In den Anführungszeichen teilen sich die Einträge den Takt gleichmäßig. `~` ist eine Pause. Acht
  Einträge sind Achtel, die Snare fällt damit auf die Schläge 2 und 4.
- `hh*8` ist die Kurzform für acht Hi-Hats.
- `.lpf(300)` ist der Tiefpass, der aus der Sägezahnwelle einen Bass macht. Genau diesen Wert bewegt
  in DNB Forge der Filter-Knopf.

## Später dazugekommen

- **MP3-Decks:** zwei Decks im Stil einer DJ-Software für eigene Dateien. Tempo und Beat-Raster erkennt
  die Seite selbst per Autokorrelation, mit Auflösung von halbem und doppeltem Tempo. Dazu Sync, Loops,
  3-Band-EQ, Crossfader und ein automatischer Übergang über 8 bis 64 Schläge mit Bass-Tausch.
- **Auto-DJ:** gleicht geladene Stücke auf ein Ziel-Tempo an (Drum and Bass 174, Psytrance 146) und legt
  einen einfachen Beat darunter.
- **Live-Coder:** ein Panel, das den Code sichtbar selbst tippt, mit Tippfehlern und Korrekturen. Im
  Automatikbetrieb ändert es alle 2 bis 16 Takte etwas. Auf Wunsch entscheidet ein lokales Sprachmodell
  über Ollama, was sich ändert. Es darf dabei nur gültige Optionen wählen und keine gesperrten Spuren
  anfassen.

Alles ist auf Deutsch beschriftet und läuft lokal. Strudel selbst steht unter AGPL-3.0.
