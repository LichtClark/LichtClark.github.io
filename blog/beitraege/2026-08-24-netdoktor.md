---
titel: NetDoktor: wenn das Netz kurz weg ist
datum: 2026-08-24
geaendert: 2026-12-26
tags: Netzwerk, PowerShell, Windows
bild: bilder/2026-08-24-netdoktor-banner.png
bildtext: NetDoktor sucht die kurzen Aussetzer, die beim Nachsehen schon wieder vorbei sind
link: https://git.clarkie.de/dasho/netdoktor
linktext: Repo ansehen
privat: ja
---
Netzwerkaussetzer von wenigen Sekunden sind schwer zu fassen: Wenn man nachsieht, ist alles
wieder da. NetDoktor ist ein PowerShell-Skript, das solche Aussetzer aufspürt, die Ursache im
Klartext erklärt und auf Wunsch behebt. Jede Änderung lässt sich zurücknehmen.

<!-- mehr -->

## Ein Skript, keine Installation

NetDoktor ist eine einzige `.ps1`-Datei mit knapp 2000 Zeilen, dazu eine `.cmd` zum
Doppelklicken. Es läuft mit der PowerShell 5.1, die in Windows schon steckt.

| Befehl | macht |
|---|---|
| `check` | alle Prüfungen als Ampel, mit Ist, Soll und Begründung |
| `fix` | behebt die Befunde, vorher wird gesichert |
| `undo` | stellt eine Sicherung wieder her |
| `monitor` | misst live und schreibt jeden Aussetzer in eine CSV |
| `report` | fasst alles in einem HTML-Bericht zusammen |
| `list` | zeigt alle Prüfungen mit ihrer ID |

`check`, `monitor`, `report` und `list` brauchen keine Adminrechte. `fix` und `undo` fragen
selbst per UAC nach. Vor jeder Änderung schreibt NetDoktor den alten Zustand als JSON weg. Mit
`-Only` und `-Skip` lassen sich Prüfungen per ID auswählen, Platzhalter wie `PWR-*` gehen auch.

![Ausgabe von netdoktor list mit allen Prüfungen](bilder/2026-08-24-netdoktor-pruefungen.png "Die Prüfungen nach Kategorie, echte Ausgabe von netdoktor list")

## Drei Klassiker

Die Aussetzer, die ich bisher gesehen habe, gingen fast immer auf eins von drei Dingen zurück:

- **Metrik:** Ein getrennter Adapter hat eine bessere Metrik als der aktive. Windows schaltet
  die Standardroute zwischendurch um, und für einen Moment geht nichts mehr raus.
- **Energiesparen der Netzwerkkarte:** Green Ethernet, EEE, Gigabit Lite oder Power Saving Mode
  bei Realtek-Karten. Sie handeln den Link neu aus, und das kostet Sekunden.
- **Port-Leck:** Ein Hintergrunddienst öffnet UDP-Ports und gibt sie nicht zurück. Ist der
  kurzlebige Portbereich erschöpft, scheitern neue Verbindungen. Bei mir war es ein Dienst eines
  Mainboard-Herstellers. Auf manuellen Start gestellt, fiel die Zahl seiner UDP-Endpunkte von
  188 auf 50.

Bei mir kamen die ersten beiden zusammen. `monitor` hilft beim Auseinanderhalten: Es markiert
Link-Wechsel mit `L` und Routen-Wechsel mit `R`. So sieht man, ob die Karte den Link verliert
oder Windows nur umleitet.

## Selbst nachsehen, auch ohne NetDoktor

Alle drei Klassiker lassen sich mit Bordmitteln prüfen. Zuerst die Metrik. Hier zählt, ob ein Adapter
mit dem Status `Disconnected` eine kleinere Zahl hat als der aktive:

```
Get-NetIPInterface -AddressFamily IPv4 | Sort-Object InterfaceMetric |
    Format-Table InterfaceAlias, InterfaceMetric, ConnectionState
Get-NetRoute -DestinationPrefix 0.0.0.0/0
```

Behoben wird es, indem der unbenutzte Adapter eine sehr schlechte Metrik bekommt und der aktive eine
gute. Genau diese zwei Zeilen führt auch NetDoktor aus, mit den passenden Namen:

