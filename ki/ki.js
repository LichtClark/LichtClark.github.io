/* ==========================================================================
   clarkie.de — KI im Tab
   Sprachmodelle laufen vollständig im Browser (WebGPU, Bibliothek WebLLM).
   Kein eigener Server: Modelldateien kommen von huggingface.co, gerechnet
   wird in worker.js auf der Grafikkarte des Besuchers.
   ========================================================================== */

const BIBLIOTHEK = './vendor/web-llm-0.2.88.js';
const WORKER = './worker.js?v=20261113a';
const MERKER = 'clarkie.ki.modell';

/* Handverlesene Auswahl: [Kennung, Name, Beschreibung, Rubrik].
   Kennungen müssen in der Modellliste der Bibliothek stehen — fehlt eine
   (nach einem Update), fällt die Zeile einfach weg. */
const AUSWAHL = [
    ['SmolLM2-360M-Instruct-q4f16_1-MLC',        'SmolLM2 · 360M',       'Winzling zum Ausprobieren, in Sekunden da · vor allem Englisch', 0],
    ['Llama-3.2-1B-Instruct-q4f16_1-MLC',        'Llama 3.2 · 1B',       'Klein und flott', 0],
    ['gemma3-1b-it-q4f16_1-MLC',                 'Gemma 3 · 1B',         'Klein, von Google', 0],
    ['Qwen3.5-2B-q4f16_1-MLC',                   'Qwen 3.5 · 2B',        'Guter Mittelweg aus Tempo und Können', 1],
    ['Llama-3.2-3B-Instruct-q4f16_1-MLC',        'Llama 3.2 · 3B',       'Solider Allrounder', 1],
    ['Phi-4-mini-instruct-q4f16_1-MLC',          'Phi-4 mini',           'Erklärt und rechnet ordentlich, von Microsoft', 1],
    ['Qwen3.5-4B-q4f16_1-MLC',                   'Qwen 3.5 · 4B',        'Merklich klüger, braucht aber Luft', 1],
    ['Qwen2.5-Coder-7B-Instruct-q4f16_1-MLC',    'Qwen 2.5 Coder · 7B',  'Schreibt und erklärt Programmcode', 2],
    ['DeepSeek-R1-Distill-Qwen-7B-q4f16_1-MLC',  'DeepSeek R1 · 7B',     'Denkt sichtbar nach, bevor es antwortet', 2],
    ['Qwen3.5-9B-q4f16_1-MLC',                   'Qwen 3.5 · 9B',        'Das Größte in dieser Auswahl', 2]
];
const RUBRIKEN = ['Klein · auch fürs Handy', 'Mittel · Laptop', 'Groß · kräftige Grafikkarte'];

const $ = (id) => document.getElementById(id);
const el = {
    geraetTag: $('kiGeraetTag'), gpuApi: $('kiGpuApi'), gpuName: $('kiGpuName'), f16: $('kiF16'),
    speicher: $('kiSpeicher'), geraetHinweis: $('kiGeraetHinweis'),
    modellTag: $('kiModellTag'), regal: $('kiRegal'), lade: $('kiLade'), ladeBalken: $('kiLadeBalken'),
    ladeText: $('kiLadeText'), alle: $('kiAlle'), auswerfen: $('kiAuswerfen'),
    log: $('kiLog'), form: $('kiForm'), text: $('kiText'), senden: $('kiSenden'), neu: $('kiNeu'),
    lampe: $('kiLampe'), statusText: $('kiStatusText'), tempo: $('kiTempo'),
    system: $('kiSystem'), temp: $('kiTemp'), tempWert: $('kiTempWert'), max: $('kiMax'), maxWert: $('kiMaxWert')
};

let webllm = null;          // Bibliothek (wird nachgeladen)
let modelle = [];           // nutzbare Einträge der Bibliothek
let hatF16 = false;
let hatGpu = false;
let zeigeAlle = false;
let worker = null, engine = null;
let geladen = null;         // Kennung des geladenen Modells
let laedt = null;           // Kennung, die gerade lädt
let antwortet = false;
let verlauf = [];           // [{role, content}]
let imSpeicher = new Set(); // Kennungen, die im Browser-Speicher liegen

