---
titel: IOS Prompt-Atlas: wo bin ich gerade?
datum: 2026-11-21
geaendert: 2026-12-26
tags: CCNP, Cisco IOS
bild: bilder/2026-11-21-ios-prompt-atlas-leiter.png
bildtext: Der Kopf des Atlas mit der Leiter: sechs Stufen von R1> bis in den EIGRP Named Mode
---
In Cisco IOS hängt alles am Prompt: `Router(config-router)#` ist ein anderer Ort als
`Router(config-if)#`. Der Prompt-Atlas ist ein Nachschlagewerk aller Konfigurationsmodi, die mir
beim Lernen für ENARSI begegnen. Zu jedem steht, wie man hineinkommt, was man dort tippt und wie
man wieder herauskommt.

<!-- mehr -->

## Warum ein Atlas

Bei EIGRP und OSPF gingen mir die vielen Klammern im Prompt durcheinander. Ein Befehl wie
`area 3 stub` funktioniert nur unter `router ospf`, nicht im globalen Modus. Tippt man ihn an der
falschen Stelle, kommt nur „Invalid input“. Die Frage ist dann immer dieselbe: Wo bin ich, und
wie komme ich dorthin, wo der Befehl hingehört?

## Was drinsteht

- **79 Modi** mit **68 verschiedenen Prompts**. Es sind mehr Modi als Prompts, weil sich manche
  einen Prompt teilen. `(config-router)#` steht für OSPF, klassisches EIGRP und BGP.
- **1147 Befehle mit Erklärung**, in 65 Gruppen.
- **11 Themen**, wie sie ENARSI ordnet: Grundlagen, Statisch & RIP, EIGRP, OSPF, BGP, Route-Maps &
  PBR, VRF & MPLS, DMVPN & IPsec, Sicherheit, Dienste und Verwaltung.
- ein Index von A bis Z und ein Abschnitt mit typischen Fallen.

Zu jedem Modus gehört der Befehl, der hineinführt, der Weg zurück und eine Liste der Befehle, die
dort erlaubt sind.

## Die Leiter

Ganz oben steht ein Beispiel, das bis zur tiefsten Verschachtelung geht, die in ENARSI vorkommt:
EIGRP im Named Mode. Von `R1>` über `R1#`, `(config)`, `(config-router)` und
`(config-router-af)` bis `(config-router-af-interface)` sind es sechs Stufen. Daneben stehen die
Wege zurück: `exit` eine Stufe, `end` oder Strg+Z ganz nach `R1#`, `do` für einen
EXEC-Befehl, ohne den Modus zu verlassen.

Eine Beobachtung, die mir geholfen hat: Die Einrückung in der `running-config` verrät den Modus.
Was eingerückt unter `router eigrp` steht, wurde in dessen Untermodus getippt.

Als Sitzung am Gerät sieht die Leiter so aus. Jede Zeile ist eine Stufe tiefer:

```
R1> enable
R1# configure terminal
R1(config)# router eigrp LAB
R1(config-router)# address-family ipv4 unicast autonomous-system 100
R1(config-router-af)# af-interface GigabitEthernet0/1
R1(config-router-af-interface)# hello-interval 2
R1(config-router-af-interface)# do show ip eigrp neighbors
R1(config-router-af-interface)# end
R1#
```

In der Konfiguration steht das Ergebnis eingerückt. Die Stufen der Einrückung sind die Stufen der Leiter:

```
router eigrp LAB
 !
 address-family ipv4 unicast autonomous-system 100
  !
  af-interface GigabitEthernet0/1
   hello-interval 2
  exit-af-interface
 exit-address-family
```

## Suche mit ganzen Lab-Zeilen

Die Suche nimmt ganze Zeilen aus einem Lab, mit Prompt. Werte wie Nummern oder Adressen ignoriert
sie und sucht nach dem Befehl selbst. Abkürzungen versteht sie wie IOS, `sh ip int br` findet
`show ip interface brief`.

![Suche nach einer Lab-Zeile mit Treffern im Modus config-router](bilder/2026-11-21-ios-prompt-atlas-suche.png "Die Suche mit einer Zeile aus einem Lab: Treffer im passenden Modus, mit dem Weg dorthin")

Jeder Treffer zeigt, in welchem Prompt man ihn tippt und welche Befehle dorthin führen. Genau
diese Zeile war übrigens der Anlass für die zweite Fassung. In der ersten fehlte `area 3 stub`,
weil die Listen nur typische Befehle enthielten. Seitdem sind die Befehlslisten je Modus
vollständig.

Der Fall `area 3 stub` als Beispiel. Oben die falsche Stelle, unten die richtige:

```
R1(config)# area 3 stub
             ^
% Invalid input detected at '^' marker.

R1(config)# router ospf 1
R1(config-router)# area 3 stub
```

Das Dach zeigt auf die Stelle, an der IOS nicht mehr weiterweiß. Steht es ganz vorn unter dem ersten Wort,
ist man fast immer im falschen Modus. Steht es weiter hinten, stimmt der Modus, und nur ein Parameter ist
verkehrt. Was an einer Stelle erlaubt ist, verrät ein Fragezeichen:

```
R1(config-router)# area 3 ?
R1(config-router)# area 3 stub ?
```

Auch die Konfiguration lässt sich gezielt lesen, ohne sie ganz durchzublättern:

```
R1# show running-config | section router ospf
R1# show running-config interface GigabitEthernet0/1
R1# show running-config | include area
```

## Aufbau und Prüfung

Der Atlas ist eine einzelne Webseite ohne Server. Die Daten liegen in einer eigenen
JavaScript-Datei, getrennt von der Darstellung. So lassen sich Modi und Befehle ergänzen, ohne
das Layout anzufassen. Ein kleines Prüfskript lädt die Seite mit einer DOM-Attrappe in Node und
testet sie ohne Browser.

## Was noch offen ist

Nicht alles habe ich am Gerät nachgeprüft. Offen sind der Weg zurück aus
`(config-ip-sla-echo)` und die genauen Prompts von `(config-sisf-sourceguard)`,
`(config-nd-inspection)`, `(config-bfd)`, `(conf-isa-prof)` und `(conf-keyring)`.
