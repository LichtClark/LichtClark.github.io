---
titel: System-Info: was ein Browser verrät
datum: 2026-08-24
geaendert: 2026-12-26
tags: Browser, JavaScript, WebRTC
bild: bilder/2026-08-24-system-info-quellen.png
bildtext: Woher die Werte der System-Info kommen. Das meiste liefert der Browser selbst, für IP und Stadt fragt die Seite drei fremde Dienste.
link: https://webrtc.clarkie.de/
linktext: System-Info öffnen
---
Die System-Info zeigt, was eine Webseite über Gerät und Verbindung erfahren kann, ohne dass man
etwas installiert oder freigibt: Betriebssystem, Grafikkarte, Prozessor, Bildschirm, Sprache,
Zeitzone und die eigene IP-Adresse. Ende August habe ich die Seite gründlich durchgesehen und zwei
alte Fehler behoben.

<!-- mehr -->

## Was die Seite zeigt

Die Werte stehen in Karten nach Themen: Netzwerk und Standort, Hardware, Prozessor, Speicher,
Browser, Zeit und ganz unten ein Fingerabdruck. Das meiste davon liefert der Browser auf Nachfrage
selbst:

- `navigator` nennt Sprache, Anzahl der logischen Kerne und den Arbeitsspeicher, grob gerundet.
- **Client Hints** verraten in Chromium-Browsern Architektur, Wortbreite und die genaue
  Windows-Version.
- **WebGL** nennt den Namen der Grafikkarte, **WebGPU** zusätzlich die Chip-Generation.
- `screen`, `Intl` und die Akku-Schnittstelle liefern Auflösung, Zeitzone und Ladestand.

Für die öffentliche IP, getrennt nach IPv4 und IPv6, und für die Stadt fragt die Seite drei
fremde Dienste: cloudflare.com, icanhazip.com und geojs.io. Die sehen dabei die IP-Adresse, das
steht auch so auf der Seite. Mehr als Stadt und Region lässt sich aus einer IP nicht ablesen.
Andere Dienste lagen bei Kabelanschlüssen sogar daneben und nannten den Sitz des Anbieters. Eine
genaue Adresse gibt es nur über die Standortfreigabe des Browsers. Dafür hat die Seite einen
eigenen Knopf, und erst nach Klick und Freigabe macht photon.komoot.io aus den Koordinaten eine
Anschrift.

Über **WebRTC**, den Verbindungsaufbau für Video-Telefonie im Browser, konnte man früher die
lokalen Adressen im Heimnetz auslesen. Aktuelle Browser geben stattdessen meist nur einen
zufälligen Namen auf `.local` heraus. Die Seite zeigt, was im jeweiligen Browser noch durchkommt.

## Schätzen statt messen

Zwei Werte gibt der Browser absichtlich nicht her, die Seite nähert sich ihnen an und sagt das
dazu.

**Prozessor:** Einen Modellnamen gibt keine Schnittstelle heraus, er wäre ein starkes
Wiedererkennungsmerkmal. Aus der Zahl der logischen Kerne schlägt die Seite deshalb passende
Modelle vor, bei 16 etwa Ryzen 7 3700X, Core i9-9900K oder Core i5-12600K. Bei Intel-Chips mit
Leistungs- und Effizienzkernen zählen nur die großen Kerne doppelt. Eindeutig wird es nie. Auf
Android steht im Client Hint immerhin die Gerätebezeichnung, daraus folgt der verbaute Chip.

**Speicherplatz:** `navigator.storage.estimate()` sieht aus, als nenne es die Größe der Platte.
Chromium meldet dort aber fest „Belegung plus 10 GiB“, damit man Inkognito-Fenster nicht am
kleineren Kontingent erkennt. Ein Rechner mit großer Platte und ein Handy mit einem Achtel davon
meldeten fast denselben Wert, rund 9 GiB. Die Seite ordnet deshalb nur die Geräteklasse zu und
schreibt „Zuordnung, keine Messung“ daneben.

