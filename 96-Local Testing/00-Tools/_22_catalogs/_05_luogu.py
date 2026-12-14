"""Luogu's problem lists (types P and B), and SPOJ through Luogu's remote mirror (type SP)."""
import functools
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from . import _00_fetch as fx
G = 2
def fget(u, tries=1):
    for k in range(tries):
        s = fx.get(u, gap=G, retry_err=True)
        if s is not None and not fx.blocked(s): return s
        if k + 1 < tries and not os.environ.get('FX_OFFLINE'): time.sleep(5)
    return None
def ctx(s):
    m = re.search(r'<script id="lentille-context" type="application/json">(.*?)</script>', s or '', re.S)
    return json.loads(m.group(1)) if m else None
@functools.cache
def tagnames():
    s = fget('https://www.luogu.com.cn/_lfe/tags', 6)
    return {t['id']: t['name'] for t in json.loads(s).get('tags', [])} if s else {}
U = lambda typ, p: f'https://www.luogu.com.cn/problem/list?type={typ}&page={p}&_contentOnly=1'
def crawl(types):
    tagname, rows, notes = tagnames(), {}, []
    for typ in types:
        d = ctx(fget(U(typ, 1), 6))
        if d is None: notes.append(f'type {typ}: first page failed'); continue
        pr = d['data']['problems']; pages = (pr['count'] + pr['perPage'] - 1) // pr['perPage']
        failed = list(range(1, pages + 1))
        for rnd in range(7):
            todo, failed = failed, []
            with ThreadPoolExecutor(3) as ex:
                got = list(ex.map(lambda p: (p, ctx(fget(U(typ, p)))), todo))
            for p, d in got:
                if d is None: failed.append(p); continue
                for x in d['data']['problems']['result']:
                    rows[x['pid']] = (x['pid'], x['name'], ', '.join(tagname.get(t, str(t)) for t in x.get('tags', [])) + f" [difficulty {x.get('difficulty')}]", f"https://www.luogu.com.cn/problem/{x['pid']}")
            print(typ, 'round', rnd, 'failed', len(failed), flush=True)
            if not failed or os.environ.get('FX_OFFLINE'): break
            time.sleep(30)
        notes.append(f'type {typ}: {pages - len(failed)}/{pages} pages' + (f' (failed pages {failed[:20]}{"..." if len(failed) > 20 else ""})' if failed else ''))
    return list(rows.values()), notes
def LUOGU():
    """Luogu's own problems (types P and B) with tag names and difficulty."""
    rows, notes = crawl(['P', 'B'])
    f, n = fx.write_tsv('LUOGU', rows)
    fx.manifest('LUOGU', f, n, 'partial' if any('failed' in x for x in notes) else 'ok', 'problem/list lentille-context JSON, types P and B with tag names and difficulty (remote CF/AT/UVA mirrors skipped: those judges are indexed directly); www.luogu.com.cn answered intermittently (Cloudflare 522/523, timeouts), failed pages retried in up to seven rounds; ' + '; '.join(notes))


def SPOJ():
    """SPOJ's problems through Luogu's remote mirror (type SP, names 'CODE - Title'): spoj.com refuses tools."""
    rows, notes = crawl(['SP'])
    rows = [(m[1], m[2], f'{tags} | Luogu {pid} {url}', f'https://www.spoj.com/problems/{m[1]}/')
            if (m := re.match(r'([A-Z0-9_]+) - (.*)', name)) else (pid, name, f'{tags} | Luogu {pid} {url}', url)
            for pid, name, tags, url in rows]  # a name without its SPOJ code keeps Luogu's id and page
    f, n = fx.write_tsv('SPOJ', rows)
    pages = (re.findall(r'\d+/\d+', notes[0]) if notes else None) or ['0/0']
    fx.manifest('SPOJ', f if n else '', n, 'partial' if n else 'unavailable', f'www.spoj.com and spoj.com answer HTTP 403 (Cloudflare) to curl on 2026-12-11, not bypassed; titles taken from Luogu remote mirror (type SP, {pages[0]} pages: the SPOJ problems Luogu mirrors, with Luogu tags), ids are SPOJ codes; keyword classes of SPOJ codes are under PROBCLASS')


BUILD = {'LUOGU': LUOGU, 'SPOJ': SPOJ}
