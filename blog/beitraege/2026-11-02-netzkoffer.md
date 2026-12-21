---
titel: Netzkoffer: alle Netzwerk-Werkzeuge in einem Programm
datum: 2026-11-02
tags: Netzwerk, Go
bild: bilder/2026-11-02-netzkoffer-banner.png
bildtext: Netzkoffer: 51 Netzwerk-Werkzeuge in einer einzigen Exe
link: https://git.clarkie.de/dasho/netzkoffer
linktext: Repo ansehen
privat: ja
---
Ping, Traceroute, mtr, DNS-Abfragen, WLAN-Analyse, Zertifikate, Speedtest: Für jedes davon hatte
ich ein anderes Programm. Netzkoffer packt sie in eine einzige Datei. Mit Menü für den schnellen
Griff und mit Unterbefehlen für Skripte.

<!-- mehr -->

## Eine Exe, 51 Werkzeuge

Netzkoffer ist in Go geschrieben, gut 14 700 Zeilen, gebaut mit Go 1.26.4. Heraus kommt eine
Exe von 16 MB ohne Installation. Die 51 Werkzeuge sind in 13 Kategorien sortiert. Das Menü hat
zwei Stufen: erst die Kategorie, dann das Werkzeug. Wer den Namen kennt, tippt ihn direkt ein,
zum Beispiel `ping`.

![Hauptmenü von Netzkoffer mit 13 Kategorien](bilder/2026-11-02-netzkoffer-menue.png "Das Hauptmenü. Kategorien mit Fähnchen enthalten Werkzeuge, die Adminrechte brauchen")

Jedes Werkzeug meldet sich beim Start selbst an, über eine `init()`-Funktion in seiner eigenen
Datei. Ein neues Werkzeug ist damit eine neue Datei, sonst nichts. Dazu kommen wenige
Bibliotheken: gopacket für Pakete, miekg/dns für DNS, x/crypto für SSH und go.bug.st/serial für
die serielle Konsole.

## Ohne Adminrechte, wo es geht

Ping und Traceroute brauchen normalerweise Rohsockets und damit Adminrechte. Netzkoffer nutzt
stattdessen die Windows-Funktion `IcmpSendEcho`. Sie braucht keine Rechte und lässt trotzdem die
TTL setzen, was für Traceroute reicht. Nur Mitschnitt und das Versenden eigener Pakete brauchen
Npcap. Diese beiden Teile werden mit CGO gebaut.

Die offenen Verbindungen holt Netzkoffer über `GetExtendedTcpTable` direkt aus Windows. Eine
Falle dabei: Die Ports kommen in Netzwerk-Byte-Reihenfolge zurück und müssen erst umgedreht
werden. Aus Port 443 wird sonst 47873.

## Abfragen ohne Konto

Ab dem 05.11. kamen WHOIS- und IP-Abfragen dazu. Alle Quellen funktionieren ohne Schlüssel:
WHOIS, RDAP, RIPEstat und crt.sh für Zertifikate. Zwei Dinge musste ich lernen:

- RIPEstat liefert XML, wenn man nicht ausdrücklich `Accept: application/json` mitschickt.
- AS-Namen frage ich zuerst per DNS ab, als TXT-Eintrag unter `AS<nummer>.asn.cymru.com`.

Für Subnetze gibt es einen Rechner. Er teilt ein Netz nach Hostbedarf auf (VLSM) und prüft, ob
eine Adresse in einem Netz liegt:

![Terminal mit Subnetz-Aufteilung und Prüfung einer Adresse](bilder/2026-11-02-netzkoffer-rechner.png "Echte Ausgabe, mit Adressen aus den Dokumentationsbereichen")

## An welchem Port hänge ich?

Das Werkzeug „Nachbarn“ zeigt, an welchem Switch-Port der Rechner hängt. Es sendet dafür nichts,
sondern lauscht auf LLDP- und CDP-Ankündigungen, die Switches ohnehin regelmäßig verschicken.
Ein Test baut dafür echte LLDP-Pakete mit gopacket und prüft, ob Switch, Port und VLAN richtig
erkannt werden. Die Länge jedes Feldes muss man dabei selbst eintragen.

## Bedienung im Terminal

- Das Paket `flag` von Go hört beim ersten freien Argument auf zu lesen. Optionen hinter dem Ziel
  gingen so verloren. Netzkoffer hat deshalb einen eigenen Parser.
- Zurück geht es überall mit `b` oder Esc. Intern löst die Eingabe dafür ein `panic` mit einem
  eigenen Typ aus, das Menü fängt es mit `recover` wieder auf. So muss nicht jedes Werkzeug den
  Rückweg selbst durchreichen.
- Strg+C beendet das Programm nur im Hauptmenü. In einem Werkzeug wird es ignoriert, damit etwa
  eine SSH-Sitzung nicht die ganze App schließt.
- Telnet verhandelt seine Optionen selbst, ohne fremde Bibliothek.
- `--color` erzwingt Farben auch dann, wenn die Ausgabe umgeleitet wird. Damit entstehen die
  Bilder für die Doku.

Den Anfang machte Netzkoffer am 02.11.2026. Am 05. und 06.11. kamen die Abfragen, der Rechner und
die Nachbarn dazu.
