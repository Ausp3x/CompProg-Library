"""Wikis and catalogs read from their sites: ITMO conspects, e-maxx, NTNU notes, Olympiads in Informatics, the
Codeforces catalog, CP4's methods table and the CSES handbook."""
import html
import json
import re
import subprocess
import urllib.parse
from . import _00_fetch as fx
from ._11_wikis import out

def itmo():
    lines = ['# ITMO conspect wiki (neerc.ifmo.ru/wiki), all main-namespace pages via MediaWiki API: title<TAB>url']
    cont = ''; ok = True
    while True:
        u = 'https://neerc.ifmo.ru/wiki/api.php?action=query&list=allpages&aplimit=500&apfilterredir=nonredirects&format=json' + (f'&apcontinue={urllib.parse.quote(cont)}' if cont else '')
        s = fx.get(u)
        if s is None: ok = False; break
        j = json.loads(s)
        for p in j['query']['allpages']:
            lines.append(f'{p["title"]}\thttps://neerc.ifmo.ru/wiki/index.php?title=' + urllib.parse.quote(p['title'].replace(' ', '_')))
        cont = j.get('continue', {}).get('apcontinue')
        if not cont: break
    out('ITMO', lines, 'ok' if ok else 'partial', 'MediaWiki allpages, non-redirects, namespace 0')

def emaxx():
    b = fx.get('http://e-maxx.ru/algo/')
    lines = ['# e-maxx.ru/algo index: title<TAB>url']
    for href, t in fx.anchors(b, 'http://e-maxx.ru/algo/'):
        if href.startswith('http://e-maxx.ru/algo/') and t and href.rstrip('/') != 'http://e-maxx.ru/algo':
            lines.append(f'{t.replace(" [TeX]", "")}\t{href}')
    out('EMAXX', lines, 'ok', 'index page of e-maxx.ru/algo')

def ntnu():
    base = 'https://web.ntnu.edu.tw/~algo/'
    idx = fx.get(base)
    pages = []
    for href, t in fx.anchors(idx, base):
        if href.startswith(base) and href.endswith('.html') and href not in pages: pages.append(href)
    lines = ['# 演算法筆記 (web.ntnu.edu.tw/~algo): page > heading<TAB>url']; fails = 0
    for p in pages:
        s = fx.get(p)
        if s is None: fails += 1; continue
        name = p[len(base):-5]
        hs = [(m.group(1), m.group(2)) for m in re.finditer(r'<(h[1-3][^>]*|p class="t")>(.*?)</(?:h[1-3]|p)>', s, re.S | re.I)]
        lines.append(f'{name}\t{p}')
        for lv, h in hs:
            h = fx.clean(h)
            if h: lines.append(f'{name} > {h}\t{p}')
    out('NTNU', lines, 'ok' if not fails else 'partial', f'{len(pages)} pages from the index with their section titles (p.t); {fails} failed')

def oijournal():
    u = 'https://ioinformatics.org/page/ioi-journal-index/44'
    s = fx.get(u)
    lines = ['# Olympiads in Informatics paper index: volume | title (authors)<TAB>url']
    vol = ''
    for m in re.finditer(r'id="volume(\d+)"|<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>|<(?:li|p|td)\b[^>]*>(.*?)</(?:li|p|td)>', s, re.S):
        if m.group(1): vol = m.group(1); continue
        if not vol: continue
        if m.group(2):
            t = fx.clean(m.group(3)); href = urllib.parse.urljoin(u, html.unescape(m.group(2)))
            if t and ('files' in href or '.pdf' in href.lower() or 'doi' in href): lines.append(f'vol {vol} | {t}\t{href}')
        elif m.group(4):
            t = fx.clean(m.group(4))
            if len(t) > 15: lines.append(f'vol {vol} | {t}\t{u}#volume{vol}')
    out('OIJOURNAL', lines, 'ok', 'paper index page ioi-journal-index/44, all volumes')

