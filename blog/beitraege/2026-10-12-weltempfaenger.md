---
titel: Weltempfänger: Radio, Musik und Kassetten
datum: 2026-10-12
geaendert: 2026-12-26
tags: Musik, Python, FastAPI
link: https://git.clarkie.de/dasho/weltempfaenger
linktext: Repo ansehen
projekt: weltempfaenger
bild: bilder/2026-10-12-weltempfaenger-partymodus.png
bildtext: Der Partymodus mit zwei Decks, Pads und Auto-DJ, hier noch ohne geladene Titel
---
Der Weltempfänger ist mein Musikspieler für Windows und Linux: Internetradio aus aller Welt,
Online-Musikquellen und die eigene Sammlung in einer Oberfläche. Statt Playlists gibt es
Kassetten. Das Ziel: alles ohne Abo und ohne Anmeldung.

<!-- mehr -->

## Worum es geht

Ich wollte weg von einem Musik-Abo, ohne auf die Bibliothek zu verzichten. Der Weltempfänger sucht
deshalb auf mehreren „Bändern“ gleichzeitig: YT Music, YouTube, SoundCloud, Deezer, Spotify-Links und
die eigene Sammlung. Dazu kommt jeder Link, den yt-dlp kennt. Die Bedienung folgt der Metapher eines
alten Radios: Die Senderskala oben wählt das Band, Playlists sind Kassetten mit Banderole und
Spielzeit wie C46 oder C90, und „Überspielen“ holt Musik aus anderen Diensten.

Überspielen versteht Links, Google-Takeout, den Datenexport von Spotify, CSV-Dateien und M3U-Listen.
Titel von Spotify oder Deezer bekommen automatisch einen Partner bei YT Music. Verglichen werden Titel,
Künstler, Länge und ISRC. Karaoke-Fassungen, Cover und Remixe erkennt der Abgleich und wertet sie ab.

## Wie es gebaut ist

Ein FastAPI-Server löst die Quellen auf und reicht den Ton mit Spul-Unterstützung durch. Die Oberfläche
läuft in einem eigenen App-Fenster ohne Konsole und hat zwei Decks mit Web Audio. Vor dem Abspielen
misst der Server jeden Titel: Stille am Anfang, hörbares Ende, Lautheit nach BS.1770, Tempo und
Taktanfang. Übergänge sitzen dadurch am hörbaren Ende, und alle Titel spielen auf −14 LUFS angeglichen.

Am 18. Oktober kamen Internetradio dazu (alle 242 Länder und gut 2000 Genres aus radio-browser.info,
später mit zehn Minuten Zurückspulen je Sender), ein Equalizer mit zehn Bändern und ein eigenes Symbol
in der Taskleiste. Seit dem 19. Oktober gibt es ein Setup mit eigenem Python, ffmpeg und Node.js, heute
rund 137 MB, dazu eine Update-Funktion mit SHA256-Prüfung. Seit dem 25. Oktober gibt es ein Debian-Paket. Gebaut
wird es mit reinem Python, also auch unter Windows. Getestet habe ich es in einem Wegwerf-Container auf
einem Raspberry Pi mit arm64.

## Der Partymodus

Einen Tag nach dem Start wollte ich einen DJ, bei dem man den Übergang nicht merkt. Daraus wurde
ein Drehbuch je Titelpaar: Drop auf Drop, Loop-Bett, Intro-Loop des Neuen oder bei sehr verschiedenem
Tempo ein Ausstieg über Filter. Alles läuft auf der Uhr des AudioContext. Loops sind vorbereitete Puffer
mit überblendeter Naht. Gemessen liegt der Phasenfehler bei 1 bis 4 ms, die Einsätze bei ±6 ms. Darunter
gibt es Pads wie an einem DJ-Controller und einen Auto-DJ, der den nächsten Titel nach Tempo, Tonart auf
dem Camelot-Rad und Energie wählt.

Drei Messungen haben dabei viel geändert:

- Das Schlagraster lag bei vier von fünf Titeln auf dem Offbeat, weil die Hi-Hats die Anschlagskurve
  beherrschen. Jetzt prüft die Analyse das Raster zusätzlich an den Anschlägen unter 150 Hz und klappt
  es bei Bedarf um einen halben Schlag.
- Ein `<audio>`-Element klingt 2,9 ms hinter der Zeit, die es meldet. Das hat eine Kreuzkorrelation
  gezeigt, seitdem wird es ausgeglichen.
- ffmpegs Zeitstrecker rubberband bringt etwa 0,5 s Verzögerung mit, die er nicht meldet. Für
  Ausschnitte nehme ich deshalb atempo, das bleibt bei ±5 ms.

## Vom Lied zur Zahlenreihe

