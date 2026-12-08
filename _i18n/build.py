#!/usr/bin/env python3
"""
Genera le versioni statiche e indicizzabili in altre lingue (/zh/, /ja/ …) a partire dalle pagine italiane.

Uso (dalla cartella del sito):   python3 _i18n/build.py          (tutte le lingue)
                                 python3 _i18n/build.py ja       (una sola lingua)
Rilanciarlo dopo ogni modifica alle pagine italiane tradotte: le pagine tradotte vengono rigenerate.
Le stringhe senza traduzione vengono elencate a fine esecuzione (restano nel testo italiano).
Traduzioni: <lingua>_part1-3.py (testi, indicizzati su source.json) e <lingua>_extra.py (meta, attributi, ecc.).
"""
import importlib, json, os, posixpath, re, sys


def urljoin(page_path, rel):
    """Risolve un percorso relativo rispetto alla pagina, restituendo un percorso dalla radice (mai sopra /)."""
    m = re.match(r'([^?#]*)(.*)$', rel)
    path, tail = m.group(1), m.group(2)
    if path == '':
        return page_path + tail
    base = page_path if page_path.endswith('/') else posixpath.dirname(page_path) + '/'
    out = posixpath.normpath(posixpath.join(base, path))
    while out.startswith('/..'):
        out = out[3:] or '/'
    if not out.startswith('/'):
        out = '/' + out
    if (path.endswith('/') or path in ('.', '..')) and not out.endswith('/'):
        out += '/'
    return out + tail

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from langgroups import find_groups
from langs import LANGS, PAGES, EXTRA_PAGES, lang_url, pages_for, alternates

SITE = 'https://studio33club.com'
SRC = {k: os.path.join(ROOT, it.strip('/'), 'index.html') for k, it in dict(PAGES, **EXTRA_PAGES).items()}

SRCURL = dict(PAGES, **EXTRA_PAGES)

def norm(s):
    return ' '.join(s.split())

SOURCE = json.load(open(os.path.join(HERE, 'source.json'), encoding='utf-8'))
_keys = list(SOURCE.keys())

# lingua corrente (impostata da use_lang)
L = None; CODE = None; TM = {}; X = None
META = CRUMB = ATTR = JSONLD = WA = REVIEWS = TEXT = None
missing = {}


def use_lang(code):
    """Carica configurazione e traduzioni della lingua."""
    global L, CODE, TM, X, META, CRUMB, ATTR, JSONLD, WA, REVIEWS, TEXT
    L, CODE = LANGS[code], code
    TM = {}
    for n in (() if L.get('native') else (1, 2, 3)):
        for i, tr in importlib.import_module('%s_part%d' % (code, n)).T.items():
            TM[norm(_keys[i])] = tr
    # titoli dei video YouTube nella griglia della home (indici 23-47): titoli propri, restano in originale
    for _i in (() if L.get('native') else range(23, 48)):
        TM.setdefault(norm(_keys[_i]), _keys[_i].strip())
    X = importlib.import_module('%s_extra' % code)
    META, CRUMB, ATTR, JSONLD, WA, REVIEWS, TEXT = X.META, X.CRUMB, X.ATTR, X.JSONLD, X.WA, X.REVIEWS, X.TEXT


ARCH = json.load(open(os.path.join(HERE, 'traduzioni.json'), encoding='utf-8'))


def lang_css():
    if L.get('native'):
        return ('<style id="s33-%s">.nav-lang a,.drawer-lang a{color:inherit;text-decoration:none;cursor:pointer;transition:color .2s}'
                '.nav-lang a{padding:.1rem .3rem;border-bottom:.5px solid transparent}.nav-lang a:hover,.drawer-lang a:hover{color:var(--w)}</style>\n') % CODE
    return '''
<style id="s33-%(code)s">
/* ── %(name)s (generata da _i18n/build.py) ── */
body.lang-%(code)s [data-lang="%(code)s"]{display:inline}
:root{
  --fd:'Inter',%(fonts)s,system-ui,-apple-system,sans-serif;
  --fb:'Inter',%(fonts)s,system-ui,-apple-system,sans-serif;
}
body.lang-%(code)s em, body.lang-%(code)s i{font-style:normal!important}
body.lang-%(code)s{line-break:strict;word-break:normal}
%(extra_css)s
.nav-lang a,.drawer-lang a{color:inherit;text-decoration:none;cursor:pointer;transition:color .2s}
.nav-lang a{padding:.1rem .3rem;border-bottom:.5px solid transparent}
.nav-lang a:hover,.drawer-lang a:hover{color:var(--w)}
.nav-lang [data-code],.drawer-lang [data-code]{letter-spacing:.08em}
</style>
''' % dict(code=CODE, name=L['name_it'], fonts=L['fonts'], extra_css=L.get('css', ''))


