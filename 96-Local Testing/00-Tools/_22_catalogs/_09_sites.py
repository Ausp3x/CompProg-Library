"""Judges and archives read from their own list pages or APIs, one function per key."""
import json
import html
import os
import re
import time
import urllib.parse
from . import _00_fetch as fx
C = fx.clean


def get(url, **kw):
    """fx.get, retrying a network-level failure (curl exit with HTTP 000, e.g. DNS) after 10, 30 and 60 seconds."""
    s = fx.get(url, **kw)
    for w in (10, 30, 60):
        if s is not None or os.environ.get('FX_OFFLINE') or not fx.err(url, kw.get('data')).startswith('000'): break
        time.sleep(w); s = fx.get(url, **dict(kw, retry_err=True))
    return s


def paged(fmt, start, step, parse, stop=2000, gap=1.0, empty_stop=1):
    """Fetch fmt.format(i) for i = start, start+step, ...; parse(html) -> rows; stop after a page adds nothing new."""
    rows, seen, i, fails, empties = [], set(), start, [], 0
    while i < start + stop * step:
        u = fmt.format(i); s = get(u, gap=gap)
        if s is None and fx.err(u).startswith('000') and not os.environ.get('FX_OFFLINE'):
            time.sleep(5); s = get(u, gap=gap, retry_err=True)
        if s is None:
            if not (rows and fx.err(u).startswith('404')): fails.append(f'{u}: {fx.err(u)}')
            break
        if fx.blocked(s): fails.append(f'{u}: blocked'); break
        new = [r for r in parse(s, u) if r[0] not in seen]
        if not new:
            empties += 1
            if empties >= empty_stop: break
        else: empties = 0
        for r in new: seen.add(r[0]); rows.append(r)
        i += step
    return rows, fails

def finish(key, rows, fails, note, partial_if_fail=True):
    f, n = fx.write_tsv(key, rows)
    st = 'ok' if n and not (fails and partial_if_fail) else ('partial' if n else 'unavailable')
    if fails: note += '; failed: ' + '; '.join(fails[:3])
    fx.manifest(key, f if n else '', n, st, note)
    print(key, n, st, note[:300])

def DMOJ():
    rows, fails, p = [], [], 1
    while True:
        u = f'https://dmoj.ca/api/v2/problems?page={p}'
        s = get(u, gap=1.5)
        if s is None: fails.append(fx.err(u)); break
        d = json.loads(s)['data']
        for o in d['objects']:
            rows.append((o['code'], o['name'], ', '.join(o['types']) + (f" | {o['group']}" if o.get('group') else ''), f"https://dmoj.ca/problem/{o['code']}"))
        if not d['has_more']: break
        p += 1
    finish('DMOJ', rows, fails, 'dmoj.ca API v2 /problems, types and group as tags')

def TIMUS():
    u = 'https://acm.timus.ru/problemset.aspx?space=1&page=all&locale=en'
    s = get(u)
    rows = [(m[0], C(m[2]), C(m[3]), 'https://acm.timus.ru/problem.aspx?space=1&num=' + m[0])
            for m in re.findall(r'<TD>(\d{4})</TD><TD CLASS="name"><A HREF="problem\.aspx\?space=1&amp;num=(\d+)">(.*?)</A></TD><TD CLASS="source">(.*?)</TD>', s)]
    tags = {}
    for tg in sorted(set(re.findall(r'tag=([a-z_]+)', get('https://acm.timus.ru/problemset.aspx?locale=en') or ''))):
        t = get(f'https://acm.timus.ru/problemset.aspx?space=1&tag={tg}&page=all&locale=en', gap=1)
        for n in re.findall(r'<TD>(\d{4})</TD><TD CLASS="name">', t or ''): tags.setdefault(n, []).append(tg)
    rows = [(i, t, ' | '.join(x for x in (src, 'tags: ' + ', '.join(tags[i]) if i in tags else '') if x), u) for i, t, src, u in rows]
    finish('TIMUS', rows, [], f'problemset page=all with source column, plus {len(tags)} problems tagged from the 21 Timus tag pages')

def OJUZ():
    def parse(s, u):
        return [(m[0], C(m[1]), m[0].split('_')[0] + (' ' + C(m[2]) if m[2] else ''), 'https://oj.uz/problem/view/' + m[0])
                for m in re.findall(r'<a href="/problem/view/([^"]+)">(.*?)</a>(?:<span>\s*<span class="label[^"]*">(.*?)</span>)?', s)]
    rows, fails = paged('https://oj.uz/problems?page={}', 1, 1, parse, stop=200)
    # source names
    src = get('https://oj.uz/problems/source')
    finish('OJUZ', rows, fails, 'oj.uz /problems pages; id prefix is the contest, type label appended')

def TIOJ():
    def parse(s, u):
        return [(m[0], C(m[1]), '', 'https://tioj.ck.tp.edu.tw/problems/' + m[0])
                for m in re.findall(r'<div style="float:left"><a href="/problems/(\d+)">(.*?)</a>', s)]
    rows, fails = paged('https://tioj.ck.tp.edu.tw/problems?page={}', 1, 1, parse, stop=200)
    finish('TIOJ', rows, fails, 'tioj /problems pages')

def TOPH():
    def parse(s, u):
        out = []
        for blk in re.findall(r'<div class=plist__problem>(.*?)</div></div>|<div class=plist__problem>(.*?)</div><td>', s):
            b = blk[0] or blk[1]
            m = re.search(r'href=/p/([^\s>]+)>(.*?)</a>', b)
            if not m: continue
            tags = ', '.join(C(t) for t in re.findall(r'class=label href=/problems/tags/[^>]+>(.*?)</a>', b))
            out.append((m[1], C(m[2]), tags, 'https://toph.co/p/' + m[1]))
        return out
    rows, fails = paged('https://toph.co/problems/all?start={}', 0, 25, parse, stop=400)
    finish('TOPH', rows, fails, 'toph /problems/all pages with tags')

