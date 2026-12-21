#!/usr/bin/env python3
"""Baut den Blog von clarkie.de (blog.clarkie.de, Dateien in blog/).

Quelle:   blog/beitraege/JJJJ-MM-TT-name.md   ein Beitrag je Datei (Kopf + Markdown); JJJJ-MM-name.md,
                                              wenn nur der Monat bekannt ist
          blog/entwuerfe/*.md                 Entwürfe (nie committet, siehe .gitignore)
          blog/projekte.json                  Projektliste
          blog/bilder/                        Bilder der Beiträge
Ergebnis: blog/index.html, blog/<beitrag>/index.html, blog/feed.xml – ausgeliefert unter https://blog.clarkie.de/

Aufruf (von überall, nur Python-Standardbibliothek):
  python blog/bauen.py               bauen
  python blog/bauen.py --pruefen     nichts schreiben, nur melden, ob alles aktuell ist (Exit 1, wenn nicht)
  python blog/bauen.py --entwuerfe   Entwürfe mitbauen – nur zum Ansehen, so NICHT committen

Anleitung: blog/LIESMICH.md
"""
import argparse
import datetime as dt
import html
import json
import re
import struct
import sys
from pathlib import Path

BLOG = Path(__file__).resolve().parent
WURZEL = BLOG.parent
QUELLEN = BLOG / 'beitraege'
ENTWUERFE = BLOG / 'entwuerfe'
PROJEKTE = BLOG / 'projekte.json'
SEITE = 'https://clarkie.de'
BLOG_URL = 'https://blog.clarkie.de/'
MARKE = '<meta name="generator" content="clarkie-blog">'
MEHR = '<!-- mehr -->'

KOPF_FELDER = {'titel', 'datum', 'tags', 'bild', 'bildtext', 'link', 'linktext',
               'privat', 'projekt', 'entwurf', 'geaendert'}
PROJEKT_FELDER = {'id', 'name', 'status', 'text', 'tech', 'stand', 'link', 'linktext',
                  'privat', 'entwurf'}
STATUS = {
    'live': 'öffentlich in Betrieb',
    'code': 'Quellcode offen',
    'proto': 'Prototyp',
    'lokal': 'nicht veröffentlicht (Repo privat)',
}
TAGE = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']
MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September',
          'Oktober', 'November', 'Dezember']
MONAT_KURZ = ['Jan.', 'Feb.', 'März', 'Apr.', 'Mai', 'Juni', 'Juli', 'Aug.', 'Sept.', 'Okt.', 'Nov.', 'Dez.']
PRIVAT_TITEL = 'Privates Repo – Anmeldung nötig'


class Fehler(Exception):
    pass


def esc(s):
    return html.escape(str(s), quote=True)


def datum_de(d, mit_tag=False, genau=True):
    if not genau:
        return f'{MONATE[d.month - 1]} {d.year}'
    s = d.strftime('%d.%m.%Y')
    return f'{TAGE[d.weekday()]}, {s}' if mit_tag else s


def b_datum(b, mit_tag=False):
    return datum_de(b['datum'], mit_tag, b['genau'])


def b_iso(b):
    return b['datum'].isoformat() if b['genau'] else b['datum'].strftime('%Y-%m')


def vom(b):
    return f'vom {b_datum(b)}' if b['genau'] else f'aus dem {b_datum(b)}'


def ja(wert):
    return str(wert).strip().lower() in ('ja', 'true', '1', 'yes')


# --------------------------------------------------------------------------- Adressen

def extern(url):
    return bool(re.match(r'^https?://', url)) and not re.match(r'^https?://(www\.)?clarkie\.de(/|$)', url)


def adresse(ziel, basis):
    """Relative Ziele gelten ab blog/ – basis setzt sie für die jeweilige Seite davor."""
    if re.match(r'^([a-z][a-z0-9+.-]*:|/|#)', ziel, re.I):
        return ziel
    return basis + ziel


def bild_pruefen(ziel, wo):
    if re.match(r'^([a-z][a-z0-9+.-]*:|/)', ziel, re.I):
        raise Fehler(f'{wo}: Bild „{ziel}“ bitte als Datei unter blog/bilder/ ablegen (relativ angeben)')
    pfad = (BLOG / ziel).resolve()
    if BLOG not in pfad.parents or not pfad.is_file():
        raise Fehler(f'{wo}: Bild „{ziel}“ fehlt (gesucht: {pfad})')
    return pfad


