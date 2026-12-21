---
titel: DomainCheck: freie Domains finden
datum: 2026-11-20
tags: Werkzeug, Python, RDAP
bild: bilder/2026-11-20-domaincheck-ablauf.png
bildtext: Von der Wortliste zur Tabelle: erst DNS, dann RDAP, auf Wunsch Preise
---
Wer eine Domain sucht, tippt Namen einzeln in Suchmasken. DomainCheck nimmt eine Wortliste und
prüft alle Wörter auf einmal gegen viele Endungen. Dabei habe ich gelernt, dass „frei“ und
„günstig“ zwei verschiedene Dinge sind.

<!-- mehr -->

## Das Prinzip

Eine Textdatei mit einem Wort pro Zeile, dazu eine Auswahl an Endungen. Standard sind `.com`,
`.online`, `.space` und `.site`, mit „viele“ werden es 14. Jedes Wort wird mit jeder Endung
kombiniert und in zwei Stufen geprüft.

**Erst DNS.** Löst ein Name auf, ist er vergeben. Das geht schnell. Vorher macht das Tool eine Gegenprobe mit einem erfundenen Namen. Manche DNS-Server beantworten
nämlich auch Namen, die es nicht gibt, mit einer Adresse, etwa für eine Werbeseite. Dann wäre jede
Domain scheinbar vergeben.

**Dann RDAP.** Was nicht auflöst, kann trotzdem registriert sein. RDAP ist der Nachfolger von
WHOIS und antwortet in JSON. Welcher Server für welche Endung zuständig ist, steht in einer Liste
der IANA. DomainCheck lädt sie und hält sie sieben Tage vor. `.de` und `.io` fehlen dort, die habe
ich von Hand ergänzt. Antwortet der Server mit 200, ist die Domain vergeben, bei 404 ist sie frei.

## Die Radix-Bremse

Die Endungen `.online`, `.space`, `.site`, `.store`, `.tech` und `.website` gehören alle zur
Registry Radix. Deren RDAP-Server lässt etwa 20 Anfragen am Stück zu, danach nur noch eine pro
Sekunde. Wer schneller fragt, bekommt HTTP 429. DomainCheck hat dafür eine Bremse, die ihren Takt
selbst einregelt. 60 Wörter mit vier Endungen dauern so etwa dreieinhalb Minuten.

## Frei heißt nicht günstig

RDAP meldete `pixel.online`, `pixel.space` und `pixel.site` als frei. Bei Hostinger sind sie aber
Premium-Domains und kosten 750 bis 3 250 Dollar im ersten Jahr. RDAP verrät das nicht.

Deshalb gibt es eine dritte, freiwillige Stufe: Preise über die Schnittstelle eines Registrars.
Hostinger kam dafür nicht in Frage. Die Schnittstelle hinter der Suchseite ist per Cloudflare gegen
Skripte gesperrt, und das umgehe ich nicht. Porkbun dagegen hat eine offizielle API. Sie prüft bis
zu 25 Domains pro Anfrage, höchstens 200 pro Minute, und liefert Preis, Verlängerung und ob die
Domain Premium ist.

## Was herauskommt

Am Ende stehen zwei Dateien im Ordner `ergebnisse`: eine Textdatei nur mit den freien Namen und
eine CSV mit allem. In der Tabelle steht je Domain einer dieser Werte:

| Wert | Bedeutung |
|---|---|
| `frei` | nicht registriert, ohne Schlüssel weiß das Tool nicht mehr |
| `1.03$` | normal buchbar, Preis fürs erste Jahr |
| `P750$` | Premium: frei, aber teuer |
| `gesp.` | nicht registriert, aber nicht buchbar, weil reserviert |
| `?` | Abfrage fehlgeschlagen |
| `n/a` | Registry ohne RDAP |

Eine kleine Falle zum Schluss: Preise wie `25.08` macht deutsches Excel beim Öffnen zu einem Datum.
In der CSV stehen sie deshalb mit Komma.

## Stand

`domaincheck.py` hat 587 Zeilen und braucht nur die Standardbibliothek von Python. Die Prüfung über
DNS und RDAP läuft. Für die Preise fehlt mir noch ein API-Schlüssel von Porkbun. Diesen Teil habe
ich bisher nur mit nachgebauten Antworten getestet.
