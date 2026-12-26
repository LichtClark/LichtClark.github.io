---
titel: proj: eine Kommandozeile für alle Projekte
datum: 2026-09-30
geaendert: 2026-12-26
tags: Werkzeug, Python, PowerShell
bild: bilder/2026-09-30-proj-ki-zentrale-aufbau.png
bildtext: Eine Liste, zwei Werkzeuge: proj liest die Registry, die KI-Zentrale baut darauf auf
---
Mit der Zeit sind es so viele Projekte geworden, dass ich nicht mehr wusste, welches wie
gestartet wird. `proj` ist eine Kommandozeile, die alle kennt: starten, stoppen, Status zeigen.
Die KI-Zentrale baut darauf auf und schaltet alle KI-Apps mit einem Befehl an oder aus.

<!-- mehr -->

## Eine Liste statt Gedächtnis

Herzstück ist `projects.json`, inzwischen mit 29 Einträgen. Jeder Eintrag beschreibt drei Dinge:
wie das Projekt startet, wie es stoppt und woran man erkennt, dass es läuft. Für jedes gibt es
eine feste Auswahl.

| Feld | Arten |
|---|---|
| Start | script, command, open-url, open-file, none |
| Stopp | script, command, kill-port, kill-process, none |
| Status | port, url, process, tunnel, vm, none |

Ein neues Projekt ist ein neuer Eintrag, kein neuer Code. `proj.ps1` hat 533 Zeilen und kennt die
Befehle `list`, `status`, `start`, `stop`, `restart`, `run`, `open`, `logs` und `info`. Als ID
reicht ein eindeutiger Anfang, ich muss also nicht den ganzen Namen tippen.

![Ausgabe von proj list mit dreizehn Projekten](bilder/2026-09-30-proj-ki-zentrale-liste.png "proj list mit einer gekürzten Liste, nur öffentliche Projekte")

Die Ausgabe oben stammt aus einem echten Lauf, allerdings mit einer gekürzten Kopie der Liste.
„Tool“ heißt: ein Werkzeug ohne Dauerbetrieb, das nur bei Bedarf läuft.

## So sieht ein Eintrag aus

Ein Webprojekt mit `npm` braucht nur diese Zeilen. Danach kennt `proj` es mit allen Befehlen:

```
{
  "id": "mein-projekt",
  "name": "Mein Projekt",
  "category": "service",
  "desc": "Kurzbeschreibung",
  "root": "C:\\Projekte\\MeinProjekt",
  "start":  { "available": true, "kind": "command", "run": "npm run dev", "background": true, "admin": false },
  "stop":   { "available": true, "kind": "kill-port", "run": "5000" },
  "status": { "kind": "port", "host": "127.0.0.1", "port": 5000, "url": "http://localhost:5000" },
  "ports": [5000]
}
```

Im Alltag tippe ich dann nur noch:

```
proj                     Übersicht
proj start autobeat      starten
proj status              was läuft gerade?
proj stop cam            stoppen
proj logs autobeat       Protokoll ansehen
```

Zum Testen einer anderen Liste gibt es eine Umgebungsvariable. So entstand auch das Bild oben, ohne
die echte Liste anzufassen:

```
set PROJ_REGISTRY=C:\pfad\zu\andere-projects.json
proj list
```

## Stolpersteine in PowerShell

- **Leerzeichen im Namen.** Eine Startdatei wie `AUTOBEAT ACE starten.bat` lässt sich weder mit
  `cmd /c "name.bat"` noch in Anführungszeichen aus einer Batch-Zeile starten, weil `cmd` die
  Anführungszeichen verschluckt oder verdoppelt. `proj` schreibt deshalb eine kurze temporäre
  `.cmd` mit `call "<absoluter Pfad>"` und startet die.
- **Reservierte Namen.** `$host` und `$pid` sind automatische Variablen von PowerShell und nur
  lesbar. Die Engine nennt ihre Variablen deshalb `$addr` und `$owner`.
- **Server mit Neulader.** Bei Entwicklungsservern wie Flask mit `debug=True` oder `next dev`
  lauscht ein Kindprozess am Port. Beendet man nur ihn, startet der Elternprozess ihn neu.
  `proj stop` beendet deshalb den ganzen Prozessbaum, klettert eine Ebene zum gleichnamigen
  Elternprozess hinauf und wiederholt das, bis der Port frei ist.

Wer an einem Port lauscht und zu welchem Elternprozess er gehört, zeigen in PowerShell drei Zeilen. Der
Port ist hier als Beispiel 5000:

```
$owner = (Get-NetTCPConnection -LocalPort 5000 -State Listen).OwningProcess
Get-CimInstance Win32_Process -Filter "ProcessId=$owner" | Select-Object Name, ParentProcessId, CommandLine
taskkill /PID $owner /T /F
```

`/T` nimmt die Kindprozesse mit, aber nicht den Elternprozess. Deshalb der Schritt nach oben.

## Die KI-Zentrale

Am selben Tag kam die KI-Zentrale dazu. Die Idee war einfach: alle lokalen KI-Apps
mit einem Befehl an- und ausschalten, ausdrücklich auch den Autostart. `ki.ps1` hat 397
Zeilen und liest dieselbe Liste wie `proj`.

```
ki                          interaktives Menü
ki status                   Apps und Autostart auf einen Blick
ki an   <id|all>            einschalten
ki aus  <id|all>            ausschalten
ki autostart an  <id|all>   Autostart einschalten
ki autostart aus <id|all>   Autostart ausschalten
```

`ki an all` startet bewusst nur die leichten Apps. Schwergewichte, die die Grafikkarte oder eine
virtuelle Maschine brauchen, starte ich einzeln oder mit `-Force`. Ausschalten mit `all` beendet
dagegen alles.

## Autostart ohne Adminrechte

Mein erster Ansatz war die Aufgabenplanung mit `schtasks`. Dafür verlangte Windows Adminrechte.
Jetzt legt die KI-Zentrale für jeden Eintrag eine kleine `.cmd` in den Autostart-Ordner des
Benutzers. Einschalten heißt Datei anlegen, ausschalten heißt Datei löschen. Das ist sichtbar,
leicht zu prüfen und braucht keine Rechte.

Eine letzte Falle: Ich hatte eine Hilfsfunktion `H` genannt. PowerShell unterscheidet nicht nach
Groß- und Kleinschreibung, und `h` ist schon ein Alias für `Get-History`. Aliasse gehen vor, also
heißt sie jetzt `Hd`.

Den Autostart-Ordner öffnet man am schnellsten über Windows-Taste und R mit `shell:startup`. Dort liegt
je App eine Datei nach dem Muster `KI-Zentrale - <id>.cmd`. Wer sehen will, was beim Anmelden startet,
sieht es dort auf einen Blick.
