---
titel: ClarkieOS: ein Betriebssystem in Assembly
datum: 2026-08
geaendert: 2026-12-26
tags: Eigenbau, NASM, x86
bild: bilder/2026-08-clarkieos-desktop.png
bildtext: Der Desktop der grafischen Version in 1024 × 768, aufgenommen in QEMU
---
ClarkieOS ist ein komplett eigenes Betriebssystem für x86-PCs, geschrieben in reinem Assembly:
eigener Bootloader, eigener Kernel, eigene Treiber und ein TCP/IP-Stack, der wirklich ins
Internet kommt. Am Ende konnte es clarkie.de per HTTPS laden, mit einem TLS-Client, den ich
ebenfalls in Assembly geschrieben habe.

<!-- mehr -->

## Vom Bootsektor zum Desktop

Der Bootloader passt in 512 Byte und lädt den Kernel. Version 2 lief im Textmodus: eine Shell mit
Befehlsverlauf, ein Dateisystem im RAM, deutsche Tastatur mit Umlauten, eine Uhr aus dem CMOS und
eine serielle Konsole. Der Timer-Interrupt liest 100-mal pro Sekunde die Register mit. Der Befehl
`monitor` zeigt live, wo die CPU gerade arbeitet.

Version 3 bekam einen zweistufigen Bootloader. Stufe 2 holt sich die Schrift aus dem BIOS und
schaltet per VESA auf 1024 × 768 bei 32 Bit Farbtiefe. Darauf laufen Desktop, Terminal und
Browser, mit Mauszeiger und Taskleiste. Zwei Fallen aus dieser Zeit:

- Der Kernel wuchs auf etwa 72 KB. Die Puffer für Netzwerk und HTTP mussten danach über die
  1-MB-Grenze wandern.
- Tastatur und Maus teilen sich den PS/2-Controller. Prüft der Interrupt-Handler das AUX-Bit nicht,
  gehen Tastendrücke verloren.

## Ein Netzwerkstack in Assembly

![Schichten vom Netzwerktreiber bis zum Browser](bilder/2026-08-clarkieos-stapel.png "Der Weg einer HTTPS-Seite durch ClarkieOS und die größten Quelldateien")

Unten sitzt ein Treiber für die NE2000-Netzwerkkarte, die QEMU nachbildet. Darüber liegen
Ethernet, ARP, IPv4, ICMP, UDP für DHCP und DNS, ein minimaler TCP-Client und HTTP. Eine Falle:
QEMU und v86 filtern empfangene Pakete nach der MAC-Adresse aus dem PROM der Karte, nicht nach dem
Register, in das der Treiber sie schreibt. Der Treiber muss sie deshalb beim Start aus dem PROM
lesen.

## TLS 1.2, selbst geschrieben

Für HTTPS habe ich SHA-256, HMAC mit der TLS-PRF, AES-128, GCM und X25519 einzeln gebaut. Beim
Start prüft ClarkieOS jede Funktion gegen die offiziellen Testvektoren und schreibt das Ergebnis
auf die serielle Konsole. Krypto in Assembly baue ich nur noch so: erst der Testvektor, dann der
Code. Der Handshake nutzt ECDHE mit X25519, AES-128-GCM und SNI.

Der Browser folgt bis zu sechs Weiterleitungen. Beim Prüfen der Statuszeile stolperte ich über
NASM: Die Zeichenkonstante `'HTTP'` liegt schon in Speicherreihenfolge vor. Wer sie wie in C
umdreht, vergleicht ins Leere. Handshake und Empfang haben harte Zeitlimits von 9 und 12
Sekunden. Ohne sie friert ein hängender Abruf die ganze Oberfläche ein, denn es gibt nur einen Thread.

## Was er nicht kann

![clarkie.de im Browser von ClarkieOS](bilder/2026-08-clarkieos-browser.png "clarkie.de im eigenen Browser: Links klickbar, Umlaute und Emojis fallen aus")

- Keine Zertifikatsprüfung. Der Client nimmt jedes Zertifikat an.
- Zufall nur aus dem Zeitstempelzähler `rdtsc`, also nicht kryptografisch sicher.
- Kein TLS 1.3. Server, die nur 1.3 sprechen, scheitern.
- Kein CSS-Layout und kein JavaScript. Bei google.de klappt der Handshake, der Browser folgt der
  Weiterleitung, die Seite bleibt aber leer, weil sie nur aus Skript besteht.
- UTF-8 jenseits von ASCII kann er nicht. Umlaute und Emojis werden im Bild zu Zeichensalat.

Später kam ein PNG-Decoder dazu, mit eigenem DEFLATE nach Mark Adlers puff.c. Der Selbsttest
dekodiert ein Bild mit 4 × 2 Pixeln. Ob der Browser damit Bilder auf Seiten zeigt, ist noch offen.

## Bauen und starten

Gebraucht werden nur NASM und QEMU. Beide gibt es unter Windows per winget:

```
winget install NASM.NASM
winget install SoftwareFreedomConservancy.QEMU
```

NASM übersetzt die drei Teile in rohe Binärdateien, ohne Linker und ohne Dateikopf:

```
nasm -f bin boot.asm   -o build\boot.bin
nasm -f bin stage2.asm -o build\stage2.bin
nasm -f bin kernel.asm -o build\kernel.bin
```

`build.ps1` prüft danach die Größen. Stufe 1 muss genau 512 Byte haben, Stufe 2 genau 4096. Dann legt es
alles hintereinander in ein leeres Diskettenabbild mit 1 474 560 Byte:

| Sektor | Inhalt |
|---|---|
| 0 | Stufe 1, der Bootsektor |
| 1 bis 8 | Stufe 2 |
| ab 9 | Kernel |

Gestartet wird so. `ne2k_pci` ist die Netzwerkkarte, für die ich den Treiber geschrieben habe:

```
qemu-system-i386 -drive file=build\clarkieos.img,format=raw,if=floppy `
    -boot a -m 64 -rtc base=localtime -nic user,model=ne2k_pci
```

## In der Shell von Version 2

```
dhcp                Adresse holen
net                 Netzwerkstatus
dns clarkie.de      Namen auflösen
ping 1.1.1.1        Echo per ICMP
get example.com     Seite über Port 80 holen
peek 7C00           Speicher als Hexdump
monitor             Live-Ansicht der CPU
```

Für die automatischen Tests läuft QEMU ohne Bild, mit `-display none -monitor stdio` und
`-serial file:…`. Über den Monitor kann das Testskript tippen und fotografieren:

```
sendkey h
sendkey ret
screendump build/screen.png -f png
```

## In Zahlen

Der Quelltext hat 15 566 Zeilen Assembly, der fertige Kernel 105 734 Byte. Gebaut wird mit NASM
auf ein Diskettenabbild, getestet mit QEMU ohne Fenster: Ein Testskript tippt Befehle über den
QEMU-Monitor, liest die serielle Konsole mit und macht Bildschirmfotos. 16 Prüfungen laufen dort,
einige davon über das echte Internet. Das Abbild startet auch im BrowserLinux auf clarkie.de/linux,
wenn man es dort selbst lädt.
