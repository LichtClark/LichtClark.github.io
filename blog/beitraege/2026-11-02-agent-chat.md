---
titel: Agent Chat: ein Coding-Agent, der zu Hause bleibt
datum: 2026-11-02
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
