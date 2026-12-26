---
titel: Agent Chat: ein Coding-Agent, der zu Hause bleibt
datum: 2026-11-02
geaendert: 2026-12-26
tags: Werkzeug, Go, Ollama
bild: bilder/2026-11-02-agent-chat-oberflaeche.png
bildtext: Die Oberfläche: links der Chat, rechts laufende Prozesse und Agenten-Jobs, unten Modell und Modus
link: https://git.clarkie.de/dasho/agentwerkbank
linktext: Repo ansehen
privat: ja
---
Agent Chat ist ein Coding-Agent, der komplett auf dem eigenen Rechner läuft: Ein lokales
Sprachmodell über Ollama schreibt und ändert Code, Cline führt die Schritte aus. Seit heute gibt
es ihn auch als Kommandozeile in Go. Die meiste Arbeit steckt nicht im Modell, sondern darin, ihm
nicht blind zu glauben.

<!-- mehr -->

## Starten

Das Modell kommt einmal von Ollama. Danach zeigt `ollama ps`, wie es zwischen CPU und GPU aufgeteilt ist:

```
ollama pull qwen3.6:35b-a3b-coding
ollama ps
```

Die Kommandozeile öffnet ohne Argumente ein Gespräch. Mit einer Aufgabe in Anführungszeichen arbeitet
sie diese ab und beendet sich:

```
agentchat                                      Gespräch
agentchat -cwd D:\Projekt "Behebe den Fehler in parser.py"
agentchat -auto "Baue eine CLI, die CSV in JSON umwandelt"
agentchat -auto -ohne-recherche "…"            ohne Suche im Netz
agentchat -status                              läuft Ollama, ist das Modell da?
```

`-cwd` legt den Ordner fest, in dem der Agent arbeitet. Am besten steht der unter Git und ist frisch
committet. Dann zeigt `git diff` hinterher jede Änderung, und `git restore .` nimmt sie zurück. Neu
angelegte Dateien listet `git status`, die löscht `restore` nicht.

## Lokal statt Cloud

Das Modell ist `qwen3.6:35b-a3b-coding`, ein Mixture-of-Experts-Modell mit etwa 22 GB. Auf meiner
Grafikkarte mit 16 GB passt es nicht ganz, Ollama teilt es deshalb etwa 42 zu 58 zwischen CPU und
GPU auf. Die Werkzeuge, also Dateien lesen und schreiben, Befehle ausführen, im Netz suchen,
kommen von Cline 3.0.7x.

Es gibt zwei Oberflächen. Die App ist ein kleiner Python-Server aus der Standardbibliothek mit
einer Oberfläche im Browser. Die Kommandozeile ist in Go geschrieben, ebenfalls nur mit der
Standardbibliothek, und als einzelne EXE von etwa 11 MB zu haben. Beide folgen derselben Logik.

## Der Auto-Modus

![Ablauf eines Auto-Laufs von der Recherche bis zum Bericht](bilder/2026-11-02-agent-chat-ablauf.png "Ein Auto-Lauf: Recherche, Plan, Schritte, Belege, Gegencheck, Bericht")

Im Auto-Modus zerlegt ein Planer die Aufgabe in zwei bis sechs Schritte. Vorher entscheidet das
Modell, ob es im Netz nach Aktuellem suchen muss. Die Suche läuft über DuckDuckGo, ersatzweise
Bing, ohne API-Schlüssel.

Der Planer bekommt einen Schnappschuss des Projekts: Build-System, Sprachen, wichtige Dateien. Das
kam aus einer Analyse von drei gescheiterten Läufen in einem C++-Projekt. Dort hatte der Planer das
Projekt nicht gesehen und einen Plan mit `npm run lint` und `npm test` erfunden. Halluziniert hatte
das Modell dabei nichts, die Belege meldeten korrekt „nicht fertig“. Der Fehler lag in der
Steuerung.

## Belege statt Behauptungen

Ein Sprachmodell schreibt gern „Alle Tests bestanden“, auch wenn es nie einen Test gestartet hat.
Agent Chat schreibt deshalb jede wirklich ausgeführte Aktion aus dem Ereignisstrom von Cline mit:
welche Datei geschrieben, welcher Befehl ausgeführt, mit welchem Ergebnis. Ist die letzte Prüfung
rot, gilt der Schritt als nicht fertig, egal was das Modell behauptet. Der Schlussbericht nennt
nur nachprüfbare Fakten und hängt einen Beleg-Block an. Dateien, die genannt werden, aber nicht
existieren, werden markiert.

