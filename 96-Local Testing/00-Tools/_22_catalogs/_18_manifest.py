"""MANIFEST.tsv of the catalog index: the builders' rows joined in the order of the contest keys of 09-sources.md (Source
Keys, Kind contest), then every other key; and its check.

A row is key, file, entries, status, note. Entries count the file's non-empty lines that do not start with '# ' (header
lines); the status is ok, partial or unavailable. A contest key no builder has written a row for is listed unavailable.
"""
import glob
import os
import re
from . import _00_fetch as fx

HEADER = 'key\tfile\tentries\tstatus\tnote'
STATUSES = ('ok', 'partial', 'unavailable')
AUX = {  # side files of a judge's builder, listed under its key
    'QOJ-contests': ('QOJ', 'QOJ contests with category path'),
    'CF-gym-contests': ('CF', 'Codeforces Gym contest names (API contest.list?gym=true)'),
    'BOJ-tags': ('BOJ', 'solved.ac tag list with counts'),
    'NOWCODER-archive': ('NOWCODER', 'NowCoder archive problem sets (NOI, 省选, NOIP/CSP, 进阶指南, 一本通, JOI/ROI)'),
}


def contest_keys(repo=fx.REPO):
    """The keys of kind contest in the Source Keys table of repo's 00-Guidelines/09-sources.md, in table order."""
    text = (repo / '00-Guidelines/09-sources.md').read_text(encoding='utf-8')
    return re.findall(r'^\| ([A-Z0-9]+) \| contest \|', text, re.M)


def entries(path):
    with open(path, encoding='utf-8') as f:
        return sum(1 for line in f if line.strip('\n') and not line.startswith('# '))


def write(data=None, keys=None):
    """Write data/MANIFEST.tsv from data/manifest/*.tsv; returns its rows."""
    data, keys = data or fx.DATA, contest_keys() if keys is None else keys
    rows = {}
    for f in sorted(glob.glob(f'{data}/manifest/*.tsv')):
        for line in open(f, encoding='utf-8'):
            if line.strip():
                rows.setdefault(line.split('\t')[0], []).append(line.rstrip('\n'))
    for name, (key, note) in AUX.items():
        if os.path.exists(f'{data}/judges/{name}.tsv'):
            rows.setdefault(key, []).append(f'{key}\tjudges/{name}.tsv\t{entries(f"{data}/judges/{name}.tsv")}\tok\t{note}')
    out = []
    for k in keys + sorted(set(rows) - set(keys)):
        out += rows.get(k, [f'{k}\t\t0\tunavailable\tnot built: no builder has written a row (22-catalogs.py list)'])
    with open(f'{data}/MANIFEST.tsv', 'w', encoding='utf-8') as f:
        f.write(HEADER + '\n' + '\n'.join(out) + '\n')
    return out


def check(data=None):
    """The faults of data/MANIFEST.tsv, one line each: a malformed row, an unknown status, a missing file, an entry count
    that differs from the file's, a file holding U+FFFD (a page decoded in the wrong charset)."""
    data = data or fx.DATA
    path = f'{data}/MANIFEST.tsv'
    if not os.path.exists(path):
        return [f'{path}: missing (22-catalogs.py build)']
    lines = open(path, encoding='utf-8').read().split('\n')
    bad = [] if lines[0] == HEADER else [f'line 1: header is not {HEADER!r}']
    for n, line in enumerate(lines[1:], 2):
        if not line:
            continue
        cells = line.split('\t', 4)
        if len(cells) < 5 or not cells[2].isdigit():
            bad.append(f'line {n}: malformed row {line[:80]!r}')
            continue
        key, file, count, status, _ = cells
        if status not in STATUSES:
            bad.append(f'line {n}: {key}: status {status!r} is not one of {", ".join(STATUSES)}')
        if not file:
            if status != 'unavailable' or count != '0':
                bad.append(f'line {n}: {key}: no file, yet {status} with {count} entries')
            continue
        if not os.path.isfile(f'{data}/{file}'):
            bad.append(f'line {n}: {key}: {file} missing')
            continue
        if (got := entries(f'{data}/{file}')) != int(count):
            bad.append(f'line {n}: {key}: {file} holds {got} entries, the row says {count}')
        if (fffd := open(f'{data}/{file}', encoding='utf-8', errors='replace').read().count('�')):
            bad.append(f'line {n}: {key}: {file} holds {fffd} U+FFFD')
    return bad
