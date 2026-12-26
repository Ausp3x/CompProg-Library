#!/usr/bin/env python3
"""Local catalog index: problem lists of the judges, file trees of the contest libraries and tables of contents of the
wikis and books that 00-Guidelines/09-sources.md names as contest keys (Judge Access, Web Searches). Research greps it
before searching the web.

  22-catalogs.py list               each key with its builder, in build order
  22-catalogs.py build [KEY...]     every builder, or those of the keys given, then MANIFEST.tsv
  22-catalogs.py check              each MANIFEST.tsv row against its file; exit 1 listing the faults

The index lives in the git-ignored 96-Local Testing/.catalog-index of the main checkout (--data DIR overrides): judges/
(<KEY>.tsv: id, title, tags or source, url), libs/ and wikis/ (<KEY>.txt: entry<TAB>url, '# ' header lines), manifest/
(one row per key) and MANIFEST.tsv (key, file, entries, status ok, partial or unavailable, note), and cache/ with every
page fetched. The builders are the modules of _22_catalogs/, run in the order of their names so that a key built from
other judges' files (_17_derived.py) runs after them. Fetching is polite (_00_fetch.py): one request per host per second
or slower (GitHub's API and raw files: two per second), each URL once; --offline rebuilds from the cache alone, --retry
fetches again URLs that failed transiently.
A builder that raises leaves its key's previous row and files as they were and makes the run exit 1.
Tester: 00-Tools/22-catalogs_tester.py.
"""
import argparse
import importlib
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _22_catalogs import _00_fetch as fx
from _22_catalogs import _18_manifest as manifest


def builders():
    """[(key, module name, function)] of every builder module, in build order; a key may have several."""
    out = []
    for path in sorted((HERE / '_22_catalogs').glob('_[0-9][0-9]_*.py')):
        mod = importlib.import_module(f'_22_catalogs.{path.stem}')
        out += [(key, path.stem, fn) for key, fn in getattr(mod, 'BUILD', {}).items()]
    return out


def name(fn):
    fn = getattr(fn, 'func', fn)  # functools.partial
    return fn.__name__


def build(keys):
    table = builders()
    unknown = sorted(set(keys) - {k for k, _, _ in table})
    if unknown:
        raise SystemExit(f'unknown keys: {" ".join(unknown)} (22-catalogs.py list)')
    failed = []
    for key, mod, fn in table:
        if keys and key not in keys:
            continue
        print(f'{key}: {mod}.{name(fn)}', flush=True)
        fx.UNDO.clear()
        try:
            fn()
        except Exception:
            traceback.print_exc()
            failed.append(key)
            for path, text in fx.UNDO.items():  # the files it wrote before raising
                if text is None: Path(path).unlink(missing_ok=True)
                else: Path(path).write_text(text, encoding='utf-8')
            continue
        row = Path(fx.DATA, 'manifest', f'{key}.tsv')
        if row.exists():
            print('  ' + row.read_text(encoding='utf-8').strip()[:300], flush=True)
    rows = manifest.write()
    print(f'MANIFEST.tsv: {len(rows)} rows, {sum(r.split(chr(9))[3] == "unavailable" for r in rows)} unavailable')
    if failed:
        print('FAILED builders: ' + ' '.join(failed))
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split('\n\n', 1)[1])
    parser.add_argument('command', choices=('list', 'build', 'check'))
    parser.add_argument('keys', nargs='*', help='build: the keys to build (default: every key)')
    parser.add_argument('--data', type=Path, default=fx.DEFAULT, help=f'index directory (default: {fx.DEFAULT})')
    parser.add_argument('--offline', action='store_true', help='build from the cache alone, fetching nothing')
    parser.add_argument('--retry', action='store_true', help='fetch again URLs whose recorded failure was transient')
    a = parser.parse_args(argv)
    if a.keys and a.command != 'build':
        parser.error(f'{a.command} takes no keys')
    if a.command == 'list':
        for key, mod, fn in builders():
            print(f'{key}\t{mod}.{name(fn)}')
        return 0
    if a.command == 'check':
        bad = manifest.check(str(a.data.resolve()))
        print('\n'.join(bad) if bad else f'PASS catalogs: {a.data}/MANIFEST.tsv matches its files')
        return 1 if bad else 0
    fx.use(a.data)
    os.environ.update({'FX_OFFLINE': '1'} if a.offline else {})
    os.environ.update({'FX_RETRY': '1'} if a.retry else {})
    return build(a.keys)


if __name__ == '__main__':
    raise SystemExit(main())
