---
titel: Rex bekommt ein besseres Gedächtnis und weiß, wie sein Gehirn heißt
datum: 2026-12-24
geaendert: 2026-12-26
tags: Eigenbau, Python, Ollama
bild: bilder/2026-12-24-rex-neues-gehirn-mindmap.png
bildtext: Welche Hirnregion bei Rex welche Aufgabe übernimmt, Stand 24. Dezember
link: https://git.clarkie.de/dasho/rospug-rex
linktext: Repo ansehen
privat: ja
projekt: rex
---
Mein Roboterhund [Rex](2026-07-29-rex-roboterhund/) hatte ein Problem, das man von Sprachmodellen
kennt: Er redete flüssig, aber nicht immer verlässlich. Kurz vor Weihnachten habe ich sein Gehirn
umgebaut. Er merkt sich jetzt, was man ihm sagt, rechnet nicht mehr nach Gefühl und kann erklären,
wie er selbst funktioniert.

<!-- mehr -->

## Was er sicher weiß, kommt nicht aus dem Modell

Das ist die Regel hinter dem ganzen Umbau. Ein Sprachmodell formuliert gut, aber es rät auch, wenn
es etwas nicht weiß. Deshalb übernimmt gewöhnlicher Python-Code alles, was sich nachschlagen oder
ausrechnen lässt:

- **Rechnen, Uhrzeit und Kalender** beantwortet Python direkt, meist ganz ohne Modell.
- **Name und Alter** übernimmt Rex nur, wenn jemand das wirklich über sich sagt. Bevor er etwas
  überschreibt, fragt er nach.
- **„Gemerkt“ und „gelöscht“** sagt er nur, wenn der Code es auch getan hat.
- **Zahlen ohne Beleg** fallen aus der Antwort oder bekommen einen festen Vorbehalt.

## Vorher und nachher gemessen

![Erinnern, Faktentreue und Zeit bis zum ersten Satz vor und nach dem Umbau](bilder/2026-12-24-rex-neues-gehirn-messung.png "Prüfstand mit echten Modellen, je drei Läufe, vorher und nachher")

Im Prüfstand laufen feste Gespräche gegen die echten Modelle, jeweils dreimal. Beim Erinnern und
bei der Faktentreue in diesem Szenario steht Rex jetzt bei 100 Prozent, und der erste Satz kommt
schneller. Nicht besser geworden ist die Haltung: Fragt man ihn nach seiner Meinung, bezieht er
weiterhin nur in der Hälfte der Fälle im ersten Satz Stellung.

100 Prozent im Prüfstand heißen nicht, dass er sich nie irrt. Das erste freie Gespräch danach
brachte gleich eine Reihe Fehler ans Licht, die kein Test kannte.

Gemessen wurde das am 23. Dezember, noch mit dem alten Sprachmodell.

## Ein Modell statt zwei

Bisher dachte Rex mit qwen3 und sah mit qwen2.5vl. Jetzt macht Gemma 4 mit 12 Milliarden
Parametern beides. Das braucht 7,4 statt 11,1 GB Grafikspeicher. Auch der Auftrag an das Modell ist
viel kürzer: Er beschreibt nur noch, wer da redet. Auf dieselben Fragen antwortet Rex im Mittel mit
22 statt 34 Wörtern, und das klingt deutlich mehr nach Gespräch.

Beispielsätze und Verbote stehen nicht mehr im Auftrag. Das Modell hatte sie irgendwann einfach
nachgeplappert.

Das Modell kommt wie gewohnt über Ollama:

```
ollama pull gemma4:12b-it-qat
ollama ps
```

`qat` heißt, dass es schon beim Training auf kleine Zahlen vorbereitet wurde. Es verliert beim Verkleinern
deshalb weniger als ein Modell, das man erst hinterher schrumpft. Eine Einstellung musste ich anpassen:
`repeat_penalty` steht auf 1,0, also aus. Mit den üblichen Werten darüber verschrieb sich das Modell.

Mit dem Schalter `--altes-modell` startet das Gehirn wieder mit der alten Aufteilung. So lassen sich
beide Fassungen auf demselben Stand vergleichen.

