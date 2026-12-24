"""Contest libraries and notebooks: repository file trees (gh api) and the titles of their documentation pages."""
import datetime
import functools
import re
from . import _00_fetch as fx
# key: ([repo or (repo, path prefix filter)], [doc index pages])
L = {
 'PTC': (['programming-team-code/programming_team_code'], ['https://programming-team-code.github.io/programming_team_code/']),
 'KMYK': (['kmyk/competitive-programming-library'], ['https://kmyk.github.io/competitive-programming-library/']),
 'NEAL': (['nealwu/competitive-programming'], []),
 'BCW': (['chmnchiang/bcw_codebook'], []),
 'FOREVERBELL': (['foreverbell/acm-icpc-cheat-sheet'], []),
 'JIANGLY': ([('hh2048/XCPC', '')], ['https://www.cnblogs.com/WIDA/p/17633758.html']),
 'T3NSOR': (['t3nsor/codebook'], []),
 'UNLP': (['juanv4/NaN'], []),
 'ACL': (['atcoder/ac-library'], ['https://atcoder.github.io/ac-library/production/document_en/', 'https://atcoder.github.io/ac-library/production/document_ja/']),
 'ACLPY': (['not522/ac-library-python'], []),
 'ANQOOQIE': (['anqooqie/proconlib'], ['https://anqooqie.github.io/proconlib/']),
 'BEET': (['beet-aizu/library'], ['https://beet-aizu.github.io/library/']),
 'BENQ': (['bqi343/cp-notebook'], []),
 'CPAUX': (['cp-algorithms/cp-algorithms-aux'], ['https://lib.cp-algorithms.com/']),
 'DACIN': (['dacin21/dacin21_codebook'], []),
 'DRKEN': (['drken1215/algorithm'], []),
 'ECN': (['ecnerwala/cp-book'], []),
 'EI': (['ei1333/library'], ['https://ei1333.github.io/library/']),
 'EMTHRM': (['emthrm/cp-library'], ['https://emthrm.github.io/cp-library/']),
 'ENDLESS': ([('EndlessCheng/codeforces-go', 'copypasta/')], []),
 'HIT': (['hitonanode/cplib-cpp'], ['https://hitonanode.github.io/cplib-cpp/']),
 'HOS': (['hos-lyric/libra'], []),
 'INDY': (['indy256/codelibrary'], []),
 'ITMOTB': (['GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook'], []),
 'JHUI': (['justiceHui/icpc-teamnote', 'justiceHui/AlgorithmImplement'], []),
 'KACTL': (['kth-competitive-programming/kactl'], []),
 'KOO': ([('koosaga/olympiad', 'Library/')], []),
 'KOPRICKY': (['kopricky/My-Algorithm'], []),
 'MAS': (['maspypy/library'], ['https://maspypy.github.io/library/']),
 'NACHIA': (['NachiaVivias/cp-library'], ['https://nachiavivias.github.io/cp-library/']),
 'NOSHI': (['noshi91/Library'], ['https://noshi91.github.io/Library/']),
 'NYA': (['NyaanNyaan/library'], ['https://nyaannyaan.github.io/library/']),
 'OLDYAN': (['old-yan/CP-template'], []),
 'PYRIVAL': (['cheran-senthil/PyRival'], ['https://pyrival.readthedocs.io/en/latest/']),
 'RSK': (['rsk0315/library-rs'], ['https://rsk0315.github.io/library-rs/']),
 'SHOHAG': (['ShahjalalShohag/code-library'], []),
 'SPAGHETTI': (['spaghetti-source/algorithm'], []),
 'STANFORD': (['jaehyunp/stanfordacm'], []),
 'SUI': (['suisen-cp/cp-library-cpp'], ['https://suisen-cp.github.io/cp-library-cpp/']),
 'TATYAM': (['tatyam-prime/SortedSet'], []),
 'TITAN': (['titan-23/Library_py'], ['https://titan-23.github.io/Library_py/']),
 'TKO': (['tko919/library'], ['https://tko919.github.io/library/']),
 'TOOMER': (['to-omer/competitive-library'], ['https://to-omer.github.io/competitive-library/']),
 'TOURIST': (['the-tourist/algo'], []),
 'TRUNG': (['ngthanhtrung23/ACM_Notebook_new'], ['https://ngthanhtrung23.github.io/ACM_Notebook_new/']),
 'UFMG': (['brunomaletta/Biblioteca'], []),
 'VERN': (['verngutz/cp-library'], []),
 'YOSUPO': (['yosupo06/yosupo-library'], []),
 'AMIAST': (['amiast/cpp-utility'], []),
 'BRUNOVSKY': (['brunodccarvalho/competitive'], []),
 'CKISEKI': (['OmeletWithoutEgg/ckiseki'], []),
 'DNX': (['dnx04/algo'], ['https://dnx04.github.io/algo/']),
 'DROGSKOL': (['dr0gsk0l/library'], []),
 'FIRIEXP': (['firiexp/library'], ['https://firiexp.github.io/library/']),
 'HAAR': (['Haar-you/kyopro-lib-rust'], []),
 'HLY': (['hly1204/library'], []),
 'HOTMAN': (['hotman78/cpplib'], ['https://hotman78.github.io/cpplib/']),
 'HYUNJAE': (['HyunjaeLee/Algorithms'], []),
 'JAAGUP': (['jaaguptamme/data-structures'], []),
 'KAZUN': (['Kazun1998/library_for_python'], []),
 'KEMUNIKU': (['kemuniku/cplib'], []),
 'MATSUTAKU': (['MatsuTaku/matsutaku-library'], []),
 'MISCALC': (['miscalculation53/library'], ['https://miscalculation53.github.io/library/']),
 'MISUKI': (['Misuki743/competitive-programming-templates'], ['https://misuki743.github.io/competitive-programming-templates/']),
 'NOYA': (['noya2ruler/noya2_Library'], ['https://noya2ruler.github.io/noya2_Library/']),
 'POTATO': (['potato167/po167_library'], ['https://potato167.github.io/po167_library/']),
 'SAKIKUROE': (['sakikuroe/algorithms-and-data-structures-rs'], []),
 'SSERXHS': (['SSerxhs/SSerxhs-ICPC-library'], []),
 'WERY': (['wery0/CP-library'], []),
 'WLEUNG': (['wesley-a-leung/Resources'], []),
 'ZAWATIN': (['zawa-tin/cp-documentation'], ['https://zawa-tin.github.io/cp-documentation/']),
}


