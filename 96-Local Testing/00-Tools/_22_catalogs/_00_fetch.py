"""Polite cached fetcher of the catalog index: one request per gap seconds per host (shared across processes through
lock files), each URL fetched once into the cache, pages decoded in the charset they declare.

DATA is the index directory (use() moves it; default: 96-Local Testing/.catalog-index of the main checkout, which linked
worktrees share), CACHE its cache/: one file per URL at cache/<host>/<sha1 of the key, 20 hex digits> with the HTTP
Content-Type beside it (.ct) or the failure (.err). FX_OFFLINE=1 answers from the cache alone; FX_RETRY=1 fetches again a
URL whose recorded failure was transient (HTTP 5xx, curl timeouts and connection errors).
"""
import fcntl
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.parse
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import _00_memory_gate

REPO = Path(__file__).resolve().parents[3]
DEFAULT = _00_memory_gate.main_checkout(REPO) / '96-Local Testing/.catalog-index'
SUBDIRS = ('cache', 'judges', 'libs', 'wikis', 'manifest')


def use(data):
    """Point every builder at the index directory data, creating its subdirectories."""
    global DATA, CACHE
    DATA, CACHE = str(Path(data).resolve()), str(Path(data).resolve() / 'cache')
    for d in SUBDIRS:
        os.makedirs(f'{DATA}/{d}', exist_ok=True)


DATA, CACHE = str(DEFAULT), str(DEFAULT / 'cache')
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0'

def _wait(host, gap):
    os.makedirs(CACHE + '/.locks', exist_ok=True)
    with open(f'{CACHE}/.locks/{host}', 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0); s = f.read().strip()
        d = (float(s) if s else 0) + gap - time.time()
        if d > 0: time.sleep(d)
        f.seek(0); f.truncate(); f.write(str(time.time())); f.flush()

def path_for(key):
    host = urllib.parse.urlsplit(key).netloc or 'misc'
    return f'{CACHE}/{host}/{hashlib.sha1(key.encode()).hexdigest()[:20]}'

CS = re.compile(rb'''<meta[^>]+charset\s*=\s*["']?\s*([A-Za-z0-9_.:-]+)''', re.I)
ALIAS = {'gb2312': 'gb18030', 'gbk': 'gb18030', 'x-gbk': 'gb18030', 'windows-1251': 'cp1251', 'win-1251': 'cp1251', 'windows-1250': 'cp1250', 'windows-1252': 'cp1252', 'iso-8859-1': 'cp1252', 'latin1': 'cp1252', 'euc-kr': 'cp949', 'shift_jis': 'cp932', 'sjis': 'cp932', 'euc-jp': 'euc_jp', 'big5': 'big5hkscs'}
def charset(b, ctype=''):
    m = re.search(r'charset\s*=\s*["\']?([A-Za-z0-9_.:-]+)', ctype or '', re.I)
    if not m:
        m2 = CS.search(b[:8192])
        name = m2.group(1).decode('ascii', 'ignore') if m2 else 'utf-8'
    else:
        name = m.group(1)
    name = name.strip().lower()
    return ALIAS.get(name, name)

def decode(b, p=None):
    """Decode in the charset the page declares: HTTP Content-Type (saved beside the cache file) first, then <meta charset>."""
    ct = open(p + '.ct').read() if p and os.path.exists(p + '.ct') else ''
    cs = charset(b, ct)
    try: return b.decode(cs, 'replace')
    except LookupError: return b.decode('utf-8', 'replace')

