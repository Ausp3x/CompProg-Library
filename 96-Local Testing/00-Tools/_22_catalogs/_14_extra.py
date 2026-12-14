"""Books and notes from PDF outlines (qpdf, pdftotext), course pages, PEGWiki, igor's archive, Saad's repository and
Looking for a Challenge."""
import html
import json
import re
import subprocess
import urllib.parse
from . import _00_fetch as fx
from ._11_wikis import out

def pdf_toc(key, url, label, toc_pages=(1, 12)):
    b = fx.get(url, text=False)
    if b is None:
        fx.manifest(key, '', 0, 'unavailable', f'{url}: {fx.err(url)}'); return
    p = fx.path_for(url)
    if not b.startswith(b'%PDF'):
        fx.manifest(key, '', 0, 'unavailable', f'{url}: not a PDF ({b[:60]!r})'); return
    lines = [f'# {label}: outline entry (page)<TAB>url']
    r = subprocess.run(['qpdf', '--json', '--json-key=outlines', p], capture_output=True, text=True)
    try: ol = json.loads(r.stdout).get('outlines', [])
    except Exception: ol = []
    def walk(xs, d):
        for x in xs:
            t = re.sub(r'\s+', ' ', x.get('title', '')).strip()
            pg = x.get('destpageposfrom1')
            if t: lines.append(f'{"  " * d}{t}{f" (p{pg})" if pg else ""}\t{url}')
            walk(x.get('kids', []), d + 1)
    walk(ol, 0)
    how = f'qpdf outline {len(lines) - 1} entries'
    if len(lines) < 6:
        t = subprocess.run(['pdftotext', '-layout', '-f', str(toc_pages[0]), '-l', str(toc_pages[1]), p, '-'], capture_output=True, text=True).stdout
        for l in t.splitlines():
            m = re.match(r'^\s*((?:\d+(?:\.\d+)*|[A-Z])\.?)?\s*(.+?)\s*(?:\.\s*){2,}\s*(\d+)\s*$', l) or re.match(r'^\s*((?:\d+(?:\.\d+)*)\.?)\s+([A-Z].+?)\s{2,}(\d+)\s*$', l)
            if m: lines.append(f'{(m.group(1) or "").strip()} {m.group(2).strip()} (p{m.group(3)})'.strip() + f'\t{url}')
        how = f'no outline; TOC lines of pages {toc_pages[0]}-{toc_pages[1]} via pdftotext'
    out(key, lines, 'ok' if len(lines) > 10 else 'partial', how)

def sannemo(): pdf_toc('SANNEMO', 'https://jsannemo.se/latest.pdf', 'Sannemo, Principles of Algorithmic Problem Solving (latest.pdf)')
def yao(): pdf_toc('YAO', 'https://darrenyao.com/usacobook/cpp.pdf', 'Darren Yao, An Introduction to the USA Computing Olympiad (cpp.pdf)')
def csguide(): pdf_toc('CSGUIDE', 'https://www.dropbox.com/s/z2lur71042pjaet/guide.pdf?dl=1', 'Hsiang, Wei, Liu, CS Guide (guide.pdf)')
def zingaro():
    url = 'https://nostarch.com/download/AlgorithmicThinking2e_TOC.pdf'
    fx.get(url, text=False); p = fx.path_for(url)
    t = subprocess.run(['pdftotext', '-f', '1', '-l', '20', p, '-'], capture_output=True, text=True).stdout
    lines = ['# Zingaro, Algorithmic Thinking 2nd edition, No Starch detailed contents PDF (plain pdftotext): entry (page)<TAB>url']
    for l in t.splitlines():
        l = l.strip()
        m = re.match(r'^(.+?)\s*(?:\.\s*){2,}\s*([0-9]+|[ivxl]+)$', l)
        if m: lines.append(f'{m.group(1)} (p{m.group(2)})\t{url}')
        elif re.fullmatch(r"[A-Z][A-Z0-9 ,:'’()&-]{3,}", l) and l != 'CONTENTS IN DETAIL': lines.append(f'== {l}\t{url}')
    out('ZINGARO', lines, 'ok', 'detailed contents PDF from nostarch.com, plain pdftotext: chapter headings (==) and sections')
def links(key, u, label, keep):
    s = fx.get(u)
    if s is None: fx.manifest(key, '', 0, 'unavailable', f'{u}: {fx.err(u)}'); return
    lines = [f'# {label}: link text<TAB>url']; seen = set()
    for h, t in fx.anchors(s, u):
        if keep(h) and (t, h) not in seen and t: seen.add((t, h)); lines.append(f'{t}\t{h}')
    out(key, lines, 'ok', f'links of {u}')

def cmu295():
    links('CMU295', 'https://contest.cs.cmu.edu/295/f17/', 'CMU 15-295 Fall 2017 course page (lectures, problems)', lambda h: not h.startswith('mailto'))
def cs97si():
    links('CS97SI', 'https://web.stanford.edu/class/cs97si/', 'Stanford CS97SI course page (lecture PDFs, POJ problem sets)', lambda h: not h.startswith('mailto'))
