# clarkie.de — vereinheitlichte Version

Alle Seiten von [clarkie.de](https://clarkie.de/) in **einem** Design.
Vorlage ist das Terminal-/Monospace-Design von `ExpenseSplitter-Cloud`
(→ [split.clarkie.de](https://split.clarkie.de/)).

Die Startseite behält ihre Idee: Partikel-Canvas, anklickbarer Titel,
Menü. Alles andere wurde auf ein gemeinsames System umgestellt.

## Was sich geändert hat

| Vorher | Jetzt |
|---|---|
| Jede Seite mit eigenem `<style>`-Block (roter Kasten, graues Menü, gelbe Rechtsseite) | Eine Datei `assets/style.css` für alles |
| Kein gemeinsamer Kopf, keine Navigation zwischen Unterseiten | Masthead + Tab-Navigation auf jeder Seite, unten fixiert auf dem Handy |
| Startseite: Menü nur über Titelklick erreichbar | Menü in der Mitte (startet eingeklappt) **plus** dauerhaft erreichbare Seitenleiste über den Burger oben links |
| Datenschutz-Overlay nur auf der Startseite | Einheitliches Modal, zentral in `assets/site.js`, greift von jeder Seite aus |
| System-Info als ASCII-Strichlinien-Wüste | Nach Themen gruppierte Karten mit deutschen Beschriftungen |
| YouTube-Video lud sofort mit Autoplay | Klick-zum-Laden über `youtube-nocookie.com` |
| Ungenutztes CDN-Skript (UAParser von cdnjs) | Entfernt — keine externen Skripte mehr |
| Kein Light-Mode | Hell/Dunkel automatisch über `prefers-color-scheme` |
| `split.clarkie.de` nirgends erwähnt | Eigener Eintrag in Menü und Seitenleiste, dazu in jeder Fußzeile |

## System-Info: was inhaltlich dazugekommen ist

* **Externe IP unverändert** — weiterhin das Ergebnis der Cloudflare-Abfrage aus `index.js`.
  Zusätzlich zwei neue Zeilen **IPv4** und **IPv6**, getrennt über `icanhazip.com` (Cloudflare).
* **Speicher: Originalrechnung, Schlusszeile über die Geräteklasse.** Die Zwischenzeilen
  rechnen unverändert wie früher. Die Schlusszeile kann aber nicht aus dem Kontingent
  stammen: Chromium meldet dort seit der Umstellung auf ein „predictable quota“ fest
  `Belegung + 10 GiB`, unabhängig vom Datenträger — eingeführt, damit sich
  Inkognito-Fenster nicht mehr am kleineren Kontingent erkennen lassen. Gemessen wurden
  9,00 GiB auf dem 2-TB-Rechner und 9,68 GiB auf dem 256-GB-Handy. Praktisch derselbe Wert
  bei achtfach verschiedener Platte; keine Formel macht daraus zwei Größen. Die
  60-%-Angabe bei MDN ist überholt.

  Deshalb wird die Geräteklasse erkannt (`userAgentData.mobile`, ersatzweise der
  User-Agent) und der hinterlegte Bezugswert eingesetzt: 1,81 TB für Rechner, 256 GB für
  Mobilgeräte. Das ist eine **Zuordnung, keine Messung** — die Profile stehen oben in
  `webrtc/index.js` und lassen sich für weitere Geräte ergänzen. Die Zeile
  „Geräteklasse“ macht sichtbar, welches Profil gegriffen hat.

* **Neu: Prozessor-Karte.** Einen CPU-Modellnamen gibt keine Browser-Schnittstelle heraus.
  Verfügbar sind über die User-Agent Client Hints aber Architektur (`x86` / `arm`),
  Wortbreite, Plattform-Version und auf Mobilgeräten die Gerätebezeichnung — daraus folgt
  dort der verbaute SoC. Dazu `hardwareConcurrency` (logische Kerne) und `deviceMemory`
  (Arbeitsspeicher, vom Browser gerundet). Firefox und Safari kennen die Client Hints
  nicht; dann sagt die Karte das auch.

  Aus Architektur, Plattform und Kernzahl leitet die Karte zusätzlich eine **Liste
  möglicher Modelle** ab. Die Threadzahl grenzt den Kreis gut ein, weil Hersteller nur
  wenige Kombinationen bauen — 24 Threads etwa treffen Ryzen 9 3900X/5900X, Core i9-12900K
  und i7-13700K. Eindeutig wird es nie. Intels Hybrid-Chips zählen dabei P-Kerne doppelt
  und E-Kerne einfach. Die Tabellen stehen in `webrtc/index.html` und decken x86-Desktop,
  Apple-Silicon und Mobil-SoCs ab.

  Die Client-Hint-Plattformversion korrigiert nebenbei einen Dauerfehler: die alte
  Zeile „Betriebssystem“ meldet auf jedem Windows 11 ein „Windows 10“, weil der
  User-Agent-String seit Jahren auf `NT 10.0` eingefroren ist. Die neue Zeile erkennt
  ab Client-Hint-Version 13 korrekt Windows 11.

* **Neu: GPU-Architektur.** WebGPU nennt die Chip-Generation im Klartext, etwa
  `nvidia · lovelace` für eine GeForce RTX 4000. Ergänzt die ANGLE-Zeile.
* **Stadt korrigiert.** `ipapi.co` ordnete deutsche Kabelanschlüsse dem Providersitz zu
  (Berlin statt Heidelberg), `ipinfo.io` lag mit Leipzig ebenfalls daneben. Jetzt
  `get.geojs.io` — das trifft die Stadt korrekt und liefert zusätzlich die Region.
  Das ist die einzige inhaltliche Änderung an `webrtc/index.js`.
* **Neu: genauer Standort.** Kein IP-Dienst der Welt kann Straße und Hausnummer —
  IP-Geolocation endet bei Stadt/PLZ. Straßengenau geht nur über die Standortfreigabe
  des Browsers (GPS beziehungsweise WLAN-Ortung). Dafür gibt es jetzt einen Knopf:
  nach Klick und Freigabe werden die Koordinaten per `photon.komoot.io` (OpenStreetMap,
  ersatzweise Nominatim) in eine Adresse übersetzt — inklusive Hausnummer, Stadtteil
  und Postleitzahl. Ohne Klick und ohne Freigabe passiert nichts davon.

Die Label-Bereinigung entfernt nur exakt das in `data-strip` genannte englische Präfix
(`data-strip="Timezone"` macht aus „Timezone: Europe/Berlin“ ein „Europe/Berlin“).
Felder ohne `data-strip` — Speicher, externe IP, Uhrzeit, Datum, Grafikkarte,
Schleifendurchlauf — bleiben unangetastet.

## Wichtig beim Ändern: Versionsmarke hochzählen

GitHub Pages liefert Skripte und Stylesheets mit `Cache-Control: max-age=14400` aus — vier
Stunden. Ohne Gegenmaßnahme ist jede Änderung an `assets/*.js`, `assets/style.css` oder
`webrtc/index.js` für Besucher stundenlang unsichtbar, während der Server längst die neue
Fassung hat. Genau das hat hier mehrfach zu „ist immer noch falsch“ geführt, obwohl der
Code stimmte.

Deshalb hängt an jeder eigenen Datei eine Versionsmarke:

```html
<link rel="stylesheet" href="assets/style.css?v=20260728a">
<script src="index.js?v=20260728a"></script>
```

**Nach jeder Änderung an CSS oder JS die Marke in allen HTML-Dateien hochzählen**, sonst
sehen Besucher weiter die alte Datei. Das HTML selbst wird nur zehn Minuten
zwischengespeichert und kommt schnell genug durch.

```bash
find . -name "*.html" -print0 | xargs -0 sed -i 's/?v=20260728a/?v=20260729a/g'
```

## Struktur

```
index.html                    Startseite (Canvas + Menü + Seitenleiste)
assets/style.css              Design-System — die einzige Stildatei
assets/site.js                Consent-Modal, aktive Navigation, Jahreszahl
assets/bg.js                  Partikel-Hintergrund
csgo/                         Configs, Startparameter, Maus-Screenshots
filme/ · filme/thriller/      Filmempfehlungen mit Bewertung
setting/ · opsec/ · motivation/
webrtc/index.html             System-Info (Skript index.js unverändert)
webrtc/datenschutz.html       Datenschutzerklärung
projekte/                     Projektübersicht (40 Einträge, von Hand gepflegt)
blog/                         Blog: Beiträge als Markdown, gebaut von blog/bauen.py
```

**Blog (seit 20.12.2026):** Beiträge liegen als `blog/beitraege/JJJJ-MM-TT-name.md`, die
Projektliste als `blog/projekte.json`; `python blog/bauen.py` erzeugt daraus
`blog/index.html`, je Beitrag `blog/<name>/index.html` und den Atom-Feed `blog/feed.xml`.
Die erzeugten Dateien werden mit committet. Ausgeliefert unter **blog.clarkie.de** (eigener
nginx-`server` mit Root `blog/`, Assets per alias wie bei filme.); Entwürfe in `blog/entwuerfe/`
sind gitignored. Anleitung: `blog/LIESMICH.md`.

## Design-Tokens

Identisch zu ExpenseSplitter-Cloud, definiert in `assets/style.css`:

```
--bg #000      --panel #0a0a0a   --border #2a2a2a
--text #d8d8d8 --bright #fff     --dim #888
--up #2fbb6e   --down #e23b3b    --neu #d6a43a
--mono 'Clarkie Mono' (eigene Schrift, assets/fonts), Ersatz 'Courier New'
```

Keine abgerundeten Ecken, 1px-Rahmen, Versalien mit Sperrung in Überschriften.

## Zwei Punkte zum Nachziehen

1. **Ordner umbenannt.** `CS:GO/` heißt jetzt `csgo/` — ein Doppelpunkt ist unter
   Windows kein gültiger Ordnername. Ebenso `Filme/` → `filme/` und `Setting/` → `setting/`,
   damit alle Pfade klein geschrieben sind. GitHub Pages unterscheidet Groß- und
   Kleinschreibung: alte Links wie `clarkie.de/Filme/` laufen danach ins Leere.
2. **`webrtc/Datenschutzerklärung.html` heißt jetzt `webrtc/datenschutz.html`** — Umlaut
   im Dateinamen raus.
3. **Datumsfehler in `webrtc/index.js` — behoben (2026-08-24).** Das Skript baute das
   Datum mit `getMonth()` ohne `+ 1` und zeigte durchgehend den Vormonat. Jetzt mit
   `getMonth() + 1` korrigiert. Zugleich nutzt der WebRTC-Block wieder das
   unpräfixierte `window.RTCPeerConnection` zuerst (Firefox/Safari-kompatibel).

## Entfernte Altlasten (2026-08-24)

Aus dem Repo entfernt, weil von keiner Seite verlinkt und teils Reputations-/
Datenschutzrisiko: `Sites/` (alte Kopie mit Falsch-Domain-Redirect), `other/friends/`
(private Fremdfotos), `xssjs/` (XSS-Payload-Experimente), `test/` (curl|iex-Skript) und
`csgo/test.txt` (als .txt getarnte .exe). Bei Bedarf über die Git-Historie wiederherstellbar.

## Lokal ansehen

```bash
python -m http.server 8000
```

Dann [http://localhost:8000](http://localhost:8000) öffnen. Über `file://` funktioniert
alles außer der IP-Abfrage auf der System-Info-Seite.