/* ---- Kleinkram ----------------------------------------------------------- */
const zahl = (n, stellen) => n.toLocaleString('de-DE', { maximumFractionDigits: stellen, minimumFractionDigits: stellen });
function groesse(bytes) {
    if (bytes >= 1073741824) return zahl(bytes / 1073741824, 1) + ' GB';
    return zahl(bytes / 1048576, 0) + ' MB';
}
function esc(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function status(text, zustand) {
    el.statusText.textContent = text;
    el.lampe.className = 'ki-lampe' + (zustand ? ' ' + zustand : '');
}
function nameVon(id) {
    const a = AUSWAHL.find((x) => x[0] === id || x[0].replace('q4f16_1', 'q4f32_1') === id);
    return a ? a[1] : id.replace(/-MLC/, '');
}

/* ---- 1) Gerät prüfen ----------------------------------------------------- */
async function pruefeGeraet() {
    if (!('gpu' in navigator)) {
        el.gpuApi.innerHTML = '<span class="neg">WebGPU fehlt</span>';
        el.gpuName.textContent = '–';
        el.f16.textContent = '–';
        return false;
    }
    let adapter = null;
    try { adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); } catch (e) { /* unten */ }
    if (!adapter) {
        el.gpuApi.innerHTML = '<span class="neg">WebGPU vorhanden, aber keine Grafikkarte freigegeben</span>';
        el.gpuName.textContent = '–';
        el.f16.textContent = '–';
        return false;
    }
    hatF16 = adapter.features.has('shader-f16');
    const info = adapter.info || {};
    const teile = [info.vendor, info.architecture, info.description || info.device].filter(Boolean);
    el.gpuApi.innerHTML = '<span class="pos">WebGPU bereit</span>';
    el.gpuName.textContent = teile.length ? teile.join(' · ') : 'vom Browser nicht verraten';
    el.f16.innerHTML = hatF16 ? '<span class="pos">ja</span>' : '<span class="warn">nein – Modelle brauchen etwas mehr Speicher</span>';
    return true;
}

async function zeigeSpeicher() {
    try {
        const s = await navigator.storage.estimate();
        el.speicher.textContent = s.usage > 1048576 ? groesse(s.usage) + ' belegt' : 'leer';
    } catch (e) {
        el.speicher.textContent = 'unbekannt';
    }
}

/* ---- 2) Modellregal ------------------------------------------------------ */
function eintrag(id) { return modelle.find((m) => m.model_id === id); }

/* Auswahl auf das Gerät abbilden: ohne 16-Bit-Unterstützung die 32-Bit-Fassung */
function auswahlFuerGeraet() {
    const zeilen = [];
    AUSWAHL.forEach(([id, name, text, rubrik]) => {
        let m = eintrag(id);
        if (!m || (!hatF16 && /f16/.test(id))) m = eintrag(id.replace('q4f16_1', 'q4f32_1'));
        if (m && (hatF16 || !/f16/.test(m.model_id))) zeilen.push({ m, name, text, rubrik });
    });
    return zeilen;
}

function pegel(mb) {
    const an = Math.max(1, Math.min(8, Math.ceil(mb / 1024)));
    let s = '<span class="ki-pegel" aria-hidden="true">';
    for (let i = 0; i < 8; i++) s += '<i' + (i < an ? ' class="an"' : '') + '></i>';
    return s + '</span>';
}

