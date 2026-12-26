---
titel: Sonnenwächter: eine Maske aus dem 3D-Drucker
datum: 2026-11-18
geaendert: 2026-12-26
tags: Eigenbau, 3D-Druck, Python
bild: bilder/2026-11-18-sonnenwaechter-maske-vorn.jpg
bildtext: Die Maske von vorn und schräg, gerendert ohne Grafikkarte aus sieben Millionen Punkten
---
Sonnenwächter ist eine tragbare Maske in eigenem Design: eine Sonne mit dreizehn Strahlen,
Nietenring, Mandelaugen und Spiralen auf den Wangen. Die Form ist nicht modelliert, sondern von
einem Python-Skript berechnet, samt Prüfbericht und fertiger Druckvorlage.

<!-- mehr -->

## Was herauskam

Die Maske misst 239 × 238 × 110 mm und passt damit auf das Druckbett. Sie wiegt rund 160 g PLA,
dazu kommen die Stützen. Am Rand der Schale läuft ein Ring mit Nieten, darum ein Kranz aus
langen, geraden Strahlen und kurzen, gebogenen Flammen. Auf der Stirn sitzt ein kleines Sonnenzeichen, der
Mund hat Zähne. Ein Skript, `maske.py`, erzeugt alles neu: die 3MF-Datei als Druckvorlage, eine
STL und den Prüfbericht. Alle Maße stehen oben im Skript in einem Parameterblock, von der
Wandstärke bis zur Länge der Strahlen.

## Gerechnet statt modelliert

![Ablauf vom Durchschnittsgesicht zur Druckvorlage](bilder/2026-11-18-sonnenwaechter-maske-ablauf.png "Sechs Schritte vom Gesicht zur Datei, und warum die Vorderseite keine Stützen braucht")

Am Anfang steht ein Durchschnittsgesicht für Erwachsene, beschrieben durch ein paar Kurven: Profil
der Mittellinie, Kopfbreite, Nase, Jochbeine. Die Werte sind bewusst eher großzügig. Die Innenseite
der Maske ist eine Grundwölbung, die weich über dieses Gesicht gestülpt wird, mit 7,5 mm Abstand.
Mathematisch ist das eine Softplus-Hülle: Wo das Gesicht unter der Wölbung bleibt, bleibt die
Wölbung. Wo es herausragt, folgt sie dem Gesicht. Nase, Brauen und Lippen entstehen dadurch von
selbst.

Die Außenseite liegt in gleichmäßigem Abstand darüber. Damit die Wand auch an steilen Stellen 2,6 mm
dick bleibt, wächst der Abstand mit der Steigung, und das Relief kommt obendrauf. Zwischen Innen- und
Außenseite baut das Skript einen geschlossenen Körper. manifold3d schneidet ihn mit dem Umriss
zu, den shapely aus Scheibe, Strahlen, Augen und Mund zusammensetzt. Die Schlitze für das
Gummiband sind Quader, die entlang der Flächennormale stehen.

Der Vorteil dieser Bauart: Die Vorderseite ist ein Höhenfeld und zeigt deshalb überall nach oben.
Der Prüfbericht meldet 0 cm² Überhang. Gedruckt wird mit dem Gesicht nach oben, Stützen braucht nur
die hohle Innenseite, rund 270 cm², und die wachsen frei von der Platte hoch.

## Die Formel und die Parameter

Die Softplus-Hülle ist im Skript eine Zeile. `basis` ist die Grundwölbung, `soll` das Gesicht plus
Abstand, `k` bestimmt, wie weich der Übergang wird:

```
innen = basis + k * np.logaddexp(0.0, (soll - basis) / k)
```

Liegt `soll` deutlich unter `basis`, ist der zweite Teil fast null, und es bleibt die Wölbung. Liegt es
darüber, kommt genau die Differenz dazu. Ein einfaches `max()` täte dasselbe, hinterließe aber überall dort
eine scharfe Kante, wo Gesicht und Wölbung sich treffen.

Und so beginnt der Parameterblock, alle Längen in Millimetern:

```
RASTER = 0.8 if SCHNELL else 0.45    # Auflösung des Höhenfelds
WAND = 2.6                           # Schalendicke senkrecht zur Fläche
HUELLE = 7.5                         # Abstand der Innenseite zum Gesicht
FREIRAUM_MIN = 6.0                   # Prüfgrenze
LANG   = dict(rt=123.0, w0=13.5, bogen=0.0)    # gerade Strahlen
FLAMME = dict(rt=114.0, w0=10.5, bogen=4.5)    # gebogene Flammen
SCHLITZ_SEITE = dict(x=80.0, y=3.0, quer=4.5, lang=24.0)
DRUCKBETT = 256.0
```

Zum Herumprobieren gibt es einen schnellen Lauf mit gröberem Raster:

```
python maske.py --schnell
python maske.py
python vorschau.py
```

Der volle Lauf muss mit „Alle Prüfungen bestanden.“ enden, sonst wird nicht gedruckt.

## Die Falle am Haaransatz

Das Gesichtsmodell gilt nur in einem bestimmten Bereich. In einer frühen Fassung endete es 10 cm über
Augenhöhe, also noch auf der Stirn. Dort riss die Hülle ab, und der Glättungsfilter zog die Innenseite unter den
nötigen Freiraum. Jetzt reicht der Gültigkeitsbereich bis über den Haaransatz. Der Prüfbericht
misst den Freiraum zwischen Innenseite und Gesicht und schlägt Alarm, wenn er irgendwo unter 6 mm
fällt.

## Vorschau ohne Grafikkarte

![Seitenansicht und Innenseite](bilder/2026-11-18-sonnenwaechter-maske-seite-innen.jpg "Von der Seite und von innen: Die Innenseite folgt dem Durchschnittsgesicht")

Die Bilder hier zeichnet ein eigenes kleines Skript ohne 3D-Fenster. Es verteilt sieben Millionen
Punkte auf der Oberfläche, beleuchtet sie und sortiert sie mit einem Tiefenpuffer, damit vorne
liegende Punkte die hinteren verdecken. Einzelne leere Pixel füllt es aus den Nachbarn.

## Drucken und tragen

Für OrcaSlicer liegt eine kurze Anleitung bei. Drei Wände reichen, weil die Schale nur 2,6 mm dick
ist, dazu 15 % Füllung und organische Baumstützen nur auf der Druckplatte. Die Druckzeit schätze ich
auf 8 bis 11 Stunden bei 0,2 mm Schichthöhe. Gesliced war die Vorlage beim Bau noch nicht.

OrcaSlicer lässt sich auch ohne Fenster benutzen, das ist praktisch zum Nachsehen. `--info` meldet Maße und
ob das Netz geschlossen ist:

```
orca-slicer.exe --info Sonnenwaechter_Maske.3mf
```

Unter Windows liegt die EXE in `C:\Program Files\OrcaSlicer`. Steht bei `manifold` ein `no`, hat das Netz
Löcher, und der Slicer muss raten, was innen und was außen ist.

Getragen wird die Maske mit einem 20 mm breiten Gummiband durch die seitlichen Schlitze auf
Augenhöhe. Ein zweites Band über den Kopf trägt auf Wunsch die Strahlen, damit die Maske nicht nach
vorn kippt. Die
Augenlöcher sind 40 × 17 mm groß und liegen etwa 7 bis 8 mm vor dem Auge. Filz an Stirn und
Wangenknochen macht sie bequemer. Als Bemalung schlage ich schwarzes Filament mit Gold trocken
darübergebürstet vor. Dann bleiben die Rillen dunkel und das Relief kommt heraus.
