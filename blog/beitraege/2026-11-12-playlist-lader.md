---
titel: Playlist-Lader: jedes Lied in drei Fassungen
datum: 2026-11-12
geaendert: 2026-12-26
tags: Musik, Python
link: https://git.clarkie.de/dasho/playlist-lader
linktext: Repo ansehen
privat: ja
bild: bilder/2026-11-12-playlist-lader-ablauf.png
bildtext: Laden, Trennen und Schreiben laufen gleichzeitig, die Grafikkarte gibt das Tempo vor
---
Der Playlist-Lader legt zu jedem Lied einer Playlist drei Fassungen an: das Original, eine
Instrumental- und eine Gesangsfassung. Die Trennung übernimmt eine KI auf der Grafikkarte. Das
Ganze ist eine einzelne EXE ohne Installation.

<!-- mehr -->

## Die Vorgaben

Die Liste für den ersten Tag war kurz: Links von YouTube oder SoundCloud rein, MP3s raus. Alles in
einem einzigen Ordner, ohne Unterordner, damit Musikprogramme es leicht finden. Kein Cover in den
Dateien. Zu jedem Lied immer Instrumental und Vocals. So schnell wie möglich, und am Ende eine EXE.

Heraus kommen je Lied drei Dateien nach dem Muster `Interpret - Titel.mp3`, dazu dieselbe Datei mit
dem Zusatz `(Instrumental)` und `(Vocals)`. Anhängsel wie „(Official Video)“, „[HD]“ oder „| Genre |
Label“ fliegen aus dem Namen. In den Tags stehen Titel, Interpret, Album (der Name der Playlist),
Nummer, Jahr und Genre, sofern die Quelle sie liefert. Was schon geladen ist, merkt sich das Programm
und überspringt es beim nächsten Lauf. Unterordner je Playlist gibt es nur auf Wunsch:

![Hilfe der Quelltext-Fassung](bilder/2026-11-12-playlist-lader-hilfe.png "Die Optionen, ausgegeben von der Quelltext-Fassung")

Ohne Argumente fragt das Programm nach einem Link. Auf der Kommandozeile geht es direkt:

```
Playlist-Lader.exe <Link>
Playlist-Lader.exe <Link> --max 5                         erst einmal nur fünf Lieder
Playlist-Lader.exe <Link> --ziel D:\Musik --ordner        Unterordner je Playlist
Playlist-Lader.exe <Link> --ohne-vocals --ohne-instrumental
Playlist-Lader.exe <Link> --bitrate 256 --parallel 4
```

Die vorletzte Zeile lädt nur die Originale und braucht die Grafikkarte gar nicht. `--parallel 4` hilft,
wenn YouTube bei acht gleichzeitigen Abrufen zickt.

## Drei Stufen gleichzeitig

Die Trennung macht BS-RoFormer, dasselbe Modell wie im Karaoke Maker. Das Instrumental ist die
Mischung minus Gesang. So geht nichts verloren, was nicht Gesang ist.

Die Grafikkarte ist der Engpass, also soll sie nie warten. Acht Lader holen parallel die Tonspuren,
säubern die Namen, schreiben das Original-MP3, schätzen das Tempo und dekodieren den Ton. Höchstens
vier fertige Lieder warten vor der Grafikkarte. Die rechnet eins nach dem anderen, ohne Pause. Vier
Schreiber kodieren derweil die getrennten Spuren. Die erste Fassung schaffte so rund 7,5 Sekunden
je Lied. Nach dem Feinschliff am zweiten Tag sind es im Dauerbetrieb 6,1 Sekunden. Das ist reine
Rechenzeit der Grafikkarte. Ohne Trennung dauert ein Lied etwa eine Sekunde.

Mehr ging nicht, und das habe ich gemessen. Stapel mit 2, 4 oder 8 Stücken sind gleich schnell, bei
12 bricht das Tempo ein. Mehr Überlappung der Trennfenster (2 statt 1,25) bringt das Ergebnis nur
4 dB näher an eine Rechnung mit vierfacher Überlappung, kostet aber das 1,6-fache an Zeit. Also
bleibt es bei 1,25. Allein der Import von torch dauert 5,4 Sekunden. Deshalb lädt das Modell im
Hintergrund, während noch Links eingelesen werden.

