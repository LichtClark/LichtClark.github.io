---
titel: Mischwerk: ein DJ mit vier Spuren
datum: 2026-11-17
geaendert: 2026-12-26
tags: Musik, Python, FastAPI
link: https://git.clarkie.de/dasho/mischwerk
linktext: Repo ansehen
privat: ja
bild: bilder/2026-11-17-mischwerk-pult.png
bildtext: Das Pult mit den Spuren A bis D, Kanälen und Effekt-Einheit (Liednamen ausgeblendet)
---
Mischwerk ist ein automatischer DJ mit vier Spuren. Er mischt beatgenau und harmonisch passend,
und weil jedes Lied als Original, Instrumental und Gesang vorliegt, kann er Stimme und Musik
getrennt überblenden.

<!-- mehr -->

## Die Idee

Der Partymodus im Weltempfänger mischt fertige Lieder. Der Playlist-Lader legt aber zu jedem Lied
schon Instrumental und Gesang ab. Am 17. November wollte ich deshalb einen eigenen Mixer, der genau
diese Spuren nutzt: mit Effekten, mit Loop-Dateien für Samples und Drops und mit einem Auto-DJ.
Auf meiner Liste standen außerdem Gesang an und aus, Loops in Takten bis hinunter zu einem Achtel, Filter,
Rückwärts, Hall, Tonhöhe und vier Spuren gleichzeitig. Zum Testen mit Techno und Drum and Bass lud
der Playlist-Lader fünf Playlists, rund 370 Lieder.

Gebaut ist es wie der Weltempfänger: ein FastAPI-Server in Python für Analyse und Dateien, die
Klangmaschine in Web Audio im Browser-Fenster. Es läuft lokal.

## Was die Werkstatt misst

Neue Lieder im Musikordner erkennt ein Hintergrund-Thread alle 20 Sekunden und misst drei
gleichzeitig. Tempo, Taktanfänge und Abschnitte wie Intro, Drop, Break und Outro kommen aus dem
Instrumental. Aus der Gesangsspur kommt, in welchen Takten
gesungen wird. Tonart (als Camelot-Code) und Lautheit kommen aus der Summe.

Danach schneidet die Sample-Werkstatt jedes Lied in Stücke: Drop-Loops über vier und einen Takt,
Beat, Break, Gesangsphrasen, Gesang-Chops, einen Einschlag und einen Rückwärts-Anlauf je Drop. Alles
taktgenau als WAV, Loops mit überblendeter Naht und mit ACID-Kopf, in dem Tempo, Schläge und Grundton
stehen. Andere Musikprogramme übernehmen die Loops damit gleich im richtigen Tempo. Je Lied sind das
etwa 9 MB.

## Vier Spuren

A und B sind das Hauptpaar, zwischen dem der Auto-DJ wechselt. C und D sind Effekt-Spuren. C spielt
vor einem Übergang den Einstieg des neuen Liedes als Loop oder bringt den Gesang eines dritten,
passenden Liedes. D trägt nach dem Übergang noch einen Loop des alten Liedes weiter. Jede Spur hat
eigene Filter, Hall und Echo für Gesang und Musik. Gesang kann so nach hinten rücken, statt zu
verschwinden.

Der Standard-Übergang ist ein Langmix wie am echten Pult. Das neue Lied läuft 16 Takte ohne Bass
und mit weniger Mitten unter dem Ende des alten Drops ein. Nach der Hälfte werden die Mitten
getauscht, am Ende der Bass, genau dort, wo der alte Drop endet. Bei Drum and Bass kann ein
Doppel-Drop kommen, bei dem beide Drops zusammenfallen. Welche Effekte passen, hängt am Tempo: Drum
and Bass bekommt mehr Rolls und Glitches, House mehr Hall und Echo.

Was der DJ darf, lässt sich einzeln abwählen:

