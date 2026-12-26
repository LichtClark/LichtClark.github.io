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

Rex kennt jetzt seinen eigenen Aufbau. Hinterlegt sind 39 Hirnregionen mit der Aufgabe, die ihr
Gegenstück im Code hat: Der Thalamus ist die Weiche für Befehle, der Hippocampus das Gedächtnis,
und das Kleinhirn hält im Körper 20-mal pro Sekunde das Gleichgewicht. Einen Riechkolben hat er
nicht, und das sagt er auch.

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