def cfcatalog():
    s = fx.get('https://codeforces.com/catalog')
    s = s[s.find('_CatalogViewFrame_catalog"'):]
    lines = ['# Codeforces catalog: folder > entry (author) [note]<TAB>url']
    stack, pending = [], None
    tok = re.compile(r'_catalogFolderName"[^>]*>(.*?)</span>|<ul class="_children">|</ul>|<a href="(/blog/entry/\d+)"><span\s+class="_nameContent">(.*?)</span></a>(.*?)</div>', re.S)
    for m in tok.finditer(s):
        g = m.group(0)
        if m.group(1) is not None: pending = fx.clean(m.group(1)); lines.append(f'{" > ".join(stack + [pending])}/\thttps://codeforces.com/catalog')
        elif g.startswith('<ul'): stack.append(pending or '?'); pending = None
        elif g == '</ul>':
            if stack: stack.pop()
        else:
            rest = m.group(4); au = re.search(r'/profile/([^"]+)"', rest); sm = re.search(r'<small>(.*?)</small>', rest, re.S)
            lines.append(f'{" > ".join(stack)} > {fx.clean(m.group(3))} ({au.group(1) if au else ""}){" [" + fx.clean(sm.group(1)) + "]" if sm else ""}\thttps://codeforces.com{m.group(2)}')
    out('CFCATALOG', lines, 'ok', 'codeforces.com/catalog folders and blog entries (read by curl 2026-12-11)')

def cp4():
    u = 'https://cpbook.net/methodstosolve'
    s = fx.get(u)
    lines = ['# CP4 Methods to Solve: OJ id [title] [CP4+5 column]<TAB>method hint<TAB>url']
    for m in re.finditer(r'<tr class="(\w+)[^"]*">(.*?)</tr>', s, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), re.S)
        if len(tds) < 4: continue
        oj, pid = m.group(1), fx.clean(tds[0]); t = fx.clean(tds[1]); col = fx.clean(tds[2]); hint = fx.clean(tds[3])
        a = re.search(r"href='([^']+)'", tds[1])
        if t in ('Fetching from uHunt', pid): t = ''
        url = a.group(1) if a else (f'https://onlinejudge.org/external/{int(pid)//100}/{pid}.pdf' if oj == 'UVa' and pid.isdigit() else u)
        lines.append(f'{oj} {pid}{" " + t if t else ""} [{col}]\t{hint}\t{url}')
    out('CP4', lines, 'ok', 'cpbook.net/methodstosolve table (UVa and Kattis); UVa titles are filled by uHunt in the browser, so only numbers')

def cph():
    pdf = fx.get('https://cses.fi/book.pdf', text=False)
    p = fx.path_for('https://cses.fi/book.pdf')
    t = subprocess.run(['pdftotext', '-layout', '-f', '1', '-l', '8', p, '-'], capture_output=True, text=True).stdout
    lines = ['# Competitive Programmer\'s Handbook (cses.fi/book.pdf) table of contents: entry .. page<TAB>url']
    for l in t.splitlines():
        m = re.match(r'^\s*(\d+(?:\.\d+)?|[A-Z][a-z]+)?\s*(.+?)\s*\.(?:\s*\.)+\s*(\d+)\s*$', l)
        if not m: m = re.match(r'^\s*(\d+|Part [IVX]+)\s+([A-Z].+?)\s{2,}(\d+)\s*$', l)
        if m: lines.append(f'{(m.group(1) or "").strip()} {m.group(2).strip()} .. p{m.group(3)}\thttps://cses.fi/book.pdf'.strip())
    out('CPH', lines, 'ok', 'TOC of cses.fi/book.pdf, pages 1-8 via pdftotext')


BUILD = {'ITMO': itmo, 'EMAXX': emaxx, 'NTNU': ntnu, 'OIJOURNAL': oijournal, 'CFCATALOG': cfcatalog, 'CP4': cp4,
         'CPH': cph}
