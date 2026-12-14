"""Baekjoon Online Judge: problemset pages, tags from the smaller solved.ac tags."""
import re
from . import _00_fetch as fx
B = 'https://www.acmicpc.net'
G = 1.5
ROW = re.compile(r'<td class="list_problem_id">(\d+)</td><td><a href="/problem/\d+">(.*?)</a>', re.S)


def BOJ():
    """acmicpc.net problemset titles, tags from the solved.ac tag pages of at most 400 problems."""
    s = fx.get(B + '/problemset?page=1', gap=G)
    last = max(int(x) for x in re.findall(r'href="/problemset/(\d+)"', s))
    title = {}
    for p in range(1, last + 1):
        s = fx.get(B + (f'/problemset/{p}' if p > 1 else '/problemset?page=1'), gap=G)
        if s is None or fx.blocked(s): print('fail page', p, fx.err(B + f'/problemset/{p}')); continue
        for i, t in ROW.findall(s): title[i] = fx.clean(t)
    t = fx.get(B + '/problem/tags', gap=G)
    tags = re.findall(r'<tr><td[^>]*><a href="/problem/tag/(\d+)">([^<]*)</a></td><td[^>]*><a[^>]*>([^<]*)</a></td><td>(\d+)</td>', t)
    ptags = {}
    done_tags = 0
    for tid, ko, en, cnt in tags:
        if int(cnt) > 400: continue
        for p in range(1, (int(cnt) + 99) // 100 + 1):
            u = B + f'/problem/tag/{tid}' + (f'/{p}' if p > 1 else '')
            s = fx.get(u, gap=G)
            if s is None: print('fail tag', tid, p, fx.err(u)); break
            for i, _ in ROW.findall(s): ptags.setdefault(i, []).append(en or ko)
        done_tags += 1
    rows = [(i, title[i], ', '.join(ptags.get(i, [])), f'{B}/problem/{i}') for i in sorted(title, key=int)]
    f, n = fx.write_tsv('BOJ', rows)
    open(f'{fx.DATA}/judges/BOJ-tags.tsv', 'w', encoding='utf-8').write(''.join(f'{tid}\t{ko}\t{en}\t{cnt}\t{B}/problem/tag/{tid}\n' for tid, ko, en, cnt in tags))
    fx.manifest('BOJ', f, n, 'partial', f'acmicpc.net problemset pages 1..{last} (titles); tags attached only for the {done_tags} solved.ac tags with <=400 problems (generic big tags skipped; tag list in judges/BOJ-tags.tsv); solved.ac API v3 retired (410), v4 needs client credentials')


BUILD = {'BOJ': BOJ}
