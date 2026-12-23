#!/usr/bin/env python3
"""The migration tracker (user decision 2026-12-20): what each implemented library file still needs of the conversions
decided since 2026-12-04, and which package owns that work (03-cpp.md, Comments, Conversion; Lite Forms; Printing).

usage: 08-migration.py [--files] [--owner ID | --package ID] [--lite]
                                                           the table of files with work left, by owner; --package
                                                           keeps the files the package owns or, not yet verified,
                                                           targets (touches())
       08-migration.py --orphans                           only files with work left and no owner; exit 1 when any
       08-migration.py --brief ID                          the lines /package's brief prints for one package (user
                                                           decision 2026-12-20): the files it owns or, not yet
                                                           verified, targets with work left, findings counted, and
                                                           the command measuring their Lite forms
       08-migration.py --check [ID] [--changed FILE...]    07-checks.py's migration stage: exit 1 while the package
                                                           owns or, not yet verified, targets, or the change touches,
                                                           a file with conversion or spelling work left (a package
                                                           writes each header it creates or changes converted:
                                                           03-cpp.md, Comments, Conversion)

Items per file (a header or module of an inventory row that exists, its Lite form, which shares its row and owner, the
aggregates, Debug Lite and any other library file a package names as a support target):
- convert: not in CONVERTED of 03-consistency.py (none once the list is deleted, when the validator checks every
  file). A conversion is one unit: comment shapes, the 135-character line length, helpers under `protected:`, printing
  with its test and the Contracts; the validator checks the first two on converted files and @reviewer the rest, so
  with --files this tool counts what a conversion still has to change (the findings of `03-consistency.py --comments`)
  and does not judge the rest;
- layout: in LAYOUT_PENDING of 03-consistency.py, a converted header that still waits for the order, spacing and group
  labels of 03-cpp.md (Style, Comments) and for the document of 02-structure.md (Header Documents);
- spelling: its row writes `operator<<`, `operator>>`, `<< (inherited)`, or `<< (stream)` without a shift `<<`;
- lite (with --lite, needs libclang): a name of a Basic, Advanced or notebook-selected row outside 01-Core that grab
  prints in more than 88 lines while the header has no Lite form (grab's count as it stands).
Owner: layout SUP51, for a Core full header SUP36 (user decision 2026-12-23); 01-template.hpp SUP35; 02-debug.hpp SUP41; Debug Lite SUP42; an aggregate SUP35; a Core full header SUP36; a
header of a verified row in 02-07 SUP35; a mini or 08-Python module whose packages are all verified without an open
follow-up SUP35. When none of these applies or the package named is verified: a package targeting the file (target or
support target) that is not verified, else a verified one with an open follow-up naming the file or, on a partial row,
one of its missing operations (01-principles.md, Evidence). A file with work left and no owner is an orphan, which the
validator reports as an error. Evidence: Docs/00-migration.md; tester: 00-Tools/24-migration_tester.py.
"""
import argparse
import ast
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r'^\| `([^`]+\.(?:hpp|py))` \| ([^|]+) \| (.*) \| ([^|]*) \|\s*$')
DIRECT = {'01-Core/01-template.hpp': ('SUP35', 'named in 03-cpp.md'), '01-Core/02-debug.hpp': ('SUP41', 'named in 03-cpp.md'),
          '01-Core/02-debug_lite.hpp': ('SUP42', 'SUP42 creates it')}
AGGREGATE = re.compile(r'/99[89]-[^/]+$')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def entries(cell):
    """The top-level `,`/`;`-separated entries of an Operations cell (separators inside brackets stay)."""
    out, depth, cur = [], 0, ''
    for ch in cell:
        depth += (ch in '([{') - (ch in ')]}')
        if ch in ',;' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    return [e for e in out + [cur.strip()] if e]


def spelling(cell):
    """The stream-operator spellings of a row that 03-cpp.md (Printing) does not allow."""
    tails = [(e, re.search(r'(?:^|\s)(<<|>>)(?: \(([^()]*)\))?$', e)) for e in entries(cell)]
    bad = [m[0] for e, _ in tails if (m := re.search(r'operator\s*(<<|>>)', e))] + [
        t[0].strip() for _, t in tails if t and t[2] == 'inherited']
    shift = any(t and t[1] == '<<' and t[2] not in ('stream', 'inherited') for _, t in tails)
    return bad + ([] if shift else [t[0].strip() for _, t in tails if t and t[2] == 'stream'])


def rows(root):
    """{path: (tier, operations, status, missing names)} of every inventory row of 01-08 whose file exists."""
    out = {}
    for inv in sorted(root.glob('0[1-8]-*/00-index.md')):
        for line in inv.read_text(encoding='utf-8').splitlines():
            if (m := ROW.match(line)) and (root / inv.parent.name / m[1]).is_file():
                items = [x.strip() for x in m[4].split(';')]  # missing: as plan.py unverified_rows reads it
                out[f'{inv.parent.name}/{m[1]}'] = (m[2].strip(), m[3], items[0], [
                    n.strip() for x in items if x.startswith('missing:') for n in x[8:].split(',') if n.strip()])
    return out