def is_relative(u):
    return not re.match(r'''^(?:[a-z][a-z0-9+.-]*:|//|/|#|\{|\$|')''', u, re.I) and u.strip() != ''


def absolutize(html, page_url):
    """Converte i percorsi relativi in percorsi assoluti dalla radice (/foto.jpg, /privacy/)."""
    def fix(u):
        return urljoin(page_url, u) if is_relative(u) else u

    def attr_sub(m):
        return '%s="%s"' % (m.group(1), fix(m.group(2)))
    html = re.sub(r'\b(href|src|data-bg|data-bg-m|data-src|poster|action)="([^"]*)"', attr_sub, html)

    def url_sub(m):
        q, u = m.group(1), m.group(2)
        return 'url(%s%s%s)' % (q, fix(u), q)
    html = re.sub(r'''url\((['"]?)([^)'"]+)\1\)''', url_sub, html)

    # stringhe nei <script>: './foto.jpg' e '../foto.jpg' -> '/foto.jpg'
    def script_sub(m):
        body = re.sub(r'''(['"])(\.\.?/)(?=[\w-])''', lambda mm: mm.group(1) + urljoin(page_url, mm.group(2)), m.group(2))
        return m.group(1) + body + m.group(3)
    html = re.sub(r'(<script\b[^>]*>)(.*?)(</script>)', script_sub, html, flags=re.S)
    return html


def link_lang_pages(html):
    """I link verso pagine che hanno una versione tradotta puntano a /<lingua>/…"""
    for k, it in pages_for(CODE).items():
        tr = lang_url(CODE, it)
        if it == '/':
            html = re.sub(r'href="/(#[^"]*)?"', lambda m: 'href="%s%s"' % (tr, m.group(1) or ''), html)
            html = html.replace('href="/index.html"', 'href="%s"' % tr)
        else:
            html = re.sub(r'href="%s(#[^"]*)?"' % re.escape(it), lambda m, tr=tr: 'href="%s%s"' % (tr, m.group(1) or ''), html)
    return html


def translate_groups(html, page):
    groups = find_groups(html)
    if L.get('native'):
        seen, edits = {}, []
        for g in groups:
            if 'it' not in g['items']:
                continue
            key = norm(g['items']['it'])
            i = seen[key] = seen.get(key, -1) + 1
            found = ARCH.get(page, {}).get(key)
            raw = found[min(i, len(found) - 1)].get(CODE) if found else None
            if raw is None:
                if re.search(r'[A-Za-zÀ-ÿ]{3,}', re.sub(r'<[^>]+>', '', key)):
                    missing.setdefault((CODE, key), set()).add(page)
                raw = g['raws']['it'].replace('data-lang="it"', 'data-lang="%s"' % CODE, 1)
            edits.append((g['start'], g['end'], raw))
        for a, b, raw in reversed(edits):
            html = html[:a] + raw + html[b:]
        return html
    for g in reversed(groups):
        it = g['items'].get('it')
        if it is None:
            continue
        key = norm(it)
        tr = TM.get(key)
        if tr is None:
            tr = it.strip()
            if re.search(r'[A-Za-zÀ-ÿ]{3,}', re.sub(r'<[^>]+>', '', tr)):
                missing.setdefault((CODE, key), set()).add(page)
        new = '<%s%sdata-lang="%s"%s>%s</%s>' % (g['tag'], g['a1'], CODE, g['a2'], tr, g['tag'])
        html = html[:g['start']] + new + html[g['end']:]
    return html


def translate_attrs(html):
    def sub(m):
        name, val = m.group(1), m.group(2)
        if val in ATTR:
            return '%s="%s"' % (name, ATTR[val])
        mm = re.match(r'In collaborazione con (.+)$', val)
        if mm:
            return '%s="%s"' % (name, X.COLLAB % mm.group(1))
        return m.group(0)
    body_start = html.find('<body')
    head, body = html[:body_start], html[body_start:]
    body = re.sub(r'\b(alt|aria-label|placeholder|title)="([^"]+)"', sub, body)
    return head + body


def translate_text(html):
    """Etichette in testo semplice fuori dagli script (es. voci di menu uguali in tutte le lingue)."""
    body_start = html.find('<body')
    head, body = html[:body_start], html[body_start:]
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', body, flags=re.S)
    for i in range(0, len(parts), 2):
        for it, tr in TEXT.items():
            parts[i] = parts[i].replace('>' + it + '<', '>' + tr + '<')
    return head + ''.join(parts)