Auch Windows 11 erkennt man nicht am User-Agent. Der steht bei „Windows NT 10.0“ fest. Erst der
Client Hint `platformVersion` ab 13 verrät die neuere Version.

## Zum Nachmachen in der Konsole

Fast alles davon kann man selbst abfragen. Mit F12 öffnet sich die Konsole des Browsers. Für Client
Hints und Speicher braucht es eine Seite mit https und einen Chromium-Browser:

```
navigator.hardwareConcurrency        // logische Kerne
navigator.deviceMemory               // Arbeitsspeicher, grob gerundet
Intl.DateTimeFormat().resolvedOptions().timeZone

await navigator.userAgentData.getHighEntropyValues(
    ['architecture', 'bitness', 'model', 'platformVersion', 'wow64'])

await navigator.storage.estimate()   // Kontingent, nicht Plattengröße
```

Den Namen der Grafikkarte gibt WebGL über eine Erweiterung heraus:

```
const gl  = document.createElement('canvas').getContext('webgl');
const ext = gl.getExtension('WEBGL_debug_renderer_info');
gl.getParameter(ext.UNMASKED_RENDERER_WEBGL);
```

Die eigene Adresse aus Sicht eines Servers geht auch ohne Browser. Der erste Befehl erzwingt IPv4, der
zweite IPv6. Scheitert der zweite, hat der Anschluss kein IPv6:

```
curl https://ipv4.icanhazip.com
curl https://ipv6.icanhazip.com
```

Der WebRTC-Teil baut eine Verbindung auf, die nie zustande kommen soll. Die Liste der Server bleibt
leer. Der Browser sammelt trotzdem seine möglichen Adressen ein, und genau die liest die Seite mit:

```
var rtc = new RTCPeerConnection({ iceServers: [] });
rtc.createDataChannel('');
rtc.onicecandidate = e => e.candidate && console.log(e.candidate.candidate);
rtc.createOffer().then(o => rtc.setLocalDescription(o));
```

Steht in der Ausgabe ein Name, der auf `.local` endet, schützt der Browser die lokale Adresse.

## Die zwei Fehler

- **Das Datum zeigte den Vormonat.** `getMonth()` zählt in JavaScript ab 0, das `+ 1` fehlte.
- **Firefox und Safari blieben bei WebRTC leer.** Der Code fragte nur nach den alten
  Schreibweisen mit Herstellerpräfix, die Standardfassung war auskommentiert. Jetzt kommt
  `RTCPeerConnection` ohne Präfix zuerst. Fehlt WebRTC ganz, steht dort ein klarer Satz statt
  „Error.“.

Schon im Juli war ein anderer Fehler aufgefallen: Ein alter Einwilligungsblock in `index.js`
schickte nach der Umstellung jeden Besuch auf die Startseite. Er suchte die Zustimmung unter
einem Schlüssel, den es nicht mehr gab. Der Block ist ersatzlos raus.

## Der Hinweis vorab

Wer die Seite öffnet, sieht zuerst einen Hinweis zur Datenerhebung mit einem Häkchen für die
Datenschutzerklärung. Wer ihn ohne Bestätigung schließt, landet wieder auf der Startseite. Die
Bestätigung gilt nur für die laufende Sitzung. Gespeichert wird auf keinem Server etwas.

![Hinweis zur Datenerhebung über der System-Info, alle Felder leer](bilder/2026-08-24-system-info-einwilligung.png "Der Hinweis beim Öffnen. Für dieses Bild habe ich die Messskripte entfernt, alle Felder bleiben leer.")

Der Fingerabdruck unten stammt von FingerprintJS 3 und fasst viele dieser Werte zu einer Kennung
zusammen. Sie zeigt, wie gut sich ein Browser auch ohne Cookie wiedererkennen ließe. Seit
Oktober hat die System-Info eine eigene Adresse.
