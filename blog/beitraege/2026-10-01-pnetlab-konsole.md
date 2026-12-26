---
titel: PNETLab-Konsole: ein Klick, ein Terminal
datum: 2026-10-01
geaendert: 2026-12-26
tags: Netzwerk, JavaScript, PowerShell
bild: bilder/2026-10-01-pnetlab-konsole-routergruppe.png
bildtext: Drei Router aus einem nachgebauten Testlabor, automatisch untereinander angeordnet
link: https://git.clarkie.de/dasho/pnetlab-konsole
linktext: Repo ansehen
projekt: pnetlab-konsole
---
Ein Klick auf ein Gerät in PNETLab oder EVE-NG öffnet normalerweise eine Konsole im Browser.
Die PNETLab-Konsole leitet diesen Klick an Tabby weiter: Telnet und SSH landen als Tabs mit dem
Gerätenamen im Titel, RDP öffnet sich mit funktionierender Zwischenablage.

<!-- mehr -->

## Der Weg eines Klicks

PNETLab verlinkt seine Knoten als `telnet://` oder `ssh://`. Das Setup meldet dafür einen
Link-Handler an, unter Windows nur im Benutzerzweig der Registry, unter Linux per
`.desktop`-Datei und `xdg-mime`. Adminrechte braucht es nicht. Was vorher eingetragen war, sichert
es, und die Deinstallation stellt es wieder her.

![Ablauf vom Klick in PNETLab bis zum Tab in Tabby](bilder/2026-10-01-pnetlab-konsole-ablauf.png "Oben der Weg eines Klicks, unten die Korrekturen an der Leitung")

Das Setup ist eine kleine eigene C#-Exe. Mein erster Versuch mit IExpress scheiterte stumm mit
Exit-Code 1, ohne Meldung.

## Installieren

Unter Windows genügt ein Doppelklick auf das Setup. Unter Linux sind es drei Schritte. `--pruefen`
ändert nichts und zeigt nur, was passieren würde:

```
tar xzf pnetlab-konsole-linux-1.4.2.tar.gz
cd pnetlab-konsole-linux-1.4.2
./install.sh --pruefen
./install.sh
```

Ohne Rückfragen geht es mit der Adresse des PNETLab-Servers, hier eine Beispieladresse:

```
./install.sh --pnet-host 10.0.0.5 --ja
```

Wer nachsehen will, welches Programm gerade für `telnet://` zuständig ist, fragt unter Linux `xdg-mime`
und unter Windows die Registry:

```
xdg-mime query default x-scheme-handler/telnet
reg query HKCU\Software\Classes\telnet\shell\open\command
```

Eine Falle bei der `.desktop`-Datei: Steht der Pfad hinter `Exec=` in Anführungszeichen, obwohl er
keine Leerzeichen enthält, verwerfen ihn `xdg-mime` und `xdg-open` ohne Meldung.

## Was das Plugin repariert

Tabby kann Telnet, aber mit Cisco-Konsolen hakte es an vielen kleinen Stellen. Das Plugin
`tabby-telnet-url` korrigiert sie:

- **Fenstergröße:** Tabby schickte seine Fenstergröße (NAWS), ohne dass der Router danach gefragt
  hatte. Im Router kam das als `^@`, „Translating "O"“ oder „Bad IP address“ an. Das Plugin sendet
  NAWS nur noch nach einem `DO NAWS`.
- **Enter:** Ich habe nachgemessen. Ein nacktes CR ergibt genau einen Prompt, CR+LF einen
  doppelten, CR+NUL ein `^@`. Das Plugin schickt nur CR.
- **Einfügen:** Tabby löst Tastenkürzel auch beim Loslassen aus. Eingefügter Text kam deshalb
  zwei- bis dreimal an. Jetzt genau einmal.
- **Tasten:** Strg+Umschalt+6, die Abbruchtaste in IOS, sendet `0x1E` auch mit deutscher
  Tastatur. Pos1 und Ende werden zu `^A` und `^E`.

Dazu kommen Kleinigkeiten: Nach dem Verbinden schickt das Plugin ein Enter, damit der Prompt
sofort steht. Bricht die Verbindung ab, verbindet es neu. Ein zweiter Klick auf dasselbe Gerät
öffnet keinen zweiten Tab.

## Ordnung nach Gerätetyp

Seit Setup 1.3.0 vom 06.10. teilt das Plugin das Fenster selbst auf: Router, Switches und
Firewalls untereinander, Hosts im Raster, ab sieben Geräten in zwei Spalten. Unbekannte Namen
ordnet es nach dem Anfangsbuchstaben ein. Zwei Fehler kamen danach ans Licht. 1.3.1 behob einen,
bei dem ein Tab in einer unsichtbaren Hülle von 0×0 Pixeln landete. 1.3.2 hörte auf, anderen
Fenstern den Fokus zu stehlen.

Getestet wird in einer portablen Tabby-Kopie gegen ein nachgebautes Labor (`fakelab.js`). Die
Eingaben kommen über die Entwicklerschnittstelle des Fensters, das Testfenster bleibt im
Vordergrund, ohne den Fokus zu nehmen.

## RDP mit Zwischenablage

Windows öffnet die `.rdp`-Datei von PNETLab mit abgeschalteter Zwischenablage. Ein kleiner
Starter namens PnetRdp fängt die Datei ab und ruft `mstsc /v:host:port` direkt auf. Andere
`.rdp`-Dateien bleiben unberührt. Unter Linux übernehmen Remmina oder FreeRDP 3. Für Linux-Knoten
im Lab liegt ein Skript bei, das xrdp offline in ein Abbild einbaut.

## Die Wartepause nach einem Tippfehler

Seit 25.10. liegt das Projekt im Repo. Version 1.4.1 vom 05.11. behob Tabs, die sich nicht
schließen ließen: Tabby hatte dabei einen unsichtbaren Dialog „Disconnect from …?“ geöffnet.

Version 1.4.2 nahm sich eine alte IOS-Eigenheit vor. Tippt man sich vertan, hält der Router das
Wort für einen Rechnernamen und versucht es aufzulösen. Ohne DNS-Server dauert das.

![Balken: Wartezeit nach einem Tippfehler vor und nach Version 1.4.2](bilder/2026-10-01-pnetlab-konsole-dns.png "Wartezeit nach einem Tippfehler, gemessen im Lab")

Das Plugin erkennt die Meldung „Translating …“ und bricht sofort ab. Ganz weg ist die Pause nur
mit `no ip domain-lookup` oder `transport preferred none` am Gerät. Das bleibt bewusst Sache der
Lab-Konfiguration.

Am Gerät sieht das so aus. Die erste Variante schaltet die Namensauflösung ganz ab, die zweite nur das
Verbinden bei unbekannten Wörtern:

```
R1(config)# no ip domain-lookup

R1(config)# line console 0
R1(config-line)# transport preferred none
R1(config-line)# logging synchronous
```

`logging synchronous` hat mit der Pause nichts zu tun, gehört für mich aber dazu. Damit zerreißt eine
Meldung nicht mehr die Zeile, die man gerade tippt.

Selbst bauen geht unter Windows mit `powershell -ExecutionPolicy Bypass -File build.ps1`. Es braucht nur
das eingebaute .NET Framework und legt beide Pakete in den Ordner `dist`.

Das Setup für Windows ist 63 KB groß, das Paket für Linux 16 KB. Beides steht unter MIT-Lizenz.
