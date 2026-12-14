"""Contest wikis kept in GitHub repositories (OI Wiki, cp-algorithms, USACO Guide, VNOI, CNOI papers); out() writes
every wikis/ file."""
import base64
import json
import re
import urllib.parse
from . import _00_fetch as fx

def content(repo, path):
    s = fx.gh(f'repos/{repo}/contents/{urllib.parse.quote(path)}', '.content')
    return None if s is None else base64.b64decode(s).decode('utf-8', 'replace')

def out(key, lines, status, note):
    open(f'{fx.DATA}/wikis/{key}.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    n = sum(1 for l in lines if l and not l.startswith('# '))
    fx.manifest(key, f'wikis/{key}.txt', n, status, note)

def oi():
    import yaml  # PyYAML, for these two builders alone
    repo = 'OI-wiki/OI-wiki'; paths, _ = fx.tree(repo)
    class L(yaml.SafeLoader): pass
    L.add_multi_constructor('', lambda l, s, n: None)
    nav = yaml.load(content(repo, 'mkdocs.yml'), Loader=L)['nav']
    lines = ['# OI Wiki nav (mkdocs.yml): section > title<TAB>url']
    def walk(x, trail):
        if isinstance(x, list):
            for y in x: walk(y, trail)
        elif isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str):
                    u = 'https://oi-wiki.org/' + re.sub(r'(index)?\.md$', '', v)
                    lines.append(f'{" > ".join(trail + [k])}\t{u}')
                else: walk(v, trail + [k])
    walk(nav, [])
    nn = len(lines) - 1
    lines.append('# OI Wiki docs tree: path<TAB>url')
    for p in paths:
        if p.startswith('docs/') and p.endswith('.md'):
            lines.append(f'{p}\thttps://oi-wiki.org/' + re.sub(r'(index)?\.md$', '', p[5:]))
    out('OI', lines, 'ok', f'{nn} nav titles + docs/*.md paths of OI-wiki/OI-wiki')

def cpa():
    repo = 'cp-algorithms/cp-algorithms'; paths, _ = fx.tree(repo)
    nav = content(repo, 'src/navigation.md')
    lines = ['# cp-algorithms navigation (src/navigation.md): section > title<TAB>url']
    stack = []
    for l in nav.splitlines():
        m = re.match(r'^(\s*)- (.*)$', l)
        if not m: continue
        d = len(m.group(1)) // 4; t = m.group(2).strip()
        stack = stack[:d]
        mm = re.match(r'\[(.*)\]\((.*)\.md\)', t)
        if mm:
            lines.append(f'{" > ".join(stack + [mm.group(1)])}\thttps://cp-algorithms.com/{mm.group(2)}.html')
        else: stack.append(t)
    nn = len(lines) - 1
    lines.append('# cp-algorithms src tree: path<TAB>url')
    for p in paths:
        if p.startswith('src/') and p.endswith('.md'):
            lines.append(f'{p}\thttps://cp-algorithms.com/{p[4:-3]}.html')
    out('CPA', lines, 'ok', f'{nn} navigation titles + src/*.md paths')

def usaco():
    import yaml
    repo = 'cpinitiative/usaco-guide'; paths, _ = fx.tree(repo)
    div = {'1_General': 'general', '2_Bronze': 'bronze', '3_Silver': 'silver', '4_Gold': 'gold', '5_Plat': 'plat', '6_Advanced': 'adv'}
    lines = ['# USACO Guide modules: division > title (id)<TAB>url; problems: P <TAB>name<TAB>source; tags<TAB>url']
    mods = probs = 0; fails = 0
    for p in sorted(x for x in paths if x.startswith('content/')):
        parts = p.split('/')
        if len(parts) != 3: continue
        d = div.get(parts[1], parts[1])
        if p.endswith('.mdx'):
            s = content(repo, p)
            if s is None: fails += 1; continue
            fm = re.search(r'^---\n(.*?)\n---', s, re.S)
            meta = yaml.safe_load(fm.group(1)) if fm else {}
            t = meta.get('title', parts[2]); i = meta.get('id', '')
            lines.append(f'{d} > {t} ({i})\thttps://usaco.guide/{d}/{i}\t{meta.get("description", "")}'.replace('\n', ' '))
            mods += 1
        elif p.endswith('.problems.json'):
            s = content(repo, p)
            if s is None: fails += 1; continue
            try: j = json.loads(s)
            except Exception: fails += 1; continue
            for sec, arr in j.items():
                if not isinstance(arr, list): continue
                for q in arr:
                    if not isinstance(q, dict): continue
                    tags = ','.join(q.get('tags') or [])
                    lines.append(f'P {d}/{parts[2][:-14]}/{sec}\t{q.get("name","")}\t{q.get("source","")}; {q.get("difficulty","")}; {tags}\t{q.get("url","")}')
                    probs += 1
    out('USACO', lines, 'ok' if not fails else 'partial', f'{mods} modules, {probs} problem rows from content/*.problems.json; {fails} fetch failures')

def vnoi():
    repo = 'VNOI-Admin/vnoi_wiki'; paths, _ = fx.tree(repo)
    lines = ['# VNOI wiki: title | path<TAB>url']
    for p in paths:
        if not p.endswith('.md') or p.startswith('uploads'): continue
        t = ''
        if p.startswith(('algo/', 'translate/')):
            s = content(repo, p) or ''
            m = re.search(r'^title:\s*(.+)$', s, re.M) or re.search(r'^#\s+(.+)$', s, re.M)
            t = m.group(1).strip().strip('"\'') if m else ''
        lines.append(f'{t} | {p}\thttps://wiki.vnoi.info/{p[:-3]}')
    out('VNOI', lines, 'ok', 'all .md pages of VNOI-Admin/vnoi_wiki, titles for algo/ and translate/')

def cnoi():
    lines = []
    for repo, pre in [('Fesdrer/NOIpaper', ''), ('OI-wiki/libs', '集训队历年论文'), ('OIerTFX/IOI', '')]:
        paths, _ = fx.tree(repo)
        lines.append(f'# repo https://github.com/{repo} {pre}: path<TAB>url')
        for p in paths:
            if pre and not p.startswith(pre): continue
            lines.append(f'{p}\thttps://github.com/{repo}/blob/HEAD/' + urllib.parse.quote(p))
        rd = content(repo, 'README.md') or ''
        lines.append(f'# README {repo}')
        lines += [f'README: {l.strip()}\thttps://github.com/{repo}' for l in rd.splitlines() if l.strip()]
        if repo == 'OI-wiki/libs':
            ct = content(repo, '集训队历年论文/content.txt') or ''
            lines.append('# 集训队历年论文/content.txt (1999-2009 paper titles)')
            lines += [f'content: {l.strip()}\thttps://github.com/{repo}/blob/HEAD/' + urllib.parse.quote('集训队历年论文/content.txt') for l in ct.splitlines() if '《' in l]
    out('CNOI', lines, 'ok', 'trees and READMEs of Fesdrer/NOIpaper, OI-wiki/libs 集训队历年论文 (with its 1999-2009 content.txt) and OIerTFX/IOI (README lists paper titles from 2013); 1999-2009 titles are also the file names, later years are single collection PDFs')


BUILD = {'OI': oi, 'CPA': cpa, 'USACO': usaco, 'VNOI': vnoi, 'CNOI': cnoi}
