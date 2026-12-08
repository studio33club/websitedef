#!/usr/bin/env python3
"""
Collega le pagine italiane alla versione cinese (idempotente: si può rilanciare).
- aggiunge «中文» al selettore lingua (desktop e menu mobile) di tutte le pagine
- aggiunge hreflang zh-Hans alle pagine che hanno una versione /zh/
- se il visitatore arriva dalla versione cinese (sessionStorage s33lang = 'zh'):
  pagine con versione cinese -> redirect a /zh/…, le altre -> mostrate in inglese
Uso:  python3 _i18n/patch_it.py
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from zh_extra import PAGES

SITE = 'https://studio33club.com'
ZH_OF = {it: zh for it, zh in PAGES.values()}

CSS = ('<style id="s33-zh-link">.nav-lang a.s33-zh,.drawer-lang a.s33-zh{color:inherit;text-decoration:none;cursor:pointer;'
       'letter-spacing:.08em;transition:color .2s}.nav-lang a.s33-zh{padding:.1rem .3rem}'
       '.nav-lang a.s33-zh:hover,.drawer-lang a.s33-zh:hover{color:var(--w)}</style>\n')


def pages():
    yield '/', os.path.join(ROOT, 'index.html')
    for d in sorted(os.listdir(ROOT)):
        f = os.path.join(ROOT, d, 'index.html')
        if d in ('zh', '_i18n', '_guide', 'src') or d.startswith('.') or not os.path.isfile(f):
            continue
        yield '/%s/' % d, f


def patch(url, path):
    s = open(path, encoding='utf-8').read()
    if 'id="s33-zh-link"' in s:
        return 'già fatto'
    zh = ZH_OF.get(url, '/zh/')
    link = '<a class="s33-zh" href="%s" hreflang="zh-Hans" lang="zh-Hans">中文</a>' % zh
    n = 0
    for cls in ('nav-lang', 'drawer-lang'):
        s, k = re.subn(r'(<div class="%s"[^>]*>.*?<span onclick="setLang\(\'fr\'\)">FR</span>)' % cls,
                       lambda m: m.group(1) + '\n      ' + link, s, count=1, flags=re.S)
        n += k
    assert n == 2, (url, 'selettore', n)
    # redirect / fallback per chi arriva dalla versione cinese
    old = "if(['it','en','es','fr'].indexOf(saved) >= 0) lang = saved;"
    assert s.count(old) == 1, (url, 'init')
    if url in ZH_OF:
        new = old + "\n      else if(saved === 'zh' && !qp){ location.replace('%s' + location.hash); return; }" % zh
    else:
        new = old + "\n      else if(saved === 'zh') lang = 'en';"
    s = s.replace(old, new)
    # hreflang
    if url in ZH_OF:
        x = '<link rel="alternate" hreflang="x-default"'
        assert s.count(x) == 1, (url, 'x-default')
        s = s.replace(x, '<link rel="alternate" hreflang="zh-Hans" href="%s%s">\n%s' % (SITE, zh, x))
    s = s.replace('</head>', CSS + '</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    return 'ok' + (' + hreflang zh' if url in ZH_OF else '')


if __name__ == '__main__':
    for url, path in pages():
        print('%-16s %s' % (url, patch(url, path)))
