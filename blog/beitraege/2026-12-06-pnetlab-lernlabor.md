---
titel: Ein Netzwerklabor zum Mitnehmen
datum: 2026-12-06
geaendert: 2026-12-26
tags: CCNP, PNETLab
bild: bilder/2026-12-06-pnetlab-lernlabor-banner.png
bildtext: Das Banner des Installers im Repo
link: https://git.clarkie.de/dasho/pnetlab-setup
linktext: Repo ansehen
privat: ja
---
Seit Ende August übe ich für CCNP in einem virtuellen Netzwerklabor mit PNETLab. Jetzt lässt es
sich mit einem Installer auf einem anderen PC einrichten, statt alles von Hand nachzubauen. Er
fragt vorher, was auf den Rechner soll, und richtet die virtuelle Maschine samt Labs ein.

<!-- mehr -->

## Von null zum laufenden Labor

PNETLab 4.2.10 läuft bei mir seit dem 31.08.2026 als virtuelle Maschine in VMware Workstation.
Der Installer entstand ab dem 09.09. mit Version 1.0. Es gibt ihn als `Setup.exe` von etwa 2 MB,
gebaut mit Inno Setup. Er braucht keine Adminrechte und legt im Startmenü eine Gruppe PNETLab an.
Dazu gehört eine Anleitung als HTML-Seite, die aus Markdown erzeugt wird.

Drei Varianten stehen zur Wahl:

| Variante | Inhalt | Daten |
|---|---|---|
| Auswahl | Images und Labs einzeln anhaken | je nach Auswahl |
| Basis | IOL, vIOS, vIOSL2 und die CCNP-Labs | rund 3 GB |
| Voll | zusätzlich Windows 11 und CSR 1000V | rund 18 GB |

Die Setup.exe enthält selbst keine Images und keine Labs. Die sind lizenzpflichtig und kommen
getrennt dazu. Aus demselben Grund bleibt das Repo privat.

![Ablauf des Installers in acht Schritten und die Erklärung des qemu-Shims](bilder/2026-12-06-pnetlab-lernlabor-ablauf.png "Der Ablauf des Installers und warum er einen qemu-Shim einbaut")

Der Installer zeigt den Fortschritt als `[i/N]` und lässt sich beliebig oft starten. Erledigte
Schritte überspringt er. Aus einer Basis-Installation wird mit einem Lauf im Voll-Modus die
volle Variante. Für Linux gibt es eine Fassung mit QEMU/KVM und libvirt. Die habe ich bisher
nur mit `bash -n` auf Syntax geprüft, nicht auf einem echten System.

## Installieren und Images nachladen

Für jede Variante gibt es eine eigene Startdatei:

```
INSTALLIEREN-AUSWAHL.bat
INSTALLIEREN.bat
INSTALLIEREN-VOLL.bat
```

Weitere Abbilder bringt der Importer ins Labor. Er erkennt gepackte Ordner ebenso wie einzelne Platten:

```
.\IMPORTIEREN.bat -Liste
.\IMPORTIEREN.bat D:\Images\mikrotik-chr-7.20.tgz
.\IMPORTIEREN.bat D:\Images\debian13.qcow2 -Name linux-debian13
```

Von Hand geht es in der VM genauso. Der Ordnername beginnt mit dem Namen der Vorlage, die Platte heißt nach
ihrem Bus, und am Ende müssen die Rechte stimmen:

```
mkdir -p /opt/unetlab/addons/qemu/linux-debian13
qemu-img convert -O qcow2 debian13.vmdk /opt/unetlab/addons/qemu/linux-debian13/virtioa.qcow2
/opt/unetlab/wrappers/unl_wrapper -a fixpermissions
```

Vergisst man die letzte Zeile, taucht das Gerät zwar in der Liste auf, startet aber oft nicht.

## Was im Labor steckt

- 46 Labs für ENCOR und 79 für ENARSI, später kamen 40 Prüfungssimulationen dazu,
- 15 eigene Security-Labs: Port Security, DHCP Snooping mit DAI, ACLs, SSH und AAA,
  VLAN-Härtung, RADIUS und TACACS+, SNMPv3, CoPP, zonenbasierte Firewall, 802.1X, IPsec mit IKEv2,
  GRE über IPsec und weitere,
