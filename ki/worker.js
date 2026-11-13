/* KI im Tab — Rechen-Thread. Das Modell läuft hier, damit die Seite beim
   Laden und Antworten bedienbar bleibt. */
import { WebWorkerMLCEngineHandler } from './vendor/web-llm-0.2.88.js';

const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg) => { handler.onmessage(msg); };
