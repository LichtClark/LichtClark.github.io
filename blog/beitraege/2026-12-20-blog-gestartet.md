---
titel: Hier gibt es jetzt einen Blog
datum: 2026-12-20
geaendert: 2026-12-26
tags: clarkie.de
bild: bilder/2026-12-20-blog-gestartet-bauen.png
bildtext: Aus Textdateien werden Seiten. Ein Python-Skript baut die Übersicht, eine Seite je Beitrag und den Feed.
projekt: clarkie-de
---
Ab heute hat clarkie.de einen Blog. Hier schreibe ich auf, was in meinen Projekten passiert: wenn
etwas fertig wird, wenn ich beim Bauen über eine Falle stolpere oder wenn sich etwas Neues
anzuschauen lohnt. Zum Start stehen 44 Beiträge drin, sie reichen zurück bis Juli 2026.

<!-- mehr -->

## Statisch wie der Rest

Der Blog ist statisches HTML wie die übrige Seite. Es gibt keine Datenbank, kein CMS und nichts,
was beim Aufruf rechnet. Geschrieben wird in kleinen Markdown-Dateien, eine je Beitrag. Oben
steht ein kurzer Kopf mit Titel, Datum und Stichworten, darunter der Text:

```
---
titel: Mein neues Projekt
datum: 2027-01-05
tags: Python, Netzwerk
---
Erster Absatz. Er steht in der Übersicht.

## Abschnitt
Der Rest steht nur auf der Seite des Beitrags.
```

Zwischen den ersten Absatz und den Rest kommt eine Trennmarke als HTML-Kommentar. Sie ist hier
nicht abgedruckt, weil sie in jedem Beitrag nur einmal vorkommen darf.

Aus diesen Dateien baut `bauen.py` die Seiten. Das Skript hat rund 750 Zeilen und braucht nur die
Standardbibliothek von Python, kein Paket, nichts zu installieren. Es versteht eine kleine
Auswahl an Markdown: Überschriften, Listen, Tabellen, Codeblöcke, Links und Bilder. HTML im Text
reicht es nicht durch.

Ein neuer Beitrag geht damit so. Die Datei bekommt Datum und Kurznamen, der Rest sind drei Befehle:

```
blog/beitraege/2027-01-05-mein-neues-projekt.md

python blog/bauen.py --entwuerfe      mit Entwürfen, nur zum Ansehen
python blog/bauen.py                  Seiten und Feed schreiben
python blog/bauen.py --pruefen        passt alles zusammen?
```

Ansehen kann ich ihn vor dem Hochladen auf dem eigenen Rechner:

```
python -m http.server 8061
```

## Was dabei herauskommt

- **Die Übersicht.** Alle Beiträge, das Neueste oben, nach Monaten gruppiert. Von längeren
  Beiträgen steht dort nur der Anfang bis zur Trennmarke, dazu eine geschätzte Lesezeit bei 200
  Wörtern pro Minute.
- **Eine Seite je Beitrag** unter einer festen Adresse aus Datum und Namen.
- **Ein Feed** im Atom-Format mit den 20 neuesten Beiträgen.

Unter den Neuigkeiten stehen die Projekte, an denen ich zuletzt gearbeitet habe, mit Stand und
Link. Zum Start sind es neun. Die ganze Liste, nach Themen sortiert, bleibt auf
[clarkie.de/projekte](https://clarkie.de/projekte/).

![Kopf der Blog-Übersicht mit Monaten und Feed-Link](bilder/2026-12-20-blog-gestartet-uebersicht.png "Die Übersicht am ersten Tag: Monate wie Verzeichnisse, rechts oben der Feed")

## Kleine Regeln, die das Skript prüft

Ein paar Dinge erzwingt `bauen.py`, statt dass ich daran denken muss:

- Das Datum im Kopf muss zum Dateinamen passen. Ist nur der Monat bekannt, geht auch
  `datum: 2026-08`, dann zeigt der Beitrag nur den Monat.
- Bilder müssen als Datei im Blog liegen. Adressen fremder Server lehnt es ab, so lädt keine
  Seite etwas von Dritten nach.
- Jedes Bild bekommt Breite und Höhe ins HTML, damit beim Laden nichts springt.
- Mit `--pruefen` baut es alles im Speicher und schreibt nichts. Es meldet nur, ob die
  erzeugten Dateien noch zur Quelle passen, und nennt Fehler mit Datei und Zeile.

Unfertiges liegt in einem eigenen Ordner für Entwürfe. Der wird nicht gebaut und landet auch nie
im öffentlichen Repo.

Die Schaubilder in den Beiträgen sind kleine HTML-Seiten. Zum Bild macht sie ein Browser ohne Fenster.
Edge ist unter Windows ohnehin da:

```
msedge --headless=new --disable-gpu --hide-scrollbars ^
    --window-size=1200,630 --virtual-time-budget=6000 ^
    --screenshot=C:\Temp\bild.png file:///C:/Temp/schaubild.html
```

`--virtual-time-budget` gibt der Seite Zeit, Schriften zu laden, bevor das Bild entsteht. Der Pfad hinter
`--screenshot` muss vollständig sein, sonst landet die Datei irgendwo, nur nicht im aktuellen Ordner.

## Nachtrag: mehr Befehle

Am 26. Dezember 2026 habe ich die älteren Beiträge noch einmal überarbeitet. In fast allen stehen jetzt die
Befehle, die ich benutzt habe, und mehr davon, warum etwas so gelöst ist. Adressen, Pfade und Namen in den
Beispielen sind teilweise durch Platzhalter ersetzt.

## Mitlesen

Wer mitlesen will, ohne vorbeizuschauen, kann den [Feed](feed.xml) in einen Feed-Reader
eintragen. Kommentare gibt es keine. Wer etwas loswerden will, findet die Kontaktadresse im
[Impressum](https://clarkie.de/impressum/).