function zeileHtml(m, name, text) {
    const id = m.model_id;
    const mb = m.vram_required_MB || 0;
    const istGeladen = geladen === id, istLaden = laedt === id, liegt = imSpeicher.has(id);
    let marke = '';
    if (istGeladen) marke = '<span class="link-tag ki-marke an">Läuft</span>';
    else if (istLaden) marke = '<span class="link-tag ki-marke arbeit">Lädt</span>';
    else if (liegt) marke = '<span class="link-tag ki-marke">Im Speicher</span>';
    return '<div class="ki-modell' + (istGeladen ? ' aktiv' : '') + '" data-id="' + esc(id) + '">' +
        '<button class="ki-modell-knopf" type="button"' + (laedt || antwortet || !hatGpu ? ' disabled' : '') + '>' +
            '<span class="ki-modell-name">' + esc(name) + '</span>' +
            '<span class="ki-modell-text">' + esc(text) + '</span>' +
            '<span class="ki-modell-mass">' + pegel(mb) +
                (mb ? 'ca. ' + zahl(mb / 1024, 1) + ' GB Grafikspeicher' : 'Bedarf unbekannt') + '</span>' +
        '</button>' + marke +
        (liegt && !istLaden ? '<button class="close ki-weg" type="button" title="Aus dem Browser-Speicher löschen" aria-label="' +
            esc(name) + ' aus dem Browser-Speicher löschen">×</button>' : '') +
    '</div>';
}

function zeichneRegal() {
    let html = '';
    if (zeigeAlle) {
        const alle = modelle.filter((m) => hatF16 || !/f16/.test(m.model_id))
            .slice().sort((a, b) => (a.vram_required_MB || 0) - (b.vram_required_MB || 0));
        html += '<div class="ki-rubrik">Alle ' + alle.length + ' Modelle · nach Speicherbedarf</div>';
        alle.forEach((m) => {
            const id = m.model_id;
            const fein = /q0f/.test(id) ? 'ungekürzt' : /q3f/.test(id) ? '3-Bit-gekürzt' : '4-Bit-gekürzt';
            const kurz = /-1k$/.test(id) ? ' · kurzes Gedächtnis (1k)' : '';
            html += zeileHtml(m, id.replace(/-MLC(-1k)?$/, ''), fein + (/f16/.test(id) ? ' · 16 Bit' : ' · 32 Bit') + kurz);
        });
    } else {
        let rubrik = -1;
        auswahlFuerGeraet().forEach((z) => {
            if (z.rubrik !== rubrik) { rubrik = z.rubrik; html += '<div class="ki-rubrik">' + RUBRIKEN[rubrik] + '</div>'; }
            html += zeileHtml(z.m, z.name, z.text);
        });
    }
    el.regal.innerHTML = html || '<div class="empty">Keine passenden Modelle gefunden.</div>';
    el.alle.hidden = false;
    el.alle.textContent = zeigeAlle ? 'Nur die Auswahl zeigen' : 'Alle ' + modelle.length + ' Modelle zeigen';
    el.modellTag.textContent = geladen ? nameVon(geladen) : laedt ? 'Lädt …' : 'Keins geladen';
    el.auswerfen.hidden = !(geladen || laedt);
    el.auswerfen.textContent = laedt ? 'Laden abbrechen' : 'Modell auswerfen';
}

async function pruefeSpeicherListe() {
    const ids = zeigeAlle ? modelle.map((m) => m.model_id) : auswahlFuerGeraet().map((z) => z.m.model_id);
    const treffer = await Promise.all(ids.map((id) => webllm.hasModelInCache(id).catch(() => false)));
    ids.forEach((id, i) => { if (treffer[i]) imSpeicher.add(id); else imSpeicher.delete(id); });
    zeichneRegal();
}

/* ---- Laden --------------------------------------------------------------- */
function fortschritt(r) {
    const p = Math.max(0, Math.min(1, r.progress || 0));
    const voll = Math.round(p * 24);
    el.ladeBalken.textContent = '[' + '#'.repeat(voll) + '.'.repeat(24 - voll) + '] ' + String(Math.round(p * 100)).padStart(3, ' ') + ' %';
    const t = r.text || '';
    const stueck = t.match(/\[(\d+)\/(\d+)\]/);
    const mb = t.match(/(\d+)\s*MB (?:fetched|loaded)/);
    let de = t;
    if (/Start to fetch/i.test(t)) de = 'Verbinde …';
    else if (/Fetching param cache/i.test(t)) de = 'Hole Modelldateien' + (stueck ? ' · Teil ' + stueck[1] + ' von ' + stueck[2] : '') + (mb ? ' · ' + zahl(+mb[1], 0) + ' MB da' : '');
    else if (/Loading model from cache/i.test(t)) de = 'Lese aus dem Browser-Speicher' + (stueck ? ' · Teil ' + stueck[1] + ' von ' + stueck[2] : '');
    else if (/shader/i.test(t)) de = 'Richte die Grafikkarte ein' + (stueck ? ' · Schritt ' + stueck[1] + ' von ' + stueck[2] : '');
    else if (/Finish loading/i.test(t)) de = 'Fertig.';
    el.ladeText.className = 'ki-lade-text';
    el.ladeText.textContent = de;
}

