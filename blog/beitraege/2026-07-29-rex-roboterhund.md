---
titel: Rex: ein Roboterhund, der zuhört
datum: 2026-07-29
geaendert: 2026-12-26
tags: Eigenbau, Python, Ollama
bild: bilder/2026-07-29-rex-roboterhund-render.png
bildtext: Der Hiwonder ROSPug als CAD-Render aus dem Repo. Zwölf Servos tragen den Körper, gedacht wird auf dem PC.
link: https://git.clarkie.de/dasho/rospug-rex
linktext: Repo ansehen
privat: ja
projekt: rex
---
Rex ist die KI für einen vierbeinigen Roboterhund. Er hört zu, denkt nach, sieht sich um und
antwortet mit eigener Stimme, alles lokal und ohne Cloud-Dienst. Am 29. Juli lief er zum ersten
Mal auf dem Roboter. Am selben Tag lag er auf dem Rücken.

<!-- mehr -->

## Der Hund und das Gehirn

Der Körper ist ein Hiwonder ROSPug: zwölf Servos, 333 × 197 × 224 mm, darin ein Jetson Nano mit
4 GB, Ubuntu 18.04 und ROS Melodic. Für Sprachmodelle ist der Jetson zu schwach. Deshalb denkt Rex
auf meinem PC mit einer RTX 4080 (16 GB). Der Hund liefert Ton und Bild und führt die Bewegungen
aus.

| Aufgabe | Modell |
|---|---|
| Hören | Whisper large-v3-turbo |
| Denken | qwen3 über Ollama |
| Sehen | qwen2.5vl:7b |
| Sprechen | Piper, Stimme „Thorsten“ |
| Geräusche erkennen | PANNs CNN14 |

Zusammen belegen die Modelle rund 13,8 der 16 GB Grafikspeicher. Das ist knapp, aber es passt.

## Der erste Tag

Rex fiel um, weil zwei Gleichgewichtsregler gegeneinander arbeiteten: der eingebaute des Hundes
und meiner. Seitdem regelt nur noch der Hund selbst. Ab 60 Grad Neigung wird jede Bewegung
gesperrt.

Am Tag danach habe ich zwei Bausteine getauscht. Vosk als Spracherkennung wich Whisper, Chatterbox
als Stimme wich Piper. Chatterbox hatte allein 15 der 16 GB Grafikspeicher belegt. Das nächste
Problem war der Lüfter. Bei voller Drehzahl maß das Mikrofon einen Grundpegel von 316 (RMS), mit
ausgeschaltetem Lüfter 87. Jetzt springt er erst ab 60 °C an.

## Schneller antworten

![Ein Gesprächsschritt von Mikrofon bis Sprache](bilder/2026-07-29-rex-roboterhund-gespraech.png "Ein Gesprächsschritt, wie er in rex_brain.py läuft, mit der gemessenen Zeit bis zum ersten Ton")

Anfangs wartete Rex die ganze Antwort des Modells ab, bevor er sprach: 2,95 Sekunden nach dem Ende
meines Satzes. Mit Streaming spricht er ab dem ersten fertigen Satz, im August waren es so etwa
1,45 Sekunden. Nach einem Umbau im September liegt die Zeit bei 0,6 bis 1,4 Sekunden. Der
Kaltstart des Modells kostete vorher 11 Sekunden. Ein Warmlauf beim Start hat das behoben.

## Wie Gehirn und Körper miteinander reden

Zwischen PC und Hund liegt eine kleine HTTP-Schnittstelle. `rex_body.py` läuft auf dem Jetson und
bietet sie an, `rex_brain.py` auf dem PC benutzt sie:

| Aufruf | Zweck |
|---|---|
| `POST /command` | Bewegung ausführen |
| `GET /sensors` | Neigung, Person, Geste |
| `GET /frame` | aktuelles Kamerabild |
| `GET /status` | Zustand des Körpers |
| `POST /stop` | sofort anhalten |

Das macht die Fehlersuche einfach, denn jeder dieser Aufrufe lässt sich von Hand ausprobieren, zum
Beispiel gegen den Simulator auf dem eigenen Rechner:

```
curl -s http://127.0.0.1:5001/status
curl -s http://127.0.0.1:5001/sensors
```

Die Sprachmodelle holt Ollama. Danach zeigt `ollama ps`, wie viel Speicher sie belegen und ob sie
wirklich ganz auf der Grafikkarte liegen:

```
ollama pull qwen2.5vl:7b
ollama ps
```

## Zwei Lektionen über Sprachmodelle

- Jede Anweisung im Prompt kann irgendwann als Antwort zurückkommen. Was dort im Befehlston steht,
  sagt das Modell manchmal wörtlich auf.
- Whisper erfindet bei Stille Sätze, typischerweise Floskeln aus Fernsehuntertiteln. Rex schneidet
  deshalb vorher nach Pegel und Stille zu und filtert seine eigene Stimme heraus.

## Simulator statt Wohnzimmer

![Simulator mit Grundriss, Kamerabild und Zustandsanzeige](bilder/2026-07-29-rex-roboterhund-simulator.png "Der Simulator: Grundriss mit Lidar-Werten, links die winkende Person, rechts das Kamerabild für das Bildmodell")

Seit dem 20. September gibt es einen Simulator. Er ersetzt den Körper: Rex steht in einem
Grundriss mit Möbeln, eine Person lässt sich setzen und winken lassen, dazu kommen Lidar-Werte und
ein Kamerabild für das Bildmodell. `sim_test.py` prüft mit 77 Fällen, ob der Simulator sich wie der
echte Körper verhält. Die Tabellen dafür liest er per AST direkt aus `rex_body.py`, damit beide
nicht auseinanderlaufen. So lassen sich Gespräche und Bewegungen am PC testen, ohne dass der Hund
danebensteht.

Gestartet wird das Ganze über Batch-Dateien. Was mit `/` beginnt, ist für den Simulator, alles andere
geht unverändert an das Gehirn:

```
REX-START.bat                                  echter Hund
REX-SIM.bat                                    Simulator, Cockpit und Gehirn
REX-SIM.bat /nur-sim                           nur Simulator und Cockpit
REX-SIM.bat /welt tisch                        Tischplatte mit Absturzkante
REX-SIM.bat --speaker EDIFIER --no-wake-word   Optionen für das Gehirn
```

Das Gehirn merkt vom Tausch nichts. Es bekommt nur eine andere Adresse, `--robot-ip 127.0.0.1` statt
der des Hundes. Der Konformitätstest läuft allein, ohne Gehirn, und dauert rund eine Minute. Mit
`--schnell` lässt er den Drehtest aus:

```
python sim_test.py
python sim_test.py --schnell
```

## Was er heute kann

Rex kennt 71 Bewegungen und 23 Choreografien. Dazu kommen 26 selbst gebaute Geräusche in 16 Arten,
etwa Seufzen, Lachen und Husten. Sie entstehen aus der Piper-Stimme, mit verschobener Tonhöhe und
Filter, damit sie zu ihm passen. Seit dem 28. September läuft ein Modul, das ich „Bewusstsein“
nenne: ein eigener Takt mit 1 Hz, angelehnt an das Modell von Antonio Damasio.

| Datei | Zeilen |
|---|---|
| rex_brain.py | 15 266 |
| rex_body.py | 2 495 |
| rex_sim.py | 2 067 |
| rex_bewusstsein.py | 1 728 |
| rex_dashboard.py | 1 207 |
