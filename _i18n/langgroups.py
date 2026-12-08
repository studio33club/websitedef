"""Trova i gruppi di elementi data-lang (it/en/es/fr) consecutivi in una pagina HTML."""
import re

LANGS = ('it', 'en', 'es', 'fr')
OPEN_RE = re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b([^>]*?)\bdata-lang="(it|en|es|fr)"([^>]*)>')

def _match_close(s, tag, start):
    """start = indice subito dopo il tag di apertura; ritorna (inner_end, close_end)."""
    tag_re = re.compile(r'<(/?)%s\b[^>]*>' % re.escape(tag), re.I)
    depth = 1
    for m in tag_re.finditer(s, start):
        if m.group(0).endswith('/>'):
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.start(), m.end()
    raise ValueError('tag non chiuso: %s @%d' % (tag, start))

def _in_script_or_style(s, pos, ranges):
    return any(a <= pos < b for a, b in ranges)

def code_ranges(s):
    out = []
    for m in re.finditer(r'<(script|style)\b[^>]*>.*?</\1>', s, re.S | re.I):
        out.append((m.start(), m.end()))
    return out

def find_groups(s):
    """Ritorna lista di dict: start, end, tag, attrs_before, attrs_after, items{lang: inner}."""
    ranges = code_ranges(s)
    groups, pos = [], 0
    while True:
        m = OPEN_RE.search(s, pos)
        if not m:
            break
        if _in_script_or_style(s, m.start(), ranges):
            pos = m.end(); continue
        items, order, raws = {}, [], {}
        g_start = m.start(); cur = m; first = m
        while True:
            tag, lang = cur.group(1), cur.group(3)
            inner_end, close_end = _match_close(s, tag, cur.end())
            items[lang] = s[cur.end():inner_end]
            order.append(lang)
            raws[lang] = s[cur.start():close_end]
            end = close_end
            nxt = OPEN_RE.match(s, end + (len(s[end:]) - len(s[end:].lstrip())))
            if nxt and nxt.group(3) not in items:
                cur = nxt; continue
            break
        groups.append(dict(start=g_start, end=end, tag=first.group(1),
                           a1=first.group(2), a2=first.group(4), items=items, order=order, raws=raws))
        pos = end
    return groups
