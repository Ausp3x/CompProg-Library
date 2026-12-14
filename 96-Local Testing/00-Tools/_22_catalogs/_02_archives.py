"""Problem archives: TopCoder, IOI, Code Jam, POJ, HDU, NowCoder, LeetCode, and AOJ's courses."""
import base64
import json
import re
from . import _00_fetch as fx

def TOPCODER():
    d = json.loads(fx.get('https://archive.topcoder.com/assets/problems.json'))
    rows = []
    for p in d:
        src = '; '.join(f"{r['name']} {r.get('date','')} div{'1' if r.get('division1') else ''}{'2' if r.get('division2') else ''}" for r in p.get('rounds', []))
        rows.append((p['id'], p['name'], (p.get('categories') or '') + (' | ' + src if src else ''), f"https://archive.topcoder.com/{'SRM' if p.get('type')=='srm' else p.get('type','').upper() or 'SRM'}/ProblemStatement/pm/{p['id']}/index.html"))
    f, n = fx.write_tsv('TOPCODER', rows)
    fx.manifest('TOPCODER', f, n, 'ok', 'archive.topcoder.com/assets/problems.json (the archive site catalog): name, categories, rounds; statement URLs follow the site pattern (TCO type guessed)')

def IOI():
    rows = []
    s = fx.get('https://stats.ioinformatics.org/tasks/')
    year = None
    for tr in re.findall(r'<tr>(.*?)</tr>', s, re.S):
        y = re.search(r'href="olympiads/(\d+)"', tr)
        if y: year = y.group(1)
        m = re.search(r'<a href="(tasks/(\d+)/([^"]+))">(.*?)</a>', tr)
        if m: rows.append((f'{m.group(2)}/{m.group(3)}', fx.clean(m.group(4)), f'IOI {m.group(2)}', 'https://stats.ioinformatics.org/' + m.group(1)))
    paths, tr = fx.tree('ioi/task-archive')
    dirs = sorted({'/'.join(p.split('/')[:3]) for p in paths if p.count('/') >= 3 and re.match(r'\d{4}/[Dd]ay\d/', p)})
    rows2 = [(d, d.split('/')[-1], 'ioi/task-archive', f'https://github.com/ioi/task-archive/tree/HEAD/{d}') for d in dirs]
    f, n = fx.write_tsv('IOI', rows + rows2)
    fx.manifest('IOI', f, n, 'ok', f'stats.ioinformatics.org task list ({len(rows)} tasks) + ioi/task-archive tree ({len(rows2)} year/task dirs, {len(paths)} files)')

def GCJ():
    paths, tr = fx.tree('google/coding-competitions-archive')
    probs = {}
    for p in paths:
        parts = p.split('/')
        if len(parts) >= 5 and parts[0] in ('codejam', 'kickstart', 'hashcode', 'codejam_io', 'distributed_codejam', 'hashcode_judge') or (len(parts) >= 4 and re.match(r'\d{4}$', parts[1] if len(parts) > 1 else '')):
            key = '/'.join(parts[:4])
            probs.setdefault(key, set()).add(parts[4] if len(parts) > 4 else '')
    rows = [(k, k.split('/')[3].replace('_', ' '), f"{k.split('/')[0]} {k.split('/')[1]} {k.split('/')[2]}", f'https://github.com/google/coding-competitions-archive/tree/HEAD/{k}') for k in sorted(probs)]
    f, n = fx.write_tsv('GCJ', rows)
    fx.manifest('GCJ', f, n, 'ok' if not tr else 'partial', f'google/coding-competitions-archive tree: competition/year/round/problem dirs ({len(paths)} files); titles from dir slugs')

def POJ():
    rows, v = [], 1
    while True:
        s = fx.get(f'http://poj.org/problemlist?volume={v}')
        if s is None: break
        got = re.findall(r'<tr align=center><td>(\d+)</td><td align=left><a[^>]*href=problem\?id=\d+>(.*?)</a>', s)
        if not got: break
        rows += [(i, fx.clean(t), f'volume {v}', f'http://poj.org/problem?id={i}') for i, t in got]
        v += 1
    f, n = fx.write_tsv('POJ', rows)
    fx.manifest('POJ', f, n, 'ok', f'poj.org problemlist volumes 1..{v-1}; no tags or sources on the list')

def HDU():
    rows = []
    s = fx.get('https://acm.hdu.edu.cn/listproblem.php?vol=1', text=False).decode('gb18030', 'replace')
    last = max(int(x) for x in re.findall(r'listproblem\.php\?vol=(\d+)', s))
    for v in range(1, last + 1):
        b = fx.get(f'https://acm.hdu.edu.cn/listproblem.php?vol={v}', text=False)
        if b is None: print('HDU fail', v); continue
        s = b.decode('gb18030', 'replace')
        for pid, t in re.findall(r'p\(\d+,(\d+),-?\d+,"((?:[^"\\]|\\.)*)"', s):
            rows.append((pid, fx.clean(t.replace('\\"', '"')), f'volume {v}', f'https://acm.hdu.edu.cn/showproblem.php?pid={pid}'))
    f, n = fx.write_tsv('HDU', rows)
    fx.manifest('HDU', f, n, 'ok' if n else 'unavailable', f'listproblem.php volumes 1..{last} (gb2312); no tags on the list')