## „Was macht dein Kleinhirn?“

Rex kennt jetzt seinen eigenen Aufbau, und zwar mit den Fachnamen, die auch beim Menschen gelten.
Die Namen sind ein Vergleich: Jede Region steht für ein Stück Programm, das eine ähnliche Aufgabe
hat. Nervenzellen hat Rex keine einzige.

### Von außen: Sinne, Denken, Sprechen

![Seitenansicht eines Gehirns mit 14 beschrifteten Regionen und ihrer Aufgabe bei Rex](bilder/2026-12-24-rex-neues-gehirn-aussen.png "Außenansicht, die Stirn ist links. Gestrichelte Regionen liegen innen, der graue Riechkolben fehlt Rex")

- **Auge und Sehrinde:** Die Kamera sitzt im Hund, gedeutet wird das Bild auf dem PC. Der Sehnerv
  dazwischen ist der Funk. Reißt er ab, sieht Rex nichts mehr, obwohl die Kamera noch läuft.
- **Hörrinde:** Whisper schreibt mit, was das Mikrofon hört, und zieht Rex' eigene Sätze wieder ab.
- **Wernicke-Areal:** Es prüft, ob Rex gemeint ist, und wirft Verhörtes weg.
- **Präfrontaler Kortex:** Hier denkt Gemma 4 und hat dabei etwa die letzten zwanzig Äußerungen im Blick.
- **Orbitofrontaler Kortex:** Beim Menschen bremst er, was man lieber nicht sagt. Bei Rex streicht
  eine Filterkette Wiederholungen, Floskeln und geratene Zahlen, bevor sie jemand hört.
- **Broca-Areal:** Piper spricht den ersten Satz schon, während der nächste noch entsteht.
- **Riechkolben:** Ausgerechnet der fehlt dem Hund. Schnüffeln ist bei ihm nur ein Geräusch.

### Von innen: Gefühl, Gedächtnis, Reflexe

![Schnitt durch die Mitte eines Gehirns mit elf beschrifteten Regionen und ihrer Aufgabe bei Rex](bilder/2026-12-24-rex-neues-gehirn-innen.png "Innenansicht, Schnitt durch die Mitte. Rot sind die Reflexe im Hirnstamm")

- **Thalamus:** Er ist die Weiche. Feste Regeln ordnen jeden Satz einer von 23 Arten zu, zum Beispiel
  Bewegung, Musik, Kamera oder Gespräch.
- **Hippocampus:** Das Gedächtnis besteht aus Dateien auf dem PC, mit Platz für 500 Fakten und
  200 Erinnerungen.
- **Amygdala:** 28 Ereignisse, etwa Lob oder ein Sturz, lösen 18 Gefühle aus. Sie klingen von
  selbst wieder ab.
- **Hypothalamus:** Er wacht über den Akku. Bei 20 Prozent sagt Rex Bescheid, bei 8 Prozent legt er
  sich hin.
- **Basalganglien:** Sie entscheiden, wann Rex von sich aus redet. Antwortet niemand, hakt er einmal
  nach und lässt es dann fünf Minuten bleiben.
- **Balken:** Er verbindet acht Programmteile, die gleichzeitig laufen. Deshalb kann Rex zuhören,
  während er spricht.
- **Kleinhirn:** Es prüft 20-mal pro Sekunde die Lage und macht einen Ausweichschritt, wenn Rex kippt.
- **Verlängertes Mark:** Hier sitzen die Notfallreflexe. Nach einem Sturz ist jede Bewegung gesperrt, und
  kommt beim Laufen drei Sekunden nichts vom PC, bremst der Hund von selbst.

### Ein Gehirn an zwei Orten

Einen Unterschied zum Menschen sieht man auf den Bildern nicht: Rex' Gehirn ist geteilt. Das Großhirn
läuft auf dem PC, weil der kleine Rechner im Hund für das Sprachmodell zu schwach ist. Kleinhirn und
Notfallreflexe sitzen im Hund, weil sie nicht auf den Funk warten dürfen.