def bild_masse(pfad):
    """Breite/Höhe für PNG, GIF, JPEG – damit die Seite beim Laden nicht springt."""
    try:
        with open(pfad, 'rb') as f:
            kopf = f.read(32)
            if kopf[:8] == b'\x89PNG\r\n\x1a\n':
                return struct.unpack('>II', kopf[16:24])
            if kopf[:6] in (b'GIF87a', b'GIF89a'):
                return struct.unpack('<HH', kopf[6:10])
            if kopf[:2] == b'\xff\xd8':
                f.seek(2)
                while True:
                    b = f.read(1)
                    while b and b != b'\xff':
                        b = f.read(1)
                    while b == b'\xff':
                        b = f.read(1)
                    if not b:
                        return None
                    if b[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(3)
                        h, w = struct.unpack('>HH', f.read(4))
                        return w, h
                    laenge = struct.unpack('>H', f.read(2))[0]
                    f.seek(laenge - 2, 1)
    except (OSError, struct.error):
        return None
    return None


# --------------------------------------------------------------------------- Markdown (kleine Auswahl)
# Unterstützt: ## / ### Überschriften, Absätze, - Listen, 1. Listen, > Zitat, ``` Codeblock,
# | Tabellen |, --- Linie, ![Bild](datei "Bildunterschrift") als eigene Zeile, <!-- mehr -->;
# im Text: **fett**, *kursiv*, `Code`, [Link](adresse), <https://…>. Kein HTML im Markdown.

class Wandler:
    def __init__(self, basis, wo, nummern=True):
        self.basis = basis
        self.wo = wo
        self.nummern = nummern
        self.abb = 0
        self.ids = set()

    # ---- im Text
    def text(self, t):
        aus, pos = [], 0
        for m in re.finditer(r'`([^`]+)`', t):
            aus.append(self._schlicht(t[pos:m.start()]))
            aus.append('<code>' + esc(m.group(1)) + '</code>')
            pos = m.end()
        aus.append(self._schlicht(t[pos:]))
        return ''.join(aus)

    def _schlicht(self, t):
        teile = []

        def merken(h):
            teile.append(h)
            return f'\x00{len(teile) - 1}\x00'

        def link(m):
            ist_bild, label, ziel = m.group(1) == '!', m.group(2), m.group(3)
            if ist_bild:
                bild_pruefen(ziel, self.wo)
                return merken(f'<img src="{esc(adresse(ziel, self.basis))}" alt="{esc(label)}" loading="lazy">')
            rel = ' rel="noopener"' if extern(ziel) else ''
            return merken(f'<a href="{esc(adresse(ziel, self.basis))}"{rel}>{self._hervor(esc(label))}</a>')

        t = re.sub(r'(!?)\[([^\]]+)\]\(([^)\s]+)\)', link, t)
        t = re.sub(r'<(https?://[^>\s]+)>',
                   lambda m: merken(f'<a href="{esc(m.group(1))}" rel="noopener">{esc(m.group(1))}</a>'), t)
        t = self._hervor(esc(t))
        return re.sub('\x00(\\d+)\x00', lambda m: teile[int(m.group(1))], t)

    @staticmethod
    def _hervor(t):
        t = re.sub(r'\*\*(?=\S)(.+?)(?<=\S)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])', r'<em>\1</em>', t)
        return t

    def _id(self, titel):
        s = titel.lower()
        for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
            s = s.replace(a, b)
        s = re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'abschnitt'
        k, n = s, 2
        while k in self.ids:
            k, n = f'{s}-{n}', n + 1
        self.ids.add(k)
        return k

    def figur(self, ziel, unterschrift, alt=''):
        pfad = bild_pruefen(ziel, self.wo)
        masse = bild_masse(pfad)
        wh = f' width="{masse[0]}" height="{masse[1]}"' if masse else ''
        alt = alt or unterschrift
        cap = ''
        if unterschrift or self.nummern:
            self.abb += 1
            nr = f'<b>Abb. {self.abb}</b>' if self.nummern else ''
            trenner = ' · ' if nr and unterschrift else ''
            cap = f'<figcaption>{nr}{trenner}{self.text(unterschrift)}</figcaption>'
        return (f'<figure class="media bl-bild"><img src="{esc(adresse(ziel, self.basis))}" alt="{esc(alt)}"'
                f'{wh} loading="lazy" decoding="async">{cap}</figure>')

    # ---- Blöcke
    def bloecke(self, md):
        z = md.split('\n')
        aus, absatz, i = [], [], 0

        def absatz_ende():
            if absatz:
                teile = []
                for k, zeile in enumerate(absatz):
                    umbruch = k < len(absatz) - 1 and (zeile.endswith('  ') or zeile.endswith('\\'))
                    teile.append(self.text(zeile.rstrip(' \\').strip()) + ('<br>' if umbruch else ''))
                aus.append('<p>' + '\n'.join(teile) + '</p>')
                absatz.clear()

        while i < len(z):
            zeile = z[i]
            s = zeile.strip()
            if s.startswith('```'):
                absatz_ende()
                code, i = [], i + 1
                while i < len(z) and z[i].strip() != '```':
                    code.append(z[i])
                    i += 1
                if i >= len(z):
                    raise Fehler(f'{self.wo}: Codeblock ohne schließendes ```')
                aus.append('<pre class="bl-code"><code>' + esc('\n'.join(code)) + '</code></pre>')
            elif s == MEHR:
                absatz_ende()
                aus.append(MEHR)
            elif not s:
                absatz_ende()
            elif re.match(r'^#{1,3}\s', s):
                absatz_ende()
                ebene = 3 if s.startswith('###') else 2
                titel = s.lstrip('#').strip()
                aus.append(f'<h{ebene} id="{self._id(titel)}">{self.text(titel)}</h{ebene}>')
            elif re.match(r'^(-{3,}|\*{3,})$', s):
                absatz_ende()
                aus.append('<hr>')
            elif re.match(r'^!\[[^\]]*\]\([^)\s]+(\s+"[^"]*")?\)$', s):
                absatz_ende()
                m = re.match(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)$', s)
                aus.append(self.figur(m.group(2), m.group(3) or '', m.group(1)))
            elif s.startswith('>'):
                absatz_ende()
                innen = []
                while i < len(z) and z[i].strip().startswith('>'):
                    innen.append(re.sub(r'^\s*>\s?', '', z[i]))
                    i += 1
                aus.append('<blockquote>' + self.bloecke('\n'.join(innen)) + '</blockquote>')
                continue
            elif re.match(r'^([-*]|\d+[.)])\s+', s):
                absatz_ende()
                geordnet = bool(re.match(r'^\d', s))
                muster = r'^\s*\d+[.)]\s+' if geordnet else r'^\s*[-*]\s+'
                punkte = []
                while i < len(z):
                    t = z[i]
                    if re.match(muster, t):
                        punkte.append(re.sub(muster, '', t).strip())
                    elif t.strip() and t[:1] in (' ', '\t') and punkte:
                        punkte[-1] += ' ' + t.strip()
                    else:
                        break
                    i += 1
                tag = 'ol' if geordnet else 'ul'
                aus.append(f'<{tag}>' + ''.join(f'<li>{self.text(p)}</li>' for p in punkte) + f'</{tag}>')
                continue
            elif s.startswith('|') and i + 1 < len(z) and re.match(r'^\|?\s*:?-{2,}', z[i + 1].strip()):
                absatz_ende()
                zellen = lambda t: [c.strip() for c in t.strip().strip('|').split('|')]
                kopf = zellen(s)
                i += 2
                reihen = []
                while i < len(z) and z[i].strip().startswith('|'):
                    reihen.append(zellen(z[i]))
                    i += 1
                th = ''.join(f'<th>{self.text(c)}</th>' for c in kopf)
                tr = ''.join('<tr>' + ''.join(f'<td>{self.text(c)}</td>' for c in r) + '</tr>' for r in reihen)
                aus.append(f'<div class="bl-tabelle"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
                continue
            else:
                absatz.append(zeile)
            i += 1
        absatz_ende()
        return '\n'.join(aus)


# --------------------------------------------------------------------------- Quellen lesen

def beitrag_lesen(pfad):
    wo = f'{pfad.parent.name}/{pfad.name}'
    roh = pfad.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', roh, re.S)
    if not m:
        raise Fehler(f'{wo}: Kopf fehlt (Datei muss mit --- … --- beginnen)')
    kopf = {}
    for n, zeile in enumerate(m.group(1).split('\n'), 2):
        if not zeile.strip() or zeile.lstrip().startswith('#'):
            continue
        if ':' not in zeile:
            raise Fehler(f'{wo}, Zeile {n}: „{zeile}“ – erwartet „feld: wert“')
        k, v = zeile.split(':', 1)
        k, v = k.strip().lower(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
            v = v[1:-1]
        if k not in KOPF_FELDER:
            raise Fehler(f'{wo}, Zeile {n}: unbekanntes Feld „{k}“ (erlaubt: {", ".join(sorted(KOPF_FELDER))})')
        kopf[k] = v
    for pflicht in ('titel', 'datum'):
        if not kopf.get(pflicht):
            raise Fehler(f'{wo}: Feld „{pflicht}“ fehlt')
    m_d = re.match(r'^(\d{4})-(\d{2})(?:-(\d{2}))?$', kopf['datum'])
    try:
        if not m_d:
            raise ValueError
        datum = dt.date(int(m_d.group(1)), int(m_d.group(2)), int(m_d.group(3) or 1))
    except ValueError:
        raise Fehler(f'{wo}: datum „{kopf["datum"]}“ – Format JJJJ-MM-TT oder JJJJ-MM (nur Monat bekannt)')
    genau = bool(m_d.group(3))
    name = pfad.stem
    if not re.match(r'^\d{4}-\d{2}(-\d{2})?-[a-z][a-z0-9]*(-[a-z0-9]+)*$', name):
        raise Fehler(f'{wo}: Dateiname wie 2026-12-20-kurzer-name.md oder 2026-12-kurzer-name.md '
                     '(klein, ohne Umlaute/Leerzeichen, Name beginnt mit Buchstabe)')
    if not name.startswith(kopf['datum'] + '-') or not name[len(kopf['datum']) + 1:][:1].isalpha():
        raise Fehler(f'{wo}: Dateiname muss mit dem datum „{kopf["datum"]}-“ beginnen')
    geaendert = None
    if kopf.get('geaendert'):
        try:
            geaendert = dt.date.fromisoformat(kopf['geaendert'])
        except ValueError:
            raise Fehler(f'{wo}: geaendert „{kopf["geaendert"]}“ – Format JJJJ-MM-TT')
    if kopf.get('bild'):
        bild_pruefen(kopf['bild'], wo)
    text = m.group(2).strip('\n')
    if text.count(MEHR) > 1:
        raise Fehler(f'{wo}: „{MEHR}“ darf nur einmal vorkommen')
    return {
        'name': name, 'wo': wo, 'titel': kopf['titel'], 'datum': datum, 'genau': genau, 'geaendert': geaendert,
        'tags': [t.strip() for t in kopf.get('tags', '').split(',') if t.strip()],
        'bild': kopf.get('bild', ''), 'bildtext': kopf.get('bildtext', ''),
        'link': kopf.get('link', ''), 'linktext': kopf.get('linktext', ''),
        'privat': ja(kopf.get('privat', 'nein')), 'projekt': kopf.get('projekt', ''),
        'entwurf': ja(kopf.get('entwurf', 'nein')) or pfad.parent == ENTWUERFE, 'md': text,
    }


def projekte_lesen():
    try:
        daten = json.loads(PROJEKTE.read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as e:
        raise Fehler(f'projekte.json: kein gültiges JSON (Zeile {e.lineno}, Spalte {e.colno}: {e.msg})')
    liste = daten.get('projekte')
    if not isinstance(liste, list):
        raise Fehler('projekte.json: Liste „projekte“ fehlt')
    gesehen = set()
    for n, p in enumerate(liste, 1):
        wo = f'projekte.json, Eintrag {n} ({p.get("id", "?")})'
        fremd = set(p) - PROJEKT_FELDER
        if fremd:
            raise Fehler(f'{wo}: unbekanntes Feld {", ".join(sorted(fremd))}')
        for pflicht in ('id', 'name', 'status', 'text'):
            if not p.get(pflicht):
                raise Fehler(f'{wo}: Feld „{pflicht}“ fehlt')
        if p['status'] not in STATUS:
            raise Fehler(f'{wo}: status „{p["status"]}“ – erlaubt: {", ".join(STATUS)}')
        if not re.match(r'^[a-z0-9-]+$', p['id']):
            raise Fehler(f'{wo}: id nur aus a–z, 0–9 und -')
        if p['id'] in gesehen:
            raise Fehler(f'{wo}: id „{p["id"]}“ doppelt')
        gesehen.add(p['id'])
        if not isinstance(p.get('tech', []), list):
            raise Fehler(f'{wo}: tech muss eine Liste sein, z. B. ["Python", "Go"]')
    return liste


# --------------------------------------------------------------------------- Bausteine HTML

def versionen():
    start = (WURZEL / 'index.html').read_text(encoding='utf-8')
    v = {}
    for datei in ('style.css', 'site.js'):
        m = re.search(r'assets/' + re.escape(datei) + r'\?v=([0-9A-Za-z]+)', start)
        if not m:
            raise Fehler(f'index.html: Versionsmarke für assets/{datei} nicht gefunden')
        v[datei] = m.group(1)
    return v


def seite(titel, wurzel, unterzeile, inhalt, v, extra_kopf=''):
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#000000">
<meta name="robots" content="noindex, nofollow">
{MARKE}
<title>{esc(titel)}</title>
<link rel="icon" href="{wurzel}favicon.gif">
<link rel="stylesheet" href="{wurzel}assets/style.css?v={v['style.css']}">
<link rel="alternate" type="application/atom+xml" title="clarkie.de – Blog" href="{BLOG_URL}feed.xml">
{extra_kopf}<!-- clarkie-Toene (Musik, Klick, 2-s-Seitenwechsel) - zentral vom clarkie Login -->
<script src="https://login.clarkie.de/static/dist/assets/clarkie-sounds/clarkie-sound.js?v=5" data-alle-links="1" data-schalter="rechts" defer></script>
</head>
<body data-section="blog" data-root="{wurzel}">
<!-- Erzeugt von blog/bauen.py aus blog/beitraege/*.md und blog/projekte.json – nicht von Hand ändern (Anleitung: blog/LIESMICH.md). -->
<div class="wrap">

    <div class="masthead">
        <h1><a href="https://clarkie.de/">CLARKIE.DE</a></h1>
        <div class="sub">
            <span class="badge on">BLOG</span>
            {unterzeile}
        </div>
    </div>

{inhalt}

    <div class="foot">
        <a href="https://split.clarkie.de/" rel="noopener">split.clarkie.de</a> ·
        <a href="https://clarkie.de/">Startseite</a> · &copy; <span data-year></span> Clarkie ·
        <a href="https://clarkie.de/datenschutz/">Datenschutz</a> · <a href="https://clarkie.de/impressum/">Impressum</a>
    </div>
</div>
<script src="{wurzel}assets/site.js?v={v['site.js']}"></script>
</body>
</html>
'''


def tags_html(tags):
    return ''.join(f'<span class="pj-tech">{esc(t)}</span>' for t in tags)


def link_knopf(b):
    if not b['link']:
        return ''
    text = b['linktext'] or ('Repo öffnen' if 'git.clarkie.de' in b['link'] else 'Link öffnen')
    rel = ' rel="noopener"' if extern(b['link']) else ''
    titel = f' title="{PRIVAT_TITEL}"' if b['privat'] else ''
    privat = f'<span class="link-tag" title="{PRIVAT_TITEL}">Privat</span>' if b['privat'] else ''
    return f'<a class="btn btn-sm bl-link" href="{esc(b["link"])}"{rel}{titel}>{esc(text)} →</a>{privat}'


def lesezeit(md):
    woerter = len(re.findall(r'\w+', re.sub(r'```.*?```', '', md, flags=re.S)))
    return max(1, round(woerter / 200))


def projekt_zeile(p, beitraege, basis_blog):
    """Eine Zeile wie auf /projekte/. Der Name ist der Link (deckt die ganze Zeile ab),
    der Verweis auf Beiträge liegt darüber – zwei Links ohne Verschachtelung."""
    st = p['status']
    tech = ''.join(f'<span class="pj-tech">{esc(t)}</span>' for t in p.get('tech', []))
    stand = f'<span class="pj-when">{esc(p["stand"])}</span>' if p.get('stand') else ''
    link = p.get('link', '')
    privat = bool(p.get('privat'))
    if link:
        rel = ' rel="noopener"' if extern(link) else ''
        titel = f' title="{PRIVAT_TITEL}"' if privat else ''
        name = f'<a class="bl-pj-name link-title" href="{esc(link)}"{rel}{titel}>{esc(p["name"])}</a>'
        kasten = 'Privat' if privat else (p.get('linktext') or ('Repo' if 'git.clarkie.de/dasho/' in link else 'Öffnen'))
        ziel = f'<span class="pj-ziel"><span class="link-tag">{esc(kasten)}</span></span>'
    else:
        name = f'<span class="link-title">{esc(p["name"])}</span>'
        ziel = '<span class="pj-ziel"></span>'
    verweis = ''
    if beitraege:
        neu = beitraege[0]
        n = len(beitraege)
        wort = 'Beitrag' if n == 1 else f'{n} Beiträge, zuletzt'
        verweis = (f' <a class="bl-pj-beitrag" href="{basis_blog}{neu["name"]}/">'
                   f'→ {wort} {vom(neu)}</a>')
    entwurf = ' <span class="badge alert">Entwurf</span>' if p.get('entwurf') else ''
    klasse = 'pj-row bl-pj' + (' bl-pj-link' if link else '')
    daten = ' data-entwurf="1"' if p.get('entwurf') else ''
    return f'''            <div class="{klasse}" id="projekt-{esc(p['id'])}" data-st="{st}"{daten}>
                <b class="pj-st {st}">{st}</b>
                <span class="link-mid">
                    <span class="pj-kopf">
                        {name}{tech}{entwurf}
                        {stand}
                        {ziel}
                    </span>
                    <span class="link-meta">{esc(p['text'])}{verweis}</span>
                </span>
            </div>'''


LEGENDE = ('<div class="pj-legende bl-legende">' + ''.join(
    f'<span><b class="pj-st {k}">{k}</b> {esc(v)}</span>' for k, v in STATUS.items()) + '</div>')


# --------------------------------------------------------------------------- Seiten bauen

def bauen(mit_entwuerfen=False):
    v = versionen()
    pfade = sorted(QUELLEN.glob('*.md')) + (sorted(ENTWUERFE.glob('*.md')) if ENTWUERFE.is_dir() else [])
    beitraege = [beitrag_lesen(p) for p in pfade]
    doppelt = {b['name'] for b in beitraege if [x['name'] for x in beitraege].count(b['name']) > 1}
    if doppelt:
        raise Fehler(f'Beitrag doppelt (beitraege/ und entwuerfe/?): {", ".join(sorted(doppelt))}')
    entwuerfe = [b['name'] for b in beitraege if b['entwurf']]
    if not mit_entwuerfen:
        beitraege = [b for b in beitraege if not b['entwurf']]
    beitraege.sort(key=lambda b: (b['datum'].year, b['datum'].month, b['datum'].day if b['genau'] else 0, b['name']),
                   reverse=True)

    alle_projekte = projekte_lesen()
    projekte = [p for p in alle_projekte if mit_entwuerfen or not p.get('entwurf')]
    entwuerfe += [f'Projekt {p["id"]}' for p in alle_projekte if p.get('entwurf')]
    nach_id = {p['id']: p for p in projekte}
    for b in beitraege:
        if b['projekt'] and b['projekt'] not in nach_id:
            grund = ('ist ein Entwurf' if any(p['id'] == b['projekt'] for p in alle_projekte)
                     else 'steht nicht in projekte.json')
            raise Fehler(f'{b["wo"]}: projekt „{b["projekt"]}“ {grund}')

    # Text jedes Beitrags zweimal wandeln: Anriss für die Übersicht, ganz für die eigene Seite
    for b in beitraege:
        voll = Wandler('../', b['wo'], nummern=True)
        kopf_bild = voll.figur(b['bild'], b['bildtext']) if b['bild'] else ''
        b['html'] = kopf_bild + voll.bloecke(b['md']).replace(MEHR, '')
        kurz_md, gekuerzt = (b['md'].split(MEHR, 1)[0], True) if MEHR in b['md'] else (b['md'], False)
        kurz = Wandler('', b['wo'], nummern=False)
        b['anriss'] = kurz.bloecke(kurz_md)
        # In der Übersicht ist das Kopfbild ein Bildstreifen, der zum Beitrag führt (CSS schneidet auf 3:1)
        b['anriss_bild'] = re.sub(
            r'(<img [^>]*>)', lambda m: f'<a class="bl-bildlink" href="{b["name"]}/" tabindex="-1" aria-hidden="true">{m.group(1)}</a>',
            kurz.figur(b['bild'], b['bildtext']), count=1) if b['bild'] else ''
        b['gekuerzt'] = gekuerzt
        feed = Wandler(BLOG_URL, b['wo'], nummern=False)
        b['feed'] = (feed.figur(b['bild'], b['bildtext']) if b['bild'] else '') + feed.bloecke(kurz_md) + (f'<p><a href="{BLOG_URL}{b["name"]}/">Weiterlesen auf blog.clarkie.de</a></p>'
                                             if gekuerzt else '')
        b['minuten'] = lesezeit(b['md'])

    pro_projekt = {}
    for b in beitraege:
        if b['projekt']:
            pro_projekt.setdefault(b['projekt'], []).append(b)

    stand = max([b['datum'] for b in beitraege] or [dt.date.today()])
    dateien = {}

    # ---- Übersicht
    eintraege, monate = [], []
    for b in beitraege:
        monat = b['datum'].strftime('%Y-%m')
        if not monate or monate[-1][0] != monat:
            monate.append([monat, b['datum'], 0])
            eintraege.append(f'        <h3 class="bl-monat" id="m-{monat}"><span>{MONATE[b["datum"].month - 1]} {b["datum"].year}</span>'
                             f'<span data-monat="{monat}"></span></h3>')
        monate[-1][2] += 1
        entwurf = ' <span class="badge alert">Entwurf</span>' if b['entwurf'] else ''
        weiter = (f'<a class="btn btn-sm" href="{b["name"]}/">weiterlesen →</a>'
                  f'<span class="bl-zeit">≈ {b["minuten"]} min</span>') if b['gekuerzt'] else ''
        fuss = weiter + link_knopf(b)
        fuss = f'\n                <div class="bl-fuss">{fuss}</div>' if fuss else ''
        daten = ' data-entwurf="1"' if b['entwurf'] else ''
        meta = f'\n                <div class="bl-meta">{tags_html(b["tags"])}</div>' if b['tags'] else ''
        d = b['datum']
        stempel = (f'<b>{d.strftime("%d.%m.")}</b><span>{d.year}</span><span>{TAGE[d.weekday()]}</span>' if b['genau']
                   else f'<b>{MONAT_KURZ[d.month - 1]}</b><span>{d.year}</span><span class="bl-monatlich">Monat</span>')
        eintraege.append(f'''        <article class="bl-eintrag" id="{b['name']}"{daten}>
            <time class="bl-stempel" datetime="{b_iso(b)}" title="{b_datum(b, True)}">
                {stempel}
            </time>
            <div class="bl-inhalt">
                <h4 class="bl-titel"><a href="{b['name']}/">{esc(b['titel'])}</a>{entwurf}</h4>{meta}
                <div class="prose bl-prosa">
{b['anriss']}
                </div>
                {b['anriss_bild']}{fuss}
            </div>
        </article>''')
    if not eintraege:
        eintraege.append('        <div class="empty">Noch keine Beiträge.</div>')
    zahl = {m: n for m, _, n in monate}
    eintraege = [re.sub(r'<span data-monat="([\d-]+)"></span>',
                        lambda m: f'<span>{zahl[m.group(1)]} {"Beitrag" if zahl[m.group(1)] == 1 else "Beiträge"}</span>', e)
                 for e in eintraege]
    verzeichnis = ''.join(
        f'\n                <a href="#m-{m}"><span class="pj-nr">{MONAT_KURZ[d.month - 1]}</span><span class="pj-dir">{m}/</span>'
        f'<span class="pj-dots"></span><span class="pj-n">{n}</span></a>' for m, d, n in monate)

    zeilen = [projekt_zeile(p, pro_projekt.get(p['id'], []), '') for p in projekte]
    if not zeilen:
        zeilen.append('            <div class="empty">Noch keine Projekte.</div>')

    inhalt = f'''    <div class="card">
        <div class="card-h"><span class="pj-cmd"><b>$</b> ls -t ~/blog</span><a class="link-tag bl-feed" href="feed.xml" title="Atom-Feed für Feed-Reader">Feed</a></div>
        <div class="card-body">
            <p>Neuigkeiten aus meinen Projekten: was fertig geworden ist, was ich unterwegs gelernt habe
            und woran ich gerade baue. Das Neueste steht oben.</p>
            <nav class="pj-index bl-index" aria-label="Monate und Projekte">{verzeichnis}
                <a href="#projekte"><span class="pj-nr">→</span><span class="pj-dir">projekte/</span><span class="pj-dots"></span><span class="pj-n">{len(projekte)}</span></a>
            </nav>
        </div>
    </div>

    <section class="card bl-liste" id="neuigkeiten" aria-labelledby="h-neuigkeiten">
        <div class="card-h"><h2 id="h-neuigkeiten">01 · Neuigkeiten</h2><span class="link-tag">{len(beitraege)}</span></div>
{chr(10).join(eintraege)}
    </section>

    <section class="card pj-kapitel" id="projekte" aria-labelledby="h-projekte">
        <div class="card-h"><h2 id="h-projekte">02 · Projekte</h2><span class="link-tag">{len(projekte)}</span></div>
        <p class="pj-intro">Woran ich zuletzt gebaut habe. Alles andere, nach Themen sortiert, steht auf
        <a href="https://clarkie.de/projekte/">clarkie.de/projekte</a>.</p>
        <div class="pj-list">
{chr(10).join(zeilen)}
        </div>
        {LEGENDE}
    </section>'''
    unter = (f'<span>{len(beitraege)} Beiträge · {len(projekte)} Projekte · Stand {datum_de(stand)}</span>')
    dateien[BLOG / 'index.html'] = seite('Blog · Clarkie.de', '../', unter, inhalt, v)

    # ---- je Beitrag eine Seite
    for k, b in enumerate(beitraege):
        neuer = beitraege[k - 1] if k > 0 else None
        aelter = beitraege[k + 1] if k + 1 < len(beitraege) else None
        entwurf = '<span class="badge alert">Entwurf</span> ' if b['entwurf'] else ''
        geaendert = (f' · geändert {datum_de(b["geaendert"])}' if b['geaendert'] else '')
        fuss = link_knopf(b)
        fuss = f'\n            <div class="bl-fuss">{fuss}</div>' if fuss else ''
        zugehoerig = ''
        if b['projekt']:
            p = nach_id[b['projekt']]
            zugehoerig = f'''
    <div class="card pj-kapitel bl-gehoert">
        <div class="card-h"><span>Gehört zu</span><a class="link-tag" href="../#projekte">Alle Projekte</a></div>
        <div class="pj-list">
{projekt_zeile(p, [x for x in pro_projekt[p['id']] if x is not b], '../')}
        </div>
    </div>'''
        blaettern = []
        blaettern.append(f'<a class="bl-blatt bl-aelter" href="../{aelter["name"]}/"><span>← älter</span>{esc(aelter["titel"])}</a>'
                         if aelter else '<span class="bl-blatt bl-leer"></span>')
        blaettern.append(f'<a class="bl-blatt bl-neuer" href="../{neuer["name"]}/"><span>neuer →</span>{esc(neuer["titel"])}</a>'
                         if neuer else '<span class="bl-blatt bl-leer"></span>')
        inhalt = f'''    <nav class="bl-pfad" aria-label="Pfad"><a href="../">← alle Beiträge</a><span>~/blog/{b['name']}.md</span></nav>

    <article class="card bl-artikel">
        <div class="card-h"><span class="pj-cmd"><b>$</b> cat {b['name']}.md</span><span class="link-tag">≈ {b['minuten']} min</span></div>
        <div class="card-body">
            <header class="bl-kopf">
                <h1 class="bl-h1">{entwurf}{esc(b['titel'])}</h1>
                <div class="bl-meta"><time datetime="{b_iso(b)}">{b_datum(b, True)}</time>{geaendert}{tags_html(b['tags'])}</div>
            </header>
            <div class="prose bl-prosa">
{b['html']}
            </div>{fuss}
        </div>
    </article>
{zugehoerig}
    <nav class="bl-blaettern" aria-label="Weitere Beiträge">{''.join(blaettern)}</nav>'''
        kopf = '<meta name="clarkie-entwurf" content="1">\n' if b['entwurf'] else ''
        dateien[BLOG / b['name'] / 'index.html'] = seite(
            f'{b["titel"]} · Blog · Clarkie.de', '../../',
            f'<span>Beitrag {vom(b)}</span>', inhalt, v, kopf)

    # ---- Feed (Atom), Entwürfe nie
    im_feed = [b for b in beitraege if not b['entwurf']][:20]
    neu = max([(b['geaendert'] or b['datum']) for b in im_feed] or [stand])
    zeit = lambda d: f'{d.isoformat()}T12:00:00+01:00'
    feed = ['<?xml version="1.0" encoding="utf-8"?>',
            '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="de">',
            '  <title>clarkie.de – Blog</title>',
            '  <subtitle>Neuigkeiten und Projekte von David (dasho)</subtitle>',
            f'  <link href="{BLOG_URL}" rel="alternate" type="text/html"/>',
            f'  <link href="{BLOG_URL}feed.xml" rel="self" type="application/atom+xml"/>',
            f'  <id>{BLOG_URL}</id>',
            f'  <updated>{zeit(neu)}</updated>',
            '  <author><name>David (dasho)</name><uri>https://clarkie.de/</uri></author>']
    for b in im_feed:
        url = f'{BLOG_URL}{b["name"]}/'
        feed += ['  <entry>',
                 f'    <title>{esc(b["titel"])}</title>',
                 f'    <link href="{url}" rel="alternate" type="text/html"/>',
                 f'    <id>{url}</id>',
                 f'    <published>{zeit(b["datum"])}</published>',
                 f'    <updated>{zeit(b["geaendert"] or b["datum"])}</updated>']
        feed += [f'    <category term="{esc(t)}"/>' for t in b['tags']]
        feed += [f'    <content type="html">{esc(b["feed"])}</content>', '  </entry>']
    feed.append('</feed>')
    dateien[BLOG / 'feed.xml'] = '\n'.join(feed) + '\n'

    # ---- alte, nicht mehr vorhandene Beitragsseiten (nur selbst erzeugte)
    weg = []
    for ordner in BLOG.iterdir():
        seite_alt = ordner / 'index.html'
        if (ordner.is_dir() and re.match(r'^\d{4}-\d{2}-(\d{2}-)?[a-z]', ordner.name) and seite_alt.is_file()
                and seite_alt not in dateien and MARKE in seite_alt.read_text(encoding='utf-8', errors='replace')):
            weg.append(seite_alt)
    return dateien, weg, beitraege, projekte, entwuerfe


def main():
    ap = argparse.ArgumentParser(description='Baut blog.clarkie.de aus blog/beitraege/*.md und blog/projekte.json')
    ap.add_argument('--pruefen', action='store_true', help='nichts schreiben, nur prüfen, ob alles aktuell ist')
    ap.add_argument('--entwuerfe', action='store_true', help='Entwürfe mitbauen (nur zum Ansehen, so nicht committen)')
    a = ap.parse_args()
    try:
        dateien, weg, beitraege, projekte, entwuerfe = bauen(a.entwuerfe)
    except Fehler as e:
        print(f'FEHLER: {e}', file=sys.stderr)
        return 2

    rel = lambda p: p.relative_to(WURZEL).as_posix()
    anders = [p for p, inhalt in dateien.items()
              if not p.is_file() or p.read_text(encoding='utf-8') != inhalt]
    if a.pruefen:
        if anders or weg:
            for p in anders:
                print(f'nicht aktuell: {rel(p)}')
            for p in weg:
                print(f'veraltet (Beitrag gelöscht): {rel(p)}')
            print('→ python blog/bauen.py ausführen und das Ergebnis mit committen.')
            return 1
        print(f'aktuell: {len(beitraege)} Beiträge, {len(projekte)} Projekte.')
        return 0

    for p in anders:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(dateien[p])
        print(f'geschrieben: {rel(p)}')
    for p in weg:
        p.unlink()
        try:
            p.parent.rmdir()
        except OSError:
            pass
        print(f'entfernt:    {rel(p)}')
    print(f'fertig: {len(beitraege)} Beiträge, {len(projekte)} Projekte'
          + ('' if anders or weg else ' – nichts geändert') + '.')
    if a.entwuerfe:
        print('ACHTUNG: mit Entwürfen gebaut. Vor dem Commit ohne --entwuerfe neu bauen.')
    elif entwuerfe:
        print(f'Entwürfe (nicht gebaut): {", ".join(entwuerfe)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