def KATTIS():
    def parse(s, u):
        out = []
        for m in re.finditer(r'<a href="/problems/([a-z0-9]+)"\s*>(.*?)</a>', s, re.S):
            out.append((m[1], C(m[2]), '', 'https://open.kattis.com/problems/' + m[1]))
        return out
    rows, fails = paged('https://open.kattis.com/problems?page={}', 1, 1, parse, stop=200, gap=1.5)
    src, nsrc = {}, 0
    for pg in range(1, 30):
        t = get(f'https://open.kattis.com/problem-sources?page={pg}', gap=1.5)
        if not t: break
        links = sorted(set(re.findall(r'href="(/problem-sources/[^"?#]+)"', t)))
        if not links: break
        for l in links:
            name = urllib.parse.unquote(l.split('/problem-sources/', 1)[1]); nsrc += 1
            for sp in range(1, 20):
                v = get('https://open.kattis.com' + l + (f'?page={sp}' if sp > 1 else ''), gap=1.5)
                if not v: break
                got = re.findall(r'<a href="/problems/([a-z0-9]+)"\s*>', v)
                for pid in got: src.setdefault(pid, []).append(name)
                if f'data-page="{sp + 1}"' not in v: break
    rows = [(i, t, '; '.join(dict.fromkeys(src.get(i, []))), u) for i, t, _, u in rows]
    finish('KATTIS', rows, fails, f'open.kattis.com /problems pages; sources from {nsrc} problem-source pages')

def LIGHTOJ():
    s = get('https://lightoj.com/problems/category')
    cats = sorted(set(re.findall(r'href="/problems/category/([a-z0-9-]+)"', s)))
    rows, d = [], {}
    for c in cats:
        t = get('https://lightoj.com/problems/category/' + c, gap=1.5)
        if t is None: continue
        for m in re.finditer(r'problemTitleStr:"((?:[^"\\]|\\.)*)",problemHandleStr:"([^"]+)",oldIdStr:("[^"]*"|[a-z]\b)', t):
            title = m[1].encode().decode('unicode_escape', 'ignore') if '\\u' in m[1] else m[1]
            h = m[2]
            old = m[3].strip('"') if m[3].startswith('"') else ''
            e = d.setdefault(h, [old, title, []]); e[2].append(c)
    rows = [((v[0] or h), v[1], ', '.join(v[2]), 'https://lightoj.com/problem/' + h) for h, v in d.items()]
    finish('LIGHTOJ', rows, [], f'lightoj category pages ({len(cats)} categories) as tags; id is the old LOJ number where given else handle')

def CSES():
    u = 'https://cses.fi/problemset/list/'; s = get(u)
    rows = []
    for sec, body in re.findall(r'<h2>(.*?)</h2>\s*<ul class="task-list">(.*?)</ul>', s, re.S):
        for i, t in re.findall(r'<a href="/problemset/task/(\d+)">(.*?)</a>', body):
            rows.append((i, C(t), C(sec), 'https://cses.fi/problemset/task/' + i))
    finish('CSES', rows, [], 'cses.fi/problemset/list, section as tag')

def INFOARENA():
    def parse(s, u):
        return [(m[1], C(m[2]), ' | '.join(x for x in (C(m[3]), C(m[4])) if x), 'https://www.infoarena.ro/problema/' + m[1])
                for m in re.findall(r'<td class="number">(\d+)</td><td class="task"><span[^>]*><a href="/problema/([^"]+)">(.*?)</a></span></td><td class="author">(.*?)</td><td class="source">(.*?)</td>', s, re.S)]
    rows, fails = paged('https://www.infoarena.ro/arhiva?display_entries=100&first_entry={}', 0, 100, parse, stop=100)
    finish('INFOARENA', rows, fails, 'infoarena /arhiva pages (author | source)')

def IPSC():
    u = 'https://ipsc.ksp.sk/archive'; s = get(u)
    rows = []
    for m in re.finditer(r'<td><a href="/(\d{4})/([a-z]+)/problems/([a-z0-9_]+)\.html">(.*?)</a></td>\s*<td>\s*(?:<div class="summary">(.*?)</div>)?', s, re.S):
        rows.append((f'{m[1]}-{m[2]}-{m[3]}', C(m[4]), f'IPSC {m[1]} {m[2]}' + (': ' + C(m[5]) if m[5] else ''), f'https://ipsc.ksp.sk/{m[1]}/{m[2]}/problems/{m[3]}.html'))
    finish('IPSC', rows, [], 'ipsc.ksp.sk/archive, year/round and one-line summary')

def ALGOSPOT():
    def parse(s, u):
        return [(m[0], C(m[1]), '', 'https://algospot.com/judge/problem/read/' + m[0])
                for m in re.findall(r'<td class="name">\s*<a href="/judge/problem/read/([^"]+)">(.*?)</a>', s, re.S)]
    rows, fails = paged('https://algospot.com/judge/problem/list/{}', 1, 1, parse, stop=60)
    finish('ALGOSPOT', rows, fails, 'algospot problem list pages')

def OPENJUDGE():
    def parse(s, u):
        return [(m[0], C(m[1]), 'bailian', 'http://bailian.openjudge.cn/practice/' + m[0] + '/')
                for m in re.findall(r'<td class="title"><a href="/practice/(\d+)/">(.*?)</a>', s)]
    rows, fails = paged('http://bailian.openjudge.cn/practice/?page={}', 1, 1, parse, stop=100)
    home = 'http://noi.openjudge.cn/'; h = get(home); nch = 0
    for cu, cname in [(u, t) for u, t in fx.anchors(h or '', home) if re.search(r'/ch\d+/$', u)]:
        t = get(cu, gap=1); nch += 1
        if not t: fails.append(f'{cu}: {fx.err(cu)}'); continue
        for u, a in fx.anchors(t, cu):
            m = re.search(r'/(ch\d+)/(\w+)/$', u)
            if m and a and a != m[2]: rows.append((f'noi/{m[1]}/{m[2]}', a, f'NOI question bank {cname}', u))
    finish('OPENJUDGE', rows, fails, f'bailian.openjudge.cn practice pages plus the noi.openjudge.cn question bank ({nch} chapters, chapter as tag)')

