"""Lingue aggiuntive del sito (pagine statiche indicizzabili) e pagine tradotte."""

# pagina -> percorso italiano
PAGES = {
    'home':         '/',
    'location':     '/location/',
    'hi-end-audio': '/hi-end-audio/',
    'esperienze':   '/esperienze/',
    'contatti':     '/contatti/',
}

LANGS = {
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