def set_meta(html, page):
    it_url = SRCURL[page]
    m = META[page]
    full_tr, full_it = SITE + lang_url(CODE, it_url), SITE + it_url
    esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
    html = re.sub(r'<html lang="[^"]*">', '<html lang="%s"%s>' % (L['html'], ' dir="rtl"' if L.get('dir') == 'rtl' else ''), html, count=1)
    html = re.sub(r'<title>.*?</title>', '<title>%s</title>' % m['title'], html, count=1, flags=re.S)
    for sel, val in (('name="description"', m['desc']), ('property="og:title"', m['title']),
                     ('property="og:description"', m['desc']), ('name="twitter:title"', m['title']),
                     ('name="twitter:description"', m['desc']), ('property="og:image:alt"', m['img_alt']),
                     ('property="og:url"', full_tr), ('property="og:locale"', L['locale'])):
        html = re.sub(r'(<meta %s content=")[^"]*(")' % re.escape(sel), lambda mm: mm.group(1) + esc(val) + mm.group(2), html, count=1)
    # og:locale:alternate per le altre lingue
    html = html.replace('<meta property="og:locale" content="%s">' % L['locale'],
                        '<meta property="og:locale" content="%s">\n<meta property="og:locale:alternate" content="it_IT">' % L['locale'], 1)
    # hreflang + canonical
    html = re.sub(r'(?:<link rel="alternate" hreflang="[^"]+" href="[^"]*">\s*)+', '', html)
    html = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '\n'.join(['<link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, u) for l, u in alternates(it_url)] +
                            ['<link rel="canonical" href="%s">' % full_tr]), html, count=1)
    return html


def jsonld(html, page):
    it_url = SRCURL[page]
    tr_url = lang_url(CODE, it_url)
    meta = META[page]

    def tr(x, key=None, parent=None):
        if isinstance(x, dict):
            t = x.get('@type')
            out = {}
            for k, v in x.items():
                if t == 'PostalAddress':
                    out[k] = v; continue
                out[k] = tr(v, k, x)
            if 'knowsLanguage' in out:
                out['knowsLanguage'] = out['knowsLanguage'] + [c for c in LANGS if c not in out['knowsLanguage']]
            if t == 'WebSite':
                out['inLanguage'] = list(dict.fromkeys(['it', 'en', 'es', 'fr'] + [c['hreflang'] for c in LANGS.values()]))
            if t == 'ListItem':
                url = out.get('item', '')
                for kk, iu in pages_for(CODE).items():
                    if url == SITE + iu:
                        out['item'] = SITE + lang_url(CODE, iu)
                        out['name'] = CRUMB[kk]
            return out
        if isinstance(x, list):
            return [tr(v, key, parent) for v in x]
        if isinstance(x, str) and key in ('name', 'description', 'text'):
            if x in JSONLD:
                return JSONLD[x]
            if not L.get('native') and re.search(r'[a-z]{4,}', x) and x not in ('Studio 33', 'Studio 33 Trastevere', 'Hi-End Audio', 'Home', 'Location'):
                missing.setdefault((CODE, '[json-ld] ' + x), set()).add(page)
        return x

    def sub(m):
        d = json.loads(m.group(1))
        d = tr(d)
        if isinstance(d, dict) and '@graph' in d:
            d['@graph'].append({
                '@type': 'WebPage', '@id': SITE + tr_url + '#webpage', 'url': SITE + tr_url,
                'name': meta['title'], 'description': meta['desc'], 'inLanguage': L['hreflang'],
                'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#business'},
                'translationOfWork': {'@id': SITE + it_url},
            })
        return '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=1) + '\n</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', sub, html, flags=re.S)