def ACMP():
    def parse(s, u):
        return [(m[0], C(m[1]), C(m[2]), 'https://acmp.ru/index.asp?main=task&id_task=' + str(int(m[0])))
                for m in re.findall(r'<td align=center>(\d{4})</td>\s*<td>\s*<a href=\?main=task&id_task=\d+>(.*?)</a>\s*</td>\s*<td align=center>(.*?)</td>', s, re.S)]
    rows, fails = paged('https://acmp.ru/index.asp?main=tasks&str=%20&page={}&id_type=0', 0, 1, parse, stop=60)
    have = {int(r[0]) for r in rows}
    allt = C(get('https://acmp.ru/index.asp?main=alltasks') or '')
    for n, t in re.findall(r'Задача №(\d+)\s+(.*?)\s+\(Время:', allt):
        if int(n) not in have:
            have.add(int(n)); rows.append((f'{int(n):04d}', t, '', f'https://acmp.ru/index.asp?main=task&id_task={n}'))
    finish('ACMP', rows, fails, 'acmp.ru task list pages 0001-1000 (topic as tag); task pages past 1000 (e.g. id_task=1001) exist outside the public list and are not indexed')

def EOLYMP():
    def parse(s, u):
        out = []
        for m in re.finditer(r'href="/problems/(\d+)">(.*?)<span[^>]*>#<!-- -->\d+</span></a><p[^>]*>(.*?)</p>', s, re.S):
            tags = ', '.join(C(t) for t in re.findall(r'href="/topics/[^"]+">(.*?)</a>', m[3]))
            out.append((m[1], C(m[2]), tags, 'https://eolymp.com/en/problems/' + m[1]))
        return out
    rows, fails = paged('https://eolymp.com/en/problems?page={}', 1, 1, parse, stop=500, empty_stop=2)
    finish('EOLYMP', rows, fails, 'eolymp.com/en/problems pages, topics as tags')

def CODECHEF():
    rows, fails, p = [], [], 0
    while p < 100:
        u = f'https://www.codechef.com/api/list/problems?page={p}&limit=1000&sort_by=difficulty_rating&sort_order=asc'
        s = get(u, gap=2)
        if s is None: fails.append(fx.err(u)); break
        d = json.loads(s)['data']
        if not d: break
        for o in d:
            rows.append((o['code'], o['name'], (o.get('contest_code') or '') + (f" rating {o['difficulty_rating']}" if o.get('difficulty_rating') not in (None, '-1') else ''), 'https://www.codechef.com/problems/' + o['code']))
        p += 1
    finish('CODECHEF', rows, fails, 'codechef.com/api/list/problems (practice list; contest code and difficulty, no tags)')

def HACKERRANK():
    rows, fails = [], []
    for tr in ('algorithms', 'data-structures', 'mathematics'):
        off = 0
        while off < 3000:
            u = f'https://www.hackerrank.com/rest/contests/master/tracks/{tr}/challenges?offset={off}&limit=50'
            s = get(u, gap=1.5)
            if s is None: fails.append(fx.err(u)); break
            d = json.loads(s); ms = d.get('models') or []
            for m in ms:
                t = m.get('track') or {}
                rows.append((m['slug'], m['name'], f"{tr}/{t.get('name','')}: " + ', '.join(m.get('tag_names') or []), 'https://www.hackerrank.com/challenges/' + m['slug']))
            off += 50
            if off >= d.get('total', 0) or not ms: break
    finish('HACKERRANK', rows, fails, 'hackerrank REST tracks algorithms, data-structures, mathematics (subdomain and tags)')

def PE():
    rows, fails = [], []
    for p in range(1, 40):
        u = f'https://projecteuler.net/archives;page={p}'
        s = get(u, gap=1.5)
        if s is None: fails.append(fx.err(u)); break
        got = [(h.split('problem=')[1], t, '', h) for h, t in fx.anchors(s, 'https://projecteuler.net/') if re.search(r'/problem=\d+$', h)]
        if not got: break
        rows += got
    pj = get('https://raw.githubusercontent.com/b0o/project-euler-categorized/HEAD/problems.json')
    cat = json.loads(pj)['problem_tags'] if pj else {}
    rows = [(i, t, ', '.join(dict.fromkeys(cat.get(i, []))), u) for i, t, _, u in rows]
    finish('PE', rows, fails, f'projecteuler.net archives pages; tags from b0o/project-euler-categorized problems.json for {len(cat)} problems')

def SZKOPUL():
    def parse(s, u):
        out = []
        for m in re.finditer(r'<tr>\s*<td>([^<]*)</td>\s*<td>\s*<a href="(/problemset/problem/[^"/]+/site/)\s*">(.*?)</a>\s*</td>\s*<td>(.*?)</td>', s, re.S):
            tags = ', '.join(dict.fromkeys(a or b for a, b in re.findall(r'<a title="([^"]*)"[^>]*>(.*?)</a>', m[4])))
            out.append((m[1].strip() or m[2], C(m[3]), tags, 'https://szkopul.edu.pl' + m[2]))
        return out
    rows, fails = paged('https://szkopul.edu.pl/problemset/?page={}', 1, 1, parse, stop=400)
    finish('SZKOPUL', rows, fails, 'szkopul.edu.pl problemset pages (POI and camps), algorithm and difficulty tags')

