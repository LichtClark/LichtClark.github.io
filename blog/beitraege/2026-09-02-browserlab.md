---
titel: BrowserLab: Netzwerklabore ohne Cisco-Geräte
datum: 2026-09-02
geaendert: 2026-12-26
tags: CCNP, Netzwerk, JavaScript
bild: bilder/2026-09-02-browserlab-ospf-dreieck.png
bildtext: Das Übungslab OSPF-Dreieck nach „Lösung einspielen“. Alle drei Ziele sind erfüllt, die Konsole zeigt die Nachbarn und die gelernten Routen von R1.
---
BrowserLab ist ein Netzwerksimulator, der im Browser läuft und CCNA/CCNP-Übungslabs abspielt.
Er braucht keine Cisco-Images, keine virtuelle Maschine und keinen Server, ein Doppelklick auf
`index.html` reicht. Gedacht ist er für alle, die keinen Rechner für ein echtes virtuelles Labor
haben.

<!-- mehr -->

## Warum nicht einfach echte Images

Die erste Idee war, echte Router-Images im Browser zu starten, etwa mit dem x86-Emulator v86. Ein
vIOS-Router braucht als virtuelle Maschine aber rund 1 GB Arbeitsspeicher. Ein einzelner Router
wäre im Browser quälend langsam, ein Lab mit fünf bis acht Geräten praktisch unmöglich. Außerdem
darf man Cisco-Images nicht weitergeben. BrowserLab simuliert die Geräte deshalb selbst, mit
einer eigenen Netzwerk-Engine in reinem JavaScript, ohne Build-Schritt.

## Was die Engine kann

Die Kommandozeile ist Cisco IOS nachgebaut, mit `?`, Tab-Ergänzung und Abkürzungen. Dahinter
rechnet echtes Protokollverhalten, keine vorbereiteten Antworten:

- Layer 2: VLANs, STP, VTP, DTP, EtherChannel, Port-Security
- Routing: OSPFv2 und OSPFv3, EIGRP auch im Named Mode, BGP und MP-BGP, RIP, Redistribution,
  VRF-Lite
- Tunnel: GRE, DMVPN Phase 1 und 3, IPsec-Profile
- Dienste: NAT, DHCP, HSRP, VRRP, GLBP, Zugriffslisten, Multicast mit PIM
- PCs als VPCS mit eigener kleiner Kommandozeile

Seltenere Funktionen wie NTP, NetFlow oder die Zone-Based Firewall stecken in Plugins, die die
Befehlsbäume erweitern.

Dazu kommt ein Mitschnitt wie in Wireshark: Paketliste, Schichtbaum, Hex-Dump, Anzeigefilter und
Export als `.pcap`. Im Simulationsmodus hält BrowserLab die Zustellung an, und jedes Paket läuft
sichtbar über sein Kabel. Farbe und Form verraten die Paketfamilie, etwa Routing, ARP oder Daten.

## Labs mit Aufgabe

Es laufen 123 Labs aus dem Kursmaterial, dazu acht freie Übungslabs von zwei Routern bis VXLAN.
Jedes Lab hat eine Aufgabe mit prüfbaren Zielen, gestuften Hinweisen und einer Lösung. Viele
Kurs-Topologien bringen ihre fertige Konfiguration mit. BrowserLab löst beim Laden die
Themen-Konfiguration heraus und behält die Grundkonfiguration. Die herausgelösten Zeilen sind
dann die Musterlösung. Beim Öffnen ist deshalb kein Ziel erfüllt. Troubleshooting-Labs bleiben,
wie sie sind: Dort ist der eingebaute Fehler die Aufgabe, und die Ziele bleiben rot, bis er
behoben ist.

## Ein Lab ohne Oberfläche

Zum Ausprobieren muss kein Browser offen sein. `tools/try.js` lädt ein Lab samt Startkonfiguration in
Node und tippt Befehle auf einem Gerät. Ein `@` davor heißt Konfigurationsmodus, ein `!` wechselt das
Gerät:

```
node tools/try.js <lab> R1 "show ip route" "@interface e0/0" "@ip ospf cost 50" "!R2" "show ip ospf neighbor"
```

Im Lab selbst geht alles wie am Gerät. Für das OSPF-Dreieck auf dem Titelbild sieht eine typische
Runde so aus, hier für einen Router mit einem Beispielnetz:

```
R1# configure terminal
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# end
R1# show ip ospf neighbor
R1# show ip route ospf
```

## So genau wie möglich

Das Ziel war: gleiche Befehle, gleiche Ausgaben, gleiche Fehlermeldungen wie am echten Gerät. Als
Maßstab dient ein IOSv 15.6, an dem ich Befehlsbäume, Ausgaben und Meldungen abgeerntet habe.
Mehrere Testsuiten halten das fest. Anfang September bestanden 212 von 212 IOS-Prüfungen und 793
von 793 Szenarien an echten Labs.

![Terminal mit den Ergebnissen der vier Testsuiten und des Befehlsabgleichs](bilder/2026-09-02-browserlab-tests.png "Die Testläufe, für diesen Text im Dezember noch einmal ausgeführt")

Diese Befehle laufen nach jeder Änderung. Ein Filter am Ende schränkt auf einen Teil ein:

```
node tools/run-tests.js ios      IOS-Konformität
node tools/run-tests.js lab      Szenarien an echten Labs
node tools/run-tests.js alle     alle Labs laden und anpingen
node tools/plugin-tests.js       Plugins wie NTP oder VRRP
```

Zum Schreiben dieses Abschnitts habe ich den ersten noch einmal gestartet: 212 von 212 bestanden.

Ein Teil der Fallen, in die ich dabei gelaufen bin:

- **Hintergrund-Tabs.** Ein Browser drosselt die Timer eines versteckten Tabs stark. Lange
  Tests im Browser sahen deshalb aus, als hingen sie. Die Suiten laufen seitdem in Node, ohne
  Oberfläche.
- **Stumme Fehler.** In den Node-Läufen war `console.error` abgeschaltet. Eine nie definierte
  Variable im OSPFv3-Code, ein Rest eines Umbaus, ließ die komplette Neuberechnung mancher Labs
  platzen, und keiner sah es. Aufgefallen ist es erst in der Browser-Konsole. Jetzt
  sammelt die Engine solche Fehler, und der Rauchtest über alle Labs meldet sie.
- **Verlorene Prüfungen.** Beim Laden kopiert BrowserLab ein Lab mit
  `JSON.parse(JSON.stringify(…))`. Das wirft Funktionen weg, auch die Prüffunktionen der Ziele.
  Die Aufgabe wird seitdem direkt vom Original übernommen.

## Unveröffentlicht

Die Kurs-Topologien stammen aus Kursmaterial und sind nur für den privaten Lerngebrauch gedacht.
BrowserLab bleibt deshalb unveröffentlicht. Der Code und die Übungslabs sind frei, eine Fassung
nur mit diesen Labs wäre also denkbar.
