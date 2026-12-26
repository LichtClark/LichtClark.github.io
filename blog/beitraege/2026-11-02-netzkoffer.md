---
titel: Netzkoffer: alle Netzwerk-Werkzeuge in einem Programm
datum: 2026-11-02
geaendert: 2026-12-26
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

## Ein paar Aufrufe

```
netzkoffer ping 1.1.1.1 -n 3
netzkoffer mtr 1.1.1.1 -c 20
netzkoffer dns clarkie.de -type MX -server 1.1.1.1
netzkoffer dnspfad clarkie.de               welchen Weg nimmt eine Namensabfrage?
netzkoffer cert clarkie.de                  Zertifikat und Ablaufdatum
netzkoffer netstat -l                       nur Ports, an denen jemand lauscht
netzkoffer uptime https://clarkie.de -n 5
netzkoffer weltping clarkie.de -c DE,US,JP  Ping aus anderen Ländern
```

Der Unterschied zwischen `traceroute` und `mtr` ist die Zeit. Traceroute misst jeden Sprung einmal. `mtr`
misst in Runden weiter und zeigt den Verlust je Sprung. Verlust an einem Sprung in der Mitte, der
dahinter wieder verschwindet, ist meist harmlos. Der Router beantwortet Pings dann nur nicht mit Vorrang.
Ernst wird es, wenn der Verlust ab einer Stelle bis zum Ziel bleibt.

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

Einzelne Adressen rechnet `ipcalc`. Die Ausgabe, hier gekürzt, zeigt alles, was man in einer Prüfung von
Hand herleiten muss:

```
netzkoffer ipcalc 192.0.2.77/26

  Netzmaske          255.255.255.192   /26
  Wildcard-Maske     0.0.0.63
  Netzadresse        192.0.2.64
  Broadcast          192.0.2.127
  Erster Host        192.0.2.65
  Letzter Host       192.0.2.126
  Hosts nutzbar      62
```

Und so sieht eine Aufteilung nach Bedarf aus:

```
netzkoffer subnetze 192.0.2.0/24 -hosts 50,20,10

  Nr.  Bedarf  Netz/Präfix    Host-Bereich              Broadcast    Hosts
    1      50  192.0.2.0/26   192.0.2.1 – 192.0.2.62    192.0.2.63      62
    2      20  192.0.2.64/27  192.0.2.65 – 192.0.2.94   192.0.2.95      30
    3      10  192.0.2.96/28  192.0.2.97 – 192.0.2.110  192.0.2.111     14
  · Frei: ab 192.0.2.112 noch 144 Adressen.
```

Der Rechenweg dahinter: das größte Netz zuerst, dann jeweils die kleinste Zweierpotenz, in die Bedarf plus
Netz- und Broadcast-Adresse passen. 50 Hosts brauchen 52 Adressen, also 64, also `/26`.

## An welchem Port hänge ich?

Das Werkzeug „Nachbarn“ zeigt, an welchem Switch-Port der Rechner hängt. Es sendet dafür nichts,
sondern lauscht auf LLDP- und CDP-Ankündigungen, die Switches ohnehin regelmäßig verschicken.
Ein Test baut dafür echte LLDP-Pakete mit gopacket und prüft, ob Switch, Port und VLAN richtig
erkannt werden. Die Länge jedes Feldes muss man dabei selbst eintragen.

Gefiltert wird dabei schon im Treiber, damit nur die richtigen Pakete ankommen. LLDP hat einen eigenen
Ethertype, CDP eine feste Zieladresse:

```
netzkoffer nachbarn

# Filter im Hintergrund, funktioniert so auch in Wireshark und tcpdump:
ether proto 0x88cc or ether dst 01:00:0c:cc:cc:cc
```

Etwas Geduld gehört dazu. Üblich sind Ankündigungen alle 30 Sekunden bei LLDP und alle 60 bei CDP. Am
Cisco-Switch selbst zeigt `show lldp neighbors detail` oder `show cdp neighbors detail` die andere
Richtung. LLDP muss dort oft erst mit `lldp run` eingeschaltet werden.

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

## Ein neues Werkzeug, eine neue Datei

Gebaut wird mit einem C-Compiler im Hintergrund, weil der Mitschnitt über Npcap CGO braucht:

```
$env:CGO_ENABLED = "1"
$env:CC = "C:\TDM-GCC-64\bin\gcc.exe"
go build -o netzkoffer.exe .
```

Ein neues Werkzeug meldet sich in seiner Datei selbst an, im Kern so:

```
func init() {
    ui.Register(ui.Tool{ /* Name, Kategorie, Hilfetext, Funktion */ })
}
```

Go ruft jede `init()` vor `main()` auf. Das Menü und die Unterbefehle lesen danach dieselbe Liste, deshalb
kann nichts nur im Menü oder nur in der Kommandozeile stehen.
