---
titel: Meshtastic: Wenn die richtige PIN falsch ist
datum: 2026-12-24
geaendert: 2026-12-26
tags: Funk, Meshtastic, Fehlersuche
bild: bilder/2026-12-24-meshtastic-kopplung-ablauf.png
bildtext: Warum die Kopplung nach einem USB-Befehl scheitert und was hilft
---
Seit Heiligabend habe ich einen Meshtastic-Knoten: einen Elecrow ThinkNode M6 mit Solarzelle.
Meshtastic verschickt kurze Textnachrichten per LoRa-Funk von Gerät zu Gerät, ohne Internet und
ohne Mobilfunk. Eingerichtet war er schnell. Nur das Handy wollte sich nicht koppeln und hielt die
richtige PIN für falsch.

<!-- mehr -->

## Knoten oder Repeater?

Die erste Frage beim Einrichten war die Rolle. Ich wollte den Knoten selbst benutzen, und er sollte
fremde Nachrichten weiterreichen. Dafür muss man sich nicht entscheiden: Die normale Rolle
`CLIENT` macht beides. `ROUTER` ist für Knoten an besonders guten Standorten gedacht, für ein Gerät
im eigenen Gebrauch passt sie schlechter.

Der Rest ist Standard: Region `EU_868`, Voreinstellung `LongFast`. Statt der vorgegebenen PIN
123456 vergibt der Knoten bei jeder Kopplung eine zufällige.

## Einrichten über USB

Das Kommandozeilenwerkzeug kommt in eine eigene Python-Umgebung, warum, steht unten bei den Fallen:

```
python -m venv meshtastic-env
meshtastic-env\Scripts\activate
pip install meshtastic
```

Der erste Befehl fragt nur ab. Danach kommen Region, Name und die übrigen Werte:

```
meshtastic --port COM4 --info
meshtastic --port COM4 --set lora.region EU_868
meshtastic --port COM4 --set-owner "Mein Knoten"
meshtastic --port COM4 --set position.gps_mode ENABLED --set position.gps_update_interval 900
```

Ohne Region sendet der Knoten gar nicht. `EU_868` sorgt dafür, dass er sich an das europäische Band und
dessen Sendezeit hält. Die Position gehört überlegt, denn wer sie im öffentlichen Kanal teilt, teilt sie
mit allen. Wie genau sie ist, lässt sich je Kanal begrenzen, `13` steht für wenige Kilometer:

```
meshtastic --port COM4 --ch-index 0 --ch-set module_settings.position_precision 13
```

Zum Schluss eine Sicherung aller Einstellungen. In der Datei stehen auch die Schlüssel des Knotens, sie
gehört also nicht in ein öffentliches Repo:

```
meshtastic --port COM4 --export-config > knoten.yaml
```

## Der Fehler

Das Handy fand den Knoten, fragte nach der PIN, und der Dialog verschwand sofort wieder:
„PIN oder Passkey falsch“. Im Protokoll des Handys stand etwas anderes:

```
REMOTE_USER_TERMINATED_CONNECTION (0x13)
```

Nicht das Handy lehnte ab, sondern der Knoten legte auf, bevor eine PIN überhaupt zählen konnte.

Unter Android liest man dieses Protokoll am PC mit `adb` mit, während man die Kopplung versucht:

```
adb logcat | grep -iE "smp|bond|pairing|TERMINATED"
```

In PowerShell steht statt `grep` ein `Select-String "smp|bond|pairing|TERMINATED"`.

## Die Ursache

Schuld war mein USB-Kabel, genauer: das, was ich darüber geschickt hatte. Nach allem, was ich im
Quelltext der Firmware nachvollziehen konnte, läuft es auf dem nRF52-Chip so ab:

1. Jeder Befehl über USB schaltet Bluetooth für die Dauer der Sitzung ab.
2. Beim Abschalten hängt die Firmware einen Notriegel ein, der jede Kopplung sofort trennt.
3. Nach der Sitzung geht Bluetooth wieder an, der Riegel bleibt aber drin.

Der Knoten ist danach sichtbar und wirkt gesund, nur koppeln lässt er sich nicht. Wer beim Suchen
zwischendurch per USB die Einstellungen prüft, löst den Fehler jedes Mal neu aus. Genau das hatte
ich getan.

## Die Lösung

Nach dem letzten USB-Befehl neu starten und dann die Finger vom Kabel lassen, bis die Kopplung
steht:

```
meshtastic --port COM4 --reboot
```

`COM4` ist der Anschluss an meinem PC, bei anderen heißt er anders. Danach klappte die Kopplung.
Beobachtet habe ich das mit der stabilen Firmware 2.7.26, die an dem Tag aktuell war. Spätere
Fassungen verhalten sich vielleicht schon anders.

## Noch zwei Fallen

- **Firmware aufspielen:** Im Update-Modus meldet sich der Knoten als USB-Laufwerk, und die neue
  Firmware wird einfach daraufkopiert. Vorher auf den Namen des Laufwerks schauen, nicht auf den
  Buchstaben: Bei mir bekam er einen, den sonst eine Backup-Platte hat.
- **Python-Pakete:** Das Kommandozeilenwerkzeug `meshtastic` bringt eine neue Fassung von
  `packaging` mit. Bei mir passte danach ein anderes Projekt nicht mehr dazu. In einer eigenen
  virtuellen Umgebung passiert das nicht.

## Firmware Schritt für Schritt

```
meshtastic --port COM4 --export-config > vorher.yaml
meshtastic --port COM4 --enter-dfu
```

Nach dem zweiten Befehl erscheint ein Laufwerk mit dem Namen des Geräts, bei mir `ThinkNodeM6`. Diese Zeile
zeigt in PowerShell, welchen Buchstaben es bekommen hat:

```
Get-Volume | Where-Object FileSystemLabel -like "ThinkNode*"
```

Dorthin kommt die passende `.uf2`-Datei für genau dieses Modell. Der Knoten startet danach von selbst neu,
das Laufwerk verschwindet, und Windows beschwert sich unter Umständen darüber. Das ist in Ordnung. Meine
Einstellungen waren danach noch da. Ob die neue Fassung läuft, sagt wieder `--info`, und danach gehört ein
`--reboot` dazu, sonst schlägt die Falle von oben gleich wieder zu.
