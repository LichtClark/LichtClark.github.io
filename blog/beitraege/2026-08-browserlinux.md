---
titel: BrowserLinux: ein ganzer PC im Browser-Tab
datum: 2026-08
tags: Browser, v86, WebAssembly
bild: bilder/2026-08-browserlinux-startseite.png
bildtext: Die Startseite von linux.clarkie.de. Alpine ist das volle System, Buildroot der schnelle Einstieg.
link: https://linux.clarkie.de/
linktext: BrowserLinux starten
projekt: browserlinux
---
BrowserLinux startet einen kompletten x86-PC im Browser: echtes Linux mit Paketverwaltung,
Netzwerk und einer Festplatte, die nach dem Schließen des Tabs erhalten bleibt. Es gibt kein
Backend. Kernel, Emulator und Oberfläche sind statische Dateien, gerechnet wird auf dem eigenen
Gerät.

<!-- mehr -->

## Wie das geht

Der Emulator v86 übersetzt x86-Maschinencode zur Laufzeit in WebAssembly. Er bildet einen
32-Bit-PC samt Interrupt-Controller, Timer, IDE-Platte, VGA-Karte und Netzwerkkarte nach. Je nach
Last kommt er auf 100 bis 500 MIPS. Die serielle Konsole zeigt xterm.js an, den Bildschirm
zeichnet v86 selbst.

Gemessen mit 512 MB Arbeitsspeicher in Chrome:

| | |
|---|---|
| Live-Start bis Login | ca. 58 s |
| Start von der Festplatte | ca. 37 s |
| `apk update` | 5969 Pakete verfügbar |
| 39 Pakete nachinstalliert | 64,2 MiB, gut anderthalb Minuten |
| Installation auf die Platte | ca. 6 min |

Danach laufen curl 8.21, git 2.54, Python 3.14 und bash 5.3 nativ für i686, ohne Nachbau. Beim
ersten Start lädt der Browser einmalig rund 65 MB.

## Sechs Systeme und ein eigenes

Neben Alpine Linux 3.24 (49 MB) gibt es Buildroot mit Kernel 6.8 (10 MB, in wenigen Sekunden
oben), Damn Small Linux und Tiny Core mit grafischem Desktop, KolibriOS (1,4 MB, komplett in
Assembler) und FreeDOS. Dazu kommt ein eigenes Abbild von der Platte.

![Buildroot läuft in BrowserLinux, Ausgabe von uname, cpuinfo und free](bilder/2026-08-browserlinux-buildroot.png "Buildroot auf der seriellen Konsole, Netz aus. Der emulierte Prozessor meldet sich als Pentium III.")

Ein Xubuntu-Abbild startet dagegen nicht: Es ist 64 Bit, v86 emuliert nur 32 Bit. Damit nicht
still ein schwarzer Bildschirm bleibt, untersucht `isoinfo.js` jede ausgewählte ISO vor dem
Start: Bootdateien unter `/EFI/BOOT/` und das 64-Bit-Kennzeichen im Kopf des Kernels. Weil nur
einzelne Sektoren gelesen werden, dauert das 1 bis 3 ms.

## Netzwerk ohne rohe Pakete

Ein Browser darf keine rohen Netzwerkpakete verschicken. BrowserLinux hat deshalb drei
Betriebsarten:

- **aus:** keine Verbindung.
- **Browser-Fetch:** v86 spielt selbst Router, DHCP und DNS und leitet Anfragen über `fetch()`
  weiter. Kein fremder Server ist beteiligt, aber es gilt die Same-Origin-Policy. Ziele ohne
  CORS-Freigabe antworten mit `502`. Für den Paketmanager reicht das nicht.
- **Relay:** volles TCP über einen WebSocket-Vermittler mit dem WISP-Protokoll. Damit gehen
  `apk`, ssh und beliebige Ports. Der Betreiber des Relays kann den Verkehr sehen. Das steht
  in der Oberfläche, und wer will, trägt einen eigenen Relay ein.

## Eine Festplatte, die bleibt

v86 bekommt die Platte als ArrayBuffer. Beim Sichern schreibt BrowserLinux sie in Blöcken zu 4 MB
in die IndexedDB des Browsers, und zwar nur die Blöcke, deren Prüfsumme sich geändert hat. Eine
1-GB-Platte braucht beim ersten Sichern etwa 30 Sekunden. Nach der Installation von Alpine
änderten sich 56 von 256 Blöcken, nach einer kleinen Konfigurationsänderung noch 4.

## Zwei Stellen, an denen der Start hing

**Entropie.** Über den ISO-Bootloader blieb Alpine jedes Mal nach „Starting busybox mdev“
stehen, die CPU fiel auf 0,7 MIPS. Der Kernel wartete auf Zufall, den ein Emulator ohne echte
Hardware nicht liefert. Jetzt bekommt v86 Kernel und initramfs direkt, mit
`random.trust_cpu=on` in der Kommandozeile.

**Hardware-Scan.** Ein frisch installiertes Alpine riss die Emulation beim Hardware-Scan von
mdev in einen Neustart und hing danach bei 0,4 MIPS in der PCI-Erkennung. Die Hardware von v86
ist fest verdrahtet, die Treiber stecken im initramfs. Das Installationsrezept nimmt den Dienst
`hwdrivers` deshalb aus dem Start.

Seit dem 23. August läuft BrowserLinux öffentlich, seit Oktober unter einer eigenen Adresse.
