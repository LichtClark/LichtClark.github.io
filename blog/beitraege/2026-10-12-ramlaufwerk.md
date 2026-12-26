---
titel: RamLaufwerk: Arbeitsspeicher als Laufwerk
datum: 2026-10-12
geaendert: 2026-12-26
tags: Windows, C#, WinFsp
bild: bilder/2026-10-12-ramlaufwerk-aufbau.png
bildtext: Vom Explorer bis in den Arbeitsspeicher: jede Dateianfrage geht durch WinFsp in mein Programm
link: https://git.clarkie.de/dasho/ramlaufwerk
linktext: Repo ansehen
projekt: ramlaufwerk
---
RamLaufwerk ist eine Tray-App für Windows, die einen Teil des Arbeitsspeichers als Laufwerk
bereitstellt, standardmäßig als R:. Große Dateien lesen sich dort mit 7,7 GB/s. Bei vielen kleinen
Dateien gewinnt trotzdem die SSD, und das hat einen einfachen Grund.

<!-- mehr -->

## Warum WinFsp

Ein Laufwerk braucht unter Windows einen Dateisystemtreiber im Kernel. Eigene Kerneltreiber laufen
aber nur mit einer Signatur von Microsoft. Deshalb setzt RamLaufwerk auf WinFsp 2.1, einen
signierten Treiber, der jede Dateianfrage an ein Programm im Benutzermodus weiterreicht. Das
eigentliche Dateisystem schreibe ich dann in C# auf dem .NET Framework 4.8. Der Quelltext hat
5 814 Zeilen.

Das Dateisystem selbst ist ein Baum mit einem Verzeichnis je Ordner. Es kennt auch Datenströme und
Junctions.

## Speicher in Blöcken

Darunter liegt ein BlockPool. Er holt sich Speicher per `VirtualAlloc` und verteilt ihn in
4-KB-Seiten, gebündelt in 2-MB-Blöcken. Es gibt zwei Arten, den Speicher zu reservieren:

- **Fest:** Die ganze Größe wird beim Einbinden belegt und einmal angefasst. Auf Wunsch sperrt
  `VirtualLock` sie gegen Auslagern.
- **Dynamisch:** Ein 2-MB-Block wird erst belegt, wenn er gebraucht wird, und wieder freigegeben,
  sobald keine Seite darin mehr benutzt ist.

## Sichern, bevor es weg ist

Ein RAM-Laufwerk ist nach Auswerfen, Absturz oder Stromausfall leer. RamLaufwerk kann den Inhalt
deshalb als Abbild sichern: beim Beenden, beim Herunterfahren oder alle N Minuten. Beim nächsten
Einbinden lädt es das Abbild wieder. Das Format `*.rlw` ist ein eigenes, Kopf und Ende tragen die
Kennungen `RLWABB02` und `RLWENDE!`.

Eine Regel war mir wichtig: Das automatische Sichern überschreibt nie ein Abbild mit Dateien durch
ein leeres Laufwerk. Das passiert sonst leicht, wenn man einmal ohne Laden eingebunden hat. „Jetzt
sichern“ von Hand sichert immer.

## Drei Fallen

**Gelöschte Dateien blieben im Speicher.** Ich wollte den Platz beim `Close` freigeben. Der
Windows-Cache verzögert dieses `Close` aber um Sekunden. Jetzt zähle ich die offenen Handles mit
und gebe den Platz beim letzten `Cleanup` frei. Damit WinFsp jedes `Cleanup` meldet, steht
`PostCleanupWhenModifiedOnly` auf `false`.

