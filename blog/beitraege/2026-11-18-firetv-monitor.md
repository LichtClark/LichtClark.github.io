---
titel: Ein Fire TV als zweiter Monitor
datum: 2026-11-18
geaendert: 2026-12-26
tags: Werkzeug, Sunshine, Moonlight
bild: bilder/2026-11-18-firetv-monitor-aufbau.png
bildtext: Aufbau und Bitrate: ein virtueller Monitor, kodiert auf der Grafikkarte, gebremst vom Netzwerkanschluss des Cube
link: https://git.clarkie.de/dasho/firetv-monitor
linktext: Repo ansehen
privat: ja
---
Ein Fire TV Cube ist jetzt mein zweiter Bildschirm rechts neben dem PC. Windows hält ihn für einen
echten Monitor: Die Maus fährt über den rechten Rand und landet auf dem Fernseher. Der Weg dahin
ging über ein mattes Miracast-Bild, ein schwarzes Bild und einen Stream, der nach elf Sekunden
abbrach.

<!-- mehr -->

## Ein Monitor, den es nicht gibt

Der Trick ist ein virtueller Bildschirmtreiber. Der Virtual Display Driver 25.7.23 meldet Windows
einen zusätzlichen Monitor mit 1920 × 1080 und 60 Hz, den es gar nicht gibt. Sunshine, ein
Streaming-Server, der als Dienst läuft, überträgt genau diesen Bildschirm. Auf dem Cube zeigt ihn
Moonlight an.

Der Ablauf im Alltag: Am Fire TV öffne ich Moonlight und wähle „Desktop“. Sunshine schaltet den
virtuellen Monitor ein, Windows erweitert den Desktop nach rechts. Beim Trennen nimmt Sunshine den
Monitor wieder weg, die Maus verschwindet also nicht ins Leere.

Kodiert wird auf der RTX 4080 mit HEVC, NVENC in der besten Qualitätsstufe P7, mit zwei
Durchgängen und räumlicher Anpassung, die Text und Kanten mehr Bits gibt als flachen Flächen. Die
Fehlerkorrektur steht auf 10 statt 20 Prozent, weil der Weg über Kabel sauber ist.

## Erst Miracast

Der erste Versuch lief über Miracast, also Windows-Taste und K. Zuerst brach die Verbindung immer
nach 30 Sekunden ab. Zwei Ursachen: Miracast braucht den WLAN-Funk am PC, auch wenn der PC am Kabel
hängt, und der war aus. Außerdem belegte ein virtueller Adapter von VMware die Adresse, die Windows
für Miracast fest vorsieht. Danach lief es, aber das Bild war matt und die Verzögerung spürbar.
Miracast bleibt deshalb nur der Notweg.

## Die Bitrate

Zuerst kamen 1280 × 720 mit 10 Mbit/s an, die Standardwerte von Moonlight. Danach
2560 × 1440, was nur Bits verschenkt, denn der Desktop hat 1080p. Dazu kam eine Falle: Moonlight
setzt den Bitraten-Regler zurück, sobald man Auflösung oder Bildrate ändert. Die Bitrate stelle ich
deshalb zuletzt ein.

Jetzt fordert Moonlight 80 Mbit/s an. Sunshine nutzt davon 70 988 kbit/s fürs Bild, der Rest ist
Fehlerkorrektur und Overhead. Mehr geht nicht, denn der Netzwerkanschluss des Cube kann nur
100 Mbit/s.

## Die Konfiguration

Das ist der Teil der `sunshine.conf`, auf den es ankommt. Den Monitor trägt man mit seiner eigenen Kennung
ein, die auf jedem PC anders ist:

```
encoder = nvenc
nvenc_preset = 7
nvenc_twopass = full_res
nvenc_spatial_aq = enabled
nvenc_vbv_increase = 0
fec_percentage = 10
max_bitrate = 0

output_name = {Kennung-des-virtuellen-Monitors}
dd_configuration_option = ensure_active
dd_resolution_option = manual
dd_manual_resolution = 1920x1080
dd_refresh_rate_option = manual
dd_manual_refresh_rate = 60
dd_config_revert_on_disconnect = enabled
```

`max_bitrate = 0` heißt, dass Moonlight die Bitrate bestimmt. Die Zeilen mit `dd_` steuern den Bildschirm:
beim Verbinden einschalten, festen Modus setzen, beim Trennen alles zurück.

Eingerichtet wird mit drei Skripten, die beiden ersten in einer PowerShell mit Adminrechten:

```
.\setup\01-sunshine-installieren.ps1
.\setup\02-vdd-installieren.ps1
.\setup\03-sunshine-konfig.ps1 -VddIdErmitteln
```

Danach koppelt man Moonlight einmal mit einer PIN über `https://localhost:47990`, die Oberfläche von
Sunshine. Die Warnung des Browsers ist normal, das Zertifikat hat sich Sunshine selbst ausgestellt.

## Drei Fehler

**Abbruch nach 11 Sekunden.** Ich hatte `nvenc_vbv_increase` auf 200 gesetzt, damit einzelne Bilder
größer sein dürfen. Bei 80 Mbit/s schossen die Spitzen damit über die 100 Mbit/s des Cube. Der
Switch verwarf Pakete, der Cube forderte ein neues Schlüsselbild an, das wieder groß war. Am Ende
waren es bis zu 29 solcher Anforderungen pro Sekunde, nach 11 Sekunden brach der Stream ab. Der
Wert muss auf 0 bleiben.

**Schwarzes Bild mit AV1.** Mit „Immer AV1 verwenden“ in Moonlight bekam der Cube die Daten, zeigte
aber nur Schwarz. Ein Bildschirmfoto vom virtuellen Monitor am PC war normal. Mit dem Codec auf
„Automatisch“ nimmt Moonlight HEVC, und das Bild ist da.

**Plötzlich gespiegelt.** Mit 90 FPS in Moonlight wollte Sunshine den virtuellen Monitor auf 90 Hz
stellen. Den Modus kennt er nicht, Windows meldete Fehler 1610, und Sunshine streamte stattdessen
den Hauptmonitor. Seitdem ist der virtuelle Monitor fest auf 1920 × 1080 bei 60 Hz eingestellt.

## Was bleibt

Inhalte mit Kopierschutz, etwa Netflix im Browser, sind im Stream schwarz. Das ist so gewollt, und
ich umgehe es nicht. Für alles andere ist der Fernseher jetzt ein Monitor mit scharfem Bild. Im Repo
liegen die Skripte zum Einrichten, die Konfiguration und ein Prüfskript, das aus dem Protokoll von
Sunshine liest, was wirklich ankommt: Auflösung, Bildrate, Bitrate, Codec und Anforderungen von
Schlüsselbildern.

Aufgerufen wird es so. Mit `-Warten` startet man es vor dem Verbinden, es wartet dann auf Moonlight:

```
.\werkzeuge\stream-pruefen.ps1 -Warten
```

Dafür muss in der Konfiguration vorübergehend `min_log_level = 1` stehen, sonst fehlen Bitrate und
Anforderungen im Protokoll. Eine Anforderung eines Schlüsselbilds beim Start ist normal. Viele davon
heißen, dass Pakete verloren gehen. Wer nur schnell nachzählen will, kommt mit einer Zeile aus:

```
(Select-String 'IDX_REQUEST_IDR_FRAME' 'C:\Program Files\Sunshine\config\sunshine.log').Count
```