def NOWCODER():
    rows = []
    s = fx.get('https://ac.nowcoder.com/acm/problem/list?page=1')
    last = max(int(x) for x in re.findall(r'page=(\d+)', s))
    for p in range(1, last + 1):
        s = fx.get(f'https://ac.nowcoder.com/acm/problem/list?page={p}')
        if s is None or fx.blocked(s): print('NC fail', p); continue
        for tr in re.findall(r'<tr data-problemId="(\d+)">(.*?)</tr>', s, re.S):
            pid, body = tr
            t = re.search(r'class="title">(.*?)</a>', body, re.S)
            tags = [fx.clean(x) for x in re.findall(r'class="tag-label[^"]*"[^>]*>(.*?)</a>', body, re.S)]
            rows.append((f'NC{pid}', fx.clean(t.group(1)) if t else '', ', '.join(tags), f'https://ac.nowcoder.com/acm/problem/{pid}'))
    f, n = fx.write_tsv('NOWCODER', rows)
    fx.manifest('NOWCODER', f, n, 'ok' if n else 'unavailable', f'ac.nowcoder.com/acm/problem/list pages 1..{last} with knowledge tags')

def LEETCODE():
    q = {'query': 'query q($skip:Int,$limit:Int){problemsetQuestionList:questionList(categorySlug:"",limit:$limit,skip:$skip,filters:{}){total:totalNum questions:data{frontendQuestionId:questionFrontendId title titleSlug difficulty topicTags{name}}}}', 'variables': {'skip': 0, 'limit': 100}}
    rows, total, note = [], None, ''
    while total is None or q['variables']['skip'] < total:
        d = json.dumps(q)
        s = fx.get('https://leetcode.com/graphql', data=d, headers=['Content-Type: application/json', 'Referer: https://leetcode.com/problemset/'])
        if s is None or fx.blocked(s): note = 'leetcode.com graphql refused: ' + fx.err('https://leetcode.com/graphql', d); break
        j = json.loads(s)['data']['problemsetQuestionList']; total = j['total']
        for x in j['questions']:
            rows.append((x['frontendQuestionId'], x['title'], ', '.join(t['name'] for t in x['topicTags']) + f" [{x['difficulty']}]", f"https://leetcode.com/problems/{x['titleSlug']}/"))
        q['variables']['skip'] += 100
    if not rows:
        paths, _ = fx.tree('doocs/leetcode')
        seen = set()
        for p in paths:
            m = re.match(r'solution/\d+-\d+/(\d+)\.([^/]+)/README_EN\.md$', p)
            if m and m.group(1) not in seen:
                seen.add(m.group(1))
                rows.append((str(int(m.group(1))), m.group(2), 'doocs/leetcode mirror', f'https://github.com/doocs/leetcode/tree/HEAD/' + p.rsplit('/', 1)[0]))
        note += '; titles from the doocs/leetcode repository tree (no tags)'
    f, n = fx.write_tsv('LEETCODE', rows)
    fx.manifest('LEETCODE', f, n, 'partial' if note else 'ok', note.strip('; ') or 'graphql questionList with topic tags')

def AOJ():
    """Course problems from the README table of github.com/yu8ikmnbgt6y/MyAOJ (the official API refused connections)."""
    s = fx.gh('repos/yu8ikmnbgt6y/MyAOJ/readme', '.content')
    t = base64.b64decode(s).decode('utf-8', 'replace') if s else ''
    course = dict(re.findall(r'^\|\s*([A-Z]+\d*)\s*\|\[([^\]]+)\]\(#', t, re.M))
    rows = [(i, ti, f'course {i.split("_")[0]} {course.get(i.split("_")[0], "")}; {ja}', f'https://onlinejudge.u-aizu.ac.jp/problems/{i}')
            for i, ti, ja in re.findall(r'^\|([A-Z]+\d*_\w+?)\s*\|([^|\r\n]*)\|([^|\r\n]*)\|', t, re.M)]
    f, n = fx.write_tsv('AOJ', rows)
    fx.manifest('AOJ', f if n else '', n, 'partial' if n else 'unavailable', 'course problems only (ITP1, ALDS1, ITP2, DSL, DPL, GRL, CGL, NTL) from the README table of github.com/yu8ikmnbgt6y/MyAOJ; the official API judgeapi.u-aizu.ac.jp refused TCP connections on 2026-12-11 (curl and WebFetch alike), so volumes (JAG, PCK, ICPC Japan) are missing')


BUILD = {f.__name__: f for f in (TOPCODER, IOI, GCJ, POJ, HDU, NOWCODER, LEETCODE, AOJ)}