function verwerfeEngine() {
    if (worker) { try { worker.terminate(); } catch (e) { /* egal */ } }
    worker = null; engine = null; geladen = null; laedt = null; antwortet = false;
}

async function lade(id) {
    if (laedt || antwortet || !hatGpu) return;
    if (geladen === id) { el.text.focus(); return; }
    laedt = id; geladen = null;
    setzeEingabe(false);
    el.lade.classList.remove('hidden');
    fortschritt({ progress: 0, text: 'Start to fetch' });
    status(nameVon(id) + ' wird geladen …', 'arbeit');
    zeichneRegal();
    try {
        if (!engine) {
            worker = new Worker(new URL(WORKER, import.meta.url), { type: 'module' });
            engine = new webllm.WebWorkerMLCEngine(worker, { initProgressCallback: fortschritt });
        }
        const meine = engine;
        await engine.reload(id);
        if (engine !== meine) return;             // inzwischen abgebrochen
        /* Probelauf: Die Grafikkarte übersetzt ihre Rechenschritte erst beim ersten
           Durchgang (rund zehn Sekunden). Das gehört zum Laden, nicht zur ersten Frage. */
        el.ladeBalken.textContent = '[########################] 100 %';
        el.ladeText.textContent = 'Wärme die Grafikkarte vor · gleich fertig';
        try {
            await engine.chat.completions.create({ messages: [{ role: 'user', content: 'Hi' }], max_tokens: 1 });
            await engine.resetChat();
        } catch (e) { /* Probelauf ist Kür — die erste Antwort dauert dann eben länger */ }
        if (engine !== meine) return;
        laedt = null; geladen = id;
        imSpeicher.add(id);
        try { localStorage.setItem(MERKER, id); } catch (e) { /* Privatmodus */ }
        el.lade.classList.add('hidden');
        verlauf = [];
        leereLog(nameVon(id) + ' ist bereit. Ab jetzt geht nichts mehr ins Netz – du kannst sogar das WLAN ausschalten.');
        status(nameVon(id) + ' · bereit', 'an');
        el.tempo.textContent = '';
        setzeEingabe(true);
        el.text.focus();
    } catch (e) {
        if (!laedt) return;                        // abgebrochen: Meldung kam schon
        const roh = String((e && e.message) || e);
        verwerfeEngine();
        el.ladeText.className = 'ki-lade-text neg';
        el.ladeText.textContent = 'Laden fehlgeschlagen: ' + deuteFehler(roh);
        status('Kein Modell geladen', '');
    }
    zeichneRegal();
    zeigeSpeicher();
}

function deuteFehler(roh) {
    if (/quota|QuotaExceeded/i.test(roh)) return 'Der Browser-Speicher ist voll. Ein anderes Modell löschen und erneut versuchen.';
    if (/out of memory|OOM|device.*lost|DeviceLost|mapAsync/i.test(roh)) return 'Der Grafikspeicher reicht nicht. Ein kleineres Modell wählen oder andere Programme schließen.';
    if (/Failed to fetch|NetworkError|network/i.test(roh)) return 'Keine Verbindung zum Modell-Lager (huggingface.co). Netz prüfen und erneut versuchen – bereits Geladenes bleibt erhalten.';
    if (/ContextWindowSize|context window/i.test(roh)) return 'Das Gespräch ist länger als das Gedächtnis des Modells. „Neu beginnen“ hilft.';
    return roh.length > 260 ? roh.slice(0, 260) + ' …' : roh;
}