```
Set-NetIPInterface -InterfaceAlias "WLAN" -InterfaceMetric 9999
Set-NetIPInterface -InterfaceAlias "Ethernet" -InterfaceMetric 10
```

Zurück geht es mit `-AutomaticMetric Enabled`. Die Stromsparfunktionen der Karte zeigt der nächste
Befehl. Die Bezeichnungen hängen vom Treiber ab, gesucht sind Einträge wie Green Ethernet oder EEE:

```
Get-NetAdapterAdvancedProperty -Name "Ethernet"
```

Und so sieht man, welcher Prozess die meisten UDP-Ports hält:

```
Get-NetUDPEndpoint | Group-Object OwningProcess | Sort-Object Count -Descending |
    Select-Object -First 5 Count, Name
```

Die Spalte `Name` ist die Prozessnummer. Mit `Get-Process -Id <Nummer>` wird daraus ein Programmname.

## NetDoktor im Einsatz

Der übliche Ablauf ist: nachsehen, trocken durchspielen, einzeln beheben.

```
netdoktor                          Diagnose, ändert nichts
netdoktor fix -DryRun              nur zeigen, was passieren würde
netdoktor fix -Only NET-METRIC     nur einen Befund beheben
netdoktor undo                     letzte Änderung zurücknehmen
netdoktor check -Json > funde.json
netdoktor monitor -Duration 3600 -Target 192.168.1.1,8.8.8.8
```

Zwei Ziele bei `monitor` sind Absicht: der eigene Router und ein Server im Internet. Fallen beide aus,
liegt es am PC, am Kabel oder am Router. Fällt nur das zweite aus, liegt das Problem dahinter.

## Wenn das Kabel unschuldig ist

Ein Fall ließ sich nur durch Messen klären. Ein Port verlor immer wieder den Link, aber nur bei
Gigabit. Ich habe denselben Kabelweg dreimal gemessen:

![Balken für Link-Abrisse, Verlust und Sendefehler an zwei Ports](bilder/2026-08-24-netdoktor-portvergleich.png "Drei Messungen mit demselben Kabel")

Bei 100 Mbit/s laufen nur zwei der vier Aderpaare, bei Gigabit alle vier. Das Flattern begann
genau beim Hochschalten. Am zweiten Port lief dasselbe Kabel mit Gigabit fehlerfrei. Damit war
das Kabel aus dem Spiel. Bemerkenswert: Weder Treiber noch Windows haben etwas protokolliert. Das
Ereignisprotokoll blieb leer, nur der Fehlerzähler des Treibers stieg.

## Der Metrik-Wächter

Am 24.08. kam ein Wächter dazu. Die korrigierte Metrik war mehrfach wieder verschwunden: gesetzt
am 30.07., weg am 05.08., erneut gesetzt am 07.08., wieder weg am 24.08. Was sie zurückstellt,
habe ich nie herausgefunden. Jetzt prüft eine geplante Aufgabe alle zehn Minuten und beim
Systemstart nach und korrigiert sie. Beim Einrichten prüft NetDoktor, ob die Aufgabe wirklich
läuft: mit einem Testlauf und einer Probe, ob sie auch wirkt.

## Fallen in PowerShell 5.1

- Ohne UTF-8-BOM liest PowerShell 5.1 die Umlaute im Skript falsch.
- `powershell -File netdoktor.ps1 -Only A,B` übergibt `A,B` als einen einzigen String. Das Skript
  muss selbst trennen.
- `netsh` und `powercfg` antworten je nach System deutsch oder englisch. Die Auswertung braucht
  Muster für beide Sprachen.
- Ein unbegrenztes Wiederholungsintervall sprengt das XML der geplanten Aufgabe. Die Dauer ganz
  wegzulassen löst das.
- `Register-ScheduledTask | Out-Null` hat einen Fehlschlag verschluckt. Seitdem gibt es keine
  Erfolgsmeldung mehr, ohne vorher nachzusehen.

Version 1.0.0 entstand am 30.07.2026. Mit 1.0.1 kam NetDoktor am 02.11. aufgeräumt ins Repo.
