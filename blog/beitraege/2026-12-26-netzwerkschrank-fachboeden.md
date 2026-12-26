---
titel: Fachböden für den 10-Zoll-Schrank aus dem 3D-Drucker
datum: 2026-12-26
tags: 3D-Druck, Homelab, Netzwerk
bild: bilder/2026-12-26-netzwerkschrank-einbauplan.png
bildtext: Der Einbauplan – links die gedruckten Teile, rechts die Geräte
---
Mein Heimlabor lag bisher als Kabelhaufen auf dem Schreibtisch. Jetzt zieht es in einen
10-Zoll-Wandschrank mit 12 Höheneinheiten. Fachböden dafür kann man kaufen, aber keiner passt zu
meinem Switch. Also habe ich sie selbst entworfen und drucke sie in PETG. Hier stehen alle Maße
zum Nachbauen.

<!-- mehr -->

## Das Problem: der Switch ist zu breit

Der Schrank ist ein DIGITUS DN-10-12U, außen 592 × 312 × 300 mm. Zwischen den Schienen sind etwa
222 mm frei. Mein Switch, ein Cisco Catalyst 1200 mit acht Ports, ist 268 mm breit. Er passt also
nicht zwischen die Schienen, wohl aber in den Schrank: Innen sind es knapp 309 mm.

Die Lösung: Der Switch liegt quer hinter den Schienen. Sein Boden wird kopfüber eingeschraubt.
Die Kanten zeigen nach unten und versteifen ihn, oben bleibt eine glatte Fläche, auf der der
breite Switch frei aufliegt. Unten in der Wanne hängt das Netzteil.

![Switch auf dem kopfüber eingebauten Boden](bilder/2026-12-26-netzwerkschrank-switch-boden.png "Der Switch liegt oben auf, das Netzteil hängt darunter")

## Die Reihenfolge im Schrank

Ich habe die Geräte so sortiert, wie das Netz läuft: oben der Router, darunter der Switch, dann
die beiden Raspberry Pi, ganz unten die Festplatte. Das Schwerste gehört nach unten.

| Platz | Teil | Darauf |
|---|---|---|
| HE 12 | Blindpanel 1 HE | |
| HE 11 | Wabenboden, 170 mm tief | Router, Streaming-Box |
| HE 10 | offen | Luft und Kabel |
| HE 8–9 | Switch-Boden, 210 mm, kopfüber | Switch, darunter Netzteil |
| HE 7 | Blindpanel 1 HE | |
| HE 6 | Boden, 150 mm | zwei Raspberry Pi |
| HE 2–5 | zwei Blindpanels 2 HE | |
| HE 1 | Platten-Boden, 210 mm | 3,5-Zoll-Platte im Dock, SSD |

Über dem Switch bleibt eine Höheneinheit offen. Er hat keinen Lüfter und braucht die Luft.

![Der Schrank schräg von vorn](bilder/2026-12-26-netzwerkschrank-schrank.png "Der Schrank mit allen Teilen, die Steckdosenleiste hängt außen")

## Die Maße zum Nachbauen

Alle Böden folgen demselben Schema. Wer sie nachzeichnet, braucht diese Werte:

| Maß | Wert |
|---|---|
| Breite über die Ohren | 250 mm (normgerecht wären 254 mm, mein Druckbett hat 256 mm) |
| Höhe der Ohren | 43,6 mm (1 HE mit etwas Luft) |
| Dicke der Ohren | 12 mm |
| Lochabstand links–rechts | 236,5 mm |
| Löcher je Ohr | drei, bei 6,35 / 22,2 / 38,1 mm über der Unterkante der HE |
| Lochdurchmesser | 7 mm für M6, Senkung 13 mm |
| Breite der Wanne | 216 mm |
| Bodendicke | 4 mm |
| Seitenwände | 6 mm dick, vorn volle Höhe, nach hinten abfallend |

In den Boden gehört ein Raster aus Schlitzen, 4 × 18 mm groß. Sie lüften und nehmen Klettband
auf, mit dem ich die Geräte festzurre. Befestigt wird mit M6-Käfigmuttern und Schrauben M6 × 20.

Die Blindpanels sind 2 mm dicke Platten mit zwei Rippen auf der Rückseite, 43,6 mm hoch für eine
Höheneinheit und 88 mm für zwei.

![Alle Druckteile einzeln](bilder/2026-12-26-netzwerkschrank-druckteile.png "Die sechs Druckteile mit Filamentverbrauch in PETG")

## Vorher nachmessen

Zwei Maße haben meinen ersten Entwurf gekippt:

1. **Die Tiefe hinter den Schienen.** Bei mir sind es 203 mm von der Hinterkante der Schiene bis
   zur Rückwand. Mein erster Switch-Boden war 230 mm tief und wäre angestoßen. Jetzt endet er
   198 mm hinter der Schiene.
2. **Der Platz für den Stromstecker.** Der Switch ist 185 mm tief, dahinter bleiben 18 mm. Ein
   gerader Stecker passt da nicht, es braucht einen Winkelstecker.

Die Schienen ließen sich nach vorn versetzen, dann stößt aber die Tür an. Und noch etwas: Ein
268 mm breites Gerät lässt sich im 309 mm breiten Schrank nicht flach drehen. Es muss hochkant
zwischen den Schienen durch und wird erst dahinter abgelegt, bevor der Boden darüber eingebaut ist.

## Drucken und Filament sparen

Gedruckt wird in PETG mit 0,2 mm Schichthöhe, die Böden flach auf dem Bett, ohne Stützen. PLA habe
ich verworfen: In einem warmen Schrank gibt es unter Dauerlast langsam nach.

Bei Wänden und Füllung habe ich nachgerechnet, statt zu raten. Der Switch-Boden braucht 5 Wände
und 40 % Füllung. Mit 3 Wänden und 20 % fiel er in der Belastungsrechnung durch. Die leichter
beladenen Böden kommen mit 3 Wänden und 20 % aus, das spart je Boden rund 50 g.

| Teil | Filament | Druckzeit |
|---|---|---|
| Switch-Boden | 270 g | 8 h 14 min |
| Platten-Boden | 189 g | 6 h 09 min |
| Wabenboden | 134 g | 5 h 06 min |
| Blindpanel 2 HE | 52 g | 1 h 21 min |
| Blindpanel 1 HE | 29 g | 49 min |

## Stand

Fertig gedruckt ist bisher der Boden für die Raspberry Pi. Er sitzt zwischen den Schienen, und
die Tür schließt. Die anderen Teile folgen. Die Tragfähigkeit ist gerechnet, nicht ausprobiert:
für den Switch-Boden mit 3 kg, für den Platten-Boden mit 1,5 kg. Schrauben und Schienen sind in
der Rechnung nicht enthalten. Wer nachbaut, sollte die Böden erst von Hand belasten, bevor Geräte
darauf stehen.

Wie das Labor aufgebaut ist, steht im Beitrag [zum Heimlabor](2026-10-11-homelab/).
