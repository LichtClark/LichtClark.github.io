---
titel: RamLaufwerk: Arbeitsspeicher als Laufwerk
datum: 2026-10-12
tags: Windows, C#, WinFsp
link: https://git.clarkie.de/dasho/ramlaufwerk
linktext: Repo ansehen
projekt: ramlaufwerk
---
RamLaufwerk ist eine Tray-App für Windows, die einen Teil des Arbeitsspeichers als Laufwerk
bereitstellt. Lesen und Schreiben gehen dort so schnell wie der RAM.

<!-- mehr -->

Das Laufwerk entsteht über WinFsp, einen signierten Dateisystemtreiber für Windows. Der Speicher
wird entweder fest reserviert oder wächst mit dem Inhalt. Weil ein RAM-Laufwerk beim Ausschalten
leer ist, kann RamLaufwerk den Inhalt als Abbild sichern und beim nächsten Start wieder laden.
Es war das erste Projekt mit eigenem Release auf meiner Git-Plattform.