def lang_switcher(html, page):
    it_url = SRCURL[page]
    links = ''
    for l in ('it', 'en', 'es', 'fr') + tuple(c for c, v in LANGS.items() if not v.get('native')):
        c = LANGS.get(l)
        label = c['label'] if c else l.upper()
        if l == CODE:
            links += '<span class="active" data-code="%s" lang="%s">%s</span>\n      ' % (l, c['html'], label)
        elif c:
            target = lang_url(l, it_url if it_url in pages_for(l).values() else '/')
            links += '<a href="%s" hreflang="%s" lang="%s" data-code="%s">%s</a>\n      ' % (target, c['hreflang'], c['html'], l, label)
        else:
            links += '<a href="%s?lang=%s" hreflang="%s" lang="%s">%s</a>\n      ' % (it_url, l, l, l, label)
    links = links.rstrip()
    html = re.sub(r'(<div class="nav-lang"[^>]*>).*?(</div>)',
                  lambda m: m.group(1) + '\n      ' + links + '\n    ' + m.group(2), html, count=1, flags=re.S)
    html = re.sub(r'(<div class="drawer-lang">).*?(</div>)',
                  lambda m: m.group(1) + '\n    ' + links + '\n  ' + m.group(2), html, count=1, flags=re.S)
    html = html.replace("document.documentElement.lang = lang;", "document.documentElement.lang = (lang === '%s' ? '%s' : lang);" % (CODE, L['html']))
    html = html.replace("s.classList.toggle('active', s.textContent.trim().toLowerCase() === lang);",
                        "s.classList.toggle('active', (s.getAttribute('data-code') || s.textContent.trim().toLowerCase()) === lang);")
    return html


def scripts(html, page):
    # niente redirect "sessione in altra lingua -> /xx/" dentro le pagine tradotte (eviterebbe loop)
    html = re.sub(r"\n\s*else if\(saved === '[a-z]{2}'[^\n]*", '', html)
    # il rimando delle pagine italiane a /en/ non serve nelle pagine tradotte
    html = re.sub(r"\n[^\n]*/\* s33-native \*/[^\n]*", '', html)
    # lingua fissa
    n = html.count("setLang(lang || 'it');")
    assert n == 1, (page, 'setLang init', n)
    html = html.replace("setLang(lang || 'it');", "setLang('%s');" % CODE)
    # messaggi WhatsApp precompilati
    for fr, cat in (("fr: 'Bonjour ! Je voudrais des informations sur Studio 33.'", 'generic'),
                    ("fr: 'Bonjour, je voudrais des informations sur la location de Studio 33.'", 'location'),
                    ("fr: 'Bonjour, je voudrais des informations sur le Cours DJ & Production qui débute le 3 mars à Studio 33.'", 'dj')):
        if L.get('native'):
            continue
        html = html.replace(fr, fr + ",\n    %s: '%s'" % (CODE, WA[cat]))
    # esperienze: meta dinamici e recensioni
    html = html.replace('var m = S33_META[lang] || S33_META.it;', 'var m = S33_META[lang]; if(!m) return;')
    if 'var pool = ' in html:
        m = re.search(r'var pool = (\[.*?\]);\n', html)
        pool = json.loads(m.group(1))
        for r in pool:
            if L.get('native'):
                continue
            city, q = REVIEWS[r['name']]
            r['q'][CODE] = q
            if r.get('city'):
                r['city'][CODE] = city
        html = html[:m.start(1)] + json.dumps(pool, ensure_ascii=False) + html[m.end(1):]
        html = html.replace("var langs = ['it','en','es','fr'];", "var langs = ['%s'];" % CODE)
    return html


def forms(html):
    # segnala nelle email di Formspree da quale versione arriva la richiesta
    hidden = '<input type="hidden" name="lingua" value="%s · %s del sito">' % (L['label'], L['name_it'])
    return re.sub(r'(<form\b[^>]*id="(?:bookingForm|expForm)"[^>]*>)', lambda m: m.group(1) + '\n' + hidden, html)


def build(page):
    it_url = SRCURL[page]
    tr_url = lang_url(CODE, it_url)
    html = open(SRC[page], encoding='utf-8').read()
    html = translate_groups(html, page)
    html = translate_attrs(html)
    html = translate_text(html)
    html = set_meta(html, page)
    html = jsonld(html, page)
    html = absolutize(html, it_url)
    html = link_lang_pages(html)
    html = lang_switcher(html, page)
    html = scripts(html, page)
    html = forms(html)
    html = html.replace('<body class="lang-it">', '<body class="lang-%s">' % CODE, 1)
    html = html.replace('</head>', lang_css() + '</head>', 1)
    html = re.sub(r'^<!-- (.*?) -->', lambda m: '<!-- %s · %s generata da _i18n/build.py: non modificare a mano -->' % (m.group(1), L['name_it'].upper()), html, count=1)
    out = os.path.join(ROOT, tr_url.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    return out


if __name__ == '__main__':
    codes = sys.argv[1:] or list(LANGS)
    for code in codes:
        use_lang(code)
        for p in pages_for(code):
            print('ok', os.path.relpath(build(p), ROOT))
    if missing:
        print('\nTesti senza traduzione (rimasti in italiano):')
        for (code, k), v in missing.items():
            print(' -', code, '|', ', '.join(sorted(v)), '|', k[:110])