def get(url, gap=1.0, data=None, headers=(), retry_err=False, text=True):
    key = url if data is None else url + '\n' + data
    p = path_for(key)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p):
        b = open(p, 'rb').read()
        return decode(b, p) if text else b
    if os.path.exists(p + '.err') and not retry_err:
        e = open(p + '.err', encoding='utf-8').read().split()
        transient = bool(e) and (e[0].startswith('5') or any(x in ('6', '7', '28', '35', '52', '56') for x in e[1:4]))
        if not (transient and os.environ.get('FX_RETRY')):
            return None
    if os.environ.get('FX_OFFLINE'): return None
    _wait(urllib.parse.urlsplit(url).netloc, gap)
    cmd = ['curl', '-sS', '-fL', '--max-time', '30', '-A', UA, '--compressed', '-o', p + '.tmp', '-w', '%{http_code}\t%{content_type}']
    for h in headers: cmd += ['-H', h]
    if data is not None: cmd += ['--data-binary', data]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    with open(CACHE + '/log.tsv', 'a') as lf:
        lf.write(f'{time.strftime("%H:%M:%S")}\t{r.stdout.strip()}\t{r.returncode}\t{url}\t{os.path.basename(p)}\n')
    if r.returncode == 0:
        os.replace(p + '.tmp', p)
        open(p + '.ct', 'w').write(r.stdout.split('\t', 1)[-1].strip())
        b = open(p, 'rb').read()
        return decode(b, p) if text else b
    if os.path.exists(p + '.tmp'): os.remove(p + '.tmp')
    open(p + '.err', 'w', encoding='utf-8').write(f'{r.stdout.split(chr(9))[0].strip()} {r.returncode} {r.stderr.strip()}\n')
    return None

def err(url, data=None):
    p = path_for(url if data is None else url + '\n' + data) + '.err'
    return open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''

def gh(endpoint, jq=None):
    """Authenticated GitHub API call, cached."""
    key = 'https://api.github.com/' + endpoint + ('#' + jq if jq else '')
    p = path_for(key)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): return open(p, encoding='utf-8').read()
    if os.environ.get('FX_OFFLINE'): return None
    _wait('api.github.com', 0.5)
    cmd = ['gh', 'api', endpoint] + (['--jq', jq] if jq else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    with open(CACHE + '/log.tsv', 'a') as lf:
        lf.write(f'{time.strftime("%H:%M:%S")}\tgh\t{r.returncode}\t{endpoint}\t{os.path.basename(p)}\n')
    if r.returncode != 0:
        sys.stderr.write(f'gh fail {endpoint}: {r.stderr[:200]}\n'); return None
    open(p, 'w', encoding='utf-8').write(r.stdout)
    return r.stdout

def tree(repo):
    """Recursive path list of repo's default branch; returns (paths, truncated)."""
    out = gh(f'repos/{repo}/git/trees/HEAD?recursive=1', '{t: .truncated, p: [.tree[] | select(.type=="blob") | .path]}')
    if out is None: return None, None
    d = json.loads(out); return d['p'], d['t']

def blocked(s):
    return s is not None and bool(re.search(r'<title>Just a moment\.\.\.|cf_chl_opt|Attention Required! \| Cloudflare|proof.of.work', s[:20000]))

TAG = re.compile(r'<[^>]+>')
def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(TAG.sub(' ', s))).strip()

def anchors(s, base):
    for m in re.finditer(r'<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', s, re.S | re.I):
        yield urllib.parse.urljoin(base, html.unescape(m.group(1))), clean(m.group(2))

def manifest(key, file, entries, status, note):
    save(f'{DATA}/manifest/{key}.tsv', f'{key}\t{file}\t{entries}\t{status}\t{note}\n')

def write_tsv(key, rows, sub='judges'):
    """rows: (id, title, tags, url); tabs/newlines removed."""
    f = f'{DATA}/{sub}/{key}.tsv'
    seen = {}
    for r in rows:
        seen.setdefault(tuple(re.sub(r'[\t\r\n]+', ' ', str(x)).strip() for x in r))
    save(f, ''.join('\t'.join(r) + '\n' for r in seen))
    return f'{sub}/{key}.tsv', len(seen)

UNDO = {}  # path -> its content before the running builder wrote it (None: it did not exist); build() clears it

def save(path, text):
    """Write text to path, keeping its previous content in UNDO so that build() can restore it when the builder raises."""
    if path not in UNDO:
        UNDO[path] = Path(path).read_text(encoding='utf-8') if os.path.exists(path) else None
    Path(path).write_text(text, encoding='utf-8')
