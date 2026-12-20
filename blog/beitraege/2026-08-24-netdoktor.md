---
titel: NetDoktor: wenn das Netz kurz weg ist
datum: 2026-08-24
tags: Netzwerk, PowerShell, Windows
link: https://git.clarkie.de/dasho/netdoktor
linktext: Repo ansehen
privat: ja
---
Netzwerkaussetzer von wenigen Sekunden sind schwer zu fassen: Wenn man nachsieht, ist alles
wieder da. NetDoktor ist ein PowerShell-Werkzeug, das solche Aussetzer aufspürt, im Klartext
erklärt und auf Wunsch behebt.

<!-- mehr -->

Es prüft Netzwerkkarte, Energiesparfunktionen, Routen und Metriken und schreibt mit, wann die
Verbindung weg war. Die Befehle heißen `check`, `fix`, `undo`, `monitor` und `report`; jede
Änderung lässt sich zurücknehmen. Bei mir war es eine Mischung aus einer Energiesparfunktion der
Netzwerkkarte und einer zweiten Verbindung, die Windows zwischendurch bevorzugte.
