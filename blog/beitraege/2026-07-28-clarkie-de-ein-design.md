---
titel: clarkie.de bekommt ein einheitliches Design
datum: 2026-07-28
geaendert: 2026-12-26
tags: clarkie.de, HTML, CSS
bild: bilder/2026-07-28-clarkie-de-ein-design-vorher-nachher.png
bildtext: Die Thriller-Liste vorher und nachher. Links aus dem alten Stand im Repo wiederhergestellt, rechts die Seite im Dezember 2026, inzwischen mit eigener Schrift.
projekt: clarkie-de
---
Bis Ende Juli sah jede Unterseite von clarkie.de anders aus. Die Thriller-Liste war ein roter
Kasten auf rotem Grund, die Startseite dunkelgrau mit einer Überschrift in Times. Jetzt gibt es
ein Design für alle Seiten: das Terminal-Design, das ich zuerst für den Expense Splitter gebaut
hatte.

<!-- mehr -->

## Woher das Design kommt

Der Expense Splitter unter split.clarkie.de hatte schon den Look, den ich für die ganze Seite
wollte: schwarzer Grund, Monospace-Schrift, Kästen mit einem Pixel Rahmen, Grün als Akzent. Statt
etwas Neues zu erfinden, habe ich dieses System übernommen und auf jede Seite gebracht.

Die Regeln passen auf einen Zettel:

- keine runden Ecken, Rahmen immer 1 px
- Überschriften in Großbuchstaben mit etwas Sperrung
- Farben nur über CSS-Variablen: Text `#d8d8d8` auf `#000`, Grün `#2fbb6e` für Positives, Rot
  `#e23b3b` für Fehler, Gelb `#d6a43a` für Hinweise
- kein Glanz, kein Glas, keine Effekte, die nur gut aussehen sollen
- Hell und Dunkel folgen der Einstellung des Systems (`prefers-color-scheme`)

## Eine Datei für alle

Vorher brachte jede Seite ihren eigenen `<style>`-Block mit. Jetzt binden alle Seiten
`assets/style.css` ein, nach der Umstellung 616 Zeilen. Dazu kommt `assets/site.js` für das, was
überall gleich ist: Menü, Hinweis zur Datenerhebung und die Jahreszahl in der Fußzeile. Eine neue
Seite bekommt das Design damit von selbst, sie muss nur die zwei Dateien einbinden.

Jede Unterseite hat jetzt denselben Kopf und eine Navigation zwischen den Bereichen. Vorher gab
es weder einen gemeinsamen Kopf noch Wege von einer Unterseite zur nächsten.

## Die Startseite

Die Startseite behält ihre Idee: ein Partikel-Hintergrund und ein Titel, der beim Anklicken das
Menü öffnet. Das Menü startet eingeklappt, dazu gibt es oben links eine Seitenleiste.

![Startseite von clarkie.de mit Titel und Untertitel](bilder/2026-07-28-clarkie-de-ein-design-startseite.png "Die Startseite heute: Titel anklicken öffnet das Menü")

Den Partikel-Code habe ich neu geschrieben. Die alte Fassung suchte rund um die Maus nach
Dreiecken aus drei Punkten, mit drei verschachtelten Schleifen. Der Aufwand wuchs mit der
dritten Potenz der Punktzahl. Jetzt legt ein Raster die Punkte in Felder, und gesucht wird nur
noch in den Nachbarfeldern. Damit läuft der Hintergrund auch auf dem Handy. Die Farben kommen aus denselben CSS-Variablen wie der
Rest, und wer im System weniger Bewegung eingestellt hat, bekommt ein ruhiges Bild.

## Was beim Aufräumen auffiel

- **Ein falscher Doppelpunkt.** Der Ordner der CS:GO-Seite hieß im Repo nicht `CS:GO`. Git für
  Windows hatte den Doppelpunkt durch ein Ersatzzeichen aus dem privaten Unicode-Bereich
  (U+F03A) ersetzt. Die Adresse `/CS:GO/` lieferte deshalb nur einen 404. Der Ordner heißt jetzt
  `csgo`.
- **YouTube erst auf Klick.** Eingebettete Videos laden nicht mehr sofort, sondern erst nach
  einem Klick, und dann über youtube-nocookie.com.
- **Kein fremdes Skript mehr.** Eine Bibliothek zur Browser-Erkennung kam von einem fremden CDN
  und wurde gar nicht mehr gebraucht. Sie ist raus.
- **System-Info lesbar.** Die Werte standen vorher als lange Liste zwischen Strichlinien da, mit
  englischen Beschriftungen. Jetzt sind sie nach Themen in Karten mit deutschen Beschriftungen sortiert.

Unverändert bleibt das Grundsätzliche: Die Seite ist statisch, hat kein Tracking und steht
bewusst nicht in Suchmaschinen.

## Das Raster im Code

So sieht der Umbau des Partikel-Hintergrunds aus, gekürzt aus `assets/bg.js`. Die Feldgröße ist genau
die Entfernung, bis zu der zwei Punkte verbunden werden. Ein Partner kann deshalb nur im eigenen Feld
oder in einem Nachbarfeld liegen:

```
var cellSize = LINK_DIST;
cols = Math.max(1, Math.ceil(w / cellSize));
rows = Math.max(1, Math.ceil(h / cellSize));

// jeden Punkt in sein Feld legen
var cx = Math.min(cols - 1, Math.max(0, Math.floor(dot.x / cellSize)));
var cy = Math.min(rows - 1, Math.max(0, Math.floor(dot.y / cellSize)));
var k  = cy * cols + cx;
(grid[k] || (grid[k] = [])).push(dot);
```

Danach läuft die Suche einmal über alle Felder und vergleicht nur noch mit den Nachbarn. Das `min`
und `max` fängt Punkte ab, die gerade am Rand oder knapp außerhalb liegen.

## Seite lokal ansehen

Weil alles statisch ist, reicht zum Ausprobieren der Webserver, den Python mitbringt. Aufgerufen wird
er im Ordner des Repos:

```
python -m http.server 8061
```

Danach steht die Seite unter `http://localhost:8061/`. Direkt als Datei geöffnet stimmen Pfade nicht,
die mit `/` beginnen, etwa zur Schrift.

## Die Falle am selben Abend

Nach dem Hochladen sahen manche Seiten halb alt aus. GitHub Pages liefert CSS und JavaScript mit
`max-age=14400` aus, Browser behalten die alte Datei also bis zu vier Stunden. Seitdem hängt an
jeder eigenen Datei eine Versionsmarke:

```
<link rel="stylesheet" href="assets/style.css?v=20260728a">
```

Ändert sich die Datei, zähle ich die Marke in allen Seiten hoch, und der Browser holt sie neu.
Das HTML selbst bleibt nur zehn Minuten im Zwischenspeicher und kommt schnell genug durch.

Ob eine neue Marke wirklich in jeder Seite steht, zeigt eine Suche über alle HTML-Dateien. Kommen
zwei verschiedene Marken heraus, habe ich eine Seite vergessen:

```
grep -rhoE "style\.css\?v=[0-9a-z]+" --include=*.html . | sort | uniq -c
```
