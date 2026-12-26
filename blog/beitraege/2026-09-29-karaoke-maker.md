---
titel: Karaoke Maker: jedes Lied zum Mitsingen
datum: 2026-09-29
geaendert: 2026-12-26
tags: Musik, Python, Whisper
link: https://git.clarkie.de/dasho/karaoke-maker
linktext: Repo ansehen
privat: ja
bild: bilder/2026-09-29-karaoke-maker-ablauf.png
bildtext: Die sechs Schritte vom Lied bis zur Bühne
---
Karaoke Maker macht aus einem Lied eine Karaoke-Fassung: Eine KI trennt die Stimme von der Musik,
der Text läuft Wort für Wort mit. Gesungen wird mit Wertung, allein, zu zweit oder als Party mit
Handys. Alles läuft lokal am PC.

<!-- mehr -->

## Worum es geht

Ich wollte nicht auf fertige Karaoke-Fassungen angewiesen sein. Jedes Lied, das man findet, soll in
einer halben Minute singbar sein. Gebaut ist es als FastAPI-Server mit einer Weboberfläche. Eine
Fassung als Windows-Programm mit Symbol im Infobereich gibt es auch.

## Wie es funktioniert

Das Lied kommt per Suche, YouTube-Link oder als eigene Datei. Zuerst trennt ein Modell die Stimme von
der Musik, anfangs demucs, später BS-RoFormer mit getrennter Haupt- und Chorstimme. Den Text sucht das
Programm in mehreren freien Quellen und gleicht jede Fassung gegen das ab, was Whisper auf der
Gesangsspur hört. Die Wertung dafür: Übereinstimmung mit dem Gesang 55 Prozent, Einigkeit der Quellen
30 Prozent, passende Länge 10 Prozent, vorhandene Zeitmarken 5 Prozent.

Für die Wortzeiten läuft faster-whisper mit large-v3-turbo. Die Zeiten von Whisper lagen aber oft
0,5 s zu früh, weil das erste Wort einer Phrase am Ende der vorigen klebte. Deshalb richtet ein
zweiter Schritt den fertigen Text per CTC-Feinausrichtung auf die Gesangsspur aus, Wort für Wort.
Die Notenbahn zeigt die Tonhöhe der Originalstimme je Wort.

Der Aufruf von Whisper ist kurz, aber fast jede Einstellung hat eine Vorgeschichte:

```
segments, info = model.transcribe(
    audio,
    word_timestamps=True,
    vad_filter=True,
    vad_parameters={"min_silence_duration_ms": 700, "speech_pad_ms": 300},
    beam_size=5,
    condition_on_previous_text=False,
    temperature=[0.0, 0.2, 0.4],
    no_speech_threshold=0.6,
)
```

- `word_timestamps` liefert Zeiten je Wort statt je Satz.
- `vad_filter` überspringt Stellen ohne Stimme. Sonst erfindet Whisper im Zwischenspiel Text.
- `condition_on_previous_text=False` nimmt Whisper das Gedächtnis an den vorigen Abschnitt. Das macht
  Wiederholungsschleifen seltener.
- `temperature` als Liste heißt: erst streng lesen und nur lockerer werden, wenn das Ergebnis schlecht
  ist.

## Singen und Wertung

Die Wertung reicht von 0 bis 100 Punkten: 60 für den Text, 30 für die Töne, 10 für saubere Zeilen.
Den Text jeder gesungenen Zeile prüft Whisper in etwa 0,1 s. Die Tonhöhe misst der Browser live mit dem
YIN-Verfahren. Zu zweit gibt es Duett und Duell, inzwischen bis zu vier Stimmen. Im Party-Modus
treten Gäste per QR-Code bei, wünschen Lieder und singen am Handy mit.

![Messwerte zu Tempo und Wortprüfung](bilder/2026-09-29-karaoke-maker-messwerte.png "Verarbeitung je Lied vorher und nachher, Wortprüfung mit und ohne Summen")

## Was knifflig war

