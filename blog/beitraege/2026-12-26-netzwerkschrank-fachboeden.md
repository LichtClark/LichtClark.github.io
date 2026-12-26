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
Außerdem laufen dort seine Kabel nach oben zum Router.

Die Steckdosenleiste ist mit 44 cm zu lang für innen. Sie hängt außen an der Seitenwand in zwei
gedruckten Klemmen, die ich erst drucke, wenn ich ihren Querschnitt gemessen habe.

![Der Schrank schräg von vorn](bilder/2026-12-26-netzwerkschrank-schrank.png "Der Schrank mit allen Teilen, die Steckdosenleiste hängt außen")

## Die Maße zum Nachbauen

Alle Böden folgen demselben Schema: zwei dicke Ohren, die an die Schienen geschraubt werden, eine
Wanne dazwischen und Seitenwände, die die Last von der Wanne zu den Ohren tragen. Vorn sitzt nur
eine niedrige Lippe, damit die Buchsen der Geräte erreichbar bleiben.

![Maßskizze eines Bodens](bilder/2026-12-26-netzwerkschrank-masse.png "Ein Boden von vorn und von oben, Maße in Millimetern")

Wer sie nachzeichnet, braucht diese Werte:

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

In den Boden gehört ein Raster aus Schlitzen, 4 × 18 mm groß, im Abstand von 13 mm quer und
26 mm längs. Sie lüften und nehmen Klettband auf, mit dem ich die Geräte festzurre. So passt
derselbe Boden für jedes Gerät, ohne dass ich Halter für einzelne Gehäuse zeichnen muss. Der
Boden für den Router hat stattdessen Waben, weil dort die meiste Wärme entsteht.

Die Ohren sind mit 12 mm bewusst dick: Dort zieht die ganze Last an vier Schrauben. Damit
Schrauben M6 × 20 trotzdem bis in die Käfigmutter reichen, sind die Köpfe 6 mm tief versenkt.
Die Hinterkante bekommt eine kleine Lippe, 3 mm dick und 8 bis 26 mm hoch. Sie verhindert, dass
die Wanne zwischen den Wänden durchhängt.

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

## Einkaufsliste

- 8 Teile brauchen je 4 Käfigmuttern M6 und 4 Schrauben, zusammen 32 Stück. Für die Böden
  M6 × 20, für die Blindpanels reichen M6 × 12. Ein Montageset liegt dem Schrank bei.
- Klettband zum Durchfädeln, etwa 15 mm breit.
- Ein Winkelstecker für den Stromanschluss des Switches.
- Rund 940 g PETG für alle Teile zusammen.

## Drucken und Filament sparen

Gedruckt wird in PETG mit 0,2 mm Schichthöhe und einer 0,4-mm-Düse, bei 240 °C an der Düse und
70 °C am Bett. Die Böden liegen flach mit der Wanne auf dem Bett, die Blindpanels mit der
Vorderseite. Stützen braucht keines der Teile. Mein Drucker ist ein Elegoo Centauri Carbon 2,
gesliced habe ich in OrcaSlicer.

Zwei Dinge sollte man beim Slicen wissen. Ein 250 mm breites Teil füllt ein 256-mm-Bett fast
aus, ein automatischer Rand (Brim) läuft dann über die Bettkante. Ich habe ihn abgeschaltet.
Und manche Drucker sperren eine Ecke des Betts für die Düsenreinigung, das Teil muss dann so
liegen, dass es diese Zone nicht berührt.

PLA habe ich verworfen: In einem warmen Schrank gibt es unter Dauerlast langsam nach. In der
Rechnung für den Switch-Boden kam PLA auf einen Sicherheitsfaktor von knapp über 1, PETG auf
über 2.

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

Der Boden für die Raspberry Pi lief noch mit den ersten Einstellungen: 5 Wände, 40 %, rund
180 g und 5 h 37 min.

## Was die Belastungsrechnung sagt

Gerechnet habe ich mit einer Dauerlast über zehn Jahre bei 35 °C im Schrank. Unter diesen
Bedingungen bleibt von der Festigkeit des Kunststoffs nur etwa ein Fünftel übrig, deshalb sehen
die Zahlen strenger aus, als man bei einem Boden für ein paar Kilo erwartet. Mein Ziel war ein
Sicherheitsfaktor von mindestens 2 und höchstens 3 mm Durchbiegung.

| Boden | Last | Wände / Füllung | Sicherheitsfaktor | Durchbiegung |
|---|---|---|---|---|
| Switch-Boden | 3 kg | 5 / 40 % | 2,3 | 2,5 mm |
| Switch-Boden | 3 kg | 3 / 20 % | 1,25 | 3,3 mm |
| Platten-Boden | 1,5 kg | 3 / 20 % | 3,0 | 2,4 mm |
| Wabenboden | 1 kg | 3 / 20 % | 4,5 | 2,1 mm |

Die Lasten liegen bewusst über dem, was wirklich draufsteht: Switch und Netzteil wiegen zusammen
etwa 2 kg, Platte und SSD gut 1,2 kg. Am schwächsten ist der Boden dort, wo das Ohr in die
Seitenwand übergeht. Die Schichten wollen sich an dieser Stelle voneinander lösen.

## Einbau Schritt für Schritt

1. Käfigmuttern setzen, je Teil das obere und das untere Loch der Höheneinheit.
2. Von unten nach oben einbauen: Platten-Boden, Pi-Boden, Switch-Boden kopfüber.
3. Jetzt den Switch einsetzen, solange darüber noch alles frei ist.
4. Danach den Wabenboden und die Blindpanels.
5. Geräte aufstellen, mit Klettband sichern, Kabel ziehen.

## Was ich falsch gemacht habe

Drei Fehler sind mir unterwegs passiert, alle bei Maßen, die ich nicht nachgeprüft hatte:

- Für den Router hatte ich die Maße eines größeren Modells derselben Reihe im Kopf. Der echte
  ist nur 34 × 119 × 98 mm groß und passt bequem zwischen die Schienen. Ein ganzer Boden fiel
  dadurch weg.
- Die Schienen hatte ich zu weit vorn angenommen. Erst das nachgemessene Maß von 203 mm zeigte,
  dass der Switch-Boden zu lang war.
- Das Dock der Festplatte sah auf dem Foto länger aus als gedacht. Der Platten-Boden ist deshalb
  jetzt so tief, wie der Schrank es zulässt.

Die Lehre daraus: erst Schrank und Geräte mit dem Maßband aufnehmen, dann zeichnen. Datenblätter
helfen, ersetzen das aber nicht. Mein Schrank steht dort mit 240 mm Einbautiefe, hinter den
Schienen sind es 203 mm.

## Noch zu beachten

Ein Stahlschrank dämpft Funk. Steht der Router mit WLAN darin, kommt durch die Glastür noch
etwas an, durch die Seitenwände kaum. Das sollte man vor dem Einbau ausprobieren.

Die Blindpanels tragen nichts und sind reine Optik. Wer Filament sparen will, lässt sie weg.

## Stand

Fertig gedruckt ist bisher der Boden für die Raspberry Pi. Er sitzt zwischen den Schienen, und
die Tür schließt. Die anderen Teile folgen. Die Tragfähigkeit ist gerechnet, nicht ausprobiert:
für den Switch-Boden mit 3 kg, für den Platten-Boden mit 1,5 kg. Schrauben und Schienen sind in
der Rechnung nicht enthalten. Wer nachbaut, sollte die Böden erst von Hand belasten, bevor Geräte
darauf stehen.

Wie das Labor aufgebaut ist, steht im Beitrag [zum Heimlabor](2026-10-11-homelab/).
