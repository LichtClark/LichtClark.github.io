---
titel: Klangmandala: Bilder zum PC-Ton
datum: 2026-11-21
geaendert: 2026-12-26
tags: Musik, Electron, WebGL
bild: bilder/2026-11-21-klangmandala-pult.jpg
bildtext: Die erste Fassung im Prüflauf: Programm „Kosmos“ zum Systemton, unten das Pult
---
Klangmandala ist ein Visualizer für alles, was der PC gerade abspielt. Aus dem Ton entstehen
Bilder: Fraktale, Mandalas, Blüten, Polarlicht und Rosenfenster. Die App erkennt Tempo, Break,
Aufbau und Drop und wechselt im Takt.

<!-- mehr -->

## Vom Browser auf den Desktop

Am 21. November wollte ich einen Visualizer mit Mandala- und Mandelbrot-Effekten. Die erste Fassung
war eine einzelne HTML-Seite mit WebGL2-Shadern. Kurz danach sollte sie als PC-App laufen und den
Systemton nehmen, also einfach alles, was gerade spielt. Daraus wurde eine Electron-App mit
Startdatei. Das Pult hält sich an eine Lichtorgel: drei Lampen für Bass, Mitte und Höhe, eine für
den Drop und Programmtasten mit LED.

## Den Systemton abgreifen

Chromium kann den Systemton eigentlich selbst mitschneiden. An meiner Soundkarte, einer AE-7 mit
sechs Kanälen und 96 kHz, scheiterte das aber jedes Mal mit „Could not start audio source“. Das
passierte in Edge und in Electron gleichermaßen, egal welche Schalter ich setzte.

Die Lösung ist ein kleiner Helfer in C#. Er greift mit NAudio per WASAPI-Loopback den
Standardausgang ab, mischt links und rechts zu Mono, halbiert 96 auf 48 kHz und schreibt 16-Bit-Proben
auf stdout. Electron reicht sie an die Seite weiter, die ihre eigene FFT rechnet. Gerätewechsel
prüft der Helfer alle zwei Sekunden selbst, weil NAudio die Benachrichtigung von Windows intern
festhält.

Das Abgreifen selbst ist mit NAudio nicht viel Code. Hier auf den Kern gekürzt:

```
var geraet   = new MMDeviceEnumerator().GetDefaultAudioEndpoint(DataFlow.Render, Role.Multimedia);
var aufnahme = new WasapiLoopbackCapture(geraet);
aufnahme.DataAvailable += (_, e) => Verarbeite(e.Buffer, e.BytesRecorded);
aufnahme.StartRecording();
```

`DataFlow.Render` ist der Punkt, an dem man leicht falsch abbiegt. Gemeint ist das Ausgabegerät, nicht ein
Mikrofon. Loopback heißt, dass Windows dessen Ton noch einmal zum Mitlesen herausgibt. Ist es am PC still,
kommen gar keine Daten. Das ist kein Fehler, das Programm muss damit nur rechnen.

## Der Musik folgen

![Vom Systemton zum Bild](bilder/2026-11-21-klangmandala-ablauf.png "Ton-Helfer, Analyse und Shader, dazu die Werte aus dem Prüflauf")

Am Nachmittag sollte sich alles von selbst anpassen: Empfindlichkeit, Farben,
Bewegung, passend zum Drop und schneller bei hohem Tempo. Dafür gibt es jetzt ein Tempo-Raster, das
Schläge 50 ms im Voraus vorhersagt, damit Bild und Ohr zusammenfallen. Die Abschnitte erkennt die App
am Bass: Zieht er sich zurück, ist es ein Break. Steigen die Höhen, ist es ein Aufbau. Kommt der Bass
mit Kick zurück, ist es der Drop, mit Lichtblitz, neuer Farbe und neuem Programm im selben Moment.
Der Pegel regelt sich je Band selbst, die Bewegung läuft mit dem Tempo mit.