def converted(root, name='CONVERTED'):
    """CONVERTED of 03-consistency.py, or its LAYOUT_PENDING, read without running it; None once the list is gone (every file converted)."""
    for node in ast.parse((root / '96-Local Testing/03-consistency.py').read_text(encoding='utf-8')).body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(isinstance(t, ast.Name) and t.id == name for t in targets):
            return set(ast.literal_eval(node.value))
    return None


def owner(path, row, packages, core_full, grouping=False):
    """(package id or None, reason) for the migration work of one file; grouping: when it is layout work."""
    by_id = {p['id']: p for p in packages}
    mine = [p for p in packages if path in p.get('targets', []) + p.get('support_targets', [])]
    # a follow-up changes the file when it names it, or a missing operation of its partial row (01-principles.md, Evidence)
    names = [Path(path).name] + (row[3] if row and row[2] == 'partial' else [])
    open_fu = lambda p: any(re.search(rf'(?<![\w:-]){re.escape(n)}(?!\w)', f) for f in p.get('followups') or [] for n in names)
    if grouping:
        fixed = ('SUP36' if core_full(path) else 'SUP51'), 'layout and document'
    elif path in DIRECT:
        fixed = DIRECT[path]
    elif AGGREGATE.search(path):
        fixed = 'SUP35', 'aggregate'
    elif core_full(path):
        fixed = 'SUP36', 'Core full header'
    elif re.match(r'0[2-7]-', path) and row and row[2] == 'verified':
        fixed = 'SUP35', 'verified row'
    elif (path.endswith('mini.hpp') or path.startswith('08-Python/')) and mine and all(
            p['status'] == 'verified' and not p.get('followups') for p in mine):
        fixed = 'SUP35', 'mini or module of a verified package'
    else:
        fixed = None
    if fixed and by_id.get(fixed[0], {}).get('status', 'verified') != 'verified':
        return fixed
    live = [p for p in mine if p['status'] != 'verified'] or [p for p in mine if open_fu(p)]
    if live:
        return live[0]['id'], 'its package' if live[0]['status'] != 'verified' else 'its open follow-up'
    return None, '; '.join(([f'{fixed[0]} is verified'] if fixed else []) + [
        'no package works on it' if not mine else ', '.join(p['id'] for p in mine) + ' verified, no open follow-up on it'])


def lite_needs(root, files):
    """{header: [names over 88 lines]} of the rows 05-extraction.py `lite` would measure, Basic, Advanced or selected,
    whose header has no Lite form; None without libclang."""
    ext = module('library_extraction_migration', root / '96-Local Testing/05-extraction.py')
    grab, ix = ext.grab, ext.grab.Index(root)
    if ix.ci is None:
        print('SKIP lite: python3 cannot import clang.cindex (libclang); see /setup-check', file=sys.stderr)
        return None
    chosen = set(json.loads((root / ext.SELECTION).read_text(encoding='utf-8')).get('selected', []))
    out, memo = {}, {}
    for r in grab.SEARCH.rows(root):
        if r.header not in files or r.header.startswith('01-Core/') or r.header in grab.EXCLUDED or (
                root / ext.lite(r.header)).is_file() or not (r.tier in ('Basic', 'Advanced') or r.header in chosen):
            continue
        for n in r.names:
            if r.header.endswith('.py'):
                size = ext.py_measure(root, Path(r.header).name, n, memo)
            else:
                own = [i for i in ix.resolve(n) if ix.units[i]['header'] == r.header]
                size = grab.counted(ix, own) if own else 0
            if size > grab.LITE_CAP:
                out.setdefault(r.header, []).append(n)
    return out


def shape_counts(root, files):
    """{file: findings} of `03-consistency.py --comments` (comment shapes and line length) on unconverted files."""
    if not files:
        return {}
    r = subprocess.run([sys.executable, str(root / '96-Local Testing/03-consistency.py'), '--comments', *[str(root / f) for f in files]],
                       capture_output=True, text=True, cwd=root)
    counts = dict.fromkeys(files, 0)
    for line in r.stdout.splitlines() + r.stderr.splitlines():
        for f in files:
            if f + ':' in line:
                counts[f] += 1
                break
    return counts