def OITED():
    rows = []
    u = 'https://archive.org/advancedsearch.php?q=identifier%3Aoi-ted%2A&fl%5B%5D=identifier&fl%5B%5D=title&rows=200&output=json'
    s = get(u, gap=2)
    ids = ['oi-ted-ioi-archive']
    if s:
        ids = sorted(set(ids + [d['identifier'] for d in json.loads(s)['response']['docs']]))
    for it in ids:
        t = get(f'https://archive.org/metadata/{it}', gap=2)
        if not t: continue
        for f in json.loads(t).get('files', []):
            n = f['name']
            if n.startswith(it): continue
            rows.append((f'{it}/{n}', n.rsplit('/', 1)[-1], n.split('/')[0], f'https://archive.org/download/{it}/{urllib.parse.quote(n)}'))
    finish('OITED', rows, [], f'archive.org items {", ".join(ids)}: file list (per-contest archives, no task names)')

def UOI():
    u = 'https://archive.uoi.ua/oi/'; s = get(u)
    rows, sec = [], ''
    hdr = []
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>|<tr[^>]*>(.*?)</tr>', s, re.S):
        if m[1]: sec = C(m[1]); continue
        cells = re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', m[2], re.S)
        if cells and '<a' not in m[2]: hdr = [C(c) for c in cells]; continue
        if not cells: continue
        year = C(cells[0])
        for j, c in enumerate(cells[1:], 1):
            for h, t in fx.anchors(c, u):
                lab = hdr[j] if j < len(hdr) else t
                rows.append((f'{sec} {year} {lab}', f'{sec} {year} {lab}', sec, h))
    finish('UOI', rows, [], 'archive.uoi.ua/oi link table (EJOI, EGOI, CEOI and others: day statements, results, solutions)')

def ACWING():
    s = get('https://www.acwing.com/problem/')
    fx.manifest('ACWING', '', 0, 'unavailable', 'acwing.com/problem/ answers HTTP 403 on 2026-12-11 (statements need a login per keys.txt); not bypassed')
    print('ACWING unavailable')

def KILONOVA():
    rows, fails, off = [], [], 0
    while off < 20000:
        u = 'https://kilonova.ro/api/problem/search'; d = json.dumps({'offset': off, 'limit': 50})
        t = get(u, data=d, headers=['Content-Type: application/json'], gap=1.5)
        if t is None: fails.append(fx.err(u, d)); break
        dd = json.loads(t)['data']; ps = dd.get('problems') or []
        for o in ps:
            tags = [g['name'] for g in (o.get('tags') or []) if g.get('type') != 'author']
            rows.append((str(o['id']), o['name'], ' | '.join(x for x in (o.get('source_credits') or '', ', '.join(tags)) if x), f"https://kilonova.ro/problems/{o['id']}"))
        off += 50
        if not ps or off >= dd.get('count', 0): break
    finish('KILONOVA', rows, fails, 'kilonova.ro /api/problem/search (source credits and non-author tags)')

def CSACADEMY():
    st = json.loads(get('https://csacademy.com/contest/archive/', headers=['X-Requested-With: XMLHttpRequest']))['state']
    cn = {c['id']: c.get('longName') or c['name'] for c in st['Contest']}
    rows = [(t['name'], t.get('longName') or t['name'], cn.get(t.get('originalContestId'), ''), 'https://csacademy.com/contest/archive/task/' + t['name'] + '/')
            for t in st['contesttask']]
    finish('CSACADEMY', rows, [], 'csacademy.com/contest/archive state JSON (archive tasks, original contest when known)')

def ALGOIS():
    rows, fails, q, seen, n = [], [], ['https://archive.algo.is/'], set(), 0
    while q and n < 900:
        u = q.pop(0)
        if u in seen: continue
        seen.add(u); s = get(u, gap=1); n += 1
        if s is None: fails.append(f'{u}: {fx.err(u)}'); continue
        for h, t in fx.anchors(s, u):
            if not h.startswith(u) or h == u or t == '../': continue
            if h.endswith('/'): q.append(h)
            else:
                rel = h[len('https://archive.algo.is/'):]
                rows.append((urllib.parse.unquote(rel), urllib.parse.unquote(rel.rsplit('/', 1)[-1]), urllib.parse.unquote(rel.split('/')[0]), h))
    note = f'archive.algo.is directory crawl ({n} index pages)' + (f', {len(q)} directories left unvisited at the cap' if q else '')
    f, k = fx.write_tsv('ALGOIS', rows)
    fx.manifest('ALGOIS', f, k, 'partial' if q or fails else 'ok', note + ('; failed: ' + '; '.join(fails[:2]) if fails else ''))
    print('ALGOIS', k, note)

def TLX():
    rows, fails, pg, sets, arch = [], [], 1, [], {}
    while pg < 100:
        u = f'https://api.tlx.toki.id/v2/problemsets?page={pg}'
        t = get(u, gap=1)
        if t is None: fails.append(fx.err(u)); break
        d = json.loads(t); arch.update(d.get('archiveSlugsMap') or {})
        page = d['data']['page']
        if not page: break
        sets += page; pg += 1
        if len(sets) >= d['data']['totalCount']: break
    for ps in sets:
        u = f"https://api.tlx.toki.id/v2/problemsets/{ps['jid']}/problems"
        t = get(u, gap=1)
        if t is None: fails.append(fx.err(u)); continue
        d = json.loads(t); pm = d.get('problemsMap') or {}; mm = d.get('problemMetadatasMap') or {}
        for it in d['data']:
            p = pm.get(it['problemJid'], {}); tl = p.get('titlesByLanguage') or {}
            title = tl.get('en') or tl.get(p.get('defaultLanguage')) or next(iter(tl.values()), '')
            tags = ', '.join(mm.get(it['problemJid'], {}).get('tags') or [])
            src = f"{arch.get(ps.get('archiveJid'), '')}: {ps['name']}" + (f' | {tags}' if tags else '')
            rows.append((f"{ps['slug']}/{it['alias']}", title, src, f"https://tlx.toki.id/problems/{ps['slug']}/{it['alias']}"))
    finish('TLX', rows, fails, f'api.tlx.toki.id problemsets ({len(sets)}) and their problems; archive (osn, icpc, troc ...) and problemset as source, tags when given')