- ein WLAN-Knoten auf Debian 13 mit simulierten Funkkarten (`mac80211_hwsim` und vwifi) und
  hostapd mit WPA2,
- ein eigener Windows-11-Knoten mit Wireshark, Nmap, Net-SNMP und Tftpd64, der in 41 Sekunden
  startet,
- dazu MikroTik CHR, ein ONTAP-Simulator, ESXi und vCenter, Kali, Parrot und Proxmox.

Die Security-Labs schreibe ich nicht von Hand. Sie stehen als JSON da, ein Python-Skript setzt
daraus die `.unl`-Dateien von PNETLab zusammen. Ein eigener Image-Importer bringt weitere Abbilder
ins Labor. Dabei gilt eine Namensregel: Der Präfix des Ordners bestimmt die Vorlage, der Dateiname
den Plattenbus (`hda`, `virtioa` oder `sataa`).

## Fallen, die mich Zeit gekostet haben

- **qemu-Shim:** Die Labs verlangen für vIOS das alte qemu 2.4.0. Die Vorlage setzt `-cpu max`,
  das qemu erst ab 2.9 kennt. Ergebnis: Knoten starten nicht. Ein kleiner Shim vor den alten
  qemu-Versionen macht aus `max` und `host` ein `qemu64`.
- **Schritt 5 „eingefroren“:** `ifup` auf der Netzwerkbrücke der VM blockierte und hielt den
  Installer für immer an. Jetzt setzt er die Adresse direkt mit `ip addr replace`.
- **OpenSSH fehlt nach der Installation:** Nach `Add-WindowsCapability` findet dieselbe
  PowerShell-Sitzung `ssh` nicht. Der Installer ruft es deshalb über den festen Pfad auf.
- **Leere Installation, die als Erfolg durchging:** Am 10.12. meldete ein Lauf „fertig“, obwohl
  Labs fehlten. Seitdem entpackt der Installer mit Pythons `zipfile` statt `unzip`, holt seinen
  Bericht notfalls über VMware zurück und zählt am Ende nach. Stimmt etwas nicht, versucht er es
  ein zweites Mal und bricht dann hart ab. Das kam mit Version 1.4.3.
- **z statt y:** Ohne `-k` startet qemu mit US-Tastatur. Mit `-k de` passt es, aber Optionen am
  Knoten überschreiben die der Vorlage.
- **Merksatz zur CPU:** Ohne KVM will ein moderner Linux-Kernel `qemu64`, NX-OS dagegen `max`.

## Der Shim im Detail

Die Lösung für die erste Falle im Ganzen: Die echte Programmdatei wird umbenannt, an
ihre Stelle tritt ein kleines Skript. Es sieht sich nur das Wort nach `-cpu` an und reicht alles andere
unverändert weiter:

```
#!/bin/sh
DIR=$(dirname "$0")
args=""
next_is_cpu=0
for a in "$@"; do
  if [ "$next_is_cpu" = "1" ]; then
    case "$a" in max|max,*|host|host,*) a="qemu64" ;; esac
    next_is_cpu=0
  elif [ "$a" = "-cpu" ]; then
    next_is_cpu=1
  fi
  args="$args '$(printf '%s' "$a" | sed "s/'/'\\\\''/g")'"
done
eval exec "$DIR/qemu-system-x86_64.real" $args
```

Das Einpacken in Anführungszeichen am Ende ist nötig, weil manche Argumente Leerzeichen enthalten, etwa
der Name des Knotens. Eingebaut wird das Skript je Version mit drei Befehlen:

```
cd /opt/qemu-2.4.0/bin
mv qemu-system-x86_64 qemu-system-x86_64.real
cp /tmp/shim qemu-system-x86_64 && chmod +x qemu-system-x86_64
```

## Nachgezählt

Am 12.12. habe ich auf einer VM nachgezählt, die der Installer eingerichtet hatte: 245 Labs,
keinem fehlt ein Image.