def survey(root=ROOT, lite=False, shapes=False):
    """[(file, work items, owner, reason)] for every implemented library file."""
    plan = module('library_plan_migration', root / '00-Guidelines/13-Plan/plan.py')
    packages, inv, done = plan.load(root)['packages'], rows(root), converted(root)
    # a Lite form beside its header shares its row and so its owner (03-cpp.md, Lite Forms)
    base = dict.fromkeys(inv)
    base |= {lf: f for f in list(base) if (root / (lf := re.sub(r'(\.hpp|\.py)$', r'_lite\1', f))).is_file()}
    base |= {f: f for f in DIRECT if (root / f).is_file()}
    base |= {f: f for x in root.glob('0[1-8]-*/99[89]-*') if x.suffix in ('.hpp', '.py') for f in [str(x.relative_to(root))]}
    base |= {t: t for p in packages for t in p.get('support_targets', []) if re.match(r'0[1-8]-', t) and t.endswith(
        ('.hpp', '.py')) and t not in base and (root / t).is_file()}  # a library file without a row the validator accepts
    base = {f: b or f for f, b in base.items()}
    files = sorted(base)
    needs = lite_needs(root, set(files)) if lite else {}
    todo, pending = lambda f: done is not None and f not in done, converted(root, 'LAYOUT_PENDING') or ()
    counts = shape_counts(root, [f for f in files if todo(f)]) if shapes else {}
    out = []
    for f in files:
        work = ([f'convert ({counts[f]} findings)' if f in counts else 'convert'] if todo(f) else []) + \
               (['layout'] if f in pending else []) + \
               ([f'spelling {", ".join(s)}'] if f in inv and (s := spelling(inv[f][1])) else []) + \
               ([f'lite {", ".join(needs[f])}'] if needs and f in needs else [])
        who, why = owner(base[f], inv.get(base[f]), packages, plan.core_full, 'layout' in work)
        out.append((f, work, who, why))
    return out, needs


def touches(pkg, f):
    """Whether package pkg, not yet verified, targets file f (target or support target) or the header of its Lite form,
    whoever owns it: the package writes it converted (03-cpp.md, Comments, Conversion)."""
    t = set(pkg.get('targets', []) + pkg.get('support_targets', []))
    return pkg.get('status') != 'verified' and (f in t or re.sub(r'_lite(\.hpp|\.py)$', r'\1', f) in t)


def left_for(pid, pkg, f, work, who):
    """The work items of file f that package pid does: all when it owns the file, all but layout when it targets it (touches()),
    since SUP51 converts the layout and no package waits for it (user decision 2026-12-23)."""
    return work if who == pid else [w for w in work if w != 'layout'] if touches(pkg, f) else []


def brief(pid, root=ROOT):
    """(lines, rest, keep) for plan.fit: the migration lines of /package's brief (user decision 2026-12-20): `next` resolved as plan.py next prints it, each
    file the package owns or, not yet verified, targets (touches()) with convert or spelling work left, a conversion with
    its findings counted, then, when it owns or, not yet verified, targets a file of 02-08, the command that measures their
    Lite forms (slow, so the brief only names it), which is kept when the others are cut."""
    plan = module('library_plan_migration', root / '00-Guidelines/13-Plan/plan.py')
    pid = plan.resolve(root, pid)
    pkg = next((p for p in plan.load(root)['packages'] if p['id'] == pid), None)
    if pkg is None:
        return [f'Migration work: no package {pid}' if pid else 'Migration work: no ready package'], '', lambda line: True
    every = [(f, left_for(pid, pkg, f, w, who)) for f, w, who, _ in survey(root)[0] if who == pid or touches(pkg, f)]
    mine = [(f, w) for f, w in every if w]
    counts = shape_counts(root, [f for f, w in mine if 'convert' in w])
    head = f'Migration work of {pid} (08-migration.py; 03-cpp.md, Comments, Conversion and Lite Forms), done in /package step 4:'
    lib = lambda t: re.match(r'0[2-8]-', t)
    lite = any(lib(f) for f, _ in every) or pkg.get('status') != 'verified' and any(
        lib(t) for t in pkg.get('targets', []) + pkg.get('support_targets', []))
    lines = [head] + ([f'- {f}: ' + '; '.join(f'convert ({counts[f]} findings)' if x == 'convert' and f in counts else x for x in w)
                       for f, w in mine] or ['- no conversion' if lite else '- none'])
    if lite:
        lines += [f"- Lite forms: python3 '96-Local Testing/08-migration.py' --package {pid} --files --lite lists each operation "
                  'that still needs one (libclang; 10 s to two minutes)']
    return lines, f"python3 '96-Local Testing/08-migration.py' --package {pid} --files", lambda line: 'Lite forms' in line