def YANDEX():
    s = get('https://yandex.com/cup/algorithm/archive')
    rows = []
    for m in re.finditer(r'\{"title":"([^"]+)","tasks":\[(.*?)\]', s):
        for t in re.finditer(r'"text":"([^"]*)","url":"([^"]+)"', m[2]):
            rows.append((f'{m[1]} {t[1]}', f'Yandex Cup algorithm {m[1]} {t[1]}', 'Yandex Cup', t[2]))
    f, n = fx.write_tsv('YANDEX', rows)
    fx.manifest('YANDEX', f, n, 'partial', 'yandex.com/cup/algorithm/archive: rounds only (year, round, Yandex Contest link); problem titles sit behind Yandex Contest pages, not crawled')
    print('YANDEX', n)

def ICPC():
    u = 'http://seusa.vanb.org/finals_archive/'; s = get(u)
    rows = []
    for m in re.finditer(r'<tr>\s*<td>Problem ([A-Z0-9]+)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', s, re.S):
        yr = re.sub(r'.*?(\d{4}).*', r'\1', C(m[3]))
        a = re.search(r'href="([^"]+)"', m[2])
        rows.append((f'WF{yr}-{m[1]}', C(m[2]), f'ICPC World Finals {C(m[3])}, {C(m[4])}', urllib.parse.urljoin(u, a[1]) if a else u))
    finish('ICPC', rows, [], 'seusa.vanb.org/finals_archive World Finals problem index (regionals: see KATTIS, CF Gym, QOJ)')

def COCI():
    s = get('https://hsin.hr/coci/')
    seasons = [h for h, t in fx.anchors(s, 'https://hsin.hr/coci/') if '/coci/archive/' in h]
    rows = []
    for su in seasons:
        t = get(su, gap=1)
        if t is None: continue
        season = su.rstrip('/').rsplit('/', 1)[-1].replace('_', '-')
        for h, a in fx.anchors(t, su):
            if re.search(r'tasks|\.pdf$', h, re.I) and h.startswith('https://hsin.hr'):
                name = urllib.parse.unquote(h.rsplit('/', 1)[-1])
                rows.append((f'COCI {season} {name}', f'COCI {season} {a or name}', 'hsin.hr archive', h))
    # problem titles from already indexed judges (DMOJ codes coci*, oj.uz COCI*)
    for k, pat in (('DMOJ', r'^coci'), ('OJUZ', r'^COCI')):
        fn = f'{fx.DATA}/judges/{k}.tsv'
        if os.path.exists(fn):
            for line in open(fn, encoding='utf-8'):
                c = line.rstrip('\n').split('\t')
                if re.match(pat, c[0]): rows.append((c[0], c[1], f'{k}: {c[2]}', c[3]))
    finish('COCI', rows, [], f'hsin.hr/coci season archives ({len(seasons)}: task PDF links) plus COCI problems already on DMOJ and oj.uz')

def EGOI():
    rows, fails = [], []
    for y in (2023, 2024, 2025):
        u = f"https://open.kattis.com/problem-sources/European%20Girls'%20Olympiad%20in%20Informatics%20{y}"
        s = get(u, gap=1.5)
        if s is None: fails.append(fx.err(u)); continue
        for m in re.finditer(r'<a href="/problems/([a-z0-9]+)"\s*>(.*?)</a>', s, re.S):
            rows.append((m[1], C(m[2]), f'EGOI {y} (Kattis)', 'https://open.kattis.com/problems/' + m[1]))
    fn = f'{fx.DATA}/judges/UOI.tsv'
    if os.path.exists(fn):
        for line in open(fn, encoding='utf-8'):
            c = line.rstrip('\n').split('\t')
            if 'Girls' in c[0]: rows.append(tuple(c))
    finish('EGOI', rows, fails, "Kattis problem sources EGOI 2023-2025 plus archive.uoi.ua EGOI rows; 2022 Gym 104229 not read (Codeforces pages refuse tools)")

def OLYMPIADS():
    u = 'https://usaco.guide/general/olympiads'; s = get(u)
    rows = []
    body = s[s.find('<h1'):] if '<h1' in s else s
    for h, t in fx.anchors(body, u):
        if t and not h.startswith('https://usaco.guide') and not h.startswith('https://github.com/cpinitiative'):
            rows.append((t, t, 'USACO Guide olympiads list', h))
    r = 'https://neerc.ifmo.ru/school/archive/'; t = get(r, gap=1)
    if t:
        for h, a in fx.anchors(t, r):
            if '/school/archive/' in h and a: rows.append((f'ROI {a}', f'Russian olympiad archive {a}', 'neerc.ifmo.ru/school/archive', h))
    finish('OLYMPIADS', rows, [], 'usaco.guide/general/olympiads outbound links (olympiad sites and archives) plus neerc.ifmo.ru/school/archive index; olympiad-level entries, not problems')

