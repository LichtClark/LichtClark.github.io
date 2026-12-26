---
titel: Der Weltempfänger fürs Handy
datum: 2026-10-19
geaendert: 2026-12-26
tags: Musik, Android, Kotlin
link: https://git.clarkie.de/dasho/weltempfaenger-android
linktext: Repo ansehen
projekt: weltempfaenger
bild: bilder/2026-10-19-weltempfaenger-android-app.jpg
bildtext: Empfang, Suche über alle Bänder und Radio mit Zurückspulen in der Android-App
---
Den Weltempfänger gibt es jetzt auch für Android, als eigene App, die ohne PC auskommt. Lieder
lassen sich vorab laden und offline hören. Ist ein PC-Weltempfänger im WLAN, gleichen beide ihre
Kassetten ab.

<!-- mehr -->

## Das Ziel

Am 18. Oktober stand das Ziel fest: eine Fassung für Android, die allein läuft und auch offline
Musik spielt, am besten mit einem Smartdownload. Kurz danach kam die zweite Vorgabe dazu: alles 1:1 wie
am PC. Also alle Quellen ohne Konto, Überspielen auf dem Handy, Überblenden, Equalizer, Radio für
jedes Land und Genre und dieselben Filter für die Kassetten.

Version 1.1 war am 19. Oktober fertig, rund 4 MB groß. Am selben Tag folgte 1.2 mit dem Abgleich zum
PC, Radio-Funden, Rückblick, einem Partymodus, Chromecast, Widgets und Android Auto. Die App gibt es
nicht im Store. Am einfachsten installiert man sie über einen QR-Code in den Einstellungen des
PC-Weltempfängers, der auf eine Ladeseite im WLAN führt. Sie läuft ab Android 8.0.

## Wie die App aufgebaut ist

![Aufbau der App und Abgleich mit dem PC](bilder/2026-10-19-weltempfaenger-android-aufbau.png "Die Schichten der App und was beim Abgleich mit dem PC hin- und hergeht")

Geschrieben ist sie in Kotlin mit Jetpack Compose. Für die Wiedergabe sorgt Media3 mit ExoPlayer. Das
bringt Hintergrundwiedergabe, Sperrbildschirm, Kopfhörertasten und Android Auto fast geschenkt mit.
YouTube und SoundCloud liest NewPipeExtractor ohne Konto, die Daten liegen in reinem SQLite.
Downloads laufen über WorkManager in Stücken zu 2 MB. Der Smartdownload hält automatisch offline,
was ich höre: Lieblingslieder, Meistgehörtes und Passendes dazu. Er lädt nur im WLAN und auf Wunsch
nur am Ladekabel. Ohne Netz zeigen die Kassetten nur, was offline da ist.

Der Partymodus ist eine leichte Fassung des DJ-Pults vom PC. Das Handy misst Tempo, Taktraster und
Energie selbst, gleicht das Tempo um bis zu ±8 % an, ohne die Tonhöhe zu ändern, und blendet über
16 Takte mit Bass-Tausch über. Pads, Sampler und Tonart bleiben dem PC vorbehalten.

## PC und Handy als Paar

Der PC ist die Zentrale, das Handy der Begleiter. Beide halten dieselben Kassetten, ohne Cloud und
nur im eigenen WLAN. Gekoppelt wird per QR-Code oder Kopplungs-Code. Abgeglichen werden Kassetten,
Lieblingslieder, Radiosender, Verlauf und ein Teil der Einstellungen. Je Element gewinnt, was zuletzt
geschrieben wurde. Löschungen merkt sich die App, damit eine gelöschte Kassette beim nächsten
Abgleich nicht zurückkommt. Das passiert alle 15 Minuten im WLAN, 30 Sekunden nach jeder Änderung
und auf Knopfdruck. Neue APKs bietet der PC beim Abgleich gleich mit an.

## Was knifflig war

- **Media3 vergisst Adressen.** Zwischen Controller und Wiedergabedienst geht die Abspieladresse
  eines Titels verloren. Ich lege sie deshalb in den Metadaten ab und baue den Titel im Dienst neu.
- **SQLite je nach Android-Version.** UPSERT gibt es erst ab Android 11, die App soll aber ab
  Android 8 laufen. Das Speichern muss also ohne UPSERT auskommen.
- **Radio mit Zurückspulen.** Jeder Sender hat einen Puffer für zehn Minuten. Legt man ihn schon beim
  Anzeigen an, öffnet jede Senderliste 20 Verbindungen. Er entsteht jetzt erst beim ersten Abspielen.
- **Gleichnamige Kassetten.** Am PC dürfen drei Kassetten gleich heißen. Der Import darf eine
  gleichnamige deshalb nur beim ersten Vorkommen ersetzen.
- **Anmeldung bei YT Music.** In der App geht sie nicht zuverlässig, weil Google eingebettete
  Anmeldefenster blockt. Die eigenen Listen kommen über Google Takeout oder die Sicherung vom PC.
- **Der Emulator.** Einmal fror der ganze PC ein, Sekunden nach dem Start eines Emulators ohne
  Fenster, während nebenher Gradle baute. Seitdem prüfe ich neue Fassungen im Code und teste sie am
  echten Handy.

Vor jeder Abgabe lief eine Code-Prüfung in Runden. Für 1.2 waren es 38 bestätigte Funde, alle
behoben. Chromecast und DLNA (kein Gerät im Netz) sowie Android Auto waren damals nur gebaut, nicht
real ausprobiert.

## Bauen auf der Kommandozeile

Android Studio muss dafür nicht laufen, es liefert nur das passende Java mit. Unter Windows:

```
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
.\gradlew.bat assembleDebug
.\gradlew.bat assembleRelease
.\gradlew.bat testDebugUnitTest --tests "de.clarkie.weltempfaenger.dj.*"
```

- `assembleDebug` baut schnell und groß, gut zum Ausprobieren.
- `assembleRelease` schickt den Code zusätzlich durch R8. Das wirft weg, was niemand benutzt, und ist der
  Grund, warum die App nur wenige MB groß ist.
- Der letzte Befehl prüft nur den DJ-Teil, also Tempo und Taktraster. Das läuft auf dem PC, ohne Handy und
  ohne Emulator.

Über USB kommt eine neue Fassung mit `adb` aufs Handy. Vorher muss dort in den Entwickleroptionen das
USB-Debugging an sein:

```
adb devices
adb install -r app-release.apk
adb logcat --pid=$(adb shell pidof -s de.clarkie.weltempfaenger)
```

`-r` ersetzt die alte Fassung und lässt die Daten stehen. Das klappt nur, wenn beide mit demselben
Schlüssel signiert sind. Die dritte Zeile zeigt nur die Meldungen der App statt die des ganzen Handys.
Sie läuft so in der Git Bash und in PowerShell.

## Stand

Am 23. November kam 1.3 dazu: eine Reihenfolge je Kassette, Teilen mit zwei Links und Radio, das ab
dem laufenden Titel ohne Pause weiterspielt. Die Lieblingslieder zeigen seitdem das zuletzt Gemochte
oben. 1.3.1 vom 2. Dezember behebt Fehler im Abgleich, etwa dass der PC umbenannte Kassetten
zurücksetzte. Die APK ist 5,8 MB groß und lässt sich über ältere Fassungen installieren, ohne dass
Kassetten verloren gehen.
