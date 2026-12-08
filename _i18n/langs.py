"""Lingue aggiuntive del sito (pagine statiche indicizzabili) e pagine tradotte."""

# pagina -> percorso italiano
PAGES = {
    'home':         '/',
    'location':     '/location/',
    'hi-end-audio': '/hi-end-audio/',
    'esperienze':   '/esperienze/',
    'contatti':     '/contatti/',
}

# pagine in più, solo per le lingue "native" (testi già presenti nelle pagine italiane)
EXTRA_PAGES = {'produzione': '/produzione/', 'works': '/works/', 'formazione': '/formazione/',
               'accordatura': '/accordatura/', 'credits': '/credits/', 'lavori': '/lavori/',
               'privacy': '/privacy/', 'resonance': '/resonance/', 'streaming': '/streaming/'}

LANGS = {
    'en': dict(native=True, html='en', hreflang='en', label='EN', locale='en_US', name_it='versione inglese', fonts=''),
    'es': dict(native=True, html='es', hreflang='es', label='ES', locale='es_ES', name_it='versione spagnola', fonts=''),
    'fr': dict(native=True, html='fr', hreflang='fr', label='FR', locale='fr_FR', name_it='versione francese', fonts=''),
    'zh': dict(html='zh-Hans', hreflang='zh-Hans', label='中文', locale='zh_CN', name_it='versione cinese',
               fonts='"PingFang SC","Hiragino Sans GB","Noto Sans SC","Source Han Sans SC","Microsoft YaHei"'),
    'ja': dict(html='ja', hreflang='ja', label='日本語', locale='ja_JP', name_it='versione giapponese',
               fonts='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic","Meiryo"',
               css='body.lang-ja h1,body.lang-ja h2,body.lang-ja h3{word-break:auto-phrase}'),
    'hi': dict(html='hi', hreflang='hi', label='हिन्दी', locale='hi_IN', name_it='versione hindi',
               fonts='"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal"',
               # la spaziatura fra lettere spezza la linea superiore (shirorekha) del devanagari
               css='body.lang-hi *{letter-spacing:normal!important}'),
}


def lang_url(code, it_url):
    return '/%s%s' % (code, it_url)


def pages_for(code):
    return dict(PAGES, **EXTRA_PAGES) if LANGS[code].get('native') else PAGES


def alternates(it_url):
    """(hreflang, percorso) di tutte le versioni. es/fr restano sull'URL italiano finché non generate."""
    out = [('it', it_url)]
    for l in ('en', 'es', 'fr'):
        ok = l in LANGS and it_url in pages_for(l).values()
        out.append((l, lang_url(l, it_url) if ok else it_url))
    out += [(c['hreflang'], lang_url(cc, it_url)) for cc, c in LANGS.items()
            if not c.get('native') and it_url in pages_for(cc).values()]
    return out + [('x-default', it_url)]
