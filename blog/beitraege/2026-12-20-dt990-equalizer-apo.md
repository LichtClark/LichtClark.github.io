---
titel: DT 990 an der Sound Blaster AE-7: neutral entzerrt und nachgemessen
datum: 2026-12-20
geaendert: 2026-12-26
tags: Audio, Equalizer APO, Messen
bild: bilder/2026-12-20-dt990-frequenzgang.png
bildtext: Gemessene Korrektur (blau, mit Vorverstärkung) und das Crossfeed von links nach rechts (orange)
link: https://git.clarkie.de/dasho/soundblaster-dt990
linktext: Repo soundblaster-dt990
privat: ja
projekt: soundblaster-dt990
---
Der Beyerdynamic DT 990 mit 600 Ω klingt ab Werk scharf: Zischlaute und Becken stechen heraus,
unten fehlt Tiefbass. An meiner Sound Blaster AE-7 läuft er jetzt hinter einer genauen Korrektur
in Equalizer APO und einem dezenten Crossfeed, so eingestellt, dass nichts übersteuert.
Nachgemessen habe ich zweimal: einmal ohne Ton, einmal am echten Gerät.

<!-- mehr -->

## Die Kette

- Kopfhörer-Verstärkung der AE-7 auf **Hoch (150–600 Ω)**, denn 600 Ω brauchen Spannung.
- Creative-Equalizer, SBX und Direktmodus **aus**, damit nur an einer Stelle korrigiert wird.
- **Equalizer APO 1.4.2** nur auf dem Ausgang „Lautsprecher (Sound Blaster AE-7)“, an dem der
  Kopfhörer hängt.

## Die Korrektur

Grundlage ist die AutoEQ-Korrektur für den „DT 990 (fresh earpads)“ aus der Messung von
oratory1990: zehn parametrische Filter. Für die 600-Ω-Fassung gibt es keine eigene Messung,
akustisch ist es derselbe Hörer. Die Kurve

- senkt die Schärfe bei 8–10 kHz ab,
- setzt eine schmale Kerbe bei 5,85 kHz, die mit den zehn festen Bändern des Creative-EQ nicht
  zu treffen ist,
- hebt den Tiefbass an, der beim offenen DT 990 abfällt,
- und füllt die Mitten um 500 Hz etwas auf, damit Stimmen voller klingen.

Dazu kommt ein Hochpass bei 14 Hz. Ohne ihn hebt der Bass-Filter auch Infraschall an, den
niemand hört und der nur Reserve kostet. Ich habe mich für die **neutrale** Abstimmung
entschieden; eine Variante mit Extra-Bass (+3,5 dB bei 60 Hz) liegt fertig in der Datei, ist
aber ausgeschaltet.

## Alle Filter zum Abschreiben

So steht die Korrektur in `dt990.txt`. Die Hauptdatei `config.txt` bindet sie nur ein:

```
Include: dt990.txt
Include: crossfeed.txt
```

```
Preamp: -6.5 dB
Filter 1: ON LSC Fc 105 Hz Gain 10.2 dB Q 0.70
Filter 2: ON PK Fc 536 Hz Gain 3.1 dB Q 0.49
Filter 3: ON PK Fc 64 Hz Gain -7.5 dB Q 0.37
Filter 4: ON PK Fc 7739 Hz Gain -4.6 dB Q 1.05
Filter 5: ON PK Fc 633 Hz Gain 0.7 dB Q 2.48
Filter 6: ON HSC Fc 10000 Hz Gain -11.8 dB Q 0.70
Filter 7: ON PK Fc 8968 Hz Gain 4.4 dB Q 0.59
Filter 8: ON PK Fc 5846 Hz Gain -5.4 dB Q 5.18
Filter 9: ON PK Fc 3201 Hz Gain -0.2 dB Q 1.07
Filter 10: ON PK Fc 1131 Hz Gain -1.1 dB Q 3.36
Filter 11: OFF PK Fc 60 Hz Gain 3.5 dB Q 0.80
Filter 12: ON HPQ Fc 14 Hz Q 0.71
```