**Der Cache vor dem Sichern.** Mit `FileInfoTimeout = -1` liegen frisch geschriebene Daten noch
im Cache von Windows. Vor dem Sichern muss der Cache also geleert werden. Das ganze Laufwerk als
`\\.\R:` zu öffnen braucht Adminrechte. Es reicht aber, das Wurzelverzeichnis `R:\` mit
`BACKUP_SEMANTICS` zu öffnen und `FlushFileBuffers` aufzurufen. Das leert den Cache des ganzen
Laufwerks.

**Unsichtbar für Admin-Programme.** Ohne Adminrechte eingebunden ist das Laufwerk nur in der
eigenen Anmeldesitzung sichtbar. Eine Konsole, die als Administrator läuft, sieht R: unter
Umständen nicht.

Der Aufruf, der den Cache leert, sieht in C# so aus. Der Trick steckt im Flag `0x02000000`, das ist
`FILE_FLAG_BACKUP_SEMANTICS`. Ohne es lässt sich ein Verzeichnis gar nicht öffnen:

```
foreach (var ziel in new[] { @"R:\", @"\\.\R:" })
    using (var h = CreateFileW(ziel, 0xC0000000, 7, IntPtr.Zero, 3, 0x02000000, IntPtr.Zero))
        if (!h.IsInvalid && FlushFileBuffers(h)) return true;
return false;
```

Zuerst kommt der Weg ohne Adminrechte, der andere ist nur die Reserve.

## Gemessen

![Balken für Lesen, Schreiben und kleine Dateien](bilder/2026-10-12-ramlaufwerk-messwerte.png "Messwerte mit 4 GB fest reserviertem Speicher")

Mit 4 GB fest reserviert schreibt RamLaufwerk 3,6 GB/s und liest 7,7 GB/s. Das Einbinden dauert
0,4 Sekunden. Beim Anlegen kleiner Dateien schafft es etwa 2 200 pro Sekunde, NTFS auf meiner SSD
etwa 6 000. Jede Anfrage muss einmal vom Treiber in den Benutzermodus und zurück, und diese
Umwege kosten mehr, als der schnellere Speicher spart. Es lohnt sich also vor allem für große
Dateien.

Der Selbsttest prüft den Kern mit 21 Fällen über echte Windows-Dateizugriffe. RamLaufwerk war mein
erstes Projekt mit eigenem Release auf meiner Git-Plattform.

## Bauen und bedienen

Gebaut wird mit einem Skript, das nur das .NET Framework und eine installierte WinFsp braucht:

```
winget install WinFsp.WinFsp
powershell -ExecutionPolicy Bypass -File build.ps1
```

Die App kennt eine Handvoll Schalter. Damit lässt sie sich auch aus einer Aufgabe oder einem Skript
steuern:

```
RamLaufwerk.exe --minimiert      startet nur im Infobereich
RamLaufwerk.exe --einbinden      Laufwerk anlegen
RamLaufwerk.exe --auswerfen      sichern, falls eingestellt, und auswerfen
RamLaufwerk.exe --beenden
```

Beim Selbsttest gab es eine kleine Überraschung. Die EXE ist ein Fensterprogramm, deshalb wartet die
Konsole nicht auf ihr Ende. Wer den Rückgabewert haben will, muss das Warten ausdrücklich verlangen:

```
$p = Start-Process .\RamLaufwerk.exe --selbsttest -Wait -PassThru
$p.ExitCode
```

In der alten Eingabeaufforderung heißt es `start /wait RamLaufwerk.exe --selbsttest`.

Wie schnell das eigene Laufwerk ist, lässt sich mit einem Windows-Werkzeug nachmessen. `winsat` braucht
eine Konsole mit Adminrechten. Sieht die das Laufwerk nicht, ist das die dritte Falle von oben:

```
winsat disk -seq -read -drive r
```

Sinnvoll ist so ein Laufwerk für Zwischendateien, die nach der Arbeit weg dürfen, etwa entpackte Archive
oder Videoschnitt. Den Ordner für temporäre Dateien stellt man für die laufende Konsole so um:

```
$env:TEMP = "R:\Temp"; $env:TMP = $env:TEMP
New-Item -ItemType Directory -Force $env:TEMP
```
