---
titel: Ein Netzplan aus einer einzigen Quelle
datum: 2026-10-11
tags: CCNP, Python, SVG
---
Für mein CCNP-Übungsnetz mit drei Standorten wollte ich keinen Netzplan von Hand zeichnen, der
nach der ersten Änderung veraltet ist. Ein Python-Skript erzeugt ihn aus einer Datenquelle: als
SVG, als HTML-Seite und als Kabelliste.

<!-- mehr -->

Bei jedem Lauf schreibt es ein Prüfprotokoll, das Widersprüche in den Daten meldet. Zwei Tage
später kamen Beispielkonfigurationen für die Rechenzentrumsteile dazu, ebenfalls gegen eine
Spezifikation geprüft. Die Grafik ist rund 11 000 Bildpunkte breit und zum Hineinzoomen gedacht.
