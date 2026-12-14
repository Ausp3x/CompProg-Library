"""UVa Online Judge: a crawl of its category tree (volumes, regionals, book chapters)."""
import re
from . import _00_fetch as fx
B = 'https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&category='
CAP = 900


def UVA():
    """UVa problems from a crawl of the onlinejudge.org category tree, category paths as tags."""
    seen, todo, pages = {0}, [(0, '')], 0
    prob = {}
    while todo and pages < CAP:
        cid, path = todo.pop(0)
        u = B + str(cid); s = fx.get(u); pages += 1
        if s is None or fx.blocked(s): print('fail', cid, fx.err(u)); continue
        for h, t in fx.anchors(s, u):
            m = re.search(r'[?&]category=(\d+)(?:&page=show_problem&problem=(\d+))?$', h)
            if not m: continue
            c = int(m.group(1))
            if m.group(2):
                mm = re.match(r'(\d+)\s*-\s*(.*)', t)
                num, title = (mm.group(1), mm.group(2)) if mm else ('', t)
                e = prob.setdefault(m.group(2), [num, title, []])
                if path not in e[2]: e[2].append(path)
            elif c not in seen:
                seen.add(c); todo.append((c, (path + ' > ' if path else '') + t))
    rows = [(v[0] or pid, v[1], ' | '.join(v[2]), f'https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&page=show_problem&problem={pid}') for pid, v in sorted(prob.items(), key=lambda x: int(x[0]))]
    f, n = fx.write_tsv('UVA', rows)
    fx.manifest('UVA', f, n, 'ok' if not todo else 'partial', f'onlinejudge.org category tree crawl ({pages} category pages{", capped, " + str(len(todo)) + " left" if todo else ""}): volumes, ICPC regionals, book chapters (Programming Challenges, AOAPC/LRJ, CP1-3) as category paths; uHunt API returned 502')


BUILD = {'UVA': UVA}