def check(pid, root=ROOT, changed=()):
    """07-checks.py's `migration` stage (user decision 2026-12-20): a FAIL line per file with convert or spelling work left
    that the package (`next` resolved; none when pid is None) owns or, not yet verified, targets (touches()) or that is
    among the changed files, since a package writes each header it creates or changes converted (03-cpp.md, Comments,
    Conversion), else one PASS line; layout work counts for its owner alone (left_for()), and Lite forms are the
    `extraction lite` stages' work."""
    pkg = {}
    if pid is not None:
        plan = module('library_plan_migration', root / '00-Guidelines/13-Plan/plan.py')
        pid = plan.resolve(root, pid)
        pkg = next((p for p in plan.load(root)['packages'] if p['id'] == pid), None)
        if pkg is None:
            return [f'FAIL migration: no package {pid}' if pid else 'FAIL migration: no ready package']
    left = [(f, w) for f, work, who, _ in survey(root)[0]
            for w in [pid is not None and left_for(pid, pkg, f, work, who) or [x for x in work if x != 'layout' and f in set(changed)]] if w]
    what = ' or '.join(x for x in (pid and f'{pid} owns or targets', changed and 'the change touches') if x) or 'named'
    return [f'FAIL migration: {f} has {"; ".join(w)} left; convert it (03-cpp.md, Comments, Conversion)'
            + ('; it then leaves LAYOUT_PENDING' if w == ['layout'] else ' and add it to CONVERTED')
            for f, w in left] or [f'PASS migration: no file {what} has conversion or spelling work left']


def orphans(root=ROOT):
    """The validator's messages: each file with convert or spelling work left and no owner (lite needs libclang)."""
    return [f'Migration: {f} has {"; ".join(w)} left and no owner ({why}); file a follow-up on its package naming it '
            f'(96-Local Testing/08-migration.py)' for f, w, who, why in survey(root)[0] if w and not who]


def main(argv=None, root=ROOT):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog='\n'.join(__doc__.splitlines()[1:]))
    p.add_argument('--files', action='store_true', help='one line per file with work left')
    p.add_argument('--owner', help='only the files this package owns')
    p.add_argument('--package', metavar='ID', help='only the files this package owns or, not yet verified, targets')
    p.add_argument('--lite', action='store_true', help='also measure Lite forms (libclang, slow)')
    p.add_argument('--orphans', action='store_true', help='only orphans; exit 1 when any')
    p.add_argument('--brief', metavar='ID', help="the lines /package's brief prints for one package")
    p.add_argument('--check', nargs='?', const='', metavar='ID',
                   help='exit 1 while the package owns, or --changed names, a file with conversion or spelling work left')
    p.add_argument('--changed', nargs='*', default=[], metavar='FILE', help='with --check: the files the change touches')
    a = p.parse_args(argv)
    if a.check is not None:
        lines = check(a.check or None, root, a.changed)
        print('\n'.join(lines))
        return 1 if lines[0].startswith('FAIL') else 0
    if a.brief:
        plan = module('library_plan_migration', root / '00-Guidelines/13-Plan/plan.py')
        lines, rest, keep = brief(a.brief, root)
        print('\n'.join(plan.fit(lines, plan.room_of(root / '.claude/skills/package/SKILL.md'), rest, keep)))
        return 0
    if a.orphans:
        found = orphans(root)
        print('\n'.join(found) or 'PASS: every file with migration work left has an owner')
        return 1 if found else 0
    pkg = None
    if a.package:
        plan = module('library_plan_migration', root / '00-Guidelines/13-Plan/plan.py')
        a.package = plan.resolve(root, a.package)
        pkg = next((p for p in plan.load(root)['packages'] if p['id'] == a.package), None)
        if pkg is None:
            print(f'migration: no package {a.package}', file=sys.stderr)
            return 2
    every, needs = survey(root, lite=a.lite, shapes=a.files)
    if pkg:
        every = [(f, left_for(a.package, pkg, f, work, who), who, why) for f, work, who, why in every]
    found = [x for x in every if x[1] and (not a.owner or x[2] == a.owner)]
    total = None if a.owner or pkg else len(every)
    by = {}
    for f, work, who, why in found:
        by.setdefault(who or 'ORPHAN', []).append((f, work, why))
    for who in sorted(by, key=lambda k: (k != 'ORPHAN', k)):
        items = by[who]
        kinds = {k: sum(any(w.startswith(k) for w in work) for _, work, _ in items) for k in ('convert', 'layout', 'spelling', 'lite')}
        print(f'{who}: {len(items)} files (' + ', '.join(f'{k} {n}' for k, n in kinds.items() if n) + ')')
        if a.files or who == 'ORPHAN':
            for f, work, why in items:
                print(f'  {f}: {"; ".join(work)} [{why}]')
    print(f'migration: {len(found)} files with work left' + (f' of {total}' if total else '')
          + f', {len(by.get("ORPHAN", []))} without an owner' + ('' if needs is not None and a.lite else '; Lite forms not measured' + ('' if a.lite else ' (--lite)')))
    return 1 if by.get('ORPHAN') else 0


if __name__ == '__main__':
    sys.exit(main())
