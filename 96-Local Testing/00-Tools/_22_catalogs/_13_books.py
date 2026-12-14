"""Book tables of contents from publisher pages, and Programming Challenges through its UVa category."""
import functools
import re
from . import _00_fetch as fx
from ._11_wikis import out

def toc_lines(s, start, end):
    i = re.search(start, s)
    if not i: return []
    seg = s[i.end():]
    j = re.search(end, seg); seg = seg[:j.start()] if j else seg[:60000]
    seg = re.sub(r'<br\s*/?>|</div>|</p>|</li>|</h\d>|</tr>', '\n', seg, flags=re.I)
    return [l for l in (fx.clean(x) for x in seg.split('\n')) if l and l != '\xa0' and not l.startswith('▲')]

def book(key, u, start, end, label, extra=()):
    s = fx.get(u)
    if s is None or fx.blocked(s):
        fx.manifest(key, '', 0, 'unavailable', f'{u}: {fx.err(u) or "blocked"}'); return
    lines = [f'# {label}: table of contents line<TAB>url'] + [f'{l}\t{u}' for l in toc_lines(s, start, end)]
    lines += list(extra)
    out(key, lines, 'ok' if len(lines) > 5 else 'partial', f'TOC from {u}' + (f'; {len(extra)} extra rows' if extra else ''))

def tessoku_tasks():
    u = 'https://atcoder.jp/contests/tessoku-book/tasks'
    s = fx.get(u) or ''
    rows = []
    for m in re.finditer(r'<tr>\s*<td[^>]*>\s*<a href="(/contests/tessoku-book/tasks/[^"]+)">([^<]*)</a>\s*</td>\s*<td[^>]*>\s*<a[^>]*>([^<]*)</a>', s):
        rows.append(f'task {fx.clean(m.group(2))} {fx.clean(m.group(3))}\thttps://atcoder.jp{m.group(1)}')
    return ['# AtCoder tessoku-book exercise set: task id title<TAB>url'] + rows

MY = (r'<h2 class="htype02">目次</h2>', r'</section>')
BOOKS = {  # key: (url, start and end of the table of contents, label)
    'RASEN': ('https://book.mynavi.jp/ec/products/detail/id=35408', *MY, 'プログラミングコンテスト攻略のためのアルゴリズムとデータ構造 (螺旋本), Mynavi'),
    'TESSOKU': ('https://book.mynavi.jp/ec/products/detail/id=131288', *MY, '競技プログラミングの鉄則, Mynavi'),
    'ANTBOOK': ('https://www.tatsu-zine.com/books/procon-challenge', r'<h3>目次</h3>', r'<h3|<footer|<div class="footer', 'プログラミングコンテストチャレンジブック 第2版 (蟻本), Tatsu-zine ebook page'),
    'DRKENBOOK': ('https://www.kspub.co.jp/book/detail/5128442.html', r'id="BDC-INDEX"[^>]*>\s*<h2[^>]*>目次</h2>', r'<div class="tab-content"|</section>', '問題解決力を鍛える!アルゴリズムとデータ構造, Kodansha'),
}


def toc(key):
    book(key, *BOOKS[key], tessoku_tasks() if key == 'TESSOKU' else ())


def pchallenges():
    base = 'https://onlinejudge.org/index.php?option=com_onlinejudge&Itemid=8&category='
    s = fx.get(base + '28')
    if s is None: fx.manifest('PCHALLENGES', '', 0, 'unavailable', 'UVa category 28: ' + fx.err(base + '28')); return
    chs = [(h, t) for h, t in fx.anchors(s, base + '28') if re.search(r'category=\d+$', h) and t.startswith('Chapter')]
    lines = ['# Programming Challenges (Skiena, Revilla): problems by chapter from the UVa judge category "Programming Challenges (Skiena & Revilla)": chapter | UVa number - title<TAB>url']
    fails = 0
    for h, t in chs:
        c = fx.get(h)
        if c is None: fails += 1; continue
        for ph, pt in fx.anchors(c, h):
            if 'page=show_problem' in ph: lines.append(f'{t} | {pt}\t{ph}')
    lines.append('# Book table of contents: Springer page refused (bot challenge, not bypassed)')
    out('PCHALLENGES', lines, 'ok' if not fails else 'partial', f'{len(chs)} chapters of UVa category 28 with their problems; chapter titles not available (Springer TOC page answers a bot challenge){"; " + str(fails) + " chapter pages failed" if fails else ""}')


BUILD = {**{key: functools.partial(toc, key) for key in BOOKS}, 'PCHALLENGES': pchallenges}
