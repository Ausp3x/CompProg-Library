"""GeeksforGeeks hub pages, the NOI.PH notes filed under 95-Resources, and the blog platforms (no catalog)."""
import functools
import os
import re
from . import _00_fetch as fx
from ._11_wikis import out

def gfg():
    hubs = ['https://www.geeksforgeeks.org/fundamentals-of-algorithms/',
            'https://www.geeksforgeeks.org/dsa/dsa-tutorial-learn-data-structures-and-algorithms/',
            'https://www.geeksforgeeks.org/competitive-programming/competitive-programming-a-complete-guide/']
    lines = ['# GeeksforGeeks hub pages (fundamentals of algorithms, DSA tutorial, CP guide): link text<TAB>url']
    seen = set(); got = []
    for u in hubs:
        s = fx.get(u)
        if s is None or fx.blocked(s): got.append(f'{u.split("/")[-2]} failed {fx.err(u)}'); continue
        n = 0
        for h, t in fx.anchors(s, u):
            h = h.split('#')[0].split('?')[0]
            if not re.match(r'https://www\.geeksforgeeks\.org/(dsa|competitive-programming|mathematical|data-structures|strings|graph|dynamic-programming|geometric)/[^/]+/$', h) or not t or h in seen: continue
            seen.add(h); lines.append(f'{t}\t{h}'); n += 1
        got.append(f'{u.split("/")[-2]} {n}')
    out('GFG', lines, 'partial', 'links of three hub pages only (no full catalog; sitemaps hold every article): ' + ', '.join(got))

def noiph():
    d = fx.REPO / '95-Resources/11-NOI.PH Notes'
    lines = ['# NOI.PH lecture notes saved locally (file names only): file<TAB>path']
    lines += [f'{f}\t95-Resources/11-NOI.PH Notes/{f}' for f in sorted(os.listdir(d))]
    out('NOIPH', lines, 'ok', 'file names of the saved PDFs (topics only, contents not read)')

BLOGS = {'QIITA': 'qiita.com', 'HATENA': 'hatena.blog', 'ZHIHU': 'zhuanlan.zhihu.com', 'CSDN': 'blog.csdn.net', 'CNBLOGS': 'cnblogs.com'}


def blog(key):
    fx.manifest(key, '', 0, 'unavailable', f'blog platform ({BLOGS[key]}) without a catalog of algorithm articles; individual posts are found by search per operation')


BUILD = {'GFG': gfg, 'NOIPH': noiph, **{key: functools.partial(blog, key) for key in BLOGS}}
