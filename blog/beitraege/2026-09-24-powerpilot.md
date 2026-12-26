---
titel: PowerPilot: der Energieplan schaltet sich selbst
datum: 2026-09-24
geaendert: 2026-12-26
tags: Windows, C#, .NET
bild: bilder/2026-09-24-powerpilot-status.png
bildtext: Das Statusfenster: aktuelle Stufe, Messwerte, die letzten zehn Minuten und die größten Verbraucher
link: https://git.clarkie.de/dasho/powerpilot
linktext: Repo ansehen
privat: ja
---
Mein i7-13700K lief im Energieplan „Ultimative Leistung“ auch bei 2 bis 5 Prozent Last dauerhaft
mit etwa 4,8 GHz. PowerPilot ist eine kleine Tray-App, die den Plan nach Last selbst umschaltet:
Leistung, Ausgewogen oder Sparen. Die Regeln waren schnell geschrieben, die Fallen haben länger
gedauert.

<!-- mehr -->

## Drei Stufen

Die Grundregel: schnell hoch, langsam runter. Wer arbeitet, soll nie auf Leistung warten. Wer
Pause macht, verliert nichts, wenn der Rechner erst nach einer Minute spart.

- **Leistung**, sobald die CPU 6 Sekunden lang über 60 Prozent liegt, ein Spiel im Vordergrund
  läuft oder der Arbeitsspeicher zu 90 Prozent voll ist.
- **Sparen** nur, wenn alles passt: 10 Minuten keine Eingabe (bei gesperrtem Bildschirm 2), seit
  einer Minute kaum Last, RAM unter 75 Prozent, kein Video.
- **Zurück nach unten** erst nach 60 Sekunden Nachlauf und 20 Sekunden Mindesthaltezeit. Die
  Schwelle liegt dann 15 Punkte tiefer, damit es nicht pendelt.

Pendelt es trotzdem, greift ein Schutz: Mehr als acht Wechsel in zehn Minuten verdreifachen alle
Haltezeiten. Schalte ich selbst um, pausiert die Automatik 30 Minuten.

![Drei Stufen mit ihren Bedingungen und ein Lastvergleich](bilder/2026-09-24-powerpilot-stufen.png "Die drei Stufen und warum der Sparplan eine eigene Schwelle braucht")

## Drei Fallen

**Der Rechner schlief ein.** Jeder Energieplan hat eigene Standby-Zeiten. „Ausbalanciert“ hatte
Standby nach 15 Minuten, die anderen Pläne nie. Schaltete PowerPilot dorthin, war der PC nach einer
Viertelstunde weg. Abhilfe: „Zeiten angleichen“ übernimmt die Zeiten eines Plans in alle anderen und
sichert die Originale. Dazu hält ein Schlafschutz per `SetThreadExecutionState` den PC wach, bis
die gewohnte Zeit erreicht ist.

**Sparen machte die Last größer.** Der Energiesparplan ist bei mir auf 20 Prozent
Prozessorleistung gedeckelt. Dieselbe Arbeit misst dort etwa fünfmal so viel Last. Mit der
normalen Schwelle sprang PowerPilot sofort wieder hoch. Im Sparen gilt deshalb eine eigene
Austrittsschwelle von 40 Prozent, danach 10 bis 30 Minuten Sperre.

**Ein voller Kern fällt nicht auf.** Ein Thread, der einen Kern ganz auslastet, sind bei 24
logischen Prozessoren nur etwa 4 Prozent Gesamtlast. Ein Programm, das an einem Kern hängt, wäre
so im Sparplan gelandet. PowerPilot prüft deshalb jeden Kern einzeln, bevor es spart.

Zwei kleinere Fallen noch: Der Wert `SystemExecutionState`, an dem man sieht, ob ein Programm den
Bildschirm wach hält, stand bei mir dauerhaft auf `0x3`. Diese Prüfung lässt sich deshalb
abschalten. Und in WinForms ist `Control.Visible` nach `ShowDialog()` immer `false`. Wer danach
darauf prüft, prüft ins Leere. Beinahe hätte das im Willkommensdialog das Angleichen der Zeiten
stillgelegt.

## Den eigenen PC prüfen

Ob einen die ersten Fallen auch treffen, sieht man mit `powercfg`, das in Windows steckt:

```
powercfg /list                                                     alle Pläne
powercfg /getactivescheme                                          der aktive
powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE               Standby in Sekunden, als Hexzahl
powercfg /query SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX       Obergrenze der CPU in Prozent
powercfg /requests                                                 wer hält den PC wach? (als Admin)
```

`0x00000384` bei Standby sind 900 Sekunden, also die Viertelstunde, die mich erwischt hat. Eine
Obergrenze von `0x00000014` sind die 20 Prozent aus der zweiten Falle. Ändern lässt sich der Standby am
Netzteil im aktiven Plan mit einer Zeile, `0` heißt nie:

```
powercfg /change standby-timeout-ac 0
```

## Gebaut ohne Visual Studio

PowerPilot ist C# auf dem .NET Framework 4.8, das in Windows ohnehin steckt. Kompiliert wird mit
`build.ps1` und dem Roslyn-Compiler aus dem .NET SDK. So geht modernes C# ohne zusätzliche
Laufzeit. Die EXE ist etwa 230 KB groß, der Quelltext hat 5 265 Zeilen.

Die Oberfläche hat eigene Steuerelemente im clarkie-Stil. NumericUpDown, TabControl und CheckBox
lassen sich in WinForms nicht dunkel färben, also habe ich sie nachgebaut. Seit dem 11. Oktober
zählt auch der Arbeitsspeicher mit.

Gebaut wird mit einem Befehl:

```
powershell -ExecutionPolicy Bypass -File build.ps1
```

Mit dem alten `csc.exe` aus dem .NET Framework geht es nicht, der versteht nur C# 5. Das Skript nimmt
deshalb die `csc.dll` aus dem SDK, übersetzt aber gegen die Bibliotheken des Frameworks.

Zum Prüfen gibt es vier Schalter:

| Schalter | Zweck |
|---|---|
| `--selbsttest` | 46 Prüfungen: Logik, Regeln, Systemzugriff |
| `--messen 60` | 60 Sekunden messen und entscheiden, ohne umzuschalten |
| `--trocken` | läuft als Tray-App und protokolliert nur, was sie schalten würde |
| `--bilder` | rendert alle Fenster unsichtbar als PNG, zur Layoutkontrolle |

Eine Messung dauert etwa 3 Millisekunden und läuft alle 2 Sekunden. Version 1.0.0 liegt als Release
im Repo. Inzwischen steckt PowerPilot auch als Baustein im Nachrüster.

Nach jeder Änderung ist die Reihenfolge fest: erst der Selbsttest, dann ein Trockenlauf, erst dann darf
das Programm wirklich umschalten.

```
PowerPilot.exe --selbsttest
PowerPilot.exe --messen 60
PowerPilot.exe --trocken
PowerPilot.exe --beenden
```