### Wer mit wem arbeitet

![Vier Abläufe: Befehl, Gespräch, Streicheln und Sturz mit den beteiligten Hirnregionen](bilder/2026-12-24-rex-neues-gehirn-wege.png "Vier Wege durch das Gehirn. Ein Befehl kommt ohne Sprachmodell aus, beim Sturz reagiert zuerst der Hund selbst")

Ein klares „Sitz!“ geht vom Thalamus direkt an die Motorrinde. Das Sprachmodell wird gar nicht
gefragt, deshalb geht das schneller als eine Antwort. Beim Sturz ist die Reihenfolge noch strenger:
Erst reagiert der Körper, dann kommt das Gefühl, und ganz zuletzt sagt Rex etwas dazu.

### So steht es im Code

Hinterlegt sind 39 Einträge zu Hirnteilen, 16 Abläufe und 35 Ausfälle, also was Rex ohne diesen Teil
nicht mehr könnte. Welcher Eintrag zu einer Frage passt, entscheiden feste Regeln. Das lässt sich ohne
Hund und ohne Sprachmodell ausprobieren:

```
import rex_selbst as selbst

selbst.thema("Was macht dein Kleinhirn?")
# 'hirn:kleinhirn'
selbst.thema("Und wenn das ausfällt?", "hirn:kleinhirn")
# 'ausfall:kleinhirn'
selbst.thema("Was passiert in deinem Gehirn, wenn ich dich streichle?")
# 'weg:beruehrung'
selbst.thema("Wie wird das Wetter morgen?")
# ''
```

Der zweite Wert ist das Thema davor, sonst wüsste Rex nicht, was „das“ ist. Bei einem leeren Ergebnis
geht es nicht um ihn. Sonst bekommt das Modell den passenden Eintrag und formuliert daraus die Antwort.
Behauptet es trotzdem etwas Falsches über Rex, fängt ein Filter viele solcher Sätze ab.

### Latein für eine deutsche Stimme

Die Fachwörter brachten eine neue Falle mit: Die deutsche Stimme las lateinische Namen falsch vor.
Lautschrift nach Gefühl machte es oft schlimmer. Geholfen hat ein stiller Hörtest: Mehrere
Fassungen werden in den Speicher gesprochen, Whisper schreibt mit, und die am besten verstandene
gewinnt.

## „Fahr herunter“

Auf diesen Satz legt Rex sich hin, schaltet den Rechner im Hund aus und beendet dann das Programm
am PC. Weil ein versehentliches Ausschalten ärgerlich wäre, zählt der Befehl nur, wenn zwei
getrennte Durchgänge der Spracherkennung ihn verstanden haben.

## Gespräche ohne Hund

Zum Prüfen muss der Hund nicht laufen. Ein Skript schickt feste
Sätze an das Gehirn, als hätte die Spracherkennung sie verstanden:

```
REX-SIM.bat /nur-sim
python rex_gespraech_test.py --sagen "Ich heiße Alex" "Wie heiße ich?" "Was ist 17 mal 23?"
python rex_gespraech_test.py --datei szenario_kontext.txt --frisch
```

- `--datei` liest ein ganzes Gespräch, ein Satz je Zeile.
- `--frisch` leert vorher das Gedächtnis der Testumgebung. Rex' echte Erinnerungen bleiben unberührt, die
  benutzt der Test nur mit `--echt`.
- `--guete` täuscht vor, wie sicher sich die Spracherkennung war. Damit lässt sich prüfen, ob Rex bei
  schlecht verstandenen Sätzen nachfragt, statt zu raten.
- `--hoerbar` lässt ihn wirklich sprechen. Ohne den Schalter bleibt es still.

## Was noch offen ist

Die Änderungen vom Heiligabend sind am PC und im Simulator geprüft, am echten Hund noch nicht. Eine
Grenze bleibt auch danach: Das Mikrofon sitzt am Hund. Redet Rex laut, hört er vor allem sich
selbst. Dagegen hilft nur eine echte Echo-Auslöschung.