SKIP = re.compile(r'\.(png|jpe?g|gif|svg|ico|woff2?|ttf|eot|pdf\.map|lock)$|(^|/)(\.git|node_modules|\.github|\.vscode|\.idea)/', re.I)


def lib(key):
    """The file tree of each repository of key and the titles of its documentation pages."""
    repos, pages = L[key]
    lines, notes, n, status = [], [], 0, 'ok'
    for r in repos:
        repo, pre = (r, '') if isinstance(r, str) else r
        paths, trunc = fx.tree(repo)
        if paths is None:
            notes.append(f'{repo}: tree failed'); status = 'partial'; continue
        if trunc: notes.append(f'{repo}: tree truncated'); status = 'partial'
        lines.append(f'# repo https://github.com/{repo} (default branch, {datetime.date.today()})')
        for p in paths:
            if pre and not p.startswith(pre): continue
            if SKIP.search(p): continue
            lines.append(f'{p}\thttps://github.com/{repo}/blob/HEAD/{p}'); n += 1
        notes.append(f'{repo}{" "+pre if pre else ""}')
    for u in pages:
        s = fx.get(u)
        if s is None:
            notes.append(f'pages {u}: {fx.err(u)}'); continue
        host = u.split('/')[2]
        got = []
        for href, t in fx.anchors(s, u):
            if not t or href.split('#')[0].rstrip('/') == u.rstrip('/'): continue
            if not href.startswith(u.rsplit('/', 1)[0] if u.endswith('.html') else u) and host not in href: continue
            got.append(f'{t}\t{href}')
        for hid, t in re.findall(r'<h[1-4][^>]*\bid="([^"]+)"[^>]*>(.*?)</h[1-4]>', s, re.S):
            if fx.clean(t): got.append(f'{fx.clean(t)}\t{u}#{hid}')
        if got:
            lines.append(f'# pages {u}'); lines += got; n += len(got); notes.append(f'pages {len(got)}')
        else:
            notes.append(f'pages {u}: no titles parsed')
    if not lines:
        fx.manifest(key, '', 0, 'unavailable', '; '.join(notes)); return
    fx.save(f'{fx.DATA}/libs/{key}.txt', '\n'.join(lines) + '\n')
    fx.manifest(key, f'libs/{key}.txt', n, status, '; '.join(notes))


BUILD = {key: functools.partial(lib, key) for key in L}
