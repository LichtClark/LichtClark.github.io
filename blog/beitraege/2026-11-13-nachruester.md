---
titel: Nachrüster: was Windows fehlt
datum: 2026-11-13
tags: Windows, C#, .NET
link: https://git.clarkie.de/dasho/nachruester
linktext: Repo ansehen
privat: ja
---
Der Nachrüster ist eine einzige EXE für Dinge, die Windows nicht kann: Ton auf mehreren Geräten
zugleich, mehrere Mikrofone mischen, USB-Laufwerke sicher auswerfen und herausfinden, welches
Programm das Auswerfen blockiert.

<!-- mehr -->

Auf mehreren Ausgaben gleichzeitig zu spielen klingt einfach, bis man merkt, dass jedes Gerät
eine andere Verzögerung hat. Der Nachrüster misst sie über das Mikrofon ein. Später kamen eine
Seite für die Bildschirmhelligkeit dazu, die direkt am Monitor regelt statt mit einem
Software-Filter, und PowerPilot als eingebauter Baustein. Alles läuft ohne Installation auf dem
.NET, das in Windows ohnehin steckt.
