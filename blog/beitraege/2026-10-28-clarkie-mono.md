---
titel: Eine eigene Schrift: Clarkie Mono
datum: 2026-10-28
tags: Schrift, Python, clarkie.de
projekt: clarkie-mono
---
Seit heute ist clarkie.de in einer eigenen Schrift gesetzt: Clarkie Mono. Die erste Fassung war
eine Pixelschrift aus 5 × 7 Punkten, sah aber aus wie jede andere Terminalschrift. Die zweite
folgt einer einzigen Idee, der **Schnittkante**: Alle Striche sind gleich stark, und jedes freie
Strichende ist entlang derselben Diagonale „/“ abgeschnitten.

<!-- mehr -->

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
→ ← ↑ ↓  ✓ ✗  ┌──┬──┐ █▓▒░
```

## Wie sie entsteht

Gezeichnet ist keine Glyphe von Hand. Ein Python-Skript setzt jedes Zeichen aus Strichen
zusammen, vereinigt sie mit shapely, schneidet die Enden an, fast die Innenräume und schreibt mit
fontTools eine TTF- und eine WOFF2-Datei. 144 Zeichen sind drin: ASCII, Umlaute und ß, €, §, °,
deutsche Anführungszeichen, Pfeile, Häkchen und Kreuz, Block- und Rahmenzeichen. Einen fetten
Schnitt gibt es noch nicht; was hier fett aussieht, rechnet der Browser.