Jede dieser Messungen beginnt gleich: ffmpeg liest die Quelle, wirft das Bild weg und gibt eine
Mono-Spur als Fließkommazahlen auf die Standardausgabe. Von dort landet sie ohne Umweg über eine Datei
in NumPy:

```
args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
        "-t", str(MAX_SECONDS), "-i", src,
        "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1"]
out = subprocess.run(args, capture_output=True, timeout=180)
ton = np.frombuffer(out.stdout, dtype=np.float32)
```

`-nostdin` ist wichtig, sonst wartet ffmpeg im Hintergrund unter Umständen auf eine Taste.

Lautheit und Stille eines Liedes kann man mit ffmpeg auch von Hand nachsehen. Der erste Befehl endet mit
einer Zeile `I:` in LUFS, der zweite nennt Anfang und Ende jeder stillen Stelle:

```
ffmpeg -hide_banner -i lied.mp3 -af ebur128 -f null -
ffmpeg -hide_banner -i lied.mp3 -af silencedetect=noise=-50dB:d=0.5 -f null -
```

Steht dort zum Beispiel −9 LUFS, spielt der Weltempfänger das Lied 5 dB leiser, damit es bei −14 liegt.

## Ohne Anmeldung, ohne Aussetzer

YouTube weist Server ohne Anmeldung zeitweise als Bot ab. Ein Titel, der nicht spielt, ist deshalb
eingeplant und kein Fehler:

![Ausweichkette beim Abspielen](bilder/2026-10-12-weltempfaenger-ausweichkette.png "Fünf Stufen, bevor ein Titel übersprungen wird, und die gemessene Zeit bis zum Ton")

Eine Lehre daraus: Jede Ausweich- und Vorlade-Logik zählt Anfragen gegen YouTube. Als die damalige
Fassung von yt-dlp keine Tonspur mehr bekam, fragte der Weltempfänger für jeden Titel vier Wege
gleichzeitig. YouTube sperrte daraufhin die ganze Adresse. Seitdem wartet er eine Sperre mit
wachsenden Pausen von 5 bis 60 Minuten ab, statt sie mit weiteren Anfragen zu verlängern.

Die Tonspur sucht yt-dlp nach einer Wunschliste aus. Zuerst Opus über eine einfache Verbindung, dann
jede andere Tonspur, die ohne zerstückeltes HLS auskommt:

```
bestaudio[protocol=https][acodec=opus]/bestaudio[protocol=https]/bestaudio[protocol=http]
```

Welche Fassungen es zu einem Titel überhaupt gibt, zeigt `yt-dlp -F <Adresse>`. Spielt etwas nicht, ist
das der erste Blick. Der zweite ist `yt-dlp -U`, denn oft ist nur die Fassung zu alt.

## Was sonst knifflig war

- **Fehlende Symbole.** Im App-Fenster fehlten Icons und Cover. Schuld waren Browser-Erweiterungen: Ein
  Dunkelmodus schrieb die Strichfarbe der Symbole um, ein Werbeblocker sperrte die Bildserver. Das
  App-Fenster läuft jetzt mit eigenem Profil und ohne Erweiterungen.
- **Spotify.** Die Suche der Spotify-API verlangt seit Februar 2026 ein Premium-Konto beim Besitzer
  der Entwickler-App. Links und Überspielen gehen trotzdem, das Deezer-Band liefert denselben Katalog.
- **Taskleiste.** Angeheftet zeigte das App-Fenster das Symbol des Browsers. Jetzt bekommt jedes
  Fenster eine eigene App-Kennung samt Symbol und Startbefehl.

## Installieren und starten

Unter Windows ist es das Setup aus dem Repo. Die Prüfsumme steht im Release daneben und lässt sich mit
Bordmitteln vergleichen:

```
certutil -hashfile Weltempfaenger-Setup-1.3.exe SHA256
```

Unter Debian, Ubuntu und Mint:

```
sudo apt install ./weltempfaenger_1.3_all.deb
weltempfaenger
```

Das `./` ist nötig, sonst sucht apt das Paket in den Paketquellen statt im Ordner. Auf anderen
Distributionen hilft `sh linux/install.sh`. Aus dem Quelltext geht es überall, wo Python und ffmpeg da
sind:

```
python -m pip install -r requirements.txt
python server.py --no-browser --port 8043
```

Danach liegt die Oberfläche unter `http://localhost:8043`. Das Debian-Paket baue ich mit
`python installer/build-deb.py`. Ein `.deb` ist nur ein ar-Archiv mit zwei tar.gz-Dateien darin, das
kann Python ohne fremde Hilfe schreiben. Eine Falle gibt es trotzdem: Shell-Skripte müssen vorher auf
LF-Zeilenenden umgestellt werden, sonst starten sie unter Linux nicht.

Den Weltempfänger gibt es auch als [eigene App fürs Handy](2026-10-19-weltempfaenger-android/).
