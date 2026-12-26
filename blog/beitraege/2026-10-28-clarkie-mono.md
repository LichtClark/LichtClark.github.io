---
titel: Eine eigene Schrift: Clarkie Mono
datum: 2026-10-28
geaendert: 2026-12-26
tags: Schrift, Python, clarkie.de
bild: bilder/2026-10-28-clarkie-mono-schriftmuster.png
bildtext: Schriftmuster von Clarkie Mono: alle Strichenden im selben Winkel angeschnitten, Null mit Strich, i und l mit Füßen.
projekt: clarkie-mono
---
Seit heute ist clarkie.de in einer eigenen Schrift gesetzt: Clarkie Mono. Die erste Fassung war
eine Pixelschrift aus 5 × 7 Punkten, sah aber aus wie jede andere Terminalschrift. Die zweite
folgt einer einzigen Idee, der **Schnittkante**: Alle Striche sind gleich stark, und jedes freie
Strichende ist entlang derselben Diagonale „/“ abgeschnitten.

<!-- mehr -->

![Derselbe Text in der verworfenen Pixelschrift und in Clarkie Mono](bilder/2026-10-28-clarkie-mono-v1-v2.png "Oben die erste Fassung aus 5 × 7 Punkten, unten die Schnittkante")

## Die Regeln

- Strichstärke überall 90 von 1000 Einheiten
- jedes freie Strichende und jede äußere Ecke oben links und unten rechts schräg angeschnitten,
  immer im selben Winkel
- Innenräume kleiner angefast, Bögen eckig
- die Null mit Schrägstrich, i und l mit Füßen, damit nichts verwechselt wird

Die Zeilen unten sind kein Bild, sondern die Schrift selbst:

```
ABCDEFGHIJKLMNOPQRSTUVWXYZ ÄÖÜ
abcdefghijklmnopqrstuvwxyz äöü ß
0123456789  € § °  „Anführung“  «»
→ ← ↑ ↓  ✓ ✗  ┌──┬──┐ █▌▒░
```

## Wie sie entsteht

Gezeichnet ist keine Glyphe von Hand. Ein Python-Skript setzt jedes Zeichen aus Strichen
zusammen, vereinigt sie mit shapely, schneidet die Enden an, fast die Innenräume und schreibt mit
fontTools eine TTF- und eine WOFF2-Datei. 144 Zeichen sind drin: ASCII, Umlaute und ß, €, §, °,
deutsche Anführungszeichen, Pfeile, Häkchen und Kreuz, Block- und Rahmenzeichen. Einen fetten
Schnitt gibt es noch nicht; was hier fett aussieht, rechnet der Browser.

Ein Zeichen ist im Skript nur eine kurze Liste. `V()` ist ein senkrechter Strich, `Hz()` ein
waagrechter, `Dg()` eine Diagonale, dazu kommen Punkt, Ring und Rechteck. Jedes Strichende hat
eine Kappe: `"s"` für den Schrägschnitt oder `"b"` für stumpf, wenn der Strich an einen Stamm
stößt. Die Stämme stehen bei 95, 300 und 505 Einheiten. Wer ein Zeichen ändern will, ändert ein
paar Zahlen und baut neu.

So stehen ein paar Buchstaben wirklich im Skript. `XL`, `XM` und `XR` sind die drei Stämme, `CAP` ist die
Versalhöhe, `YT`, `YM` und `YB` sind die Höhen der waagrechten Striche:

```
XL, XM, XR = 95, 300, 505
YT, YM, YB = 655, 350, 45

g("H", V(XL, 0, CAP, "s", "s"), V(XR, 0, CAP, "s", "s"), Hz(YM, XL, XR, "b", "b"))
g("L", V(XL, 0, CAP, "b", "s"), Hz(YB, XL, R, "b", "s"))
g("E", V(XL, 0, CAP, "b", "b"), Hz(YT, XL, R, "b", "s"),
       Hz(YM, XL, 480, "b", "s"), Hz(YB, XL, R, "b", "s"))
```

Beim H liest sich das so: ein Stamm links, ein Stamm rechts, beide oben und unten schräg geschnitten.
Dazwischen ein Querstrich auf mittlerer Höhe, der an beiden Seiten stumpf an einen Stamm stößt. Die
Umlaute sind keine eigenen Zeichnungen, sie sind A, O und U mit zwei Punkten.

Gebaut wird mit einem Aufruf. Neben den beiden Schriftdateien entsteht ein Übersichtsblatt mit allen
Zeichen, auf dem Fehler sofort auffallen:

```
pip install fonttools shapely brotli
python build_font.py
```

`brotli` braucht fontTools für WOFF2, ohne es klappt nur die TTF.

## Maße

| | Einheiten von 1000 |
|---|---|
| Breite jedes Zeichens | 600 |
| Versalhöhe | 700 |
| x-Höhe | 500 |
| Unterlänge | 200 |
| Zeilenhöhe | 1100 |

Die WOFF2-Datei für die Website ist 4128 Byte groß, die TTF zum Installieren 11 KB.

## Drei Fallen beim Bauen

- **Kerben an den Stämmen.** Stumpfe Strichenden an einem Stamm müssen bis zu dessen Mitte
  reichen. Sonst bleiben nach dem Vereinigen und Anfasen kleine Kerben stehen.
- **Ein Schlüsselname.** In der Panose-Tabelle heißt das Feld für die Buchstabenform bei
  fontTools `bLetterForm`. Den Namen rät man leicht falsch.
- **Zeilenabstand.** Damit Browser und Programme den Zeilenabstand aus den Typo-Werten nehmen,
  braucht die Schrift das Flag `USE_TYPO_METRICS`. Das gibt es erst ab Version 4 der
  OS/2-Tabelle, also `setupOS2(version=4)`.

Auf clarkie.de lädt `style.css` die WOFF2-Datei per `@font-face`. Fehlt sie, springt Courier New
ein.

Eingebunden ist das in wenigen Zeilen:

```
@font-face {
  font-family: "Clarkie Mono";
  src: url("/assets/fonts/ClarkieMono-Regular.woff2") format("woff2");
  font-display: swap;
}
:root { --mono: "Clarkie Mono", "Courier New", monospace; }
body  { font-family: var(--mono); }
```

`font-display: swap` zeigt den Text sofort in der Ersatzschrift und tauscht ihn aus, sobald die Datei da
ist. Bei gut 4 KB sieht man den Wechsel kaum.
