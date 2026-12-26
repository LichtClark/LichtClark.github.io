---
titel: Eine eigene Git-Plattform
datum: 2026-10-23
geaendert: 2026-12-26
tags: Homelab, Forgejo
bild: bilder/2026-10-23-git-plattform-repos.png
bildtext: Die öffentliche Repo-Übersicht, so wie sie jeder ohne Anmeldung sieht
link: https://git.clarkie.de/explore/repos
linktext: Öffentliche Repos ansehen
---
Meine Projekte liegen jetzt auf einer eigenen Git-Plattform: Forgejo, dieselbe Software, die auch
hinter Codeberg steckt. Die öffentlichen Repos samt Downloads kann man ohne Anmeldung ansehen.
Sie läuft auf dem Raspberry-Pi-Cluster, den ich vor knapp zwei Wochen aufgebaut habe.

<!-- mehr -->

## Warum Forgejo

GitLab war mir für einen Raspberry Pi zu schwer. Forgejo ist ein Fork von Gitea, in Go
geschrieben und genügsam. Es läuft als ein einziger Container im k3s-Cluster auf dem Pi 5, mit
SQLite als Datenbank und eingeschaltetem LFS für große Dateien. Angefangen habe ich am 23.10. mit
Version 17.0.0 im Rootless-Image, inzwischen ist es 17.0.2.

Private Repos bleiben privat. In den Beiträgen hier sind sie mit „Privat“ markiert.

## Das erste Release

Den Anfang machte RamLaufwerk, eine eigene RAM-Disk für Windows. Version 1.0.0 bekam ein Release
mit der fertigen Exe zum Herunterladen.

![Release-Seite von RamLaufwerk 1.0.0 mit der Exe als Anhang](bilder/2026-10-23-git-plattform-release.png "Das erste Release auf der Plattform")

Releases sind für mich der eigentliche Grund für eine eigene Plattform. Ein Programm soll man
herunterladen können, ohne es selbst zu bauen. Anhänge dürfen bis zu 2048 MB groß sein. Das
reicht auch für das Setup des Weltempfängers mit 137 MB, für Android-APKs und `.deb`-Pakete.

## Ein Projekt hochladen

Für ein Projekt, das bisher nur als Ordner existiert, ist der Weg derselbe wie bei jeder anderen
Git-Plattform. Das leere Repo muss es dort schon geben:

```
git init -b main
git add -A
git commit -m "Erster Stand"
git remote add origin https://git.clarkie.de/<name>/<repo>.git
git push -u origin main
```

Vor dem ersten `git add` zeigt `git status --short`, was alles mitkäme. Zugangsdaten, Bauordner und große
Abbilder gehören vorher in die `.gitignore`. Ist etwas erst einmal in der Geschichte, reicht Löschen
nicht mehr.

Für ein Release kommt ein Tag dazu, und die Prüfsumme der Datei, die ich anhänge:

```
git tag -a v1.0.0 -m "Version 1.0.0"
git push origin v1.0.0
certutil -hashfile RamLaufwerk.exe SHA256
```

## Jedes Repo gleich aufgebaut

Inzwischen liegen dort viele weitere Projekte. Sie folgen alle demselben Muster:

- ein README mit Banner, 1200 × 320 Pixel, aus einer SVG per Headless-Edge gerendert,
- eine Bildergalerie,
- eine Tabelle der Downloads, jeweils mit SHA256-Prüfsumme,
- Themen und ein eigenes Avatar-Bild.

Repo anlegen, Themen setzen und Avatar hochladen erledigt ein Skript über die API von Forgejo.
So sieht jedes neue Projekt von Anfang an aus wie die alten.

Die Schnittstelle liegt unter `/api/v1`. Die wichtigsten Aufrufe des Skripts, gekürzt:

```
with httpx.Client(base_url="https://git.example.org/api/v1",
                  headers={"Authorization": "token " + TOKEN}) as c:
    c.post("/user/repos", json={"name": NAME, "private": True, "default_branch": "main"})
    c.put(f"/repos/{USER}/{NAME}/topics", json={"topics": THEMEN})
    c.post(f"/repos/{USER}/{NAME}/avatar", json={"image": bild_als_base64})
```

Das Token liest das Skript aus einer Datei außerhalb des Projekts. Es steht weder im Code noch in
`.git/config`, und aus Fehlermeldungen wird es herausgefiltert, bevor sie auf dem Bildschirm landen.

Was öffentlich ist, kann jeder ohne Token abfragen, zum Beispiel die Liste der offenen Repos:

```
curl -s "https://git.clarkie.de/api/v1/repos/search?limit=50"
```

## Updates aus dem Repo

Der Weltempfänger, mein Musikspieler, prüft auf Updates, indem er eine `version.json` direkt aus
seinem öffentlichen Repo liest. Ein eigener Update-Server ist damit überflüssig.

Eine nützliche Kleinigkeit: Verschiebe ich einen Tag nachträglich (`git tag -f` und
`git push -f`), zieht Forgejo das zugehörige Release automatisch nach.

In der Konsole sind das drei Zeilen, etwa wenn nach dem Taggen noch ein Fehler im README auffällt:

```
git commit -am "README korrigiert"
git tag -f v1.0.0
git push && git push -f origin v1.0.0
```

Das geht nur gut, solange niemand den alten Tag schon benutzt. Sobald sich am Programm etwas ändert, gibt
es eine neue Versionsnummer.

## Im eigenen Look

Seit dem 26.10. heißt die Oberfläche „clarkie Git“ und sieht aus wie der Rest meiner Seiten:
schwarzer Hintergrund, Courier New, Grün als Akzentfarbe, eckige Fenster, runde Bedienelemente,
alles auf Deutsch. Das Favicon ist ein `>_`, die Fußzeile kommt ohne „Powered by“ aus.

Die Anpassungen liegen nicht im Container, sondern werden von außen als ConfigMap eingehängt.
Damit überleben sie jedes Update.

Eingespielt wird alles mit `kubectl`. Ein Skript baut aus Vorlagen, CSS und Bildern die ConfigMaps,
danach müssen sie nur noch angewendet und der Dienst neu gestartet werden:

```
python branding/bau_branding.py
kubectl apply -f forgejo-branding.yaml -f forgejo-custom.yaml
kubectl rollout restart deployment/forgejo
kubectl rollout status deployment/forgejo
```

Ein Update der Software selbst ist noch kürzer: die Versionsnummer am Image in der YAML-Datei ändern und
`kubectl apply -f forgejo.yaml`. Vorher gehört eine Sicherung dazu, denn eine neue Fassung kann die
Datenbank umbauen, und dann führt kein Weg mehr zur alten zurück.