def MENDO():
    rows, d = [], {}
    pages = [(f'https://mendo.mk/Training.do?cid={c}', f'Training cid={c}') for c in range(1, 11)]
    s = get('https://mendo.mk/Competitions.do')
    if s: pages += [(h, t) for h, t in fx.anchors(s, 'https://mendo.mk/') if 'User_Competition.do?id=' in h and t]
    seen = set()
    for u, lab in pages:
        if u in seen: continue
        seen.add(u); t = get(u, gap=1)
        if not t: continue
        for h, a in fx.anchors(t, 'https://mendo.mk/'):
            m = re.search(r'/Task\.do\?id=(\d+)$', h)
            if m and a:
                e = d.setdefault(m[1], [a, []]); e[1].append(lab)
    rows = [(i, v[0], ', '.join(dict.fromkeys(v[1])), f'https://mendo.mk/Task.do?id={i}') for i, v in sorted(d.items(), key=lambda x: int(x[0]))]
    finish('MENDO', rows, [], f'mendo.mk training sections and {len(seen)} competition pages; competition or section as source')

def OLINFO():
    def parse(s, u):
        out = []
        for h, a in fx.anchors(s, 'https://training.olinfo.it/'):
            m = re.match(r'https://training\.olinfo\.it/task/([^/?#]+)$', h)
            if m and a: out.append((m[1], a, '', h))
        return out
    rows, fails = paged('https://training.olinfo.it/tasks/{}', 1, 1, parse, stop=200, gap=2)
    finish('OLINFO', rows, fails, 'training.olinfo.it /tasks pages (Italian olympiad training)')

def OMEGAUP():
    rows, fails, pg = [], [], 1
    while pg < 200:
        u = f'https://omegaup.com/api/problem/list/?page={pg}&rowcount=100'
        t = get(u, gap=3)
        if t is None: fails.append(fx.err(u)); break
        d = json.loads(t); rs = d.get('results') or []
        for o in rs:
            tags = ', '.join(g['name'] for g in (o.get('tags') or []) if isinstance(g, dict) and g.get('source') != 'owner') if o.get('tags') else ''
            rows.append((o['alias'], o['title'], tags, f"https://omegaup.com/arena/problem/{o['alias']}/"))
        if not rs or len(rows) >= d.get('total', 0): break
        pg += 1
    finish('OMEGAUP', rows, fails, 'omegaup.com /api/problem/list, 100 per page at a 3 s gap: the API answered HTTP 429 (rate limit) from page 6 on and to a 1000-row page 15 s later, so only the first 500 of its 11702 public problems are indexed')

def MCCME():
    home = 'https://informatics.msk.ru/'
    s = get(home)
    courses = [(h, t) for h, t in fx.anchors(s, home) if '/course/view.php?id=' in h and t]
    d, n = {}, 0
    for h, t in courses:
        c = get(h, gap=1.5); n += 1
        if not c: continue
        for u, a in fx.anchors(c, h):
            m = re.search(r'/mod/statements/view\.php\?(?:id=\d+&(?:amp;)?)?chapterid=(\d+)', u) or re.search(r'/mod/statements/view\.php\?id=(\d+)', u)
            if m and a:
                e = d.setdefault(u, [a, []]); e[1].append(t)
    rows = [(re.sub(r'.*\?', '', u), v[0], ', '.join(dict.fromkeys(v[1])), u) for u, v in d.items()]
    finish('MCCME', rows, [], f'informatics.msk.ru course pages ({n} courses from the front page): statement links with course as topic')

def A2OJ():
    es = 'https://earthshakira.github.io/a2oj-clientside/server/'; nb = 'https://a2oj.netlify.app/'
    pages = []
    for idx, kind in ((es + 'Ladders.html', 'ladder'), (es + 'Categories.html', 'category'), (nb + 'ladders', 'ladder'), (nb + 'categories', 'category')):
        t = get(idx) or ''
        pages += [(h, a, kind) for h, a in fx.anchors(t, idx)
                  if a and (re.search(r'/server/(Ladder|Category)\d+\.html$', h) or h.startswith(nb) and h.rstrip('/') not in (nb + 'ladders', nb + 'categories', nb + 'dsa_interview', nb + 'codeforces', nb.rstrip('/')))]
    d, seen, dead = {}, set(), 0
    for h, a, kind in pages:
        if h in seen: continue
        seen.add(h); t = get(urllib.parse.quote(h, safe=':/?=&%'), gap=1)
        if t is None: dead += 1; continue
        for u, name in fx.anchors(t, h):
            if 'a2oj' in u or 'earthshakira' in u or not name or u.startswith('mailto:') or not re.match(r'https?://', u): continue
            e = d.setdefault(u, [name, []]); e[1].append(f'{kind}: {a}')
    rows = [(u.split('://', 1)[-1], v[0], '; '.join(dict.fromkeys(v[1])), u) for u, v in d.items()]
    finish('A2OJ', rows, [], f'A2OJ ladders and categories from the earthshakira a2oj-clientside mirror and a2oj.netlify.app ({len(seen)} pages, {dead} dead links on the mirrors); id is the judge URL (Codeforces, SPOJ, UVa, Timus, Live Archive ...), tags list ladders and categories')

def NERC():
    idx = 'https://nerc.itmo.ru/archive/index.html'; s = get(idx) or ''
    years = sorted(set(h for h, a in fx.anchors(s, idx) if re.search(r'/archive/\d{4}\.html$', h)))
    rows, n = [], 0
    for yu in years:
        y = re.search(r'(\d{4})', yu)[1]; t = get(yu, gap=1) or ''
        for su in sorted(set(h for h, a in fx.anchors(t, yu) if h.startswith(f'https://nerc.itmo.ru/archive/{y}/') and h.endswith('standings.html'))):
            v = get(su, gap=1); n += 1
            if not v: continue
            part = su[len(f'https://nerc.itmo.ru/archive/{y}/'):-len('standings.html')].strip('/') or 'NERC'
            for title, letter in re.findall(r'<th[^>]*title="([^"]+)"[^>]*>\s*([A-Z0-9]{1,2})\s*<', v):
                rows.append((f'{y}-{part}-{letter}', html.unescape(title), f'NEERC/NERC {y} {part}', su))
    finish('NERC', rows, [], f'nerc.itmo.ru archive: problem titles from the column headers of {n} standings pages over {len(years)} years (main contest and subregionals); St. Petersburg training camps not crawled')

