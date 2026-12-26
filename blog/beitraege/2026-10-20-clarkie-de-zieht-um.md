---
titel: clarkie.de zieht nach Hause
datum: 2026-10-20
geaendert: 2026-12-26
tags: clarkie.de, Homelab
bild: bilder/2026-10-20-clarkie-de-zieht-um-vorher-nachher.png
bildtext: Der Weg einer Änderung vor und nach dem Umzug. Das Repo bleibt die Quelle, nur der Server, der ausliefert, ist neu.
projekt: clarkie-de
---
clarkie.de kam bisher von GitHub Pages. Seit heute liefern zwei Raspberry Pis bei mir zu Hause die
Seite aus. Der Quelltext bleibt öffentlich auf GitHub, die Pis holen ihn sich von dort.

<!-- mehr -->

## Warum der Umzug

Ich wollte die ganze Seite auf eigener Hardware haben. Auf den Pis läuft bereits ein kleiner
Kubernetes-Cluster mit k3s, da passt eine statische Website gut dazu. Am selben Tag ist auch der
Expense Splitter vom Cloud-Anbieter auf die Pis umgezogen. Jetzt liegt beides an einem Ort, und
jeder Bereich der Seite kann eine eigene Adresse bekommen. Das folgt gleich am nächsten Tag.

## Wie die Seite auf den Cluster kommt

Die Seite ist rein statisch, also reicht ein nginx. Er läuft als Deployment mit zwei Repliken.
Fällt ein Pod aus oder startet neu, liefert der andere weiter.

Den Inhalt baue ich nicht in ein Container-Image ein. Jeder Pod holt ihn beim Start selbst: Ein
kleiner Init-Container mit git klont das öffentliche Repo in ein leeres Verzeichnis, nur den
letzten Stand:

```
git clone --depth 1 <repo> <verzeichnis>
```

Danach startet nginx und liefert dieses Verzeichnis aus. Für eine Änderung muss ich so kein Image
bauen und nirgends hochladen. Der Ablauf ist:

1. Änderung committen und nach GitHub pushen, wie bisher.
2. `kubectl rollout restart` für das Deployment.
3. Die neuen Pods klonen den neuen Stand, die alten werden nacheinander ersetzt.

Der Haken steckt in Schritt 2. Ohne Neustart passiert gar nichts, die Pods liefern weiter den
Stand aus, den sie beim Start geklont haben. GitHub Pages hat nach jedem Push von selbst neu
gebaut. Jetzt muss ich daran denken.

Das Gerüst dafür ist kurz. Hier ist es auf das Wesentliche gekürzt, mit Beispielnamen. Der Init-Container
schreibt in ein leeres Volume, nginx liest daraus:

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: website
spec:
  replicas: 2
  selector: { matchLabels: { app: website } }
  template:
    metadata: { labels: { app: website } }
    spec:
      volumes:
        - name: seite
          emptyDir: {}
      initContainers:
        - name: holen
          image: alpine/git
          args: ["clone", "--depth", "1", "https://github.com/<name>/<repo>.git", "/seite"]
          volumeMounts: [{ name: seite, mountPath: /seite }]
      containers:
        - name: nginx
          image: nginx:alpine
          volumeMounts: [{ name: seite, mountPath: /usr/share/nginx/html, readOnly: true }]
          readinessProbe: { httpGet: { path: /, port: 80 } }
```

Die `readinessProbe` sorgt dafür, dass ein neuer Pod erst Besucher bekommt, wenn er antwortet. Startet
der Klon nicht durch, etwa weil GitHub gerade nicht erreichbar ist, bleiben die alten Pods einfach in
Betrieb.

## Größe

Die Website hat inzwischen rund 291 MB. Gut die Hälfte davon, 150 MB, ist BrowserLinux mit
seinen Systemabbildern. Der flache Klon holt davon nur den letzten Stand, nicht die ganze
Geschichte des Repos mit allen alten Fassungen.

## Nachtrag vom 28. Oktober: erst warten, dann nachsehen

Eine Woche nach dem Umzug habe ich meine eigene Schrift eingebunden und dafür die Versionsmarke an
`style.css` auf `20261028a` hochgezählt. Die Marke hängt seit Juli an jeder CSS- und JS-Datei,
damit Browser nach einer Änderung neu laden.

Ich habe gepusht, den Neustart angestoßen und sofort die neue Adresse
`style.css?v=20261028a` aufgerufen. Zu diesem Zeitpunkt lief noch ein alter Pod, und der
antwortete mit der alten Datei. Der Zwischenspeicher vor der Seite merkte sich diese alte Datei
unter der neuen Adresse. Repo und Pods waren danach längst aktuell, die Seite blieb trotzdem alt.

![Ablauf des Fehlers mit der Versionsmarke und die Reparatur](bilder/2026-10-20-clarkie-de-zieht-um-cache-buster.png "Ein einziger Abruf zur falschen Zeit reicht, und die neue Versionsmarke ist verbrannt.")

Repariert habe ich es mit einer zweiten Marke, `20261028b`, also noch einmal Push und Neustart.
Seitdem gilt eine feste Reihenfolge:

1. pushen
2. `kubectl rollout restart`
3. `kubectl rollout status` abwarten, bis alle neuen Pods laufen
4. erst dann die Seite mit der neuen Marke öffnen

Zum Ausprobieren vorher hänge ich einen zusätzlichen Parameter an. Der verbrennt dann nur eine
Adresse, die sonst niemand benutzt.

Der ganze Ablauf in der Konsole:

```
git push
kubectl rollout restart deployment/website
kubectl rollout status deployment/website
curl -sI "https://clarkie.de/assets/style.css?probe=1"
```

`rollout status` kehrt erst zurück, wenn alle neuen Pods bereit sind. Deshalb steht es zwischen Neustart
und erstem Abruf und nicht dahinter.
