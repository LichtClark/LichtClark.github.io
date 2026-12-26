---
titel: Fensterhüpfer: Parkour auf dem Desktop
datum: 2026-10-07
geaendert: 2026-12-26
tags: Eigenbau, C#, Spiel
link: https://git.clarkie.de/dasho/fensterhuepfer
linktext: Repo ansehen
privat: ja
bild: bilder/2026-10-07-fensterhuepfer-parcours.png
bildtext: Parcours-Elemente auf zwei Testfenstern, gerendert im unsichtbaren Selbsttest
---
Ein Strichmännchen läuft über den Bildschirm und springt dabei auf die echten Fenster:
Titelleisten sind Plattformen, die Taskleiste ist der Boden. Wer ein Fenster verschiebt,
verschiebt die Welt. Ein eigenes Spielfenster gibt es nicht.

<!-- mehr -->

## Worum es geht

Fensterhüpfer sitzt unauffällig im Infobereich. F8 schaltet den Spielmodus an, dann gehören die
Spieltasten der Figur, danach wieder Windows. Die Figur rennt, klettert an Fensterecken hoch, läuft an
Wänden, rollt ab, tritt Fenster beiseite und stellt sich ab und zu einem angekündigten Herausforderer.
Es gibt mehrere Spielarten: Abenteuer, Parkour, Rätsel, Minispiele, Kampf und „Haustier“, bei dem die
Figur einfach mitwohnt, während man arbeitet.

## Wie es funktioniert

Gebaut ist es in C# 5 mit WinForms, System.Drawing und UI Automation, übersetzt mit dem `csc`, der bei
Windows ohnehin dabei ist. Alles ist eine einzige `partial class Game`, verteilt auf 91 Dateien mit
zusammen rund 55.000 Zeilen.

- **Die Welt lesen.** Alle 30 ms holt das Spiel die Fenster in ihrer Z-Reihenfolge samt sichtbarem
  Rahmen. Über UI Automation werden auch Knöpfe, Tabs und Desktop-Symbole zu Plattformen. Wo ein
  Programm nichts verrät, hilft eine einfache Bilderkennung für Kanten, Karten und Trennlinien.
- **Zeichnen.** Die Figur und alle Effekte sind durchklickbare Overlays ganz oben. Man kann also
  weiterarbeiten, während sie über das Fenster läuft.
- **Spielfluss.** Die erste Fassung war überladen. Jetzt gilt „weniger ist mehr“: immer nur ein
  Herausforderer mit Ansage, danach 35 bis 60 Sekunden Ruhe, und immer nur eine große Aktion zur
  selben Zeit. Eine Missions-Regie bietet in ruhigen Momenten genau ein Angebot an, etwa einen Parcours
  auf Bestzeit oder die Rätselkammer. Angenommen wird mit Enter.

## Bauen ohne Visual Studio

Der Compiler liegt auf jedem Windows im Ordner des .NET Frameworks. Das ganze Bauskript sind ein paar
Zeilen:

```
taskkill /im Fensterhuepfer.exe /f >nul 2>&1
set FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319
"%FW%\csc.exe" /nologo /target:winexe /optimize+ /out:Fensterhuepfer.exe ^
    /r:System.Windows.Forms.dll /r:System.Drawing.dll ^
    /r:"%FW%\WPF\UIAutomationClient.dll" /r:"%FW%\WPF\UIAutomationTypes.dll" ^
    /r:"%FW%\WPF\WindowsBase.dll" src\*.cs
```

- `taskkill` steht am Anfang, weil Windows eine laufende EXE nicht überschreiben lässt.
- `/target:winexe` verhindert, dass beim Start eine Konsole aufgeht.
- Die drei WPF-Dateien braucht nur UI Automation. Die Oberfläche selbst kommt ohne WPF aus.

Der Preis ist die alte Sprache: Dieser Compiler versteht nur C# 5. Kein `$"…"` für Texte, kein `?.` und
keine `out`-Variablen direkt im Aufruf. Dafür muss niemand etwas installieren, um das Spiel zu bauen.

## Die zweite Ausbaustufe