## Klang und Tempo

Geschrieben wird mit 320 kbit und gründlicher LAME-Einstellung. Der Ton geht als Fließkomma an
ffmpeg, umgerechnet wird mit dem soxr-Resampler. Kommt die Quelle schon als MP3 (SoundCloud), wird
sie unverändert übernommen statt ein zweites Mal verlustbehaftet kodiert.

Als ffmpeg-Aufruf sieht das so aus. `-compression_level 2` ist die gründliche Einstellung von LAME, der
Standard wäre 5:

```
ffmpeg -i quelle.webm -vn -af aresample=resampler=soxr:precision=28 -ar 44100 \
    -c:a libmp3lame -compression_level 2 -b:a 320k ziel.mp3
```

Die 320 kbit machen den Ton nicht besser als die Quelle. Sie halten nur den Verlust beim zweiten
Kodieren klein, denn YouTube liefert schon komprimiertes Opus oder AAC. Was in einer Datei wirklich
steckt, zeigt ffprobe:

```
ffprobe -hide_banner lied.mp3
```

Seit dem zweiten Tag stehen auch die BPM in den Tags. Die Erkennung ist selbst geschrieben: Anschläge
im Spektrum finden, Autokorrelation, dann ein Kamm über alle Vielfachen des Schlagabstands bis vier
Sekunden. Nur beim echten Tempo liegen alle Zähne auf Schlägen. Bei geradem Vier-Viertel-Takt stimmt
das, etwa bei 128, 140 oder 100 BPM. Drum and Bass erscheint dagegen als halbes Tempo, 87 statt 174.
Ein Merkmal, das DnB mit 174 sicher von Trap mit 87 trennt, habe ich nicht gefunden. Eine engere
Vorliebe für die Mitte machte es schlimmer und lieferte 116.

## Eine EXE mit 2,6 GB

PyInstaller packt Python, torch mit CUDA, das Trennmodell und ffmpeg in einen Ordner. Ein kleiner
Starter in C# trägt diesen Ordner als ZIP mit sich. Beim ersten Start entpackt er ihn einmalig,
das dauert 24 Sekunden und belegt 3,7 GB. Danach startet die EXE sofort. Alle drei Tage holt sie
sich das neueste yt-dlp, damit Downloads weiter gehen, wenn YouTube etwas ändert.

Was dabei schiefging:

- **torch lädt jede DLL in seinem Ordner.** Beim Abspecken musste eine weitere Bibliothek mit raus,
  die an einer schon entfernten hing. Zwei bestimmte cuDNN-Dateien müssen dagegen bleiben, sonst
  stürzt das Programm ab.
- **PowerShell 5.1.** Mit `$ErrorActionPreference='Stop'` brach das Bauskript an der ersten Zeile
  ab, die PyInstaller auf stderr schrieb.
- **Acht Abrufe auf einmal.** YouTube meldet dann vereinzelt „Requested format is not available“.
  Der Lader versucht es nach einer Pause erneut.
- **Testen.** Eine Suche ohne Längenfilter erwischt gern einen stundenlangen Mix.

Die EXE ist größer als die 2048 MB, die mein Forge je Anhang erlaubt. Das Release trägt sie deshalb
in zwei Teilen und eine kleine Batch-Datei, die sie zusammensetzt und die Prüfsumme kontrolliert.
Der Ordner mit den drei Fassungen ist heute die Grundlage für den DJ im Mischwerk.

Zusammensetzen lässt sich so etwas mit Bordmitteln. Das `/b` steht für binär, ohne es bricht `copy` bei
einem bestimmten Steuerzeichen ab:

```
copy /b Playlist-Lader.exe.001+Playlist-Lader.exe.002 Playlist-Lader.exe
certutil -hashfile Playlist-Lader.exe SHA256
```

Die Namen der Teile sind hier Beispiele. Gebaut wird mit `.\BAUEN.ps1`. Wer Python und die Pakete ohnehin
hat, startet stattdessen `python playlist_lader.py <Link>`.
