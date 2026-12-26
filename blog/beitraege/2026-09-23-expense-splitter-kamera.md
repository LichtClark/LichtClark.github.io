---
titel: Expense Splitter liest Belege mit der Kamera
datum: 2026-09-23
geaendert: 2026-12-26
tags: Browser, PWA, OCR
bild: bilder/2026-09-23-expense-splitter-kamera-ablauf.png
bildtext: Vom Foto zum Betrag an einem selbst erzeugten Testbon. Ecken und Ergebnis stammen aus echten Läufen von docscan.js und parseReceipt(), der OCR-Text mit typischen Lesefehlern ist nachgestellt.
link: https://split.clarkie.de/
linktext: Expense Splitter öffnen
projekt: expense-splitter
---
Der Expense Splitter teilt Gruppenausgaben fair auf: wer was bezahlt hat und wer wem wie viel
schuldet. Seit heute liest er Kassenbons mit der Kamera. Betrag, Datum und Geschäft tragen sich
selbst ein, und alles passiert auf dem Handy, kein Foto geht an einen fremden Dienst.

<!-- mehr -->

## Bon finden und gerade rücken

„Beleg scannen“ öffnet die Kamera direkt in der App. `docscan.js` sucht im verkleinerten
Graubild die größte helle Fläche, legt eine konvexe Hülle darum und daraus das Viereck mit der
größten Fläche. Hält man kurz still, löst die App von selbst aus. Eine Homographie entzerrt dann
die Perspektive, sodass aus einem schräg fotografierten Bon ein gerades Rechteck wird. Passt der
Rahmen nicht, zieht man die vier Ecken zurecht. Eine Bibliothek brauchte das nicht, es ist reine
Bildrechnung in JavaScript.

Dazu gibt es einen Blitz-Knopf für dunkle Restaurants, und Fotos aus der Galerie lassen sich genauso
zuschneiden. Die Kamera geht nach der Aufnahme sofort aus. Gespeichert wird nur der
zugeschnittene Beleg, verkleinert und ohne Standortdaten.

## Texterkennung im Browser

Gelesen wird mit Tesseract.js 7, das ich selbst ausliefere, samt deutscher Sprachdatei mit
1,3 MB. Geladen wird erst beim ersten Scan, einmalig rund 5 MB. Die Dateien liegen danach in einem
eigenen Cache, der App-Updates übersteht. Vor dem Lesen wird das Bild in Graustufen umgerechnet,
im Kontrast angehoben und auf höchstens 1800 × 3200 Pixel begrenzt.

Eine Falle steckte im Seitenlayout-Modus von Tesseract. Die Modi 3 (automatisch) und 4 (eine
Spalte) trennten die rechte Preisspalte vom Rest und verloren die Beträge. Modus 6 liest den Bon
als einen Textblock und behält die Zeilen zusammen. Ist das Ergebnis unsicher, folgt ein zweiter
Durchgang mit Modus 11 für verstreuten Text.

Im Code ist das ein einziger Wert, der vor jedem Lesen gesetzt wird. Die Dateien kommen alle vom
eigenen Server, deshalb ist auch der Umweg über einen Blob-Worker abgeschaltet:

```
const worker = await Tesseract.createWorker('deu', 1, { workerBlobURL: false, /* eigene Pfade */ });
await worker.setParameters({ tessedit_pageseg_mode: '6' });
const { data } = await worker.recognize(bild);
```

Wer den Unterschied selbst sehen will, kann ihn am PC mit dem Kommandozeilenprogramm von Tesseract
nachstellen. Bei Modus 4 fehlen auf vielen Bons die Preise, bei Modus 6 stehen sie in der Zeile:

```
tesseract bon.png stdout -l deu --psm 4
tesseract bon.png stdout -l deu --psm 6
```

Zwei Scans dürfen nie gleichzeitig laufen. Einstellung und Lesen gehören zusammen, sonst liest der
erste Scan mit dem Modus des zweiten. Die App stellt sie deshalb in eine Warteschlange.

## Aus Text werden Zahlen

Die eigentliche Arbeit macht `parseReceipt()`. Es ordnet jede Zeile ein: Summe, Zahlung,
Zwischensumme oder Rauschen. Dabei

- erkennt es Schlüsselwörter auch mit einem Lesefehler,
- repariert typische Verwechsler wie `O` statt `0` oder `l` statt `1`,
- rechnet bei Barzahlung „Gegeben minus Rückgeld“ nach,
- erkennt Trinkgeld auf Kartenbelegen und überspringt Steuertabellen,
- nimmt kein Datum aus der Zukunft,
- und erkennt bekannte Marken im Kopf des Bons.

Bei Franken, Kronen, Złoty, Pfund oder Dollar stellt sich die Währung um. Liegt die App daneben,
tippt man einen der anderen Beträge vom Beleg an. Was man selbst eingetippt hat, überschreibt sie
nie.

Ein paar echte Fälle, an denen man sieht, warum das nicht mit einem einzigen Suchmuster geht:

| Auf dem Bon gelesen | Bedeutung |
|---|---|
| `2O,OO` | 20,00, das O ist eine Null |
| `32.3S` | 32,35, das S ist eine Fünf |
| `l2,5O` | 12,50 |
| `5UMME` | Summe |
| `0,2l` | bleibt eine Menge, kein Preis |
| `6x0,33` | bleibt eine Menge, kein Preis |

Die letzten beiden Zeilen sind die gemeinen. Repariert man zu eifrig, wird aus einem Glas Cola ein
Betrag. Die Korrektur arbeitet deshalb Wort für Wort und nicht über den ganzen Text.

## Die Lektion vom Auswendiglernen

Mein erster Parser bestand eine Sammlung von 84 Bons aus acht Ländern. Dann kam eine zweite
Sammlung mit 61 gezielt schweren Bons aus zwölf Ländern, und er las nur 32 davon richtig. Er
hatte die erste Sammlung gelernt, nicht Kassenbons. Ich habe ihn danach an vielen Stellen
umgebaut, etwa mit einer eigenen Klasse für „zu zahlen“ in mehreren Sprachen und Regeln für
getrennte Wort- und Zahlenspalten.

Der eigentliche Test kam danach: 50 Bons, die vor der Überarbeitung niemand angesehen hatte.
Ergebnis: Betrag, Datum und Geschäft 50 von 50, die Währung 49 von 50. Beim fünfzigsten blieb sie
offen, falsch war keine. Alle drei Sammlungen laufen seitdem mit festen Mindestquoten in der
Testsuite mit. Im Dezember meldete ein Lauf 7815 bestandene Tests.

## Nur für die Gruppe

Mit den Belegfotos habe ich auch das Rechtemodell umgebaut. Ausgaben, Zahlungen und Belege sieht
nur, wer Mitglied der Gruppe ist. Gruppen funktionieren dabei über mehrere Geräte hinweg.

Seit dem 20. Oktober läuft die App nicht mehr bei einem Cloud-Anbieter, sondern auf eigener
Hardware. Angemeldet wird man mit dem clarkie-Konto.
