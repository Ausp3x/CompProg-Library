"""Sources no tool reads: the sites found unreadable by hand on 2026-12-11 (UNREADABLE, each with the reason found),
and the tables of contents taken through WebFetch, a summarizing model no tool can call (HAND, kept as they are).

A HAND file is never rebuilt: its builder rewrites the row from the file it finds, or lists the key unavailable when
the file is gone."""
import functools
import os
from . import _00_fetch as fx
from ._18_manifest import entries

UNREADABLE = {
    'ALGOLEAGUE': 'algoleague.com serves a 7 KB JavaScript shell; no problem list or public API found in it (2026-12-11)',
    'ALGOTESTER': 'algotester.com/en/ArchiveProblem rows are rendered in the browser; no list endpoint found in the page',
    'BEECROWD': 'judge.beecrowd.com/en/problems/index serves the login page (403 to tools per keys.txt); not bypassed',
    'BSU': 'acm.bsu.by/problems/ asks for a login (iRunner 2); not bypassed',
    'BZOJ': 'Hydro mirror hydro.ac/d/bzoj sits behind a proof-of-work check (not bypassed, per the 2026-12-11 note); darkbzoj.cc/problems answered "There is something wrong with database ... Too many connections"',
    'CODEARENA': 'codearena.uz problems need a login (keys note 2026-12-11); the public page has no problem list or API',
    'CODESPRINTLA': 'codesprintla.uclaacm.com is a 1 KB JavaScript shell; no API and no problem repository found on GitHub',
    'FIFTYONENOD': 'www.51nod.com is a JavaScript single-page app (1 KB shell); no public list endpoint found; keys.txt notes titles only',
    'GSU': 'dl.gsu.by gates its pages behind a JavaScript form submit (screen size) and its archive folders list no problems to tools',
    'HACKEREARTH': 'hackerearth.com/practice topic pages render their problem lists client-side (Next.js, no problem links in the HTML); no public list API found',
    'MITIT': "mitit.org is a JavaScript shell with no API; GitHub holds only contestants' solution repositories, not a problem index",
    'PYTHONCODE': 'pythoncode.club/problems renders its list in the browser; no list endpoint found',
    'ROBOCONTEST': 'robocontest.uz is a JavaScript single-page app (/problems answers 404 to tools); no public API found',
    'SORTME': 'sort-me.org is a JavaScript shell; no public problem list or API found',
    'VJUDGE': 'vjudge.net/problem/data answers with an empty list without a login (recordsTotal 9999999, data []); aggregator only, its judges are indexed directly where reachable',
    'VNOJ': 'oj.vnoi.info pages and its DMOJ-style /api/v2/problems answer HTTP 403',
    'ZEROJUDGE': 'zerojudge.tw/Problems serves the same page shell for every page; the list is rendered by JavaScript, no public list API found (2026-12-11)',
    'ZOJ': 'pintia.cn problem-set API returns the browser app shell (JS-rendered, login for lists); not indexed',
}
HAND = {
    'LRJ': ('wikis/LRJ.txt', 'TOCs of 训练指南 (douban 20254543, full) and 入门经典 第2版 (douban 25902102, exercise/summary subsections dropped) through WebFetch; curl could not resolve book.douban.com'),
    'LYD': ('wikis/LYD.txt', 'chapter and section TOC from douban 30136932 through WebFetch (summarizing model; checked plausible, not byte-exact); curl could not resolve book.douban.com'),
}


def unreadable(key):
    fx.manifest(key, '', 0, 'unavailable', UNREADABLE[key])


def hand(key):
    file, note = HAND[key]
    if os.path.exists(f'{fx.DATA}/{file}'):
        fx.manifest(key, file, entries(f'{fx.DATA}/{file}'), 'ok', note)
    else:
        fx.manifest(key, '', 0, 'unavailable', f'{file} missing: it was made by hand ({note})')


BUILD = {**{key: functools.partial(unreadable, key) for key in UNREADABLE},
         **{key: functools.partial(hand, key) for key in HAND}}
