---
titel: DT 990 an der Sound Blaster AE-7: neutral entzerrt und nachgemessen
datum: 2026-12-20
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
