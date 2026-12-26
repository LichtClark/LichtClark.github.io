---
titel: Nachrüster: was Windows fehlt
datum: 2026-11-13
geaendert: 2026-12-26
tags: Windows, C#, .NET
bild: bilder/2026-11-13-nachruester-ton.png
bildtext: Die Seite Ton: jedes angekreuzte Gerät spielt mit, je Gerät mit eigener Verzögerung und Lautstärke
link: https://git.clarkie.de/dasho/nachruester
linktext: Repo ansehen
privat: ja
---
Der Nachrüster ist eine einzige EXE für Dinge, die Windows nicht kann: Ton auf mehreren Geräten
zugleich, mehrere Mikrofone mischen, USB-Laufwerke sicher auswerfen und herausfinden, welches
Programm das Auswerfen blockiert. Am schwierigsten war, drei Lautsprecher in denselben Takt zu
bringen.

<!-- mehr -->

## Sieben Seiten

Angefangen hat es am 13. November mit vier Seiten, bis zum 19. November waren es sieben.

| Seite | Was sie macht |
|---|---|
| Ton | spielt den Windows-Ton auf beliebig vielen Ausgaben, je Gerät mit Verzögerung und Lautstärke |
| Mikrofone | mischt mehrere Aufnahmegeräte auf ein Ausgabegerät |
| Netzwerk | lokaler Proxy (SOCKS5, SOCKS4a, HTTP), der jede Verbindung an einen gewählten Netzwerkadapter bindet |
| Bildschirm | Helligkeit und Kontrast direkt am Monitor, dazu ein Abendmodus |
| USB | Laufwerke auswerfen und zeigen, wer sie blockiert |
| Updates | Windows-Updates suchen und installieren |
| Energie | PowerPilot, als Baustein eingebaut |

PowerPilot ist dabei nicht kopiert. Das Bauskript kompiliert dessen Quelltext einfach mit, und ein
gemeinsamer Mutex verhindert, dass zwei PowerPilots gleichzeitig laufen.

## Drei Lautsprecher, ein Takt

Ton auf mehreren Ausgaben klingt einfach, bis man es hört. Mein Aufbau: die Sound Blaster am Kabel,
dazu zwei Bluetooth-Lautsprecher von EDIFIER und JBL. Bluetooth kommt deutlich später an als Kabel.
Gemessen waren es 59, 303 und 315 Millisekunden, also ein Versatz von 256 ms und damit ein klares
Echo.

![Laufzeiten vor und nach dem Einmessen](bilder/2026-11-13-nachruester-einmessen.png "Gemessene Laufzeiten vorher und die eingestellten Verzögerungen nach dem Einmessen")

Der Synchron-Modus stellt den Windows-Standard auf ein stilles Gerät und verteilt den Ton von dort
auf alle gewählten Ausgaben. Zum Einmessen spielt der Nachrüster über jedes Gerät einen Chirp,
also einen Ton mit gleitender Frequenz. Ein Mikrofon nimmt ihn auf, und eine Kreuzkorrelation
findet die genaue Laufzeit. Daraus setzt das Programm die Verzögerungen: EDIFIER
0 ms, JBL 14 ms, Sound Blaster 228 ms.

Danach kamen alle drei zwischen 329 und 336 ms an. Weil jedes Gerät seine eigene Uhr hat, laufen
sie mit der Zeit trotzdem auseinander. Eine Feinregelung streckt oder staucht den Ton deshalb um
höchstens 0,4 Prozent und hält die Abweichung unter einer Millisekunde.

## Wer blockiert den Stick?

![Dialog mit den Programmen, die ein Laufwerk festhalten](bilder/2026-11-13-nachruester-blockiert.png "Lässt sich ein Laufwerk nicht auswerfen, zeigt der Nachrüster, wer es festhält")

Ausgeworfen wird mit `CM_Request_Device_Eject`. Lehnt Windows ab, liest der
Nachrüster die Handle-Tabelle des Systems über `NtQuerySystemInformation` und zeigt, welche
Programme noch Dateien oder Ordner auf dem Laufwerk offen haben. Angekreuzte werden beendet, erst
höflich, nach drei Sekunden hart. Adminaufgaben erledigt dieselbe EXE als Helfer mit erhöhten
Rechten. Das Programm selbst läuft ohne.

## Helligkeit am Monitor

Statt mit einem Software-Filter stellt der Nachrüster Helligkeit und Kontrast per DDC/CI direkt am
Monitor ein (VCP-Codes `0x10` und `0x12`), am Laptop über WMI. Für den Abendmodus
wollte ich auch die Farbtemperatur am Monitor senken. Mein AOC ignoriert die Farb-Codes aber. Die
Wärme kommt deshalb über `SetDeviceGammaRamp` aus der Grafikkarte.

Welche Codes ein Monitor versteht, ist von Modell zu Modell verschieden. Die wichtigsten:

| VCP-Code | Bedeutung |
|---|---|
| `0x10` | Helligkeit |
| `0x12` | Kontrast |
| `0x14` | Farbvorwahl |
| `0x16`, `0x18`, `0x1A` | Verstärkung Rot, Grün, Blau |
| `0x60` | Eingang wählen |

Unter Linux lässt sich dasselbe mit ddcutil ausprobieren, ganz ohne eigenes Programm:

```
ddcutil detect
ddcutil getvcp 10
ddcutil setvcp 10 60
```

## Fallen

- `Application.DoEvents()` wirft den SynchronizationContext von WinForms weg. Ein `await` landet
  danach auf einem fremden Thread.
- Ein TableLayoutPanel mit einer Zeile ohne RowStyle lässt ein Panel mit Standardhöhe 100 die
  Zeilenhöhe bestimmen, und der Inhalt rutscht aus der Karte.
- Eine ListView mit dunklem Thema malt Spaltenlinien in den leeren Bereich. Ich übermale sie nach
  `WM_PAINT`.
- Die Windows-Update-Schnittstelle meldet bei Sammelupdates eine Fantasiegröße von 90 GB als
  `MaxDownloadSize`. Brauchbar ist nur `MinDownloadSize`.
- Das schmale Leerzeichen U+202F fehlt in Cascadia Mono.

## Gebaut

C# auf dem .NET Framework 4.8, das in Windows ohnehin steckt, 6 542 Zeilen, keine Installation.
Zum Prüfen ohne Nebenwirkungen gibt es `--diag` für einzelne Bereiche, `--trocken` und `--bilder`,
das alle Seiten als PNG rendert. Daher stammen auch die Bildschirmfotos hier.

Die Prüfaufrufe schreiben ihr Ergebnis in eine Textdatei, weil ein Fensterprogramm keine Konsole hat:

```
.\build.ps1
Nachruester.exe --trocken
Nachruester.exe --bilder D:\Temp\bilder
Nachruester.exe --diag ton ton.txt
Nachruester.exe --diag usb usb.txt
Nachruester.exe --diag blockierer E blockierer.txt        wer hält Laufwerk E: fest?
Nachruester.exe --diag vcp 10 vcp.txt                     Helligkeit am Monitor lesen
```

Wer nur einmal wissen will, wer eine Datei festhält, braucht dafür kein eigenes Programm. Der
Ressourcenmonitor (`resmon`) hat unter „CPU“ eine Suche nach zugeordneten Handles. Dort `E:\` eintippen,
und die Schuldigen stehen in der Liste.
