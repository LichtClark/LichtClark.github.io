---
titel: StickRetter: Daten von kaputten USB-Sticks
datum: 2026-11-12
tags: Werkzeug, Go
link: https://git.clarkie.de/dasho/stickretter
linktext: Repo ansehen
privat: ja
---
Ein USB-Stick meldete beim Kopieren CRC-Fehler, also Daten, die nicht mehr so zurückkommen, wie
sie geschrieben wurden. StickRetter rettet, was noch zu lesen ist, und repariert den Stick, soweit
Software das kann.

<!-- mehr -->

Beim ersten Einsatz an einem 32-GB-Stick fanden sich 714 Blöcke mit Lesefehlern; verloren ging am
Ende ein einziges Kilobyte. Die erste Fassung war ein PowerShell-Skript, noch am selben Tag habe
ich sie in Go neu geschrieben, ohne fremde Bibliotheken. Das Programm läuft unter Windows und
Linux, die Oberfläche öffnet sich im Browser.
