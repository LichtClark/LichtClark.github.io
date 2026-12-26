---
titel: clarkie OS: Linux Mint im eigenen Design
datum: 2026-11-14
geaendert: 2026-12-26
tags: Linux, Linux Mint, Bash
bild: bilder/2026-11-14-clarkie-os-hintergrund.jpg
bildtext: Einer der Hintergründe, gerendert mit bau_grafik.py in 3840 × 2160
link: https://git.clarkie.de/dasho/clarkie-os
linktext: Repo ansehen
privat: ja
---
Auf meinem Laptop läuft jetzt clarkie OS: Linux Mint, umgebaut zu einem System im
clarkie-Design, vom Startbild über das Fensterdesign bis zu den Symbolen. Mein Ziel war, dass man
nicht mehr erkennt, dass es Mint ist, auch nicht an der Taskleiste.

<!-- mehr -->

## Die Grundlage

Unter der Haube ist es Linux Mint 22.3 mit Cinnamon 6.6 auf einem Dell Inspiron 17 5770. Ich habe
nichts neu erfunden, sondern umgefärbt, ersetzt und entschlackt. Alles, was ich ändere, kommt aus
Skripten. So lässt es sich auf einem zweiten Rechner wiederholen.

## Was ich geändert habe

**Hintergründe.** `bau_grafik.py` rendert sie mit Pillow in 3840 × 2160: ein Partikelfeld mit der
Wortmarke, eine ruhige Variante und einen Hintergrund für die Anmeldung. Schrift ist Cascadia Mono.

**Startbildschirm.** Ein Plymouth-Theme im Script-Modus zeigt die Wortmarke mit blinkendem grünem
Cursor und darunter eine Ladeleiste von 2 Pixeln Höhe.

![Plymouth-Startbildschirm mit Wortmarke und Ladeleiste](bilder/2026-11-14-clarkie-os-plymouth.png "Der Startbildschirm beim Hochfahren")

**Fensterdesign.** Das Theme „Clarkie“ ist aus Mint-Y-Dark umgefärbt. Fenster sind eckig,
Kontrollkästchen zeigen ein Kreuz statt eines Hakens, die Leiste ist schwarz und unterstreicht das
aktive Fenster grün. Die Uhr steht in Cascadia Mono.

![Vorschau des Themes mit Einstellungsfenster und Farbpalette](bilder/2026-11-14-clarkie-os-theme.png "Das Theme Clarkie in der Vorschau, rechts die Palette")

**Symbole.** Die Symbol-Ebene „Clarkie-Symbole“ erbt von Papirus-Dark und ersetzt nur, was nach
Mint aussieht: Logos, das Startmenü-Symbol, die Mint-eigenen Programme.

**Name.** `PRETTY_NAME` heißt jetzt „clarkie OS 22.3“, ebenso die Anzeige in `lsb-release` und
beim Anmelden. `ID=linuxmint` bleibt aber stehen, damit Updates weiter funktionieren. Die
Originaldateien liegen als Sicherung daneben.

## Die Befehle dazu

Ein eigenes Startbild meldet man bei Plymouth als Alternative an und baut danach die Startdateien neu. Der
letzte Befehl zählt nach, ob das Theme wirklich darin gelandet ist:

```
sudo install -d /usr/share/plymouth/themes/clarkie
sudo install -m 644 plymouth/clarkie/* /usr/share/plymouth/themes/clarkie/
sudo update-alternatives --install /usr/share/plymouth/themes/default.plymouth \
    default.plymouth /usr/share/plymouth/themes/clarkie/clarkie.plymouth 300
sudo update-alternatives --set default.plymouth /usr/share/plymouth/themes/clarkie/clarkie.plymouth
sudo update-initramfs -u -k all
lsinitramfs /boot/initrd.img-$(uname -r) | grep -c plymouth/themes/clarkie
```

Kommt am Ende `0` heraus, sieht man beim Start weiter das alte Bild.

