---
titel: Agent Chat: ein Coding-Agent, der zu Hause bleibt
datum: 2026-11-02
tags: Werkzeug, Go, Ollama
link: https://git.clarkie.de/dasho/agentwerkbank
linktext: Repo ansehen
privat: ja
---
Agent Chat ist ein Coding-Agent, der komplett auf dem eigenen Rechner läuft: Ein lokales
Sprachmodell über Ollama schreibt und ändert Code, Cline führt die Schritte aus. Seit heute gibt
es ihn auch als Kommandozeile in Go.

<!-- mehr -->

Die Desktop-App zeigt live, was der Agent gerade tut, und hat einen Auto-Modus, der eine Aufgabe
in Schritte zerlegt und sie nacheinander abarbeitet. Bevor er loslegt, kann er im Netz nach
aktuellen Informationen suchen, und er merkt sich Fehler, damit er sie nicht zweimal macht. Für
Rechnungen wie Subnetze nimmt er einen festen Rechner, statt das Modell raten zu lassen.