def PA():
    rows, got = [], []
    for y in range(2009, 2027):
        for c in (f'pa-{y}-1', f'pa-{y}'):
            t = get(f'https://sio2.mimuw.edu.pl/c/{c}/p/', gap=1.5)
            if t is not None: break
        if t is None: continue
        got.append(y)
        for m in re.finditer(r'<tr id="([^"]+)">\s*<td>[^<]*</td>\s*<td>\s*<a href="(/c/pa-\d+(?:-1)?/p/[^"]+/)">(.*?)</a>', t, re.S):
            rows.append((f'pa{y}-{m[1]}', C(m[3]), f'Potyczki Algorytmiczne {y}', 'https://sio2.mimuw.edu.pl' + m[2]))
    finish('PA', rows, [], f'sio2.mimuw.edu.pl problem lists of contests pa-YYYY-1 or pa-YYYY found for {", ".join(map(str, got))}; years 2009-2026 not listed answer 404 under both names (2023 among them); title brackets give the division')

def LIT():
    idx = 'https://lit.lhsmathcs.org/archive'; s = get(idx) or ''
    rows = []
    for h, a in fx.anchors(s, idx):
        m = re.search(r'/archive/(\d{4})/problems$', h)
        if m:
            t = get(h, gap=1) or ''
            for u, name in fx.anchors(t, h):
                if re.search(r'/archive/\d{4}/problems?/[^/]+$', u) and name:
                    rows.append((u.rsplit('/', 1)[-1] + '-' + m[1], name, f'LIT {m[1]} Standard Round', u))
        if re.search(r'/archive/\d{4}/|codeforces\.com/gym|ctftime', h):
            y = re.search(r'(\d{4})', h)
            rows.append((h, f'LIT {y[1] if y else ""} {a}'.replace('  ', ' '), 'LIT archive link', h))
    f, n = fx.write_tsv('LIT', rows)
    fx.manifest('LIT', f, n, 'partial', 'lit.lhsmathcs.org/archive: round-level rows (results, problems, editorial, Codeforces Gym and CTFtime links); the /archive/YYYY/problems pages answer 404 and Gym pages refuse tools, so no problem titles')
    print('LIT', n)

def PROBCLASS():
    u = 'https://problemclassifier.appspot.com/'; s = get(u)
    rows = [(code, code, C(kw), url)
            for url, code, kw in re.findall(r'<a href="(https?://www\.spoj\.com/problems/([A-Z0-9_]+))">[^<]*</a>\s*</td>\s*<td>(.*?)</td>', s, re.S)]
    finish('PROBCLASS', rows, [], 'problemclassifier.appspot.com: SPOJ problem codes with their keyword classification (titles are the codes)')

def CALICO():
    repos = [r for r in (fx.gh('orgs/calico-team/repos?per_page=100', '.[].name') or '').split() if re.match(r'(calico|calsuco)-', r) and 'submissions' not in r]
    rows, fails = [], []
    for r in sorted(repos):
        paths, _ = fx.tree('calico-team/' + r)
        if paths is None: fails.append(r); continue
        dirs = sorted(set(p.split('/')[0] for p in paths if '/' in p and re.search(r'/(make_data\.py|check|README\.md|statement[^/]*|problem\.(md|tex|pdf))$', p) and not p.startswith(('.', 'scripts/', 'templates/', 'template/', 'lib/'))))
        for d in dirs:
            title = d
            if f'{d}/README.md' in paths:
                t = get(f'https://raw.githubusercontent.com/calico-team/{r}/HEAD/{urllib.parse.quote(d)}/README.md', gap=0.5) or ''
                m = re.search(r'^#+\s*(.+)$', t, re.M)
                if m: title = m[1].strip()
            rows.append((f'{r}/{d}', title, f'CALICO {r}', f'https://github.com/calico-team/{r}/tree/HEAD/{urllib.parse.quote(d)}'))
    finish('CALICO', rows, fails, f'GitHub calico-team contest repositories ({len(repos)}): one row per problem folder, title from its README heading when present')

def TEAMSCODE():
    idx = 'https://teamscode.org/contests'; s = get(idx) or ''
    rows = []
    for h, a in fx.anchors(s, idx):
        if not re.match(r'https://teamscode\.org/contests/[^/#]+$', h): continue
        name = re.sub(r'^Past\s+(Youtube Live\s+)?', '', a)
        rows.append((h.rsplit('/', 1)[-1], name, 'TeamsCode contest', h))
        t = get(h, gap=1) or ''
        for u, lab in fx.anchors(t, h):
            if lab in ('Problem Set', 'CodeForces Gym', 'Editorial') or 'github.com' in u and 'teamscode' not in u.lower():
                rows.append((h.rsplit('/', 1)[-1] + ' ' + lab, f'{name}: {lab}', 'TeamsCode contest link (Codeforces Gym pages refuse tools)', u))
    f, n = fx.write_tsv('TEAMSCODE', rows)
    fx.manifest('TEAMSCODE', f, n, 'partial', 'teamscode.org/contests: contest-level rows with their problem-set, Gym and editorial links; problem titles live on Codeforces Gym, which refuses tools')
    print('TEAMSCODE', n)

def CEREALCODES():
    idx = 'https://cerealcodes.org/past'; s = get(idx) or ''
    rows = []
    for h, a in fx.anchors(s, idx):
        if re.match(r'https://cerealcodes\.org/past/\w+$', h):
            t = get(h, gap=1) or ''
            for u, lab in fx.anchors(t, h):
                if 'codeforces.com' in u:
                    rows.append((h.rsplit('/', 1)[-1], f'CerealCodes {h.rsplit("/", 1)[-1]}: {lab}', 'CerealCodes contest (problems on a Codeforces group, which refuses tools)', u))
    f, n = fx.write_tsv('CEREALCODES', rows)
    fx.manifest('CEREALCODES', f, n, 'partial', 'cerealcodes.org/past: one row per past contest with its Codeforces group problem-set link; problem titles not readable')
    print('CEREALCODES', n)

