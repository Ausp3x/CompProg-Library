"""NowCoder's archive problem sets, listed under the key NOWCODER and read by _17_derived.py."""
import re
from . import _00_fetch as fx
B = 'https://ac.nowcoder.com'
A = {'archive/oi-ybt': '信息学奥赛一本通-提高篇', 'archive/oi-advance': '算法竞赛进阶指南 (LYD) exercises', 'archive/noisx': '省选历年真题', 'archive/noi': 'NOI历史真题',
     'archive/foreign-oi': 'JOI/JOISC/ROI 国外OI真题', 'noip/fusai-pj': 'NOIP复赛普及组', 'noip/fusai-tg': 'NOIP复赛提高组'}
ROW = re.compile(r'<tr>\s*<td><a href="(/acm/(?:contest/\d+/\w+|problem/\d+))"[^>]*>([^<]*)</a></td>\s*<td[^>]*>\s*<a[^>]*class="title">(.*?)</a>(.*?)</td>\s*<td><a href="/acm/contest/\d+"[^>]*>(.*?)</a>', re.S)


def archive():
    """NowCoder's archive problem sets (NOI, 省选, NOIP/CSP, 进阶指南, 一本通, JOI/ROI) into judges/NOWCODER-archive.tsv."""
    rows, notes = [], []
    for slug, name in A.items():
        p, got_any = 1, 0
        while True:
            u = f'{B}/acm/{slug}{"-problem" if slug.startswith("noip/") else "/problem"}?query=&tagIds=&order=id&asc=true&status=all&pageSize=100&page={p}'
            s = fx.get(u)
            if s is None: notes.append(f'{slug} p{p} {fx.err(u)}'); break
            got = ROW.findall(s)
            if not got: break
            for href, pid, t, rest, contest in got:
                tags = [fx.clean(x) for x in re.findall(r'<a[^>]*>(.*?)</a>', rest, re.S)]
                rows.append((pid, fx.clean(t), f'{name} > {fx.clean(contest)}' + (' | ' + ', '.join(x for x in tags if x) if any(tags) else ''), B + href))
            got_any += len(got)
            if len(got) < 100: break
            p += 1
        notes.append(f'{slug} {got_any}')
    f, n = fx.write_tsv('NOWCODER-archive', rows)
    open(f'{fx.DATA}/manifest/_ncarch_note.txt', 'w', encoding='utf-8').write('; '.join(notes))


BUILD = {'NOWCODER': archive}