async function auswerfen() {
    const warLaden = !!laedt;
    if (engine && geladen && !antwortet) { try { await engine.unload(); } catch (e) { /* Worker fällt eh */ } }
    verwerfeEngine();
    el.lade.classList.toggle('hidden', !warLaden);
    if (warLaden) { el.ladeText.className = 'ki-lade-text'; el.ladeText.textContent = 'Abgebrochen. Bereits geholte Teile bleiben im Speicher.'; }
    setzeEingabe(false);
    status('Kein Modell geladen', '');
    el.tempo.textContent = '';
    zeichneRegal();
    pruefeSpeicherListe();
}

async function loesche(id) {
    if (laedt || antwortet) return;
    if (!window.confirm(nameVon(id) + ' aus dem Browser-Speicher löschen?\nBeim nächsten Mal muss es neu heruntergeladen werden.')) return;
    if (geladen === id) await auswerfen();
    try { await webllm.deleteModelAllInfoInCache(id); } catch (e) { /* unten neu geprüft */ }
    await pruefeSpeicherListe();
    zeigeSpeicher();
}

/* ---- 3) Gespräch --------------------------------------------------------- */
function setzeEingabe(an) {
    el.text.disabled = !an;
    el.senden.disabled = !an;
    el.text.placeholder = an ? 'Frage eintippen …  (Enter sendet, Umschalt+Enter = neue Zeile)' : 'Erst oben ein Modell laden …';
}

function leereLog(hinweis) {
    el.log.innerHTML = '';
    if (hinweis) {
        const d = document.createElement('div');
        d.className = 'ki-notiz';
        d.textContent = hinweis;
        el.log.appendChild(d);
    }
}

