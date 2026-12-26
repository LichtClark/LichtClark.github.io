---
titel: BrowserLinux: ein ganzer PC im Browser-Tab
datum: 2026-08
geaendert: 2026-12-26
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

## Welche Blöcke haben sich geändert?

Für jeden 4-MB-Block merkt sich die Seite eine Prüfsumme. Sie besteht aus zwei unabhängigen
32-Bit-Hashes, die in einem Durchgang über den Block laufen:

```
let h1 = 0x811c9dc5 | 0, h2 = 0xc59d1c81 | 0;
const view = new Uint32Array(bytes.buffer, bytes.byteOffset, bytes.byteLength >>> 2);
for (let i = 0; i < view.length; i++) {
  h1 = Math.imul(h1 ^ view[i], 0x01000193);
  h2 = Math.imul(h2 ^ view[i], 0x85ebca77);
}
```

Zwei Hashes sind Absicht. Bei einer Kollision würde ein geänderter Block als unverändert gelten und
nicht gesichert, also still verloren gehen. Mit 64 statt 32 Bit ist das so unwahrscheinlich, dass ich
damit leben kann.

## Im System selbst

In Alpine sind die ersten Schritte dieselben wie auf echter Hardware. Erst das Netz, dann Pakete:

```
ip link set eth0 up; udhcpc -i eth0
apk update
apk add bash curl git python3
uname -m; free -m
```

Für die Installation auf die virtuelle Platte gibt es einen Knopf, der ein Rezept eintippt. Der Kern
davon, gekürzt:

```
apk add e2fsprogs syslinux sfdisk
yes | setup-disk -m sys /dev/sda
mount /dev/sda3 /mnt && mount /dev/sda1 /mnt/boot
rm -f /mnt/etc/runlevels/sysinit/hwdrivers
printf 'ne2k-pci\nvirtio_net\n' >> /mnt/etc/modules
sync; umount /mnt/boot; umount /mnt
```

Die Zeile mit `hwdrivers` ist die Lösung für den zweiten Hänger weiter unten. Weil danach niemand mehr
die Netzwerkkarte erkennt, trägt die nächste Zeile deren Treiber fest ein. Dateien zwischen Browser und
Gast wandern über einen gemeinsamen Ordner:

```
mount -t 9p -o trans=virtio host9p /mnt
```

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

Die Parameter, mit denen v86 den Kernel startet, sind inzwischen drei:

```
random.trust_cpu=on tsc=reliable mitigations=off
```

Der erste löst das Problem mit dem Zufall. Der zweite sagt dem Kernel, dass er dem Zeitzähler der CPU
trauen darf. Der dritte schaltet die Schutzmaßnahmen gegen Spectre und Meltdown ab. In einem Emulator
im Browser-Tab kosten sie nur Zeit. Auf einem echten Rechner würde ich sie anlassen.
