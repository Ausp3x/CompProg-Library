"""QOJ through its mirrors (09-sources.md, Judge Access): problems with source badges and the contest category tree."""
import re
from . import _00_fetch as fx
MIRRORS = ['https://relia.uk', 'https://oj.qiuly.org', 'https://love.larunatre.cy', 'https://hate.larunatre.cy']
used, missing = {}, []
def get(path):
    for m in MIRRORS:
        s = fx.get(m + path)
        if s is not None and not fx.blocked(s) and '<html' in s[:2000].lower():
            used[m] = used.get(m, 0) + 1; return s
    missing.append(path); print('not on the mirrors', path); return None


def QOJ():
    """QOJ problems (id, title, source badges) and its category tree of contests, through the mirrors."""
    ROW = re.compile(r'<tr class="text-center"><td>#(\d+)</td><td class="text-left"><a href="/problem/\d+">(.*?)</a>(.*?)</td>', re.S)
    used.clear(); missing.clear()
    rows, p, fails, last = [], 1, 0, None
    while True:
        s = get(f'/problems?page={p}')
        if s is None:
            fails += 1
            if fails >= 3: break
            p += 1; continue
        fails = 0
        got = ROW.findall(s)
        if not got: break
        for i, t, rest in got:
            tags = [fx.clean(x) for x in re.findall(r'<span class="badge[^"]*">(.*?)</span>', rest)]
            rows.append((i, fx.clean(t), ', '.join(tags), f'https://qoj.ac/problem/{i}'))
        if p > 1 and got[-1][0] == last: break
        last = got[-1][0]; p += 1
    f, n = fx.write_tsv('QOJ', rows)
    # category tree
    roots = [(2, 'ICPC'), (134, 'Misc'), (3, 'Olympiad in Informatics'), (78, 'Open Cup'), (944, 'QOJ Contests'), (4, 'Training Camps'), (106, 'Universal Cup')]
    crows, seen, todo, cats = [], set(), list(roots), 0
    while todo:
        cid, path = todo.pop(0)
        if cid in seen: continue
        seen.add(cid)
        pages = [f'/category/{cid}']; k = 0
        while k < len(pages):
            s = get(pages[k]); k += 1
            if s is None: continue
            cats += 1
            for pg in sorted(set(re.findall(rf'href="(/category/{cid}\?page=\d+)"', s))):
                if pg not in pages: pages.append(pg)
            body = ''.join(re.findall(r'<tbody[^>]*>(.*?)</tbody>', s, re.S))
            for href, name in re.findall(r'<a href="(/category/\d+|/contest/\d+)">(.*?)</a>', body, re.S):
                name = fx.clean(name)
                if href.startswith('/category/'):
                    todo.append((int(href.split('/')[-1]), f'{path} > {name}'))
                else:
                    crows.append((href.split('/')[-1], name, path, f'https://qoj.ac{href}'))
    f2, n2 = fx.write_tsv('QOJ-contests', crows)
    fx.manifest('QOJ', f, n, 'ok', f'{p} problem list pages (id, title, source badges); category tree: {cats} category pages, {n2} contests with category path in {f2}; mirrors used {used}; qoj.ac URLs kept per Judge Access' + (f'; not on the mirrors (all four failed): {", ".join(missing)}' if missing else ''))


BUILD = {'QOJ': QOJ}
