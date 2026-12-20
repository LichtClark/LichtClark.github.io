# Blog – blog.clarkie.de

Der Blog ist statisches HTML wie der Rest der Seite und liegt im Ordner `blog/` dieses Repos;
nginx liefert ihn unter <https://blog.clarkie.de/> aus (`clarkie.de/blog/` leitet dorthin um).
Geschrieben wird in kleinen Textdateien, `bauen.py` macht daraus die Seiten. Nichts davon wird
von Hand im HTML geändert.

```
blog/
  beitraege/JJJJ-MM-TT-name.md   ein Beitrag je Datei          ← hier schreiben
  entwuerfe/                     Entwürfe, nur lokal (gitignored, nicht gebaut)
  projekte.json                  Projektliste unten im Blog    ← hier pflegen
  bilder/                        Bilder der Beiträge
  bauen.py                       baut alles (nur Python-Standardbibliothek)
  index.html, JJJJ-MM-TT-name/index.html, feed.xml           ← erzeugt, mit committen
```

## Neuer Beitrag

1. Datei anlegen, z. B. `blog/beitraege/2027-01-05-neues-projekt.md`
   (Datum vorn = Datum des Beitrags, danach kurz, klein, ohne Umlaute und Leerzeichen –
   das wird die Adresse `blog.clarkie.de/2027-01-05-neues-projekt/`).
   Ist nur der Monat bekannt, geht auch `2027-01-neues-projekt.md` mit `datum: 2027-01`:

   ```
   ---
   titel: Mein neues Projekt
   datum: 2027-01-05
   tags: Python, Netzwerk
   ---
   Erster Absatz. Er steht in der Übersicht.

   <!-- mehr -->

   ## Abschnitt
   Der Rest steht nur auf der Seite des Beitrags.
   ```

2. Bauen und ansehen:

   ```powershell
   python blog\bauen.py
   ```

   Vorschau lokal: `python -m http.server 8061` im Repo-Ordner, dann
   <http://localhost:8061/blog/> (oder launch.json „clarkie-web“).

3. Committen (Quelle **und** erzeugte Dateien), pushen, ausrollen – siehe unten.

### Felder im Kopf

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `titel` | ja | Überschrift |
| `datum` | ja | `JJJJ-MM-TT` oder nur `JJJJ-MM`, muss zum Dateinamen passen |
| `tags` | | Stichworte, durch Komma getrennt |
| `bild` | | Titelbild, z. B. `bilder/2027-01-05-aufbau.png` (Datei muss existieren) |
| `bildtext` | | Bildunterschrift zum Titelbild |
| `link` | | ein Link zum Beitrag, z. B. das Repo – wird als Knopf gezeigt |
| `linktext` | | Beschriftung des Knopfs (sonst „Repo öffnen“ bzw. „Link öffnen“) |
| `privat` | | `ja` = der Link braucht eine Anmeldung (Kasten „Privat“) |
| `projekt` | | `id` aus `projekte.json` – verbindet Beitrag und Projekt in beide Richtungen |
| `entwurf` | | `ja` = wird nicht gebaut (besser: Datei in `entwuerfe/`, siehe unten) |
| `geaendert` | | `JJJJ-MM-TT`, falls ein Beitrag später überarbeitet wurde |

Ohne `<!-- mehr -->` steht der ganze Beitrag in der Übersicht – gut für kurze Meldungen.

### Was im Text geht

