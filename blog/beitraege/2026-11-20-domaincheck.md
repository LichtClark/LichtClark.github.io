---
titel: DomainCheck: freie Domains finden
datum: 2026-11-20
tags: Werkzeug, Python, RDAP
---
Wer eine Domain sucht, tippt Namen einzeln in Suchmasken. DomainCheck nimmt eine Wortliste und
prüft alle Wörter auf einmal gegen viele Endungen.

<!-- mehr -->

Die Abfrage läuft über RDAP, den Nachfolger von WHOIS, direkt bei den Registrys. Manche bremsen
bei vielen Anfragen, darauf nimmt das Programm Rücksicht. Die Ergebnisse landen als Text- und
CSV-Datei. Preis und Premium-Status freier Domains soll es über die Schnittstelle eines
Registrars anzeigen; dafür fehlt noch ein API-Schlüssel.