- **Whisper glaubt, was man ihm sagt.** Den Liedtitel als Hinweis mitzugeben schadete: In einem Test
  erkannte Whisper damit 21 statt 75 Wörter. Und gab ich bei der Wertung die erwartete Zeile vor, zählte
  sogar Summen zu 30 Prozent als gesungen. Jetzt hört Whisper erst ohne Vorgabe zu. Nur wenn mindestens
  40 Prozent passen, folgt ein zweiter Durchgang mit der Zeile.
- **Feinausrichtung in Stücken.** Das Ausrichtungsmodell normiert über die ganze Eingabe. In
  30-Sekunden-Stücken erkannte es fast nichts, in 8-Sekunden-Stücken lag es genau auf den Einsätzen.
- **Schleifen.** Whisper hängt manchmal und schreibt dieselbe Phrase Dutzende Male, in einem Fall
  58-mal in 56 Sekunden. Solche Schleifen erkennt das Programm und hört die Stelle neu ab.
- **Die Sprache.** Einfach eine Sprache fest einzustellen half nicht: Bei einem niederländischen Lied
  erkannte Whisper so 25 Prozent, mit falsch geratenem Deutsch 47 Prozent. Umgekehrt hörte es bei
  einem mongolischen Lied englische Floskeln. Jetzt bestimmt die Mehrheit der gefundenen Liedtexte die
  Sprache, bei gemischten Texten bleibt Whisper mehrsprachig.
- **Gesangsreste.** demucs ließ etwa 23 dB unter der Stimme noch hörbaren Gesang im Instrumental.
  Ein zweiter Durchgang über das Instrumental entfernt ihn.
- **Browser-Cache.** Nach Updates mischte der Browser alte und neue Skripte. Seitdem muss er die
  Oberfläche bei jedem Laden neu prüfen.

## Tempo

In der ersten Fassung brauchte ein Lied 35,6 Sekunden. Danach bleiben die Modelle auf der
Grafikkarte, die Gesangsspur geht direkt als Array an Whisper, Online-Abfragen laufen parallel, und
das nächste Lied wird schon vorbereitet. Jetzt sind es 13,7 Sekunden, zwölf Lieder in 124 Sekunden.

## Einrichten und starten

```
INSTALL.bat          eigene Python-Umgebung mit torch für CUDA
START.bat            Server starten, öffnet http://localhost:8020
START-KONSOLE.bat    dasselbe mit sichtbarer Konsole zur Fehlersuche
```

Nach jedem `git pull` muss `INSTALL.bat` noch einmal laufen, damit neue Pakete dazukommen. Den Port
ändert die Umgebungsvariable `KARAOKE_PORT`.

Wer nur Stimme und Musik trennen will, braucht mein Programm nicht. Das Modell der ersten Fassung hat
eine eigene Kommandozeile:

```
pip install demucs
demucs --two-stems=vocals lied.mp3
```

Heraus kommen `vocals.wav` und `no_vocals.wav` in einem Unterordner von `separated`.

## Ein Installer in einer Datei

Das Programm sollte als eine einzige Datei ohne Internet installierbar sein. Windows und Inno Setup
kommen aber nur bis etwa 4,2 GB je EXE. Doppelte NVIDIA-Bibliotheken flogen raus, Whisper läuft jetzt
als int8-Modell: gleiche Erkennung, dreimal schneller. Das Ganze steckt als 7z-Archiv in einem
selbstentpackenden Starter. Eine Falle zum Schluss: Heißt eine EXE ohne Manifest „Setup“, verlangt
Windows Administratorrechte. Ein eigenes Manifest erlaubt jetzt die Installation nur für den eigenen
Benutzer.

Gebaut wird in drei Stufen, vom Programmordner bis zur einen großen Datei:

```
powershell -ExecutionPolicy Bypass -File exe\BAUEN.ps1
powershell -ExecutionPolicy Bypass -File exe\BAUEN.ps1 -Installer
powershell -ExecutionPolicy Bypass -File exe\BAUEN.ps1 -EineDatei
```