def pegwiki():
    u = 'https://wcipeg.com/wiki/Special:AllPages'; s = fx.get(u)
    if s is None: fx.manifest('PEGWIKI', '', 0, 'unavailable', f'{u}: {fx.err(u)}'); return
    i = s.find('mw-allpages-body'); j = s.find('printfooter')
    lines = ['# PEGWiki Special:AllPages (main namespace): title<TAB>url']
    for h, t in fx.anchors(s[i if i >= 0 else 0: j if j > 0 else None], u):
        if h.startswith('https://wcipeg.com/wiki/') and ':' not in h[len('https://wcipeg.com/wiki/'):]: lines.append(f'{t}\t{h}')
    out('PEGWIKI', lines, 'ok', 'Special:AllPages, one page (no continuation link); redirects included as listed')
def igor():
    u = 'https://naverniouk.com/tools/'; s = fx.get(u)
    arr = lambda name: re.findall(r'"((?:[^"\\]|\\.)*)"', re.search(r'var ' + name + r' = new Array\s*\((.*?)\);', s, re.S).group(1))
    files, descr = arr('files'), arr('descr')
    fb = re.search(r'var funcs = new Array\s*\((.*)', s, re.S).group(1)
    blocks = re.split(r'//\s*(\S+\.cpp)', fb)
    funcs = {blocks[k]: [html.unescape(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', blocks[k + 1])] for k in range(1, len(blocks) - 1, 2)}
    lines = ['# repo igor\'s code archive https://naverniouk.com/tools/ : file<TAB>url<TAB>description; functions']
    for f, d in zip(files, descr):
        lines.append(f'{f}\t{u}{f}\t{fx.clean(d)}; {", ".join(funcs.get(f, []))}')
    open(f'{fx.DATA}/libs/IGOR.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    fx.manifest('IGOR', 'libs/IGOR.txt', len(files), 'ok', 'file list from the page script (files, descriptions, functions)')
def saad():
    repo = 'mostafa-saad/MyCompetitiveProgramming'; paths, tr = fx.tree(repo)
    if paths is None: fx.manifest('SAAD', '', 0, 'unavailable', 'tree failed'); return
    lines = [f'# repo https://github.com/{repo}: path<TAB>url'] + [f'{p}\thttps://github.com/{repo}/blob/HEAD/' + urllib.parse.quote(p) for p in paths if not re.search(r'\.(png|jpe?g|gif)$', p, re.I)]
    out('SAAD', lines, 'partial' if tr else 'ok', 'gh tree' + (' (truncated)' if tr else ''))
def lfac():
    demo = 'https://www.nexto.pl/upload/sklep/pwn/ebook/looking_for_a_challenge-krzysztofdiks-pwn/public/looking_for_a_challenge-pwn-demo.pdf'
    lines = ['# Looking for a Challenge? (PWN 2018 demo PDF contents) and Looking for a Challenge 2 (algonotes.com): entry<TAB>url']; notes = []
    b = fx.get(demo, text=False)
    if b and b.startswith(b'%PDF'):
        t = subprocess.run(['pdftotext', '-f', '1', '-l', '12', fx.path_for(demo), '-'], capture_output=True, text=True).stdout
        n0 = len(lines)
        for l in t.splitlines():
            m = re.match(r'^(.+?)\s*(?:\.\s*){2,}\s*(\d+)$', l.strip())
            if m: lines.append(f'LFAC1 {m.group(1)} (p{m.group(2)})\t{demo}')
        notes.append(f'PWN demo PDF {len(lines) - n0} contents lines')
    else: notes.append(f'PWN demo {fx.err(demo) or "not a PDF"}')
    st = 'https://www.algonotes.com/en/stuff'; s = fx.get(st) or ''
    for li in re.findall(r'<li>(<i>Looking for a Challenge.*?)(?=<li>|</ul>)', s, re.S):
        it = [fx.clean(x) for x in re.findall(r'<i>(.*?)</i>', li, re.S)]
        lines += [f'{it[0]} | problem {x} (solution by T. Idziaszek)\t{st}#stuff-books' for x in it[1:]]
    lines.append('Looking for a Challenge 2 (2019, 44 AMPPZ 2011-2014 problems): free PDF on the refused mimuw algonotes path, not fetched\thttps://www.mimuw.edu.pl/~idziaszek/algonotes/looking-for-a-challenge-2-en.pdf')
    notes.append('problem names only from algonotes.com/en/stuff (editor contributions)')
    out('LFAC', lines, 'partial', 'mimuw algonotes 403 (one try); ' + '; '.join(notes))


BUILD = {'SANNEMO': sannemo, 'YAO': yao, 'CSGUIDE': csguide, 'ZINGARO': zingaro, 'CMU295': cmu295, 'CS97SI': cs97si,
         'PEGWIKI': pegwiki, 'IGOR': igor, 'SAAD': saad, 'LFAC': lfac}
