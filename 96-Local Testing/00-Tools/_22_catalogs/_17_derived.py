"""Keys indexed through other judges' files (QOJ, CF Gym, NowCoder archive, LOJ/UOJ/Luogu) plus their own index pages;
they run after the builders of those files."""
import os
import re
from . import _00_fetch as fx


def load(name):
    p = f'{fx.DATA}/judges/{name}.tsv'
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]


def pick(rows, pat, cols=(1, 2)):
    r = re.compile(pat, re.I)
    return [x for x in rows if any(r.search(x[c]) for c in cols if c < len(x))]


def emit(key, parts, note, status='partial'):
    rows = []
    for label, rs in parts:
        rows += [(x[0], x[1], f'[{label}] ' + (x[2] if len(x) > 2 else ''), x[3] if len(x) > 3 else '') for x in rs]
    f, n = fx.write_tsv(key, rows)
    fx.manifest(key, f, n, status if n else 'unavailable', note + ' | ' + ', '.join(f'{l}: {len(rs)}' for l, rs in parts))


def CCPC():
    """Season index page + QOJ + Gym."""
    qp, qc, gym = load('QOJ'), load('QOJ-contests'), load('CF-gym-contests')
    s = fx.get('https://www.cnblogs.com/WIDA/p/18405516') or ''
    i = s.find('id="cnblogs_post_body"'); body = s[i:s.find('<div id="blog_post_info', i)]
    idx, season = [], ''
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>|<tr>(.*?)</tr>', body, re.S):
        if m.group(1): season = fx.clean(m.group(1)); continue
        tds = re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), re.S)
        if len(tds) < 6: continue
        links = re.findall(r'href="([^"]+)"', tds[5])
        off = re.findall(r'href="([^"]+)"', tds[1])
        idx.append((f'{season} {fx.clean(tds[0])}', fx.clean(tds[1]) or fx.clean(tds[0]), f'{fx.clean(tds[2])} {fx.clean(tds[3])} upsolve: {" ".join(links) or fx.clean(tds[5])}', (links or off or [''])[0]))
    emit('CCPC', [('cnblogs WIDA season index', idx), ('QOJ contest', pick(qc, r'CCPC|China Collegiate')), ('QOJ problem', pick(qp, r'CCPC|China Collegiate', (2,))), ('CF Gym contest', pick(gym, r'CCPC|China Collegiate'))],
         'contest-level index from the per-season page (www.cnblogs.com/WIDA/p/18405516) plus CCPC contests and problems found on QOJ and Codeforces Gym; HDU/PTA/NowCoder copies not separated')


def UCUP():
    qp, qc = load('QOJ'), load('QOJ-contests')
    emit('UCUP', [('QOJ contest', [x for x in qc if x[2].startswith('Universal Cup')]), ('QOJ problem', pick(qp, r'Universal Cup', (2,)))],
         'QOJ category Universal Cup (contests with stage names) and problems whose QOJ source badge names the Universal Cup')


def OPENCUP():
    qp, qc, gym = load('QOJ'), load('QOJ-contests'), load('CF-gym-contests')
    emit('OPENCUP', [('QOJ contest', [x for x in qc if x[2].startswith('Open Cup')]), ('QOJ problem', pick(qp, r'Open Cup|Grand Prix|OpenCup', (2,))), ('CF Gym contest', pick(gym, r'Open Cup|Grand Prix|OpenCup'))],
         'QOJ category Open Cup, QOJ problems with Open Cup/Grand Prix badges, Codeforces Gym contests with those names; statement archive archive.algo.is/opencup is under ALGOIS')


def CAMPS():
    qp, qc, gym = load('QOJ'), load('QOJ-contests'), load('CF-gym-contests')
    emit('CAMPS', [('QOJ contest', [x for x in qc if x[2].startswith('Training Camps')]), ('QOJ problem', pick(qp, r'Petrozavodsk|Camp|Zhejiang .*Winter|Winter Camp|Summer Camp', (2,))), ('CF Gym contest', pick(gym, r'Petrozavodsk|Camp'))],
         'QOJ category Training Camps, QOJ problems with camp badges, Codeforces Gym camp contests; zimpha index (codeforces.com/blog/zimpha) not read (Codeforces pages 403)')


def HACKERCUP():
    qp, qc, gym = load('QOJ'), load('QOJ-contests'), load('CF-gym-contests')
    emit('HACKERCUP', [('CF Gym contest', pick(gym, r'Hacker ?Cup')), ('QOJ contest', pick(qc, r'Hacker ?Cup')), ('QOJ problem', pick(qp, r'Hacker ?Cup', (2,)))],
         'facebook.com Hacker Cup pages are browser-rendered (HTTP 400 to curl); contests located through Codeforces Gym and QOJ only')


def NOI():
    """NowCoder archive plus the judges that mirror the NOI family."""
    qp = load('QOJ')
    pat = r'NOI|省选|CTSC|CTT|集训队|冬令营|\bWC ?20\d\d|\bWC\d{4}|CSP-?[SJ]|\b[A-Z]{2,5}OI ?(?:19|20)\d\d|APIO'
    nc = load('NOWCODER-archive')
    emit('NOI', [('NowCoder archive', [x for x in nc if re.match(r'(省选|NOI|NOIP)', x[2])]), ('LOJ', pick(load('LOJ'), pat)), ('UOJ', pick(load('UOJ'), pat)), ('LUOGU', pick(load('LUOGU'), pat)), ('QOJ', pick(qp, r'NOI|省选|CTSC|集训队|WC 20|CSP', (2,)))],
         'NowCoder archive (NOI, 省选, NOIP/CSP 复赛) plus LOJ, UOJ, Luogu and QOJ problems whose title or tags carry NOI/NOIP/省选/WC/CTSC/CSP/集训队/province-OI markers')


BUILD = {f.__name__: f for f in (CCPC, UCUP, OPENCUP, CAMPS, HACKERCUP, NOI)}