![Kniffe-Liste des Mischwerks](bilder/2026-11-17-mischwerk-kniffe.png "Unter „Kniffe“ ist jeder Übergang und jeder Effekt einzeln abwählbar")

## Nie auf null

Eine frühe Fassung hatte ein Problem, das man sofort hörte: Alle 10 bis 20 Sekunden wurde es kurz
leise und wieder laut. Ursache waren Füller an jedem 4-Takt-Ende, die Gate oder Beat-Stotter ganz zu
machten. Jetzt gibt es zwei Sorten Kniffe. Was etwas dazulegt, darf oft kommen. Was etwas wegnimmt,
kommt nur etwa alle 40 Sekunden und geht nie ganz zu: Das Gate fällt höchstens um 10 dB, Gesang
„raus“ heißt nach hinten, also 12 dB leiser und dumpfer.

Damit es nicht nach Zufall klingt, wählt der DJ je Lied zwei große und zwei kleine Kniffe als Motiv.
Sie kehren an denselben Stellen jeder 16-Takt-Phrase wieder, etwa jedes fünfte Mal abgewandelt.

## Starten und einrichten

```
python server.py                                       öffnet das Pult auf Port 8050
python server.py --no-browser --stay                   nur der Server, bleibt an
python server.py --port 8052 --no-browser --nur-lesen  Prüf-Instanz neben der laufenden
```

`--nur-lesen` habe ich zum Testen eingebaut. Diese Instanz misst und schneidet nichts, kommt der
laufenden also nicht in die Quere. Ohne `--stay` beendet sich der Server, wenn das letzte Fenster zugeht.

## Gemessen

- **Strecken.** ffmpegs atempo wanderte beim Angleichen um ±20 ms, das klang nach Galopp. Mit
  rubberband und Einstellungen für Schlagzeug sind es ±3 ms, auch beim Gesang.
- **Drum and Bass als 116 BPM.** Der Two-Step wiederholt sich alle anderthalb Schläge, deshalb kam
  174 als 116 heraus. Die Analyse prüft jetzt die Kandidaten ×1,5, ×⅔, ×2 und ×½ auf Taktebene.
  Danach stimmte das Tempo bei 25 von 25 bekannten Titeln.
- **Genre.** Nur nach Tempo landeten UK-Bass und Dubstep bei 140 BPM im Techno. Jetzt zählt auch,
  wie viele Schläge einen Kick haben.
- **Spuren C und D blieben still.** Der Gast auf Spur C wurde als Letztes geplant, da waren die
  Takte schon mit Füllern belegt. Er wird jetzt zuerst eingeplant.

Der Filter für das Angleichen sieht so aus. `tempo` ist das Verhältnis der Geschwindigkeiten, `pitch` die
Tonhöhe:

```
rubberband=tempo=1.028571:pitch=1.0:transients=crisp:detector=percussive:phase=independent
```

Im Beispiel wird ein Lied mit 140 BPM auf 144 gebracht, 144 geteilt durch 140. Einen Halbton höher wäre
`pitch=1.059463`, die zwölfte Wurzel aus 2. Bei Gesang kommt `formant=preserved` dazu, damit eine höher
gestimmte Stimme nicht nach Zeichentrick klingt. Zum Vergleichen am eigenen Lied:

```
ffmpeg -i lied.mp3 -af "atempo=1.028571" a.wav
ffmpeg -i lied.mp3 -af "rubberband=tempo=1.028571:transients=crisp:detector=percussive" b.wav
```

Der zweite Aufruf braucht ein ffmpeg, das mit librubberband gebaut ist. Ob das so ist, zeigt
`ffmpeg -filters`, dort muss `rubberband` in der Liste stehen.

In den Testläufen am 17. November kamen rund 8,5 Kniffe pro Minute. Alle acht Übergangsarten
liefen ohne Fehler, und Stille gab es nur in einer gewollten Pause von höchstens 0,3 Sekunden.
