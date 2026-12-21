---
titel: StickRetter: Daten von kaputten USB-Sticks
datum: 2026-11-12
tags: Werkzeug, Go
bild: bilder/2026-11-12-stickretter-karte.png
bildtext: Die Karte in der Oberfläche: ein Kästchen pro MB, gelb sind Stellen mit Lesefehlern, die trotzdem gerettet wurden
link: https://git.clarkie.de/dasho/stickretter
linktext: Repo ansehen
privat: ja
---
Ein USB-Stick meldete beim Kopieren CRC-Fehler, also Daten, die nicht mehr so zurückkommen, wie
sie geschrieben wurden. StickRetter rettet, was noch zu lesen ist, und repariert den Stick, soweit
Software das kann. Beim ersten Einsatz ging am Ende ein einziges Kilobyte verloren.

<!-- mehr -->

## Was CRC-Fehler bedeuten

Windows bricht das Kopieren mit einem Datenfehler ab, sobald ein Bereich des Sticks nicht sauber
gelesen werden kann. Meist heißt das, dass Flash-Zellen nachlassen. Kaputt ist dabei oft nur ein
kleiner Teil. Der Rest lässt sich lesen, wenn man es geduldig und in kleinen Stücken versucht.

## Fünf Schritte

| Schritt | Was passiert | Ändert den Stick? |
|---|---|---|
| Retten | ganzen Stick in eine Abbilddatei lesen | nein |
| Auspacken | Dateien mit 7-Zip aus dem Abbild holen | nein |
| Reparieren | nur die Blöcke mit Lesefehlern neu schreiben und zurücklesen, dann `chkdsk` oder `fsck` | ja, nach getipptem `JA` |
| Volltest | freien Platz mit Prüfmuster füllen, zurücklesen, wieder löschen | nur freier Platz |
| Neu aufsetzen | alles löschen, partitionieren, formatieren, Volltest | ja, nach getipptem `LÖSCHEN` |

Die ersten beiden Schritte lesen nur. Was den Stick verändert, muss man ausdrücklich eintippen.

## Drei Lesedurchgänge

![Drei Lesedurchgänge und die Schritte danach](bilder/2026-11-12-stickretter-lesen.png "Erst das Gesunde holen, dann immer feiner nachlesen")

Das Retten läuft in drei Durchgängen:

1. Der ganze Stick in Stücken von 1 MB. Ein Lesefehler wird nur notiert, dann geht es weiter. So
   ist das Gesunde schnell gesichert, bevor der Stick vielleicht ganz aufgibt.
2. Nur die notierten Stellen, jetzt in Stücken von 64 KB.
3. Was dann noch fehlt, Sektor für Sektor mit 512 Byte, mit mehreren Versuchen je Sektor. Wie viele,
   stellt `--versuche` ein, Standard sind zwei.

Der Fortschritt wird mitgeschrieben, das Retten lässt sich also fortsetzen. Meldet sich der Stick
mitten im Lesen ab, wartet das Programm, bis er wieder da ist.

## Schutz vor Fehlgriffen

Ein Programm, das Datenträger roh beschreibt, darf sich nicht vertun. StickRetter zeigt deshalb nur
USB-Datenträger an. Alles über 300 GB ist gesperrt, außer man setzt ausdrücklich `--auch-gross`.
Die Oberfläche läuft im Browser, ist aber nur vom eigenen Rechner aus erreichbar und verlangt einen
Sitzungsschlüssel. Unter Windows fragt das Programm nach Adminrechten, denn ohne sie gibt es keinen
Rohzugriff.

## Der erste Einsatz

Beim ersten Einsatz ging es um einen SanDisk-Stick mit 32 GB und FAT32. StickRetter fand 714 Blöcke mit
CRC-Fehlern. Nach dem feinen Nachlesen fehlten am Ende 1 024 Byte, also zwei Sektoren. Reparatur
und Volltest liefen danach ohne Fehler durch.

Ehrlich gesagt: Neu schreiben heilt keinen verbrauchten Speicher. Es bringt den Stick oft wieder
in Ordnung, aber ob er hält, zeigt erst der Volltest.

## Von PowerShell nach Go

Die erste Fassung war ein PowerShell-Skript. Noch am selben Tag habe ich StickRetter in Go neu
geschrieben, nur mit der Standardbibliothek. Es sind 2 451 Zeilen, Version 2.0.0 gibt es für
Windows und Linux, jeweils für amd64 und arm64. Unter Linux braucht es `lsblk` und je nach Schritt
`7z`, `fsck` und `mkfs`. Der Linux-Teil ist an echter Hardware noch nicht getestet.
