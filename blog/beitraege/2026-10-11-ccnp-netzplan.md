---
titel: Ein Netzplan aus einer einzigen Quelle
datum: 2026-10-11
geaendert: 2026-12-26
tags: CCNP, Python, SVG
bild: bilder/2026-10-11-ccnp-netzplan-uebersicht.png
bildtext: Der ganze Plan, verkleinert: drei Standorte, darüber die Provider-Ebene, jede Verbindung doppelt
---
Für mein CCNP-Übungsnetz mit drei Standorten wollte ich keinen Netzplan von Hand zeichnen, der
nach der ersten Änderung veraltet ist. Ein Python-Skript erzeugt ihn aus einer Datenquelle: als
SVG, als HTML-Seite und als Kabelliste. Bei jedem Lauf prüft es sich selbst.

<!-- mehr -->

## Was herauskommt

`build.py` hat gut 1600 Zeilen, dazu kommen `report.py` und `beispiele.py`. Aus denselben Daten
entstehen vier Dateien:

- `netzplan.svg`, 12 976 × 6 606 Bildpunkte, zum Hineinzoomen gedacht,
- `netzplan.html` mit Zoom, Suche, Geräteliste, Kabeltabelle, VLANs und VRFs, Routing,
  Redundanzmatrix und den Bereichen, die gemeinsam ausfallen können,
- `kabel.csv` mit jedem Kabel und beiden Enden,
- `pruefprotokoll.txt`.

Das Netz ist ausgedacht und nur zum Üben da. Heidelberg ist der primäre Standort, Frankfurt der
sekundäre, München der dritte mit Notfall-Rechenzentrum, IoT und Verwaltungsnetz. Darüber liegt
eine Provider-Ebene mit Austauschknoten. Alle AS-Nummern stammen aus dem privaten Bereich.

## Kabel in Kanälen

Die eigentliche Arbeit steckt im Layout. Die Geräte stehen in festen Ebenen: zwei
Provider-Ebenen, dann Kundenrouter, Core, Distribution, Access und Endgeräte. Kabel laufen nur
in den Kanälen zwischen zwei Ebenen. Jedes Kabel geht senkrecht aus dem Gerät, waagerecht in
seiner Spur und senkrecht ins Ziel. Die Beschriftung steht gedreht direkt am Port, in einer Zone,
in der kein anderes Kabel verläuft.

Wo sich zwei Kabel kreuzen, zeichnet das Skript eine kleine Brücke. Bei 98 Kabeln zwischen
Distribution und Access sind das 523 Brücken. Welche Spur ein Kabel bekommt, sucht das Skript per
Zufallssuche mit festem Startwert. So kommt bei jedem Lauf exakt dasselbe Bild heraus.

![Ausschnitt mit Firewalls, Core-Switches und beschrifteten Kabeln](bilder/2026-10-11-ccnp-netzplan-ausschnitt.png "Ausschnitt in Originalgröße: A- und B-Kabel, gedrehte Portbeschriftungen, Brücken an den Kreuzungen")

## Doppelt verkabelt

Jede Verbindung gibt es zweimal, als Kabel A und Kabel B. Jeder Kundenrouter hat zwei
Providerleitungen über getrennte Einwahlpunkte. Zwischen den Standorten gibt es je zwei
Leitungen, mit sichtbaren Rollen primär, sekundär und tertiär. Ein Fehler in dieser Logik fällt
im Bild kaum auf. Deshalb prüft das Skript es selbst.

## Das Prüfprotokoll

Am Ende jedes Laufs stehen 23 Prüfungen. Keine Überlappung von Geräten oder Beschriftungen, kein
Kabel durch ein fremdes Gerät, jede Kabel-ID eindeutig, jedes Paar mit A und B. Der kleinste
Abstand zwischen zwei Ports muss mindestens 14 Pixel sein, er liegt bei 15,8. Schlägt eine Prüfung
fehl, steht es in der Ausgabe, bevor ich den Fehler im Bild suchen muss.

![Terminal mit 23 erfolgreichen Prüfungen](bilder/2026-10-11-ccnp-netzplan-pruefung.png "Ein echter Lauf: 23 Prüfungen, 146 Geräte, 448 Kabel")

## So sieht die Kabelliste aus

Die `kabel.csv` ist mit Semikolon getrennt und beginnt mit einer BOM, damit Excel sie auf Anhieb
richtig öffnet. Die ersten Zeilen:

```
Kabel-ID;Paar;Kabel;Kategorie;Standort A;Gerät A;Port A;Standort B;Gerät B;Port B;…
P01A;P01;A;Upstream;PRV;AS174;et-0/0/0;PRV;INET-R1;Te0/0/0;…
P01B;P01;B;Upstream;PRV;AS174;et-0/0/1;PRV;INET-R2;Te0/0/0;…
```

Dieselbe Verbindung heißt im Bild, in der HTML-Seite und in der Liste gleich. Die Prüfungen am Ende des
Laufs nennen nicht nur „OK“, sondern auch die gezählten Werte. So sehe ich, ob sich etwas verschoben hat:

```
[OK] Kein Kabel läuft durch ein Gerät/Panel
[OK] Jedes Paar hat Kabel A und Kabel B
[OK] Jeder CE: 2 Providerleitungen über getrennte PoPs
[OK] Minimaler Portabstand ≥ 14 px (ist 15.8)
[OK] Kanal DIST→ACC: 98 Kabel, 18 Spuren, 523 Kreuzungen (alle überbrückt)
```

## Zwei Tage später

Am 11.10. hatte der Plan 384 Kabel in 192 Paaren. Am 13.10. kamen Rechenzentrumsteile dazu:
Nexus-Switches im vPC, ein vSphere-Cluster mit vier ESXi-Hosts, NetApp-Speicher mit ONTAP (zwei
AFF A30 als HA-Paar) und asynchroner Spiegelung (RPO 15 Minuten), Greenbone für Schwachstellenscans und eine
Cisco Secure Firewall als Fusion-Firewall zwischen den VRFs. Die Beispielkonfigurationen dafür
erzeugt `beispiele.py`. Für jeden Teil gibt es eine Spezifikation als JSON, gegen die geprüft wird.
Seitdem sind es 146 Geräte, 448 Kabel und 224 Paare. Ein Lauf dauert bei mir 13 Sekunden.

## Eine Falle

Unter Windows brach die Ausgabe zuerst ab. Die Konsole schreibt dort cp1252, und Zeichen wie
`↔` gibt es darin nicht. Mit `PYTHONIOENCODING=utf-8` läuft es durch.

In PowerShell reicht dafür eine Zeile vor dem Aufruf:

```
$env:PYTHONIOENCODING = "utf-8"
python build.py
```

In der alten Eingabeaufforderung heißt sie `set PYTHONIOENCODING=utf-8`. Seit Python 3.7 geht auch
`python -X utf8 build.py`, das stellt gleich noch die Kodierung beim Lesen von Dateien um.

Offen ist noch, die Detailblätter je Gerät mit kleinen Schemata zu ergänzen. Bisher sind sie
reiner Text.