Die Symbol-Ebene ist ein Ordner mit einer kleinen Beschreibung. Entscheidend ist die Zeile `Inherits`. Was
im eigenen Ordner fehlt, kommt von Papirus:

```
[Icon Theme]
Name=Clarkie-Symbole
Inherits=Papirus-Dark,Adwaita,hicolor
Directories=scalable/apps,scalable/places,symbolic/apps,symbolic/places
```

Umgeschaltet wird mit `gsettings`, als normaler Benutzer und ohne `sudo`:

```
gsettings set org.cinnamon.desktop.interface icon-theme 'Clarkie-Symbole'
gsettings set org.cinnamon.desktop.interface gtk-theme 'Clarkie'
gsettings set org.cinnamon.theme name 'Clarkie'
gsettings set org.gnome.desktop.interface monospace-font-name 'Cascadia Mono 11'
```

## Fallen

- Die grünen Ordner von Papirus entstehen durch umgebogene Symlinks. Ein Paket-Update setzt sie
  zurück.
- Der Anmeldebildschirm (slick-greeter) setzt sein Logo unten links. Damit die Wortmarke nicht
  doppelt erscheint, hat der Anmelde-Hintergrund keine.
- `org.cinnamon.desktop.interface` hat keinen Schlüssel für die Monospace-Schrift. Sie steht unter
  `org.gnome.desktop.interface`.
- Ein neues Uhrformat in der Leiste greift erst nach einem Neustart von Cinnamon.

## Schlanker als vorher

Neben dem Aussehen habe ich unnötige Autostarts, Applets und Dienste abgeschaltet.

| Messwert | vorher | nachher |
|---|---|---|
| Start bis Desktop | 32,7 s | 18,1 s |
| RAM nach dem Anmelden | 1,3 GB | 1,05 GB |
| Speicher der eigenen Programme (PSS) | 719 MB | etwa 400 MB |

Wo die Zeit beim Start bleibt, sagt systemd selbst. `blame` listet die Dauer je Dienst, `critical-chain`
zeigt, worauf der Desktop wirklich gewartet hat. Der zweite Befehl ist der wichtigere, denn ein langsamer
Dienst stört nicht, wenn nichts auf ihn wartet:

```
systemd-analyze
systemd-analyze critical-chain graphical.target
systemd-analyze blame | head -15
systemctl list-unit-files --state=enabled
```

Was nicht gebraucht wird, schaltet `sudo systemctl disable --now <dienst>` ab. Mit `enable --now` ist es
wieder da. Die Programme, die beim Anmelden starten, liegen als `.desktop`-Dateien in `/etc/xdg/autostart`
und `~/.config/autostart`.

## Neu aufsetzen

Damit das alles beim nächsten Neuaufsetzen nicht verloren ist, gibt es zwei Wege. Der erste ist eine
automatische Installation vom USB-Stick mit Preseed. Getippt werden nur Name und Passwort. Eine
Sicherheitsbremse sorgt dafür, dass der Stick nur auf einem Dell Inspiron ohne Nachfrage die
Platte löscht.

Der zweite sind Dotfiles, seit dem 20. November in einem eigenen Repo. `install.sh` stellt das
System aus einem frischen Mint wieder her. Es ändert nur, was abweicht, und legt vorher
Sicherungen an. Mit `--trocken` zeigt es nur, was es tun würde. Dazu kommen `--nur`, `--ohne`
und `--erzwingen`, um Schritte auszuwählen oder zu erzwingen. Gebaut habe ich die
Dotfiles, während der Laptop aus war. Getestet sind sie bisher nur in einer Sandbox mit
Attrappen, auf dem Laptop selbst noch nicht.

Die Aufrufe in der Reihenfolge, in der man sie benutzen sollte:

```
bash install.sh --liste               welche Schritte gibt es?
bash install.sh --trocken             nur anzeigen
bash install.sh --nur benutzer        nur einen Schritt
bash install.sh --ohne design         alles außer einem Schritt
bash install.sh
```

Nicht zu verwechseln mit ClarkieOS, dem Betriebssystem in Assembly.
