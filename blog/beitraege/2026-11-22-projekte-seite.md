---
titel: Alle Projekte auf einer Seite
datum: 2026-11-22
tags: clarkie.de
bild: bilder/2026-11-22-projekte-seite-uebersicht.png
bildtext: Der Kopf von clarkie.de/projekte: drei Zahlen, sieben Kapitel als Verzeichnisliste, darunter Filter und das erste Kapitel.
projekt: clarkie-de
---
Unter [clarkie.de/projekte](https://clarkie.de/projekte/) steht jetzt alles, woran ich baue und
gebaut habe: 40 Projekte in sieben Kapiteln, von Programmen im Browser über Netzwerk-Werkzeuge
aus der CCNP-Vorbereitung bis zu Musik und einem eigenen Betriebssystem. Jede Zeile zeigt auf
einen Blick, ob man das Projekt anklicken, den Code lesen oder nur davon lesen kann.

<!-- mehr -->

## Aufbau

Die Seite sieht aus wie ein Blick ins Terminal. Oben stehen drei Kacheln: 40 Projekte, davon 26
anklickbar und 5 mit offenem Quellcode. Darunter listet `ls ~/projekte` die sieben Kapitel wie
Verzeichnisse, jeweils mit der Zahl der Einträge:

| Kapitel | Einträge |
|---|---|
| im-browser/ | 5 |
| programme/ | 5 |
| werkzeuge/ | 6 |
| netzwerk/ | 8 |
| klang/ | 7 |
| eigenbau/ | 5 |
| homelab/ | 4 |

Jedes Kapitel ist eine Karte mit einem Satz zur Einordnung, etwa „Läuft öffentlich, anklicken und
ausprobieren, ohne Installation“ bei den Projekten im Browser. Jede Zeile darin hat Name,
Technik, Stand und Monat, dazu ein Etikett für den Status:

- **live** läuft öffentlich und lässt sich sofort ausprobieren
- **code** hat offenen Quellcode
- **proto** ist ein Prototyp
- **lokal** ist nicht veröffentlicht, das Repo ist privat

Die Zahlen oben schreibe ich nicht von Hand. Ein kleines Skript zählt beim Laden die echten
Zeilen und setzt Kacheln und Kapitelzähler danach. Vergesse ich beim Nachtragen eine Zahl,
stimmt die Seite trotzdem.

## grep statt Suchfeld

Über der Liste sitzt ein Filter, der aussieht wie ein `grep` in der Konsole. Man tippt
Suchwörter, und es bleiben nur die Zeilen stehen, in denen alle Wörter vorkommen. Groß- und
Kleinschreibung und Akzente spielen dabei keine Rolle. Daneben filtern fünf Knöpfe nach Status.

![Die Projekte-Seite mit dem Suchwort go](bilder/2026-11-22-projekte-seite-grep.png "grep go: Es bleiben vier Projekte in drei Kapiteln, die Zähler zeigen Treffer und Gesamtzahl.")

Kapitel ohne Treffer verschwinden, und alle Zähler zeigen beim Filtern „Treffer / Gesamt“, zum
Beispiel `2 / 6`. Bleibt gar nichts übrig, meldet die Seite „grep: keine Treffer“.

Ohne JavaScript bleibt der Filter verborgen, und die Liste ist vollständig. Er ist eine Hilfe,
keine Voraussetzung.

## Was verlinkt ist

Verlinkt war zuerst nur, was öffentlich erreichbar ist. Wenige Minuten später kamen die Repos
auf meiner Git-Plattform dazu. Offene Repos kann jeder lesen. Private tragen den Kasten „Privat“
und brauchen eine Anmeldung, die Zeile steht trotzdem in der Liste.

## Neues Hauptmenü

Bei der Gelegenheit habe ich das Hauptmenü der Startseite in Gruppen sortiert: Im Browser, Code
und Downloads, Sonstiges. Innerhalb der Gruppen steht alles alphabetisch, und die Seitenleiste auf
allen anderen Seiten folgt derselben Ordnung. Die Projekte-Seite hat dort einen eigenen Eintrag,
gleich nach der Startseite.
