---
titel: Dateifreigabe: ein Ordner, ein Link
datum: 2026-10-01
geaendert: 2026-12-26
tags: Werkzeug, Python
bild: bilder/2026-10-01-dateifreigabe-uebersicht.png
bildtext: So sieht der Empfänger die Freigabe, hier mit einem Testordner voller Beispieldateien
link: https://git.clarkie.de/dasho/dateifreigabe
linktext: Repo ansehen
---
Manchmal will man jemandem einfach einen Ordner geben, ohne Cloud-Konto und ohne Anmeldung.
Dateifreigabe macht genau das: Ordner auf die Startdatei ziehen, Link verschicken. Der Empfänger
braucht nur einen Browser.

<!-- mehr -->

## So läuft es

Ich ziehe einen Ordner auf `Freigabe.bat`. Ein Doppelklick ohne Ordner gibt den Unterordner
`Freigabe` frei. Das Skript startet einen kleinen Webserver und baut einen Cloudflare-Schnelltunnel
mit zufälliger Adresse auf. Der Link landet in der Zwischenablage. Wer nur im eigenen Netz teilen
will, nimmt `Freigabe nur lokal.bat`, dann gibt es keinen Tunnel.

Der Tunnel lebt nur, solange das Fenster offen ist. Fenster zu, Link tot. Jeder Start gibt einen
neuen Link. Ein Konto bei Cloudflare ist dafür nicht nötig.

![Ablauf vom Ordner bis zum Link und die echte Hilfe-Ausgabe](bilder/2026-10-01-dateifreigabe-ablauf.png "Vom Ordner zum Link, darunter die Ausgabe von freigabe.py --help")

## Aufruf mit Optionen

Hinter der Batch-Datei steckt ein gewöhnliches Python-Skript, das man auch direkt starten kann:

```
python freigabe.py                              Unterordner „Freigabe“ freigeben
python freigabe.py D:\Urlaubsfotos              einen bestimmten Ordner
python freigabe.py D:\Urlaubsfotos --nur-lokal  ohne Internet-Link
python freigabe.py --port 8031                  anderer Port als 8030
```

Für den Internet-Link muss `cloudflared` da sein. Es genügt auch, die EXE neben das Skript zu legen:

```
winget install Cloudflare.cloudflared
```

## Nur lesen, nichts sonst

`freigabe.py` hat 682 Zeilen und kommt mit der Standardbibliothek von Python aus. Weil die
Freigabe ohne Anmeldung läuft, ist sie bewusst eng gebaut:

- Der Server beantwortet nur `GET` und `HEAD`. Hochladen, Löschen oder Umbenennen gibt es nicht.
- Versteckte Dateien, also alles, was mit einem Punkt beginnt, bleiben privat.
- Pfade, die aus dem freigegebenen Ordner herausführen, werden abgewiesen.

## Ordner als ZIP, ohne Zwischendatei

Jeder Unterordner lässt sich am Stück als ZIP holen. Das ZIP entsteht erst beim Herunterladen und
wird direkt in die Antwort geschrieben, ohne Kopie auf der Platte. Dafür nutze ich `zipfile` mit
einem kleinen Schreibstrom, der nicht zurückspringen kann. Komprimiert wird nicht (`ZIP_STORED`),
das ZIP ist nur eine Hülle um die Dateien. Zip64 ist eingeschaltet, damit auch Ordner über 4 GB
gehen.

Weil die Länge eines solchen ZIP vorher nicht feststeht, endet die Antwort einfach mit dem Ende
der Verbindung. Einzelne große Dateien dagegen unterstützen `Range`-Anfragen. Ein abgebrochener
Download lässt sich so fortsetzen, statt von vorn zu beginnen.

## Wer lädt gerade?

Unter `/_admin` gibt es eine Live-Ansicht der laufenden Downloads, die sich alle 1,5 Sekunden
erneuert. Sie zeigt auch, von wo geladen wird. Deshalb bekommt sie mit Internet-Link bei jedem
Start einen Zufallstoken, sonst sähe jeder, der den Link hat, die Adressen der anderen. Den
Admin-Link sieht nur der Freigebende im Konsolenfenster. Gäste bekommen keinen Knopf dafür.

Am 2. November fand ich einen Fehler: Das JavaScript der Live-Ansicht hängte den Token als
`&t=` statt `?t=` an die Datenabfrage. Mit eigenem `--admin-token` blieb die Ansicht deshalb leer.

## Der Tunnel

Der Tunnel läuft über `cloudflared` mit einer leeren, eigenen Konfiguration. So kann eine schon
vorhandene Konfigurationsdatei nicht dazwischenfunken.
Den Link zeigt das Skript erst, wenn `cloudflared` eine registrierte Verbindung meldet.

Der Aufruf selbst ist eine Zeile. Die Datei hinter `--config` enthält nur einen Kommentar:

```
cloudflared tunnel --config leer.yml --no-autoupdate --url http://127.0.0.1:8030
```

Ohne die leere Datei nimmt `cloudflared` die Konfiguration aus dem Benutzerordner, falls es eine gibt.
Deren Regeln passen nicht zur neuen Adresse, und jeder Aufruf endet mit 404. Aus der Ausgabe fischt das
Skript die Adresse, die auf `.trycloudflare.com` endet, und wartet dann auf die Zeile
`Registered tunnel connection`.

Eine Falle bleibt: Manchmal meldet der Tunnel „registriert“, und der Name lässt sich trotzdem nicht
auflösen (NXDOMAIN). Dann hilft nur Fenster schließen und neu starten, mit einem neuen Link.

Ob es daran liegt, zeigt eine Namensabfrage bei einem fremden DNS-Server:

```
nslookup zufallsname.trycloudflare.com 1.1.1.1
```

Kommt auch dort „Non-existent domain“, liegt es nicht am eigenen Netz.

Das Fortsetzen abgebrochener Downloads lässt sich mit `curl` ausprobieren. `-C -` setzt dort an, wo die
vorhandene Datei endet:

```
curl -C - -O http://127.0.0.1:8030/film.mkv
```
