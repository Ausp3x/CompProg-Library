"""LibreOJ (its JSON API) and UOJ (problem list pages, the template list marked)."""
import json
import re
from . import _00_fetch as fx

def LOJ():
    u = 'https://api.loj.ac/api/problem/queryProblemSet'
    rows, skip, total = [], 0, None
    while total is None or skip < total:
        d = json.dumps({'locale': 'zh_CN', 'skipCount': skip, 'takeCount': 100})
        s = fx.get(u, data=d, headers=["Content-Type: application/json"], retry_err=True)
        if s is None: print('LOJ fail', skip, fx.err(u, d)); break
        j = json.loads(s); total = j['count']
        if not j['result']: break
        for r in j['result']:
            m = r['meta']
            rows.append((m['displayId'], r['title'], ', '.join(t['name'] for t in r.get('tags', [])), f"https://loj.ac/p/{m['displayId']}"))
        skip += 100
    f, n = fx.write_tsv('LOJ', rows)
    fx.manifest('LOJ', f, n, 'ok' if n >= (total or 0) * 0.98 else 'partial', f'api.loj.ac queryProblemSet (count {total}), tags zh_CN (模板 among them)')

def UOJ():
    rows, p, last = [], 1, None
    ROW = re.compile(r'<tr class="text-center"><td>#(\d+)</td><td class="text-left">(?:<span[^>]*>.*?</span>\s*)?<a href="[^"]*/problem/\d+">(.*?)</a>(.*?)</td>', re.S)
    while True:
        s = fx.get(f'https://uoj.ac/problems?page={p}')
        if s is None or fx.blocked(s): print('UOJ fail', p); break
        got = ROW.findall(s)
        if not got or got[-1][0] == last: break
        for i, t, rest in got:
            tags = [fx.clean(x) for x in re.findall(r'<span class="badge[^"]*">(.*?)</span>', rest)]
            rows.append((i, fx.clean(t), ', '.join(tags), f'https://uoj.ac/problem/{i}'))
        last = got[-1][0]; p += 1
    f, n = fx.write_tsv('UOJ', rows)
    # template list
    s = fx.get('https://uoj.ac/problems/template')
    tmpl = set(re.findall(r'<a href="[^"]*/problem/(\d+)">', s or ''))
    if tmpl:
        rows = [(i, t, (tg + ', ' if tg else '') + ('template list' if i in tmpl else ''), u) for i, t, tg, u in rows]
        f, n = fx.write_tsv('UOJ', rows)
    fx.manifest('UOJ', f, n, 'ok' if n else 'unavailable', f'{p-1} problem list pages with tags; {len(tmpl)} ids from /problems/template marked')

BUILD = {f.__name__: f for f in (LOJ, UOJ)}
