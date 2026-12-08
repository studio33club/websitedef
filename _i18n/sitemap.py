#!/usr/bin/env python3
"""Aggiorna la sitemap: pagine tradotte (/zh/, /ja/ …) e hreflang reciproci (idempotente)."""
import os, re, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from langs import LANGS, PAGES, EXTRA_PAGES, lang_url, pages_for, alternates as alts
SITE = 'https://studio33club.com'
TODAY = datetime.date.today().isoformat()
p = os.path.join(ROOT, 'sitemap.xml')
s = open(p, encoding='utf-8').read()


def alternates(it):
    return ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>\n' % (l, SITE, u) for l, u in alts(it))


def entry_re(url):
    return re.compile(r'  <url>\n    <loc>%s</loc>\n.*?  </url>\n' % re.escape(SITE + url), re.S)


for k, it in dict(PAGES, **EXTRA_PAGES).items():
    for url in [it] + [lang_url(c, it) for c in LANGS if it in pages_for(c).values()]:
        m = entry_re(url).search(s)
        if m:
            block = m.group(0)
            new = re.sub(r'(    <xhtml:link [^\n]*\n)+', alternates(it), block)
            if new != block:
                new = re.sub(r'<lastmod>[^<]*</lastmod>', '<lastmod>%s</lastmod>' % TODAY, new)
                s = s[:m.start()] + new + s[m.end():]
        else:
            prio = '1.0' if it == '/' else '0.9'
            new = '  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n%s  </url>\n' % (SITE, url, TODAY, prio, alternates(it))
            s = s.replace('</urlset>', new + '</urlset>')
open(p, 'w', encoding='utf-8').write(s)
print('sitemap aggiornata:', s.count('<url>'), 'URL')