`## Abschnitt`, `### Unterabschnitt`, Absätze (Leerzeile dazwischen), `- Liste`, `1. Liste`,
`> Zitat`, Codeblöcke mit ```` ``` ````, einfache Tabellen mit `| a | b |`, `---` als Linie,
`**fett**`, `*kursiv*`, `` `Code` ``, `[Text](https://…)`, `<https://…>`.
Ein Bild in eigener Zeile wird zur Abbildung mit Nummer:
`![Beschreibung](bilder/datei.png "Bildunterschrift")`.
Relative Links gelten ab `blog/` (z. B. `[älterer Beitrag](2026-12-20-blog-gestartet/)`).
HTML im Markdown wird nicht durchgereicht, verschachtelte Listen gibt es nicht.

## Projekte

`projekte.json` – Reihenfolge in der Datei = Reihenfolge auf der Seite (neueste oben):

```json
{
  "id": "mein-projekt",
  "name": "Mein Projekt",
  "status": "code",
  "text": "Ein Satz, was es tut.",
  "tech": ["Go", "SQLite"],
  "stand": "v1.0 · 2027-01",
  "link": "https://git.clarkie.de/dasho/mein-projekt",
  "privat": false
}
```

`status` wie auf /projekte/: `live` (öffentlich in Betrieb), `code` (Quellcode offen), `proto`
(Prototyp), `lokal` (nicht veröffentlicht). `entwurf: true` blendet ein Projekt aus.
Die vollständige Liste aller Projekte bleibt `projekte/index.html`; hier stehen nur die aktuellen.

## Entwürfe

Unfertige oder noch nicht freigegebene Beiträge liegen in `blog/entwuerfe/`. Der Ordner steht in
`.gitignore` und landet nie im öffentlichen GitHub-Repo. Zum Veröffentlichen die Datei nach
`beitraege/` verschieben und neu bauen.

Daneben gibt es `entwurf: ja` im Kopf eines Beitrags bzw. `"entwurf": true` bei einem Projekt –
`bauen.py` lässt beides weg. Achtung: Solche Dateien in `beitraege/` werden mit gepusht und sind
auf GitHub lesbar; für Unveröffentlichtes deshalb `entwuerfe/` nehmen.

Zum Ansehen `python blog\bauen.py --entwuerfe` (Kasten „Entwurf“), danach **ohne** den Schalter
neu bauen, bevor committet wird.

## Vor dem Commit prüfen

```powershell
python blog\bauen.py --pruefen
```

meldet, ob die erzeugten Dateien zur Quelle passen (Exit 1, wenn nicht) – z. B. nach einem
vergessenen Bauen oder einem Bau mit `--entwuerfe`. Fehler in Kopf, JSON oder fehlende Bilder
nennt das Skript mit Datei und Zeile. Gelöschte Beiträge räumt es beim Bauen selbst ab.

## Ausrollen

Wie bei der übrigen Seite: commit + push nach `github.com/LichtClark/LichtClark.github.io`
(main), danach

```powershell
kubectl -n clarkie-web rollout restart deploy/clarkie-web
kubectl -n clarkie-web rollout status deploy/clarkie-web
```

Erst **nach** `rollout status` live ansehen (sonst cacht Cloudflare den alten Stand unter der
neuen Versionsmarke). Ein neuer Beitrag ändert nur HTML – die Versionsmarken
(`style.css?v=…`) müssen nur hoch, wenn `assets/style.css` oder `assets/site.js` geändert
wurden; `bauen.py` übernimmt sie aus `index.html`.

Die Subdomain selbst (nginx-`server` für `blog.clarkie.de`, Tunnel-Regel, DNS, Notbetrieb-Worker)
ist einmalig einzurichten; Schritte in `G-Website\clarkie-web-pi\blog-ausrollen-20261220.md`.
Im Notbetrieb liefert der Worker `blog.clarkie.de/…` aus `…/blog/…` der GitHub-Pages-Kopie.

## Fallen

- **Nur auf Dateien verlinken, die es gibt und die zur Seite gehören** – nie auf `bauen.py`,
  andere Skripte oder Quelldateien. Der Server wertet Abrufe solcher Adressen als
  Angriffsversuch. Neue Ordner direkt unter der Wurzel vorher mit der Server-Konfiguration
  abgleichen (Notiz dazu liegt außerhalb dieses Repos).
- Bilder nur als Datei unter `blog/bilder/` – fremde Bildadressen lehnt das Skript ab (kein
  Nachladen von Dritten, keine kaputten Verweise).
- Öffentlich: nur verlinken, was öffentlich ist; Zugangsdaten, interne Dienste, IP-Adressen und
  Sicherheitsdetails des Heimlabors gehören nicht in Beiträge oder Bilder (auch nicht in
  Screenshots).