/* Schlanke Darstellung: Codeblöcke, `Code`, **fett**. Alles andere bleibt Text. */
function schmuck(s) {
    return esc(s)
        .replace(/`([^`\n]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
}
function zuHtml(src) {
    const teile = src.split('```');
    let html = '';
    teile.forEach((t, i) => {
        if (i % 2 === 1) {
            const nl = t.indexOf('\n');
            const kopf = nl >= 0 ? t.slice(0, nl).trim() : '';
            const code = nl >= 0 && /^[\w+#.-]{0,20}$/.test(kopf) ? t.slice(nl + 1) : t;
            html += '<pre class="ki-code">' + esc(code.replace(/\n$/, '')) + '</pre>';
        } else if (t) {
            let s = i === 0 ? t.replace(/^\s+/, '') : t.replace(/^\n+/, '');
            if (i < teile.length - 1) s = s.replace(/\n+$/, '');   // direkt vor einem Codeblock
            if (s) html += '<span>' + schmuck(s) + '</span>';
        }
    });
    return html;
}
/* Manche Modelle denken laut: <think>…</think> wird vom Rest getrennt. */
function trenne(src) {
    const a = src.indexOf('<think>');
    if (a < 0) return { denk: '', antwort: src, offen: false };
    const b = src.indexOf('</think>', a);
    if (b < 0) return { denk: src.slice(a + 7).trim(), antwort: src.slice(0, a), offen: true };
    return { denk: src.slice(a + 7, b).trim(), antwort: (src.slice(0, a) + src.slice(b + 8)), offen: false };
}

function neueZeile(wer, text) {
    const z = document.createElement('div');
    z.className = 'ki-zeile ki-' + wer;
    const kopf = document.createElement('span');
    kopf.className = 'ki-wer';
    kopf.textContent = wer + '>';
    const inhalt = document.createElement('div');
    inhalt.className = 'ki-inhalt';
    z.appendChild(kopf); z.appendChild(inhalt);
    if (wer === 'du') {
        inhalt.textContent = text;
    } else {
        inhalt.innerHTML = '<details class="ki-denk" hidden><summary>Gedankengang</summary><div class="ki-denk-text"></div></details>' +
                           '<div class="ki-antwort"></div>';
    }
    el.log.appendChild(z);
    el.log.scrollTop = el.log.scrollHeight;
    return z;
}

function zeigeAntwort(z, roh, laeuft) {
    const unten = el.log.scrollHeight - el.log.scrollTop - el.log.clientHeight < 60;
    const t = trenne(roh);
    const denk = z.querySelector('.ki-denk');
    denk.hidden = !t.denk;
    if (t.denk) {
        denk.querySelector('.ki-denk-text').textContent = t.denk;
        denk.querySelector('summary').textContent = t.offen ? 'Denkt nach …' : 'Gedankengang';
    }
    z.querySelector('.ki-antwort').innerHTML = zuHtml(t.antwort) + (laeuft ? '<span class="ki-cursor"></span>' : '');
    if (unten) el.log.scrollTop = el.log.scrollHeight;
}

async function sende(frage) {
    if (!engine || !geladen || antwortet || laedt) return;
    antwortet = true;
    verlauf.push({ role: 'user', content: frage });
    neueZeile('du', frage);
    const z = neueZeile('ki', '');
    zeigeAntwort(z, '', true);
    el.senden.textContent = 'Stopp';
    el.senden.classList.add('ki-stopp');
    el.text.value = ''; passeHoeheAn();
    status(nameVon(geladen) + ' · liest …', 'arbeit');
    zeichneRegal();

    let roh = '', usage = null, gestoppt = false, wartet = false, stuecke = 0;
    let erstes = 0;
    const nachrichten = [];
    const vorgabe = el.system.value.trim();
    if (vorgabe) nachrichten.push({ role: 'system', content: vorgabe });
    verlauf.forEach((m) => nachrichten.push(m));
    try {
        const strom = await engine.chat.completions.create({
            messages: nachrichten,
            stream: true,
            stream_options: { include_usage: true },
            temperature: parseFloat(el.temp.value),
            max_tokens: parseInt(el.max.value, 10)
        });
        for await (const teil of strom) {
            const d = teil.choices && teil.choices[0] && teil.choices[0].delta && teil.choices[0].delta.content;
            if (d) {
                if (!erstes) { erstes = performance.now(); status(nameVon(geladen) + ' · schreibt …', 'arbeit'); }
                roh += d; stuecke++;
                if (!wartet) {
                    wartet = true;
                    /* Zeitgeber statt requestAnimationFrame: läuft auch im Hintergrund-Tab weiter */
                    setTimeout(() => { wartet = false; if (antwortet) zeigeAntwort(z, roh, true); }, 60);
                }
            }
            if (teil.choices && teil.choices[0] && teil.choices[0].finish_reason === 'abort') gestoppt = true;
            if (teil.usage) usage = teil.usage;
        }
    } catch (e) {
        const roherFehler = String((e && e.message) || e);
        const n = document.createElement('div');
        n.className = 'ki-notiz neg';
        n.textContent = 'Abgebrochen: ' + deuteFehler(roherFehler);
        el.log.appendChild(n);
        if (/device.*lost|DeviceLost|disposed|out of memory/i.test(roherFehler)) {
            verwerfeEngine(); setzeEingabe(false);
        }
    }
    antwortet = false;
    zeigeAntwort(z, roh || '(keine Antwort)', false);
    /* Gedankengänge nicht ins Gedächtnis legen — spart Platz im Kontext */
    if (roh) verlauf.push({ role: 'assistant', content: trenne(roh).antwort.trim() || roh });
    else verlauf.pop();

    el.senden.textContent = 'Senden';
    el.senden.classList.remove('ki-stopp');
    if (geladen) {
        let tempo = usage && usage.extra && usage.extra.decode_tokens_per_s;
        if (!tempo && stuecke > 1 && erstes) tempo = (stuecke - 1) / ((performance.now() - erstes) / 1000);
        el.tempo.textContent = tempo ? zahl(tempo, 1) + ' Wortteile/s' +
            (usage ? ' · ' + usage.completion_tokens + ' geschrieben' : '') : '';
        status(nameVon(geladen) + (gestoppt ? ' · angehalten' : ' · bereit'), 'an');
        el.text.focus();
    } else {
        status('Kein Modell geladen', '');
    }
    zeichneRegal();
}

function passeHoeheAn() {
    el.text.style.height = 'auto';
    el.text.style.height = Math.min(el.text.scrollHeight, 180) + 'px';
}

/* ---- Bedienung ----------------------------------------------------------- */
el.regal.addEventListener('click', (ev) => {
    const zeile = ev.target.closest('.ki-modell');
    if (!zeile) return;
    const id = zeile.getAttribute('data-id');
    if (ev.target.closest('.ki-weg')) loesche(id);
    else if (ev.target.closest('.ki-modell-knopf')) lade(id);
});
el.alle.addEventListener('click', () => { zeigeAlle = !zeigeAlle; zeichneRegal(); pruefeSpeicherListe(); });
el.auswerfen.addEventListener('click', auswerfen);
el.form.addEventListener('submit', (ev) => {
    ev.preventDefault();
    if (antwortet) { if (engine) engine.interruptGenerate(); return; }
    const frage = el.text.value.trim();
    if (frage) sende(frage);
});
el.text.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing) { ev.preventDefault(); el.form.requestSubmit(); }
});
el.text.addEventListener('input', passeHoeheAn);
el.neu.addEventListener('click', async () => {
    if (antwortet) return;
    verlauf = [];
    if (engine && geladen) { try { await engine.resetChat(); } catch (e) { /* egal */ } }
    leereLog(geladen ? 'Neues Gespräch mit ' + nameVon(geladen) + '.' : '');
    if (!geladen) el.log.innerHTML = '<div class="empty">Noch kein Modell geladen. Oben eines aussuchen – dann hier tippen.</div>';
    el.tempo.textContent = '';
});
el.temp.addEventListener('input', () => { el.tempWert.textContent = zahl(parseFloat(el.temp.value), 1); });
el.max.addEventListener('input', () => { el.maxWert.textContent = el.max.value; });

