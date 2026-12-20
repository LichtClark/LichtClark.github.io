---
titel: PNETLab-Konsole: ein Klick, ein Terminal
datum: 2026-10-01
tags: Netzwerk, JavaScript, PowerShell
link: https://git.clarkie.de/dasho/pnetlab-konsole
linktext: Repo ansehen
projekt: pnetlab-konsole
---
Ein Klick auf ein Gerät in PNETLab oder EVE-NG öffnet normalerweise eine Konsole im Browser.
Die PNETLab-Konsole leitet diesen Klick an Tabby weiter: Telnet und SSH in Tabs, RDP mit
Zwischenablage.

<!-- mehr -->

Ein eigenes Tabby-Plugin sorgt dafür, dass alle Tasten und Kopieren/Einfügen funktionieren.
Seit Oktober ordnet es die Tabs nach Gerätetyp: Router, Switches, Firewalls und Hosts landen
jeweils in einer eigenen Gruppe. Für Linux-Knoten im Lab liegen Skripte bei, die RDP einrichten.

Seit Version 1.4.2 wartet man bei einem Tippfehler in IOS nicht mehr, bis der Router vergeblich
versucht hat, das Wort als Rechnernamen aufzulösen. Es gibt einen Installer für Windows und ein
Paket für Linux.