Geprüft wird ohne sichtbares Fenster. Ein Prüflauf startet die App stumm mit eigenem Profil, spielt
einen eingebauten Demo-Beat mit Break, Aufbau und Drop und speichert Bilder und ein Protokoll. Auf
der RTX 4080 läuft das bei voller Auflösung mit 241 Bildern pro Sekunde.

Gestartet wird der Prüflauf mit einem Schalter und einem Ordner für die Ergebnisse:

```
Klangmandala.exe --pruef=D:\Temp\pruef                  ganzer Ablauf, Bilder aller Programme
Klangmandala.exe --pruef=D:\Temp\pruef --kurz           nur der Systemton
Klangmandala.exe --pruef=D:\Temp\pruef --demo=46        kürzerer Demo-Beat
```

Zu jedem Programm steht im Protokoll auch, welcher Anteil der Bildpunkte dunkel geblieben ist. So fallen
Motive auf, die den Bildschirm nicht füllen, ohne dass ich 50 Bilder einzeln ansehen muss.

## 50 Programme aus 18 Motiven

![Alle 50 Programme](bilder/2026-11-21-klangmandala-programme.jpg "Alle 50 Programme im Prüflauf vom 21. November")

Am Abend fiel mir auf einem Bildschirmfoto auf: An den Seiten war es leer, und alles sah sehr nach Computer
oder KI aus. Daraus wurden 50 Programme aus 18 Motiven, vom Mandelbulb über Rosenfenster und Blüten
bis zu Chladni-Klangfiguren. Jedes Programm ist ein Motiv mit eigener Spielart, Farbe und Spiegelung,
und jeder Auftritt fällt etwas anders aus. Die Automatik meidet die letzten 14 Programme und nie
zweimal dasselbe Motiv. Zwei Häkchen kommen dazu: „Überlagern“ legt die Umgebung eines passenden
zweiten Motivs darüber, „Kaleidoskop“ spiegelt die Mitte über das ganze Bild.

Der Mandelbrot-Tauchgang zoomt bis 1 zu 10¹³. Mit einfacher Genauigkeit auf der Grafikkarte geht
das nur mit Störungsrechnung: Ein Referenzpunkt wird genau gerechnet, die übrigen Pixel nur als
Abweichung davon. Wird eine Abweichung zu groß, setzt die Rechnung sie wieder am Anfang der
Referenzbahn auf. Die Zielpunkte verfeinert ein
Newton-Verfahren.

## Was nach KI aussah

- **Nebel.** Ein weicher Rauschnebel im Hintergrund sollte leere Stellen füllen. Genau der wirkte
  nach KI. Er flog raus, an seine Stelle kamen Lichtadern und eine Welle auf jedem Schlag.
- **Gravierte Linien.** Feine Guillochen wirkten technisch und verschwanden wieder.
- **Nachleuchten.** Das Nachbild mit Zoom zog feine Linien als Moiré-Schleier über alles. Jetzt wird
  es vorher weichgezeichnet.
- **Schneeflocken.** Der Schneefall war Partner fast aller Motive und kam viel zu oft. Er bleibt
  jetzt dem Polarlicht vorbehalten.

Einen Tag später tauschte ich Wasser, Eiskristall und Pfauenrad gegen weitere Fraktale, weil es
langsam wirkte und fraktaler sein sollte. Am 239-Hz-Monitor rechnet die App seitdem nur jedes zweite Bild und
läuft so gleichmäßig mit 120 Bildern pro Sekunde.

## Bauen

Zuerst der Helfer für den Ton, dann die App:

```
cd tonabgriff
dotnet publish -c Release -o ..\ton
cd ..
npm install
node bauen.mjs
```

Das Packen steht in einer eigenen Datei und nicht als npm-Skript. Die Ausschlussliste besteht aus
regulären Ausdrücken mit `^` am Anfang, und genau dieses Zeichen verschluckt die Windows-Konsole. Beim
ersten Versuch flog dadurch ausgerechnet der Ton-Helfer aus dem Paket.
