"""Judges with a public JSON catalog: Library Checker, AtCoder (kenkoooo), Codeforces (with the Gym contest list), yukicoder."""
import json
import re
from . import _00_fetch as fx

def LC():
    ps = json.loads(fx.get('https://v3.api.judge.yosupo.jp/problems'))['problems']
    cats = json.loads(fx.get('https://v3.api.judge.yosupo.jp/categories'))['categories']
    cat = {p: c['title'] for c in cats for p in c['problems']}
    paths, _ = fx.tree('yosupo06/library-checker-problems')
    dirs = {}
    for p in paths:
        m = re.match(r'([^/]+)/([^/]+)/info\.toml$', p)
        if m: dirs[m.group(2)] = m.group(1)
    titles = {p['name']: p['title'] for p in ps}
    rows = []
    for name in sorted(set(titles) | set(dirs)):
        tag = '; '.join(x for x in [cat.get(name, ''), 'repo:' + dirs[name] if name in dirs else 'not in repo'] if x)
        rows.append((name, titles.get(name, name), tag, f'https://judge.yosupo.jp/problem/{name}'))
    f, n = fx.write_tsv('LC', rows)
    fx.manifest('LC', f, n, 'ok', f'v3 API problems+categories ({len(titles)}) joined with library-checker-problems tree ({len(dirs)} info.toml dirs)')

def ATCODER():
    ps = json.loads(fx.get('https://kenkoooo.com/atcoder/resources/merged-problems.json'))
    cs = {c['id']: c['title'] for c in json.loads(fx.get('https://kenkoooo.com/atcoder/resources/contests.json'))}
    rows = [(p['id'], p.get('title') or p['name'], cs.get(p['contest_id'], p['contest_id']),
             f"https://atcoder.jp/contests/{p['contest_id']}/tasks/{p['id']}") for p in ps]
    rows.sort()
    f, n = fx.write_tsv('ATCODER', rows)
    fx.manifest('ATCODER', f, n, 'ok', 'kenkoooo merged-problems.json + contests.json (contest title as source); no tags exist')

def CF():
    d = json.loads(fx.get('https://codeforces.com/api/problemset.problems'))['result']['problems']
    rows = []
    for p in d:
        cid = p.get('contestId'); idx = p['index']
        tags = ', '.join(p.get('tags', [])) + (f" [r{p['rating']}]" if 'rating' in p else '')
        url = f'https://codeforces.com/contest/{cid}/problem/{idx}' if cid and cid < 100000 else f'https://codeforces.com/problemsets/acmsguru/problem/99999/{idx}'
        rows.append((f'{cid}{idx}', p['name'], tags, url))
    f, n = fx.write_tsv('CF', rows)
    g = fx.get('https://codeforces.com/api/contest.list?gym=true')
    note = 'official API problemset.problems with tags and ratings'
    if g:
        gl = json.loads(g)['result']
        f2, n2 = fx.write_tsv('CF-gym-contests', [(c['id'], c['name'], ' '.join(str(c.get(k, '')) for k in ('season', 'city', 'country', 'icpcRegion', 'difficulty') if c.get(k)), f"https://codeforces.com/gym/{c['id']}") for c in gl])
        note += f'; Gym: {n2} contest names in {f2} (API has no per-problem Gym list)'
    fx.manifest('CF', f, n, 'ok', note)

def YUKI():
    ps = json.loads(fx.get('https://yukicoder.me/api/v1/problems'))
    rows = [(p['No'], p['Title'], (p.get('Tags') or '') + f" [level {p.get('Level')}]", f"https://yukicoder.me/problems/no/{p['No']}") for p in ps]
    f, n = fx.write_tsv('YUKI', rows)
    fx.manifest('YUKI', f, n, 'ok', 'API v1 /problems with tags and level')

BUILD = {f.__name__: f for f in (LC, ATCODER, CF, YUKI)}