`PK` ist eine Glocke, `LSC` und `HSC` sind Kuhschwanzfilter für unten und oben, `HPQ` ist der Hochpass. Ein
großes `Q` macht einen Filter schmal. Filter 8 mit 5,18 ist die Kerbe gegen das Zischeln, Filter 2 mit
0,49 hebt dagegen einen breiten Bereich an.

Dass Filter 1 um 10,2 dB anhebt, sieht schlimmer aus, als es ist. Filter 3 zieht im selben Bereich 7,5 dB
wieder ab. Erst die Summe ist die Kurve, deshalb darf man keinen davon einzeln weglassen. Die beiden
letzten sind von mir: 11 ist der Extra-Bass und ausgeschaltet, 12 der Hochpass.

Die Dateien liegen unter `C:\Program Files\EqualizerAPO\config`. Equalizer APO übernimmt eine Änderung, sobald
sie gespeichert ist, ganz ohne Neustart.

## Nie ins Plus

Die größte Anhebung der Kurve liegt bei +5,8 dB um 19 Hz. Die Vorverstärkung steht deshalb auf
−6,5 dB, die lauteste Stelle landet bei −0,7 dB. Wie es nicht geht, zeigte mein altes
Creative-Preset „Bass“: +8,5 dB bei 62 Hz **und** +5 dB Vorverstärkung, also bis zu 13,5 dB
über Vollaussteuerung. Laute Musik übersteuerte digital.

## Crossfeed aus Bordmitteln

Equalizer APO hat kein eingebautes Crossfeed. Eine kleine Datei baut eins aus Mitte und Seite:

```
Channel: all
Copy: L=L+R
Copy: R=L+-2*R
Channel: R
Filter: ON LSC Fc 700 Hz Gain -6.0 dB Q 0.50
Channel: all
Copy: L=0.5*L+0.5*R
Copy: R=L+-1*R
```

Erst werden L und R zu Mitte (L+R) und Seite (L−R), dann wird die Seite unterhalb von etwa
700 Hz um 6 dB leiser, dann geht es zurück nach L und R. Mono-Inhalt wie Gesang bleibt exakt
gleich laut. Hart links gemischter Bass kommt rechts mit etwa −12 dB an, ähnlich wie bei
Lautsprechern. Weil nur L und R angefasst werden, bleiben die Surround-Kanäle von Spielen
unberührt.

## Nachgemessen

- `messen.py` schickt einen Impuls offline durch die aktive Konfiguration (mit `Benchmark.exe`
  aus Equalizer APO) und zeichnet daraus das Diagramm oben, ganz ohne Ton.
- `loopback_test.py` spielt vier Sekunden leises Rauschen links und hört über den
  WASAPI-Loopback der Karte mit, ob die Korrektur wirklich wirkt. Nach einem Neustart meldete
  er „Equalizer APO AKTIV“, und die Werte stimmten mit der Offline-Messung überein.

Aufgerufen werden beide im Ordner des Repos:

```
python werkzeuge\messen.py --bild kurve.png
python werkzeuge\loopback_test.py --selbsttest
python werkzeuge\loopback_test.py
```

Eine Falle dabei: `Benchmark.exe` schreibt nur 16 bit. Mit einem schwachen Messimpuls rundet es
die leisen Bass-Ausläufer weg und zeigt im Tiefbass bis zu 0,5 dB zu wenig Anhebung. Erst mit
einem kräftigen Impuls passte die Messung zum Filtermodell – und die Vorverstärkung ging von
−6,0 auf −6,5 dB.

## Gut zu wissen

- Exklusivmodus und ASIO, etwa in manchen Playern oder in FL Studio, gehen an Equalizer APO
  vorbei und klingen unkorrigiert.
- Wer an der AE-7 auf Lautsprecher umschaltet, sollte die Kopfhörer-Korrektur abschalten: ein
  `#` vor die beiden `Include`-Zeilen in `config.txt`.

Quellen: [AutoEQ](https://github.com/jaakkopasanen/AutoEq) (Ordner `results/oratory1990`) und
die [Konfigurationsreferenz von Equalizer APO](https://sourceforge.net/p/equalizerapo/wiki/Configuration%20reference/).
