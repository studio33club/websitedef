#!/usr/bin/env python3
"""Aggiunge alla sitemap le pagine /zh/ e i relativi hreflang (idempotente)."""
import os, re, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from zh_extra import PAGES
SITE = 'https://studio33club.com'
TODAY = datetime.date.today().isoformat()
p = os.path.join(ROOT, 'sitemap.xml')
s = open(p, encoding='utf-8').read()

def alternates(it, zh):
    return ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>\n' % (l, SITE, it) for l in ('it', 'en', 'es', 'fr')) + \
           '    <xhtml:link rel="alternate" hreflang="zh-Hans" href="%s%s"/>\n' % (SITE, zh) + \
           '    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>\n' % (SITE, it)

for k, (it, zh) in PAGES.items():
    # voce italiana: hreflang zh + lastmod
    m = re.search(r'  <url>\n    <loc>%s</loc>\n.*?  </url>\n' % re.escape(SITE + it), s, re.S)
    assert m, it
    block = m.group(0)
    if 'hreflang="zh-Hans"' not in block:
        block = block.replace('    <xhtml:link rel="alternate" hreflang="x-default"',
                              '    <xhtml:link rel="alternate" hreflang="zh-Hans" href="%s%s"/>\n    <xhtml:link rel="alternate" hreflang="x-default"' % (SITE, zh))
        block = re.sub(r'<lastmod>[^<]*</lastmod>', '<lastmod>%s</lastmod>' % TODAY, block)
        s = s[:m.start()] + block + s[m.end():]
    # voce cinese
    if '<loc>%s%s</loc>' % (SITE, zh) not in s:
        prio = '0.9' if it != '/' else '1.0'
        new = '  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n%s  </url>\n' % (SITE, zh, TODAY, prio, alternates(it, zh))
        s = s.replace('</urlset>', new + '</urlset>')
open(p, 'w', encoding='utf-8').write(s)
print('sitemap aggiornata:', s.count('<url>'), 'URL')