def DOJ():
    rows, fails, cur, n = [], [], None, 0
    while n < 500:
        u = 'https://doj.kr/api/v1/problems?limit=100' + (f'&cursor={cur}' if cur else '')
        t = get(u, gap=1); n += 1
        if t is None: fails.append(fx.err(u)); break
        d = json.loads(t)
        for o in d.get('problems') or []:
            ti = o.get('titles') or {}
            rows.append((str(o['displayId']), ti.get('en') or ti.get('ko') or next(iter(ti.values()), o.get('slug', '')),
                         ', '.join(o.get('tags') or []) + (f" | ko: {ti['ko']}" if ti.get('en') and ti.get('ko') else ''), f"https://doj.kr/ko/problems/{o['displayId']}"))
        cur = d.get('nextCursor')
        if not cur: break
    finish('DOJ', rows, fails, 'doj.kr public API v1 /problems (English title when given, tags, Korean title)')

def ACMU():
    def parse(s, u):
        return [(m[0], C(m[1]), C(m[2]), 'https://acmu.ru/index.asp?main=task&id_task=' + str(int(m[0])))
                for m in re.findall(r'<td align=center>(\d{4})</td>\s*<td>\s*<a href=\?main=task&id_task=\d+>(.*?)</a>\s*</td>\s*<td align=center>(.*?)</td>', s, re.S)]
    rows, fails = paged('https://acmu.ru/index.asp?main=tasks&str=%20&page={}&id_type=0', 0, 1, parse, stop=60)
    finish('ACMU', rows, fails, 'acmu.ru task list pages, topic as tag: the list is identical to acmp.ru (same 1000 tasks and titles; acmu.ru serves the same task base); the Yugra olympiad archive page /asp/champ lists no tasks to tools')

def CYF():
    idx = 'https://contest.yandex.ru/CYF/archive/'; s = get(idx) or ''
    cs = [(h, a) for h, a in fx.anchors(s, idx) if re.search(r'/CYF/contest/\d+/standings', h)]
    rows, fails = [], []
    for h, a in cs:
        t = get(h, gap=1)
        if t is None: fails.append(h); continue
        cid = re.search(r'/contest/(\d+)/', h)[1]
        for title, letter in re.findall(r'standings-cell__problem-title"><span[^>]*title="([^"]*)">([^<]+)</span>', t):
            rows.append((f'{cid}-{letter}', html.unescape(title), a, h.replace('/standings', f'/problems/{letter}/')))
    finish('CYF', rows, fails[:3], f'contest.yandex.ru/CYF/archive: problem titles from the standings headers of the {len(cs)} contests the archive page lists (КЮП trainings, Belarusian olympiad mirrors); contest name as source')

def KEP():
    rows, fails, pg = [], [], 1
    while pg < 300:
        u = f'https://kep.uz/api/problems/?page={pg}&pageSize=50'
        t = get(u, gap=1)
        if t is None: fails.append(fx.err(u)); break
        d = json.loads(t)
        for o in d.get('data') or []:
            rows.append((str(o['id']), o['title'], ', '.join(g['name'] for g in o.get('tags') or []) + (f" | rating {o['problemRating']}" if o.get('problemRating') else ''), f"https://kep.uz/practice/problems/problem/{o['id']}"))
        if pg >= d.get('pagesCount', 0): break
        pg += 1
    finish('KEP', rows, fails, 'kep.uz /api/problems (JSON, 50 per page): title, tags, rating')

def DRAGONBYTE():
    u = 'https://wincentdragonbyte.com/archive'; s = get(u)
    rows = []
    rnd = ''
    for m in re.finditer(r'Contest:\s*(\w+)|Problem ([A-Z0-9]+):\s*([^<]+?)\s*<', s):
        if m[1]: rnd = m[1]; continue
        rows.append((f'{rnd}-{m[2]}', C(m[3]), f'Wincent DragonByte {rnd}', f'https://wincentdragonbyte.com/archive/{rnd}/{m[2]}/statement'))
    finish('DRAGONBYTE', rows, [], 'wincentdragonbyte.com/archive: problem headings with statement links per round')

def SAMCODING():
    def parse(s, u):
        d = {}
        for h, a in fx.anchors(s, 'https://samcoding.uz/'):
            m = re.match(r'https://samcoding\.uz/problems/(\d+)/(\w+)$', h)
            if m and a and a != m[1] + m[2]: d[f'{m[1]}{m[2]}'] = (f'{m[1]}{m[2]}', a, '', h)
        return list(d.values())
    rows, fails = paged('https://samcoding.uz/problems?page={}', 1, 1, parse, stop=100)
    finish('SAMCODING', rows, fails, 'samcoding.uz /problems pages (Uzbek titles)')

BUILD = {f.__name__: f for f in (DMOJ, TIMUS, OJUZ, TIOJ, TOPH, KATTIS, LIGHTOJ, CSES, INFOARENA, IPSC, ALGOSPOT,
                                  OPENJUDGE, ACMP, EOLYMP, CODECHEF, HACKERRANK, PE, SZKOPUL, OITED, UOI, ACWING,
                                  KILONOVA, CSACADEMY, ALGOIS, TLX, YANDEX, ICPC, COCI, EGOI, OLYMPIADS, MENDO, OLINFO,
                                  OMEGAUP, MCCME, A2OJ, NERC, PA, LIT, PROBCLASS, CALICO, TEAMSCODE, CEREALCODES, DOJ,
                                  ACMU, CYF, KEP, DRAGONBYTE, SAMCODING)}