Am 7. Oktober kamen sieben Bausteine dazu: Klettern und Kriechen mit neuen Posen, mehr Spielgefühl mit
Bildschirm-Wackeln und wegschnipsbaren Kontextmenüs, Minispiele, eine Start-Welt, der Parcours, die Rätselkammer und eine vorbereitete Steam-Fassung. Jeder
Baustein entstand in einer eigenen Werkstatt mit eigenem Test und kam erst danach in den Hauptcode.

![Neun Räume der Rätselkammer](bilder/2026-10-07-fensterhuepfer-raetselkammer.jpg "Rätselkammer: drei Kammern mit je drei Räumen, alle aus eigenen echten Fenstern")

Die Rätselkammer besteht aus eigenen echten Fenstern. Jeder Raum ist ein Fenster, Kisten, Gewichte und
Spiegel sind kleine Fenster darüber. Die Figur kann sie treten, tragen und werfen. Jede Kammer steigert
sich in drei Schritten: einführen, prüfen, Wendung. Beim Zahlenschloss steht ein Hinweis im Titel eines
Fensters, beim Sternbild auf einer Karte in einem Fenster neben der Kammer. Die Schiebebilder mischt ein
IDA*-Suchlauf auf eine feste Zahl von Zügen, das dauert unter einer Millisekunde.

![Posen des Strichmännchens](bilder/2026-10-07-fensterhuepfer-posen.png "Die Posen für Klettern und Freerun")

## Was knifflig war

- **Das Startmenü von Windows 11** liegt in einer eigenen Ebene über allen Fenstern. Die normale
  Fensterliste liefert es nicht, und selbst ein Overlay mit Sonderrechten liegt darunter. Die Figur wäre
  dahinter unsichtbar. Deshalb gibt es im Spielmodus eine eigene, begehbare Start-Welt mit Suchleiste,
  Kisten zum Aufklappen und einem Ein/Aus-Knopf, der sich weigert.
- **UI Automation und Threads.** Die Elemente der Taskleiste kamen im Hauptthread leer zurück, in einem
  MTA-Thread dagegen vollständig. Die Dateiliste im Explorer verrät sich nur über eine Abfrage genau an
  der Stelle unter den Füßen.
- **Sicher bleiben.** Das Spiel löst in fremden Programmen nie Knöpfe oder Links aus und schließt nur
  Fenster, die es selbst geöffnet hat. Eine Prüfung zeigte, dass eine Sperrliste nicht reicht: Über
  Enter im Startmenü wären sonst auch Skripte und Installer startbar gewesen. Jetzt gilt eine
  Positivliste, und vor jedem Start wird das Ziel frisch geprüft. Tricks wie doppelte Dateiendungen
  oder Weblink-Dateien mit `file:`- und `javascript:`-Adressen fängt es ab.
- **Daneben getreten.** Im Live-Test öffnete Enter auf einem Desktop-Symbol zweimal das Symbol darüber.
  Jetzt öffnet sich nur, worauf die Figur genau steht.

## Getestet

Der Selbsttest läuft unsichtbar: Er simuliert sechs Minuten Spiel auf erfundenen Fenstern, 21.600
Bilder in 55 Sekunden, und malt dabei mit den echten Zeichenroutinen. Daher stammen auch die Bilder hier.
Nach der zweiten Ausbaustufe war er komplett grün, unter anderem Parcours 311 von 311 und Fenster 221
von 221 Prüfungen. Dazu kommt ein Autopilot-Test auf dem echten Bildschirm, der Tasten wie Win und Esc
sendet. Er läuft deshalb nur, wenn niemand am PC arbeitet. Sein letzter Lauf vor der zweiten Stufe
bestand 14 von 16 Schritten.

Die Prüfungen startet man über Schalter an derselben EXE:

```
Fensterhuepfer.exe --selbsttest     sechs Minuten Spiel auf erfundenen Fenstern
Fensterhuepfer.exe --uiscan         welche Knöpfe und Symbole werden als Plattform erkannt?
Fensterhuepfer.exe --bildkarte      was findet die Bilderkennung?
```

Mit den beiden letzten lässt sich trennen, ob ein Programm eine Plattform wirklich meldet oder ob die
Bilderkennung sich vertan hat.