/* ---- Start --------------------------------------------------------------- */
(async function start() {
    setzeEingabe(false);
    zeigeSpeicher();
    hatGpu = await pruefeGeraet();
    el.geraetTag.textContent = hatGpu ? 'Geeignet' : 'Nicht geeignet';
    el.geraetTag.classList.toggle('ki-marke', true);
    el.geraetTag.classList.toggle('an', hatGpu);
    if (!hatGpu) {
        el.geraetHinweis.classList.remove('hidden');
        el.geraetHinweis.classList.add('warn');
        el.geraetHinweis.textContent = 'Dieser Browser gibt keine Grafikkarte frei. Es klappt mit aktuellem Chrome oder Edge ' +
            '(Rechner und Android), Firefox ab 141 unter Windows und Safari ab 26. Die Liste unten kannst du trotzdem ansehen.';
        status('Ohne WebGPU kein Modell', '');
    }
    try {
        webllm = await import(BIBLIOTHEK);
    } catch (e) {
        el.regal.innerHTML = '<div class="empty neg">Das Rechenwerk ließ sich nicht laden. Seite neu laden.</div>';
        return;
    }
    modelle = webllm.prebuiltAppConfig.model_list.filter((m) =>
        (m.model_type === undefined || m.model_type === 0) && !/embed|vision/i.test(m.model_id));
    zeichneRegal();
    await pruefeSpeicherListe();
    /* Zuletzt benutztes Modell nach vorn holen (nur markieren, nicht ungefragt laden) */
    let zuletzt = null;
    try { zuletzt = localStorage.getItem(MERKER); } catch (e) { /* Privatmodus */ }
    if (zuletzt && imSpeicher.has(zuletzt)) {
        const z = el.regal.querySelector('.ki-modell[data-id="' + zuletzt.replace(/"/g, '') + '"] .ki-marke');
        if (z) z.textContent = 'Zuletzt benutzt';
    }
})();