## Lernen aus Fehlern

Scheitert ein Schritt und klappt nach einer Korrektur, wird daraus eine kurze Regel. Sie landet in
`lessons.json`, höchstens 300 Stück, und kommt bei passenden Aufgaben vorab in den Auftrag. Tritt
derselbe Fehler noch einmal auf, muss der Agent die Strategie wechseln, statt dasselbe erneut zu
versuchen.

## Ein Rechner, der nicht rät

![Echte Ausgabe von agentchat calc für OSPF, EIGRP und Datengrößen](bilder/2026-11-02-agent-chat-rechner.png "agentchat calc rechnet fest, ohne Sprachmodell")

Für Subnetze, Routing-Metriken, Zahlensysteme und Hashes nimmt Agent Chat einen festen Rechner
statt das Modell raten zu lassen. `agentchat calc` liefert immer dasselbe Ergebnis, und es stimmt.
Das Bild zeigt drei echte Aufrufe.

Zwei weitere Aufrufe mit ihrer Ausgabe. Der erste teilt ein Netz nach Bedarf auf, der zweite sagt, welche
Route ein Router nimmt:

```
agentchat calc vlsm 172.16.0.0/22 100 50 20 2

  Bedarf   Netz               Hostbereich                      Broadcast
  100      172.16.0.0/25      172.16.0.1 – 172.16.0.126        172.16.0.127
  50       172.16.0.128/26    172.16.0.129 – 172.16.0.190      172.16.0.191
  20       172.16.0.192/27    172.16.0.193 – 172.16.0.222      172.16.0.223
  2        172.16.0.224/30    172.16.0.225 – 172.16.0.226      172.16.0.227
```

```
agentchat calc route 10.1.2.3 0.0.0.0/0 10.1.0.0/16 10.1.2.0/24

  ✓ 0.0.0.0/0 passt
  ✓ 10.1.0.0/16 passt
  ✓ 10.1.2.0/24 passt
  → gewählt: 10.1.2.0/24 (längstes Präfix /24)
```

Daneben gibt es `ip`, `ospf-cost`, `eigrp`, `eui64`, `base`, `hash`, `epoch` und einige mehr. `agentchat
calc` ohne weitere Angabe listet alle auf.

## Fallen beim Bauen

- **Zwei Server auf einem Port.** `allow_reuse_address` erlaubt unter Windows zwei Prozessen
  denselben Port. Anfragen landeten dann beim alten. Unter Windows ist es jetzt aus, dazu gibt es
  einen Ersatzport.
- **Fremde Webseiten.** Die POST-Endpunkte prüften anfangs keine Herkunft. Jede Webseite hätte dem
  lokalen Agenten Aufgaben schicken können. Jetzt gibt es für fremde Herkunft ein 403.
- **Unsichtbares Denken.** Cline schreibt den Denktext ins Feld `reasoning`, nicht in `text`. Bis
  ich das fand, zeigte die App ihn nicht an.
- **Token-Limit.** Endete ein Schritt am Ausgabelimit, galt er als abgebrochen. Jetzt setzt der
  Agent an der Stelle fort, statt von vorn zu beginnen.
- **PowerShell 5.1** kennt kein `&&`. Der Agent ersetzt es durch `;`.
- **Kaltstart.** Ohne vorgeladenes Modell dauerte schon das Laden länger als das Zeitlimit von 120
  Sekunden. Die App meldete „Modell nicht erreichbar“. Das Limit liegt jetzt bei 300 Sekunden.
- **Hängendes Fenster.** Das eingebettete WebView2 von pywebview blieb beim Laden in einer
  Verklemmung hängen. Seit Version 1.15.2 vom 19. November öffnet die App stattdessen Edge oder Chrome im App-Modus.

## Selbst bauen

Die Kommandozeile braucht nur Go ab 1.22, fremde Pakete gibt es keine:

```
winget install GoLang.Go
powershell -ExecutionPolicy Bypass -File cli\build.ps1
```

Die App mit der Oberfläche startet über `Agent-Chat.bat` und ist unter `http://127.0.0.1:8777` erreichbar,
nur vom eigenen Rechner aus.
