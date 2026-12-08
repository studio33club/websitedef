#!/usr/bin/env python3
"""
Collega le pagine italiane alle versioni tradotte (/zh/, /ja/ …). Idempotente: si può rilanciare.
Per ogni lingua in langs.LANGS non ancora presente in una pagina:
- aggiunge la voce (es. «中文», «日本語») al selettore lingua (desktop e menu mobile)
- aggiunge hreflang alle pagine che hanno la versione tradotta
- se il visitatore arriva da una versione tradotta (sessionStorage s33lang = codice):
  pagine tradotte -> redirect a /<codice>/…, le altre -> mostrate in inglese
Uso:  python3 _i18n/patch_it.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from langs import LANGS, PAGES, lang_url, pages_for

SITE = 'https://studio33club.com'
TRANSLATED = set(PAGES.values())


def css(code):
    return ('<style id="s33-%(c)s-link">.nav-lang a.s33-%(c)s,.drawer-lang a.s33-%(c)s{color:inherit;text-decoration:none;cursor:pointer;'
            'letter-spacing:.08em;transition:color .2s}.nav-lang a.s33-%(c)s{padding:.1rem .3rem}'
            '.nav-lang a.s33-%(c)s:hover,.drawer-lang a.s33-%(c)s:hover{color:var(--w)}</style>\n') % {'c': code}


def pages():
    yield '/', os.path.join(ROOT, 'index.html')
    for d in sorted(os.listdir(ROOT)):
        f = os.path.join(ROOT, d, 'index.html')
        if d in LANGS or d in ('_i18n', '_guide', 'src', 'DA-CARICARE') or d.startswith('.') or not os.path.isfile(f):
            continue
        yield '/%s/' % d, f


def patch_native(url, path, code):
    """EN (in futuro ES/FR): link veri nel selettore, rimando di ?lang=xx e hreflang."""
    if url not in pages_for(code).values():
        return None
    s = open(path, encoding='utf-8').read()
    L, target = LANGS[code], lang_url(code, url)
    link = '<a class="s33-%s" href="%s" hreflang="%s" lang="%s">%s</a>' % (code, target, L['hreflang'], L['html'], L['label'])
    new = re.sub(r"""<span[^>]*onclick="setLang\('%s'\)[^"]*"[^>]*>%s</span>""" % (code, L['label']), link, s)
    if "/* s33-native */ if(lang === '%s')" % code not in new:
        init = "setLang(lang || 'it');"
        assert new.count(init) == 1, (url, 'init')
        new = new.replace(init, "/* s33-native */ if(lang === '%s'){ location.replace('%s' + location.hash); return; }\n  %s" % (code, target, init))
    if 'id="s33-%s-link"' % code not in new:
        new = new.replace('</head>', css(code) + '</head>', 1)
    new = re.sub(r'(<link rel="alternate" hreflang="%s" href=")[^"]*(")' % code, lambda m: m.group(1) + SITE + target + m.group(2), new)
    if new == s:
        return None
    assert new.count('class="s33-%s" href' % code) == 2, (url, 'selettore')
    open(path, 'w', encoding='utf-8').write(new)
    return code


def patch(url, path, code):
    if LANGS[code].get('native'):
        return patch_native(url, path, code)
    s = open(path, encoding='utf-8').read()
    if 'class="s33-%s"' % code in s:
        return None
    L = LANGS[code]
    target = lang_url(code, url) if url in TRANSLATED else lang_url(code, '/')
    link = '<a class="s33-%s" href="%s" hreflang="%s" lang="%s">%s</a>' % (code, target, L['hreflang'], L['html'], L['label'])
    n = 0
    for cls in ('nav-lang', 'drawer-lang'):
        s, k = re.subn(r'(<div class="%s"[^>]*>.*?)(\s*</div>)' % cls,
                       lambda m: m.group(1) + '\n      ' + link + m.group(2), s, count=1, flags=re.S)
        n += k
    assert n == 2, (url, 'selettore', n)
    # redirect / fallback per chi arriva da una versione tradotta
    init = re.compile(r"(if\(\['it','en','es','fr'\]\.indexOf\(saved\) >= 0\) lang = saved;(?:\n\s*else if\(saved === '[a-z]{2}'[^\n]*)*)")
    assert len(init.findall(s)) == 1, (url, 'init')
    if url in TRANSLATED:
        extra = "\n      else if(saved === '%s' && !qp){ location.replace('%s' + location.hash); return; }" % (code, target)
    else:
        extra = "\n      else if(saved === '%s') lang = 'en';" % code
    s = init.sub(lambda m: m.group(1) + extra, s)
    # hreflang
    if url in TRANSLATED:
        x = '<link rel="alternate" hreflang="x-default"'
        assert s.count(x) == 1, (url, 'x-default')
        s = s.replace(x, '<link rel="alternate" hreflang="%s" href="%s%s">\n%s' % (L['hreflang'], SITE, target, x))
    s = s.replace('</head>', css(code) + '</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    return code + (' + hreflang' if url in TRANSLATED else '')


def menu(path):
    """Menu lingue compatto (pulsante unico con tendina): blocco preso da menu_lingue.html."""
    block = open(os.path.join(HERE, 'menu_lingue.html'), encoding='utf-8').read()
    s = open(path, encoding='utf-8').read()
    if 'class="nav-lang"' not in s:
        return None
    new = re.sub(r'<!-- s33-langmenu -->.*?<!-- /s33-langmenu -->\n', '', s, flags=re.S)
    i = new.rfind('</body>')
    new = new[:i] + block + new[i:]
    if new == s:
        return None
    open(path, 'w', encoding='utf-8').write(new)
    return 'menu'


if __name__ == '__main__':
    for url, path in pages():
        done = [r for r in (patch(url, path, c) for c in LANGS) if r] + [r for r in [menu(path)] if r]
        print('%-16s %s' % (url, ', '.join(done) or 'già aggiornata'))
