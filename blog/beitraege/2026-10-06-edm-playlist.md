---
titel: EDM-Playlist: die eigene Sammlung sortiert
datum: 2026-10-06
geaendert: 2026-12-26
tags: Musik, Python
bild: bilder/2026-10-06-edm-playlist-punkte.png
bildtext: Jeder Hinweis bringt Punkte, ab drei Punkten kommt ein Titel in die Playlist
---
Eine große Musiksammlung, und ich wollte daraus nur die elektronische Musik. EDM-Playlist erkennt
EDM in der eigenen Sammlung und baut daraus Playlists. Was fehlt, lädt es auf Wunsch nach.

<!-- mehr -->

## Das Problem

Die Sammlung hat praktisch keine Genre-Tags. Ein Filter auf „Electronic“ hätte fast nichts gefunden.
Die Erkennung muss also aus dem arbeiten, was da ist: Dateinamen, Ordner, Künstler, Zusätze wie
„(… Remix)“ im Titel, dazu ein Blick ins Netz. Mein Anspruch war, dass auch Titel von Kanälen wie NCS
oder Monstercat sicher drin landen und Rap oder Rock sicher draußen bleiben.

## Punkte statt Ja oder Nein

Jeder Hinweis bringt Punkte, ein paar ziehen welche ab. Ab drei Punkten gilt ein Titel als EDM. Die
Grundlage sind Listen im Skript: 575 Künstler, 139 Labels und Kanäle, 127 Genre-Begriffe. Was danach
noch unsicher ist, fragt das Skript bei der offenen Deezer-API nach, ohne Schlüssel und mit kleiner
Pause zwischen den Anfragen. Zuerst sucht es nach dem Künstler und zählt die Genres seiner Alben.
Bringt das nichts Eindeutiges, sucht es nach dem konkreten Titel. Alle Antworten landen in einer
SQLite-Datei und werden nie zweimal abgefragt.

Im dritten Durchgang lernt das Skript: Wer mindestens zwei Punkte über der Schwelle liegt, gilt als
sicherer EDM-Künstler, und seine anderen Titel bekommen vier Punkte dazu. Bei Remixen lernt es nur
den Remixer. Sonst würde ein Popsänger mit einem einzigen Remix plötzlich zum EDM-Künstler.

Am Ende steht ein Bericht mit einer Begründung je Titel, etwa „Label/Kanal …; Deezer: Dance“.
Titel mit ein oder zwei Punkten stehen dort als Grenzfälle, und man kann die Schwelle senken. Im
ersten richtigen Lauf landeten 2441 Titel in der Playlist, 8 waren Grenzfälle, 149 kein EDM.

## Drei Wege zur Playlist

- `auto` erkennt EDM selbst, wie oben beschrieben. Optional misst es das Tempo: 30 Sekunden aus der
  Mitte des Stücks, Autokorrelation der Anschläge, Ergebnis gespeichert.
- `liste` nimmt eine Textdatei mit „Künstler - Titel“ je Zeile oder eine CSV.
- `link` liest eine YouTube- oder Spotify-Playlist.

Heraus kommen gewöhnliche `.m3u8`-Listen, die jeder Player öffnet. Mit `--laden` holt das Skript
fehlende Titel per yt-dlp, acht gleichzeitig. Die Sammlung wird einmal in einer Datenbank indiziert.
Beim ersten Lauf über rund 100 GB dauert das einige Minuten, danach liest es nur neue oder geänderte
Dateien.

## Die Aufrufe

Ohne Argumente kommt ein Menü. Für alles, was öfter läuft, nehme ich die Befehle direkt:

```
python edm_playlist.py auto --pfad D:\Musik
python edm_playlist.py auto --pfad D:\Musik --bpm --schwelle 2
python edm_playlist.py liste wunschliste.txt --pfad D:\Musik --laden --format mp3
python edm_playlist.py link <Playlist-Adresse> --pfad D:\Musik --laden --parallel 8
```

- `--schwelle 2` nimmt die Grenzfälle mit auf, voreingestellt ist 3.
- `--offline` verzichtet auf die Nachfrage bei Deezer. Das geht schneller, trifft aber weniger.
- `--bpm` misst zusätzlich das Tempo. Beim ersten Mal dauert das, danach steht es in der Datenbank.
- `--format` wählt zwischen `ogg`, `mp3` und `opus`.

Die Wunschliste ist eine schlichte Textdatei:

```
Pendulum - Tarantula
Netsky - Rio
```

Heraus kommt eine Playlist, die man mit jedem Editor lesen kann. Vor jedem Pfad steht eine Zeile mit
Länge in Sekunden und Namen:

```
#EXTM3U
#EXTINF:251,Pendulum - Tarantula
D:\Musik\Pendulum - Tarantula.mp3
```

Die wichtigsten Hinweise und was sie zählen:

| Hinweis | Punkte |
|---|---|
| Genre-Tag in der Datei | 5 |
| Künstler, Label oder EDM-Ordner erkannt | je 4 |
| Künstler hat weitere sichere EDM-Titel | 4 |
| Genre-Begriff im Titel | 3 |
| Party- oder Chill-Ordner | 2 |
| nur „Remix“ oder „Edit“ im Titel | 1 |

Ein bekanntes Label reicht also allein. Ein beliebiger Remix in einem Party-Ordner kommt gerade so auf
drei, ein Remix ohne weiteren Hinweis bleibt draußen.

## Was knifflig war

- **YouTube sperrt reine Audio-Streams.** Ohne PO-Token kam bei Downloads 403. Das Skript schaltet nach
  dem ersten Fehler für alle weiteren Downloads auf das HLS-Format um, AAC mit etwa 130 kbit/s.
- **Spotify zeigt nicht alles.** Ohne API-Schlüssel liefert die Einbettungsseite nur etwa 100 Titel.
  Für größere Playlists geht der Weg über einen CSV-Export, etwa mit Exportify.
- **Deezer verwechselt Namen.** Gleichnamige Künstler bekommen falsche Genres. Ein Deezer-„Nein“
  überstimmt deshalb keine eindeutigen Hinweise wie ein bekanntes Label.

## Eine Datei für Windows und NixOS

Das Skript sollte bewusst eine einzige Datei bleiben. Ohne Argumente zeigt es ein kleines Menü.
Fehlende Pakete installiert es beim Start selbst, yt-dlp hält es aktuell, ffmpeg holt es unter Windows
per winget. Für Linux ist der Kopf ein Polyglott, also gleichzeitig gültiges Shell-Skript und Python:

```
#!/bin/sh
''''python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null && exec python3 "$0" "$@" # '''
''''command -v nix >/dev/null 2>&1 && exec nix --extra-experimental-features "nix-command flakes" run nixpkgs#python3 -- "$0" "$@" # '''
''''exec nix-shell -p python3 --run "python3 \"$0\" $*" # '''
```

Die Shell führt diese Zeilen aus, für Python sind es nur Zeichenketten. Fehlt `python3`, wie oft
unter NixOS, holt sich das Skript Python über Nix. Weil pip dort nicht in den schreibgeschützten Store
installieren kann, startet es sich in einer Nix-Umgebung mit allen Paketen, ffmpeg und deno neu. Das
yt-dlp aus nixpkgs war zu alt, deshalb lädt das Skript ein frisches Zipapp in den Cache. Getestet habe
ich das auf einer Linux-VM mit nix-portable. Eine Falle bleibt: Die Datei muss LF-Zeilenenden behalten,
sonst scheitert schon die erste Zeile.
