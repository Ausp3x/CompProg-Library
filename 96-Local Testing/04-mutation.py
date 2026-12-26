#!/usr/bin/env python3
"""Mutation sample and campaigns on one library header with mewt (rules: 05-testing.md, Mutation Testing; evidence: Docs/00-mutation.md).

  sample HEADER     a mutation sample, run only when the user asks (05-testing.md, Mutation Testing): a campaign of at most
                    50 mutants (seed 1) on the lines changed (changed_lines(): their comment-stripped tokens) since the blob
                    the header's `Mutation sample` line names or, once it names the current blob, on that line's own scope;
                    without a line, since the header at the merge base with master (sample_scope(); the whole file for a
                    header master lacks). It prints the line the evidence document keeps, `Mutation sample (YYYY-MM-DD,
                    header blob `<12 hex>`, since blob `<12 hex>`): <killed> of <total> killed[; equivalent: <id> <note>; ...]`
                    (`whole file` in place of `since blob ...` for a whole-file sample; `lite blob` for a Lite form, whose
                    sample follows its header's in a workdir of its own, with the header's tester and evidence document;
                    ids are mewt's, notes hold no `;`), and exits 0 only when that document holds the line for the current
                    blob with this run's scope and counts and every survivor named as equivalent, or when no line changed and
                    `check --existing` passes (it then prints an older blob's line renewed for the current one). A Core full
                    header (a non-mini 01-Core header but the template, debug and Debug Lite headers) takes no sample: PASS.
                    --workdir keeps the campaign, so a rerun on the same blob retests only the survivors; a workdir holding
                    another header or blob is emptied first. Without mewt MEWT_VERSION it fails with the install command.
  run HEADER        a whole-file or diff campaign, also only when the user asks: copy the working tree into scratch shards (mewt mutates its target in place), generate the header's
                    mutants and select the sample: the lines whose tokens changed since the blob the evidence record names (every line
                    without a record, or with --whole), without the SKIPPED types and the mutants turning < into != on a
                    bounded loop counter (bounded_counter()); every campaign tests a seeded --sample
                    of them, a fifth of high severity, half medium and the rest low (stratified()). Each stage tests the sampled
                    mutants not yet caught: tester quick mode on the optimized build, then full mode on the optimized
                    build, then full mode on the builds not yet run in full (quick then full when the tester cannot select a build). A test
                    gets 3x its stage baseline's time (at least 60 s) and runs in its own memory-capped scope (3x the
                    baseline's peak, at least 1024 MB, at most the tester's cap); as many shards run at once as
                    --memory-mb holds, each taking every width-th mutant of a seeded shuffle, and a mutant that timed out
                    is retested before its timeout counts, side by side only as far as each test keeps its own cores
                    (the shards, at most half the logical CPUs, divided by the builds a test runs at once). One campaign runs per machine (a lock in
                    $XDG_RUNTIME_DIR, or CP_MUTATION_LOCK). Every shard's header is compared with the checkout after each
                    stage. Every compile of the campaign goes through its own ccache directory under
                    $XDG_CACHE_HOME/cp-mutation (ccache_dir()), so mutant objects stay out of the shared cache (user
                    decision 2026-11-12); the first campaign after its workdir is gone deletes it. A complete run prints the
                    counts, the survivors and the record line for the evidence document and stores the header's blob in
                    git's object store (for later diff scopes). The run stays within --budget minutes; the shards stay in
                    --workdir (locked while a run uses it), and a rerun with the same --workdir tests what is untested and
                    retests the survivors with the current tester, even once the record names the current blob. SKIP
                    without mewt MEWT_VERSION. Exit 0 complete, 3 stopped by the budget, 1 failure, 130 interrupted.
  test WORKDIR HEADER STAGE -- COMMAND
                    what a campaign runs for a stage's baseline and for each of its mutants (one()): COMMAND with the
                    builds traced, so that a mutant builds first what compiles its lines, runs no binary identical to
                    a baseline's again, and a survivor's row says whether its test binaries differ (binaries()).
  check HEADER...   exit 1 unless each header's evidence document has a `Mutation sample` line naming the header's current
                    blob, one with the same comment-stripped tokens, or the base blob of a `Machine code` line naming the
                    current one (06-compare.py same: identical, or printing only), and naming each survivor (total less
                    killed) as equivalent; a Core full header passes (no
                    sample); --existing passes headers without a line (a pruning edit of /package); --changed adds every header changed against
                    BASE (default master), committed, uncommitted or untracked.
  install           download the pinned mewt release, verify its SHA-256, unpack it into PREFIX/opt/mewt-MEWT_VERSION and
                    link it as PREFIX/bin/mewt (default PREFIX ~/.local); on arm64, which has no release binary, or with
                    --source, build the pinned source archive there with cargo --locked (Rust RUST_FLOOR or newer).
"""
import argparse
import contextlib
from datetime import date
import difflib
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import _00_memory_cap  # noqa: E402
import _00_memory_gate as gate  # noqa: E402
from _00_cpp_test_runner import closing, cpp_tokens  # noqa: E402
sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
from plan import alike  # noqa: E402

MEWT_VERSION = '4.0.0'  # AGPL-3.0: installed outside the repository, never vendored
MEWT_URL = f'https://github.com/trailofbits/mewt/releases/download/v{MEWT_VERSION}/mewt-x86_64-unknown-linux-gnu.tar.xz'
MEWT_SHA256 = '0e30678a7d090d112b9cf4d2d620053ca9da7c458ed5c2d94010304edded728b'
MEWT_SOURCE_URL = f'https://github.com/trailofbits/mewt/releases/download/v{MEWT_VERSION}/source.tar.gz'  # arm64 Linux: no binary
MEWT_SOURCE_SHA256 = 'a18b9c7d56e65f426c3d0013a51199ed42eced6d745de537b01825ee9400e3d7'
RUST_FLOOR = (1, 86)  # crates of mewt 4.0.0's Cargo.lock refuse 1.85
HEADER = re.compile(r'0[1-7]-[^/]+/(?!99[89]-)\d{2,3}-[^/]+\.hpp')  # library headers, aggregates excluded
UNCOPIED = ('OLD/', '95-Resources/')  # never included by a tester; the rest of the working tree is copied
RECORD = re.compile(r'blob `([0-9a-f]{40})`')
SAMPLE = re.compile(r'^Mutation sample \((\d{4}-\d{2}-\d{2}), (header|lite) blob `([0-9a-f]{12})`, (?:since blob `([0-9a-f]{12})`|whole file)\): (\d+) of (\d+) killed((?:; equivalent: .+)?)$', re.M)
LITE = re.compile(r'_lite(?=\.hpp$)')
SAMPLE_SIZE = 50  # mutants of a sample (user decision 2026-11-26)
CAUGHT = ('TestFail', 'Timeout')
SEVERITIES = ('high', 'medium', 'low')
SKIPPED = ('MR',)  # no candidates unless --mutations names them: without a std::move the code fails to compile or only runs slower


class Failure(RuntimeError):
    pass


def blob(data):
    """The git blob id of data as stored (git hash-object --no-filters without git)."""
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def current(root, header):
    """The git blob id of the header as git would store it (line-ending attributes applied)."""
    return git(root, 'hash-object', '--', header, raw=True).decode().strip()


def evidence(header):
    """'02-Data Structures/001-dsu.hpp' -> '02-Data Structures/Docs/001-dsu.md'; a Lite form shares its header's."""
    folder, name = LITE.sub('', header).split('/', 1)
    return f'{folder}/Docs/{Path(name).stem}.md'


def record(root, header):
    """(blob, untested count or None) of the record line under the `## Mutation Testing` heading of the header's
    evidence document, or None."""
    doc = Path(root) / evidence(header)
    text = doc.read_text(errors='replace') if doc.is_file() else ''
    section = re.search(r'^## Mutation Testing[ \t]*\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    line = next((l for l in section[1].splitlines() if RECORD.search(l)), None) if section else None
    if line is None:
        return None
    untested = re.search(r'(\d+) untested', line)
    return RECORD.search(line)[1], int(untested[1]) if untested else None


def recorded(root, header):
    """The blob of the header's record, or None."""
    found = record(root, header)
    return found and found[0]


def core_full(header):
    """Whether a header is a Core full header, which takes no sample: a non-mini 01-Core header but the template, debug and Debug Lite."""
    folder, _, name = header.partition('/')
    return (folder == '01-Core' and bool(re.fullmatch(r'\d{2}-[^/]+\.hpp', name)) and 'mini' not in name
            and not name.endswith('_lite.hpp') and name not in ('01-template.hpp', '02-debug.hpp'))


def kind(header):
    """The word a sample line names a blob with: `lite` for a Lite form, which shares its header's document, else `header`."""
    return 'lite' if LITE.search(header) else 'header'


def sample_line(root, header):
    """The `Mutation sample` line of the header's evidence document (its `lite blob` line for a Lite form) as dict(date, blob,
    base (the blob its lines changed since, None for the whole file), killed, total, equivalent={id: note}), or None; ValueError names a line that starts so but does not parse."""
    doc = Path(root) / evidence(header)
    text = doc.read_text(errors='replace') if doc.is_file() else ''
    bad = next((x for x in re.findall(r'^Mutation sample\b.*$', text, re.M) if not SAMPLE.fullmatch(x)), None)
    if bad:
        raise ValueError(f'{evidence(header)}: a `Mutation sample` line that does not parse: {bad[:120]}')
    m = next((m for m in SAMPLE.finditer(text) if m[2] == kind(header)), None)
    if m is None:
        return None
    items = [x.split(' ', 1) for x in m[7].removeprefix('; equivalent: ').split('; ')] if m[7] else []
    if any(len(x) != 2 or not x[0].isdigit() or not x[1].strip() or ';' in x[1] for x in items):
        raise ValueError(f'{evidence(header)}: each equivalent survivor is `<mewt id> <note>`: {m[0][:120]}')
    return dict(date=m[1], blob=m[3], base=m[4], killed=int(m[5]), total=int(m[6]), equivalent={int(i): note for i, note in items})


def sample_text(header, day, blob, base, killed, total, equivalent):
    """The `Mutation sample` line sample_line() parses."""
    return (f'Mutation sample ({day}, {kind(header)} blob `{blob[:12]}`, {scoped(base)}): {killed} of {total} killed'
            + ('; equivalent: ' + '; '.join(f'{i} {note}' for i, note in equivalent.items()) if equivalent else ''))


def scoped(base):
    """The scope of a sample as its line writes it."""
    return f'since blob `{base[:12]}`' if base else 'whole file'


def stored(root, name):
    """(blob id, bytes) of a blob named by its abbreviated id or `<commit>:<path>`; (None, None) when the repository lacks it."""
    r = subprocess.run(['git', 'rev-parse', '--verify', '--quiet', name + ('' if ':' in name else '^{blob}')], cwd=root, capture_output=True, text=True)
    return (None, None) if r.returncode else (r.stdout.strip(), git(root, 'cat-file', 'blob', r.stdout.strip(), raw=True))


def tokens(data):
    """The comment-stripped tokens of a header's bytes."""
    return [t for t, *_ in cpp_tokens(data.decode(errors='replace'))]


def stale(root, headers, existing=False):
    """(header, reason) for every header outside Core full whose `Mutation sample` line is missing (unless existing),
    malformed, leaves a survivor not named as equivalent, or names a blob that does not stand for the header: neither the
    current one, nor one with the same comment-stripped tokens, nor one that `Machine code` lines of its evidence
    (06-compare.py same: identical, or printing only) tie to the current one (plan.alike; user decision 2026-12-20)."""
    out = []
    for h in headers:
        if core_full(h):
            continue
        try:
            found = sample_line(root, h)
        except ValueError as e:
            out.append((h, str(e)))
            continue
        if found is None:
            if not existing:
                out.append((h, f'no `Mutation sample` line in {evidence(h)}'))
            continue
        now = current(root, h)[:12]
        if now not in alike((Path(root) / evidence(h)).read_text(errors='replace'), {found['blob']}, kind=kind(h)):
            old = stored(root, found['blob'])[1]
            if old is None:
                out.append((h, f'{evidence(h)} samples blob {found["blob"]}, which this repository lacks, the header is {now}: delete the line and sample again'))
                continue
            if tokens(old) != tokens((Path(root) / h).read_bytes()):
                out.append((h, f'{evidence(h)} samples blob {found["blob"]}, the header is {now}'))
                continue
        if found['killed'] > found['total'] or found['total'] - found['killed'] != len(found['equivalent']):
            out.append((h, f'the sample in {evidence(h)} leaves {found["total"] - found["killed"]} survivors and names '
                           f'{len(found["equivalent"])} as equivalent'))
    return out


def sample_scope(root, header, data, now):
    """(base blob or None, changed lines or None) of a sample: since the blob the `Mutation sample` line names or, when that is the
    current one, the scope the line records, so that a rerun repeats it; without a usable line, since the header at the merge base
    with master. (None, None) is the whole file: a current line that says so, a header master lacks, or no merge base."""
    with contextlib.suppress(ValueError):
        if found := sample_line(root, header):
            name = found['base'] if found['blob'] == now[:12] else found['blob']
            if name is None:
                return None, None
            base, old = stored(root, name)
            if base:
                return base, sorted(changed_lines(old, data))
            print(f'NOTE blob {name} of the sample line is not in this repository: lines changed since master', flush=True)
    r = subprocess.run(['git', 'merge-base', 'master', 'HEAD'], cwd=root, capture_output=True, text=True)
    if r.returncode:
        print('NOTE no merge base with master: whole-file sample', flush=True)
        return None, None
    base, old = stored(root, f'{r.stdout.strip()}:{header}')
    return base, sorted(changed_lines(old, data)) if base else None


def library_path(arg):
    """arg as a path relative to ROOT: absolute, relative to ROOT when that file exists, else to the working directory."""
    p = Path(arg)
    if not p.is_absolute() and (ROOT / p).is_file():
        return p.as_posix()
    return Path(os.path.relpath(p.resolve(), ROOT)).as_posix()


def git(root, *args, raw=False):
    r = subprocess.run(['git', *args], cwd=root, capture_output=True)
    if r.returncode:
        raise Failure(f'git {" ".join(args)}: {r.stderr.decode(errors="replace").strip()}')
    return r.stdout if raw else [p for p in r.stdout.decode().split('\0') if p]


def changed(root, base='master'):
    """Headers changed against base: committed since the merge base, uncommitted or untracked, and still present."""
    paths = {*git(root, 'diff', '--name-only', '--no-renames', '-z', f'{base}...HEAD'),
             *git(root, 'diff', '--name-only', '--no-renames', '-z', 'HEAD'), *git(root, 'ls-files', '-o', '--exclude-standard', '-z')}
    return sorted(p for p in paths if HEADER.fullmatch(p) and (Path(root) / p).is_file())


def changed_lines(old, new):
    """1-based lines of new holding a statement whose comment-stripped tokens changed (cpp_tokens): every line of each
    statement (between `;`, `{` and `}`) that holds a changed token, and for a pure deletion those beside the gap, so a
    rewrapped or recommented line counts as unchanged (user decision 2026-12-20)."""
    a, b = cpp_tokens(old.decode(errors='replace')), cpp_tokens(new.decode(errors='replace'))
    marked = set()
    for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, [t for t, *_ in a], [t for t, *_ in b], autojunk=False).get_opcodes():
        if tag in ('replace', 'insert'):
            marked.update(range(j1, j2))
        elif tag == 'delete':
            marked.update(x for x in (j1 - 1, j1) if 0 <= x < len(b))
    lines, ends = set(), (';', '{', '}')
    for k in marked:
        s, e = k, k
        while s > 0 and b[s - 1][0] not in ends:
            s -= 1
        while e < len(b) - 1 and b[e][0] not in ends:
            e += 1
        lines.update(range(b[s][1], b[e][1] + 1))
    return lines


ZERO_ONE = re.compile(r'[01](?:[uU]?[lL]{0,2}|[lL]{1,2}[uU])')
COUNT = re.compile(r'(?:size|ssize|length|len|count|cnt|num|sz|[nmNM]|\w*_(?:size|count|len|cnt|n))')
INTEGRAL = {'int', 'uint', 'lng', 'ulng', 'size_t', 'unsigned', 'signed', 'long', 'short', 'int32_t', 'uint32_t', 'int64_t', 'uint64_t', 'ptrdiff_t'}
READS = {'size', 'length', 'empty', 'count', 'find', 'at', 'begin', 'end', 'front', 'back', 'data'}  # members that change no size


def size_of(bound):
    """Whether tokens are evidently a size or count: a count name (COUNT) or member, `X.size()` (`length`, `count`),
    `size(X)` or `sizeof(...)`, under any integral cast."""
    while True:  # strip casts: int(x), (int)x, static_cast<int>(x)
        if len(bound) > 3 and bound[0] in INTEGRAL and bound[1] == '(' and closing(bound, 1) == len(bound) - 1:
            bound = bound[2:-1]
        elif len(bound) > 3 and bound[0] == '(' and bound[1] in INTEGRAL and bound[2] == ')':
            bound = bound[3:]
        elif len(bound) > 5 and bound[:2] == ['static_cast', '<'] and bound[2] in INTEGRAL and bound[3:5] == ['>', '('] and closing(bound, 4) == len(bound) - 1:
            bound = bound[5:-1]
        else:
            break
    chain = lambda xs: len(xs) % 2 == 1 and all(re.fullmatch(r'[A-Za-z_]\w*', x) for x in xs[::2]) and all(x in ('.', '->') for x in xs[1::2])
    if chain(bound) and COUNT.fullmatch(bound[-1]):
        return True
    if len(bound) >= 4 and bound[-2:] == ['(', ')'] and bound[-3] in ('size', 'length', 'count') and chain(bound[:-2]):
        return True
    call = bound[2:] if bound[:2] == ['std', '::'] else bound
    return len(call) > 3 and call[0] in ('size', 'sizeof') and call[1] == '(' and closing(call, 1) == len(call) - 1


def written(body, name):
    """Whether tokens of a loop body may change name: assigned, stepped, read into (`>>`), its address taken, passed as an
    argument or calling a member other than READS."""
    writes = ('=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<=', '>>=', '++', '--')
    return any(x == name and (q + 1 < len(body) and body[q + 1] in writes or q > 0 and body[q - 1] in ('++', '--', '&', '>>')
                              or q > 0 and body[q - 1] in ('(', ',') and q + 1 < len(body) and body[q + 1] in (')', ',')
                              or body[q + 1:q + 2] in (['.'], ['->']) and body[q + 3:q + 4] == ['('] and body[q + 2] not in READS)
               for q, x in enumerate(body))


def bounded_counter(data, line, before, after):
    """Whether the mutant that rewrites `before`, line `line` of data as mewt prints it (indentation stripped), into `after`
    turns `<` into `!=` in the condition of a for loop whose integral counter evidently starts at or below its bound (0
    against a size or count, 0 or 1 against a literal at least the start, or a start the enclosing function asserts `<=`
    the bound as a whole conjunct), steps by one and is not written in the body, nor the bound: then `!=` stops the loop
    where `<` does, so the mutant is equivalent and skipped (user decision 2026-12-20)."""
    c = next((k for k, (x, y) in enumerate(zip(before, after)) if x != y), None)
    if c is None or before[c:c + 1] != '<' or before[c + 1:c + 2] in ('<', '=') or after[c:c + 2] != '!=' or before[c + 1:] != after[c + 2:]:
        return False
    text = data.decode(errors='replace')
    lines = text.split('\n')
    if not 1 <= line <= len(lines) or lines[line - 1].strip() != before.strip():
        return False
    at = sum(len(l) + 1 for l in lines[:line - 1]) + len(lines[line - 1]) - len(lines[line - 1].lstrip()) + c
    toks = cpp_tokens(text)
    t = [x for x, *_ in toks]
    k = next((i for i, x in enumerate(toks) if x[2] == at), None)
    if k is None or k < 2 or t[k] != '<':
        return False
    o = k  # the `(` opening the for's clauses
    depth, semis = 0, []
    while o > 0:
        o -= 1
        if t[o] in (')', ']'):
            depth += 1
        elif t[o] in ('(', '['):
            if depth == 0:
                break
            depth -= 1
        elif t[o] == ';' and depth == 0:
            semis.append(o)
    if t[o] != '(' or o == 0 or t[o - 1] != 'for' or len(semis) != 1:
        return False
    first, end = semis[0], closing(t, o)
    second = next((i for i in range(k, end) if t[i] == ';'), None)
    if second is None or k != first + 2:
        return False
    i, init, bound, step = t[first + 1], t[o + 1:first], t[k + 1:second], t[second + 1:end]
    if not re.fullmatch(r'[A-Za-z_]\w*', i) or step not in (['++', i], [i, '++'], [i, '+=', '1']) or i not in init or not bound:
        return False
    kind, start = init[:init.index(i)], init[init.index(i) + 1:]
    start = start[1:] if start[:1] == ['='] else start[1:-1] if start[:1] in (['{'], ['(']) and start[-1:] in (['}'], [')']) else None
    if not start or ',' in start or not kind or not all(x in INTEGRAL or x in ('std', '::', 'auto') for x in kind):
        return False
    if 'auto' in kind and not (len(start) == 1 and re.fullmatch(r'\d+', start[0])):  # auto takes an int only from a literal
        return False
    literal = len(bound) == 1 and re.fullmatch(r'\d+[uUlL]*', bound[0])
    zero_one = len(start) == 1 and ZERO_ONE.fullmatch(start[0])
    counted = zero_one and (int(bound[0].rstrip('uUlL')) >= int(start[0][0]) if literal else start[0][0] == '0' and size_of(bound))
    if not counted:  # an assertion before the loop in the enclosing blocks: assert(start <= bound) or assert(bound >= start)
        j, depth, seen = o - 1, 0, []
        while j >= 0:
            if t[j] == '}':
                depth += 1
            elif t[j] == '{':
                if depth == 0:
                    if any(x in ('struct', 'class', 'union', 'namespace') for x in t[max(0, j - 12):j]) and ')' not in t[max(0, j - 3):j]:
                        break
                else:
                    depth -= 1
            elif depth == 0 and t[j] == 'assert' and j + 1 < len(t) and t[j + 1] == '(':
                a = t[j + 2:closing(t, j + 1)]
                if not {'||', '!', '?', 'or', 'not'} & set(a):
                    parts, d, last = [], 0, 0
                    for q, x in enumerate(a + ['&&']):
                        d += (x in ('(', '[', '{')) - (x in (')', ']', '}'))
                        if x in ('&&', 'and') and d == 0:
                            parts.append(a[last:q])
                            last = q + 1
                    seen += parts
            j -= 1
        if not any(a in (start + ['<='] + bound, bound + ['>='] + start) for a in seen):
            return False
    body = (t[end + 1:closing(t, end + 1) + 1] if end + 1 < len(t) and t[end + 1] == '{'
            else t[end + 1:next((q for q in range(end + 1, len(t)) if t[q] == ';'), len(t)) + 1])
    names = {x for x in bound if re.fullmatch(r'[A-Za-z_]\w*', x) and x not in INTEGRAL and x not in READS | {'std', 'sizeof', 'static_cast'}}
    return not any(written(body, x) for x in {i} | names)


def install(prefix, url=MEWT_URL, digest=MEWT_SHA256, build=False):
    """Download and verify the pinned release, then link PREFIX/bin/mewt: the binary archive's regular files flattened
    into PREFIX/opt/mewt-MEWT_VERSION, or with build (arm64, which has no release binary) the source archive built there
    by cargo --locked."""
    prefix = Path(prefix).expanduser().resolve()
    dest, link = prefix / 'opt' / f'mewt-{MEWT_VERSION}', prefix / 'bin' / 'mewt'
    if build:
        cargo = re.search(r'(\d+)\.(\d+)', subprocess.run(['cargo', '--version'], capture_output=True, text=True).stdout or '') \
            if shutil.which('cargo') else None
        if not cargo or (int(cargo[1]), int(cargo[2])) < RUST_FLOOR:
            raise Failure(f'building mewt needs cargo {".".join(map(str, RUST_FLOOR))} or newer (Ubuntu: sudo apt install cargo; '
                          'Arch: sudo pacman -S rust); nothing installed')
    with tempfile.TemporaryDirectory(prefix='cp-mewt-') as d:
        archive = Path(d) / 'mewt.tar'
        with urllib.request.urlopen(url, timeout=120) as r, open(archive, 'wb') as f:
            shutil.copyfileobj(r, f)
        have = hashlib.sha256(archive.read_bytes()).hexdigest()
        if have != digest:
            raise Failure(f'{url} has sha256 {have}, expected {digest}; nothing installed')
        with tarfile.open(archive) as tar:
            if build:
                try:
                    tar.extractall(Path(d) / 'src', filter='data')  # keeps every member, link included, inside the tree
                except tarfile.TarError as e:
                    raise Failure(f'{url}: unsafe archive member ({e}); nothing installed') from None
                tree = next((c.parent for c in sorted((Path(d) / 'src').glob('*/Cargo.lock'))), None)
                if tree is None:
                    raise Failure(f'{url} holds no Cargo.lock; nothing installed')
                print(f'building mewt {MEWT_VERSION} from source with cargo (several minutes)', flush=True)
                r = subprocess.run(['cargo', 'install', '--locked', '--path', str(tree), '--root', str(Path(d) / 'out')],
                                   capture_output=True, text=True)
                if r.returncode or not (Path(d) / 'out/bin/mewt').is_file():
                    raise Failure(f'cargo install exited {r.returncode}; nothing installed\n{tail(r.stdout + r.stderr)}')
                files = {'mewt': (Path(d) / 'out/bin/mewt').read_bytes()}
            else:
                members = [m for m in tar.getmembers() if m.isfile()]
                files = {Path(m.name).name: tar.extractfile(m).read() for m in members}
                modes = {Path(m.name).name: m.mode for m in members}
                if 'mewt' not in files:
                    raise Failure(f'{url} holds no mewt executable; nothing installed')
        dest.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            target = dest / name
            target.write_bytes(data)
            target.chmod(0o755 if build or modes[name] & 0o111 else 0o644)
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.is_file():
        link.unlink()
    link.symlink_to(dest / 'mewt')
    print(f'installed mewt {MEWT_VERSION} in {dest}, linked as {link}')
    if Path(shutil.which('mewt') or '/').resolve() != (dest / 'mewt').resolve():
        print(f'WARNING {link.parent} is not first on PATH for mewt: add it before campaigns run, or they SKIP', flush=True)


def mewt_version():
    """The installed mewt version string, '' when it prints none, None when mewt is not on PATH."""
    if not shutil.which('mewt'):
        return None
    m = re.search(r'\d+\.\d+\.\d+', subprocess.run(['mewt', '--version'], capture_output=True, text=True).stdout)
    return m[0] if m else ''


def mewt(shard, *args):
    r = subprocess.run(['mewt', *args, '--log.color', 'off'], cwd=shard, capture_output=True, text=True)
    if r.returncode:
        raise Failure(f'mewt {" ".join(args)} exited {r.returncode} in {shard}\n{tail(r.stdout + r.stderr)}')
    return r.stdout


def tail(text, n=40):
    return '\n'.join(text.splitlines()[-n:])


def sync(root, shard):
    """Copy the working tree's tracked and untracked, not ignored files (outside UNCOPIED) into shard."""
    for p in dict.fromkeys(git(root, 'ls-files', '-co', '--exclude-standard', '-z')):
        src, dst = root / p, shard / p
        if p.startswith(UNCOPIED) or not (src.is_file() or src.is_symlink()):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        shutil.copy2(src, dst, follow_symlinks=False)


def measured(cmd, cwd, env=None):
    """(seconds, exit status, output, peak MB of its largest process) of one run of cmd."""
    with tempfile.NamedTemporaryFile('r', prefix='cp-mutation-rss-') as rss:
        probe = [sys.executable, '-c', 'import resource, subprocess, sys; c = subprocess.run(sys.argv[2:]).returncode; '
                 'open(sys.argv[1], "w").write(str(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)); sys.exit(c)', rss.name, *cmd]
        start = time.monotonic()
        p = subprocess.Popen(probe, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        try:
            output = p.communicate()[0]
        except BaseException:  # a stopped campaign takes the capped tester down with it
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            raise
        return time.monotonic() - start, p.returncode, output, int(rss.read() or 0) >> 10


def available_mb():
    """MemAvailable in MB (16384 without /proc/meminfo)."""
    m = re.search(r'^MemAvailable:\s+(\d+)', Path('/proc/meminfo').read_text(), re.M) if Path('/proc/meminfo').is_file() else None
    return int(m[1]) >> 10 if m else 16384


def tester_cap(tester):
    """The memory cap the tester runs under: its ensure(mb=...) or the default."""
    m = re.search(r'ensure\([^)]*mb=(\d+)', tester.read_text(errors='replace'))
    return int(m[1]) if m else _00_memory_cap.MAIN_MB


def ccache_dir(work):
    """The campaign's own ccache directory, XDG_CACHE_HOME/cp-mutation/<hash of the workdir's path>, on disk because a workdir
    often lies on tmpfs, where a Core campaign's objects would hold up to ccache's 5 GiB default of memory; first deletes
    every such directory whose workdir is gone (user decision 2026-11-12)."""
    base = Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'cp-mutation'
    with contextlib.suppress(OSError):  # housekeeping: an unreadable directory or entry ends it, never the campaign
        for d in base.glob('*/workdir'):
            w = Path(d.read_text(errors='replace')) if d.is_file() else None
            if w is not None and not (w.is_absolute() and w.is_dir()):  # an empty or cut owner file counts as gone
                shutil.rmtree(d.parent, ignore_errors=True)
    cache = base / hashlib.sha256(str(work).encode()).hexdigest()[:16]
    try:
        cache.mkdir(parents=True, exist_ok=True)
        (cache / 'workdir').write_text(str(work))
    except OSError as e:
        raise Failure(f'cannot create the campaign cache {cache}: {e.strerror or e}') from None
    return cache


def capped(cmd, mb, need=None):
    """cmd in its own memory-capped scope, admitted by the memory gate once need MB (default mb) are free."""
    return [sys.executable, str(HERE / '_00_memory_cap.py'), '--mb', str(mb), *(['--need', str(need)] if need is not None else []), '--', *cmd]


def traced(path):
    """The build records of a trace file (the test runner's CP_TEST_TRACE: output, sources, digest, lines), [] without one."""
    return [json.loads(line) for line in path.read_text().splitlines()] if path.is_file() else []


def span(plain, mutated):
    """The 1-based lines of plain that mutated changes (the line an insertion lands on)."""
    head = len(os.path.commonprefix([plain, mutated]))
    back = len(os.path.commonprefix([plain[head:][::-1], mutated[head:][::-1]]))
    return range(plain.count(b'\n', 0, head) + 1, plain.count(b'\n', 0, max(head, len(plain) - back - 1)) + 2)


def first(records, lines):
    """The outputs of a baseline trace that a mutant of ``lines`` builds first: those whose line table holds one of the lines,
    and those without a table built from the sources of one that does (the optimized build beside the debug build)."""
    hit = [r for r in records if r['lines'] and not set(lines).isdisjoint(r['lines'])]
    return [r['output'] for r in records if r in hit or not r['lines'] and any(r['sources'] == h['sources'] for h in hit)]


def one(a):
    """`test WORKDIR HEADER STAGE -- COMMAND`, the command of a stage's baseline and of each of its mutants, run in a shard:
    COMMAND with the test runner writing its builds to WORKDIR/trace/STAGE/<blob of the shard's header>. The campaign's
    baseline (CP_MUTATION_BASELINE) also records which lines of the header each build compiles and runs every binary
    (CP_TEST_CACHE=fresh: its time and memory set the mutants' limits). A mutant, whose header differs from WORKDIR/header,
    builds first what compiles its lines (CP_TEST_FIRST), and a binary of it identical to a baseline's is not run again (the
    result cache of _00_cpp_test_runner.py). mewt's own check of the unmutated header in each shard writes no trace."""
    mutated, plain = Path(a.header).read_bytes(), (Path(a.workdir) / 'header').read_bytes()
    folder, env = Path(a.workdir) / 'trace' / a.stage, dict(os.environ)
    if mutated != plain or env.pop('CP_MUTATION_BASELINE', None):
        folder.mkdir(parents=True, exist_ok=True)
        env['CP_TEST_TRACE'] = str(folder / blob(mutated))
        Path(env['CP_TEST_TRACE']).write_text('')
        if mutated == plain:
            env |= dict(CP_TEST_CACHE='fresh', CP_TEST_TRACE_LINES=Path(a.header).name)
        else:
            env['CP_TEST_FIRST'] = ':'.join(first(traced(folder / blob(plain)), span(plain, mutated)))
    os.execvpe(a.command[0], a.command, env)


def binaries(work, data, m):
    """What the builds of a survivor's tests say: 'identical' when in every stage each build of the unmutated header was
    made with the same digest and some build compiles a changed line (no instantiation the tests build can tell the two apart,
    which says nothing of one they do not build: 05-testing.md, Mutation Testing),
    'identical, line not compiled' when none does (code no test instantiates: a survivor like any other), 'differ', or
    'not traced' (a tester that links without the shared Builder, a mutant record without its offset)."""
    old, new, at = m['old_text'].encode(), m['new_text'].encode(), m.get('byte_offset')
    if at is None or data[at:at + len(old)] != old:
        return 'not traced'
    mutated = data[:at] + new + data[at + len(old):]
    lines, same, compiled, key = set(span(data, mutated)), True, False, lambda rs: sorted((r['output'], r['digest']) for r in rs)
    folders = sorted((work / 'trace').glob('*'))
    for folder in folders:
        base, mine = traced(folder / blob(data)), traced(folder / blob(mutated))
        if not base or not mine or not all(r['digest'] for r in base + mine):
            return 'not traced'
        same, compiled = same and key(base) == key(mine), compiled or any(lines & set(r['lines'] or ()) for r in base)
    return 'not traced' if not folders else 'differ' if not same else 'identical' if compiled else 'identical, line not compiled'


def interrupt(procs):
    """Stop mewt as Ctrl-C does (it restores the target), killing what still runs after 120 s."""
    for p in procs:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGINT)
            except ProcessLookupError:
                pass
    end = time.monotonic() + 120
    for p in procs:
        try:
            p.wait(max(0, end - time.monotonic()))
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()


def stage(name, todo, cmd, timeout, deadline):
    """Run `mewt test` on each shard's ids (todo: shard -> ids) concurrently; False when the deadline stopped it. A shard
    that fails before the deadline raises Failure with its log."""
    queue, running = [s for s in todo if todo[s]], {}
    if time.monotonic() >= deadline:
        return False
    for s in queue:
        (s / f'{name}.ids').write_text(''.join(f'{i}\n' for i in todo[s]))
    try:
        while queue or running:
            while queue:
                s = queue.pop(0)
                log = open(s / f'{name}.log', 'w')
                running[s] = subprocess.Popen(['mewt', 'test', '--ids-file', f'{name}.ids', '--test.cmd', cmd, '--test.timeout',
                                               str(timeout), '--log.color', 'off'], cwd=s, stdout=log, stderr=subprocess.STDOUT,
                                              start_new_session=True), log
            for s, (p, log) in list(running.items()):
                if p.poll() is not None:
                    log.close()
                    del running[s]
                    if p.returncode:
                        raise Failure(f'{name}: mewt test exited {p.returncode} in shard {s.name}\n'
                                      + tail((s / f'{name}.log').read_text(errors='replace')))
            if running and time.monotonic() >= deadline:
                return False
            time.sleep(0.5)
        return True
    finally:
        interrupt([p for p, _ in running.values()])
        for _, log in running.values():
            log.close()


def outcomes(shards):
    """{id: (status, mutant)}: each mutant's latest outcome over the shards (any shard may test any mutant)."""
    res = {}
    for s in shards:
        for r in json.loads(mewt(s, 'results', '--all', '--format', 'json'))['results']:
            o = r.get('outcome')
            when = o and re.fullmatch(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?Z', o['time'])
            if o and not when:
                raise Failure(f'mewt outcome time {o["time"]!r} is not UTC ISO 8601')
            when = when and (when[1], (when[2] or '').ljust(12, '0'))  # fractions of varying length compare as numbers
            if o and (r['mutant']['id'] not in res or when > res[r['mutant']['id']][2]):
                res[r['mutant']['id']] = o['status'], r['mutant'], when
    return {i: v[:2] for i, v in res.items()}


def unchanged(header, shards):
    """Raise Failure when mewt left a mutant in a shard's copy of the header."""
    bad = [s.name for s in shards if (s / header).read_bytes() != (ROOT / header).read_bytes()]
    if bad:
        raise Failure(f'mewt left a mutated {header} in shard(s) {", ".join(bad)}; the outcomes after it are unreliable')


def severity_map(shard):
    text = mewt(shard, 'print', 'mutations')  # in a shard: mewt creates its database in the working directory
    cpp = text.split('Available mutations for cpp:', 1)[-1].split('Available mutations for', 1)[0]
    return {m[1]: m[2].lower() for m in re.finditer(r'\[(\w+)\].*\(Severity: (\w+)\)', cpp)}


def stratified(classes, sample, seed):
    """{severity: sorted ids}, at most `sample` ids of {severity: ids} in all: a fifth high, half medium, the rest low,
    each class drawn uniformly with the seed. A share a class cannot fill passes to the next class, and what the last one
    leaves goes back to the first classes that hold more."""
    rng, take, spare = random.Random(seed), {}, 0
    share = dict(zip(SEVERITIES, (sample // 5, sample // 2, sample - sample // 5 - sample // 2)))
    for s in SEVERITIES:
        take[s] = min(len(classes[s]), share[s] + spare)
        spare += share[s] - take[s]
    for s in SEVERITIES:
        more = min(len(classes[s]) - take[s], spare)
        take[s], spare = take[s] + more, spare - more
    return {s: sorted(rng.sample(sorted(classes[s]), take[s])) for s in SEVERITIES}


def scope(header, data, now, whole):
    """(base blob or None, changed lines or None): lines changed since the recorded blob, None for the whole file."""
    found = record(ROOT, header)
    if whole or found is None:
        return None, None
    have = found[0]
    if have == now:  # current: no git lookup, the blob may be uncommitted
        if found[1] == 0:
            return have, []
        print(f'NOTE the record of blob {have[:12]} leaves mutants untested: whole-file campaign', flush=True)
        return None, None
    try:
        old = git(ROOT, 'cat-file', 'blob', have, raw=True)
    except Failure:
        print(f'NOTE blob {have[:12]} of the record is not in this repository: whole-file campaign', flush=True)
        return None, None
    return have, sorted(changed_lines(old, data))


def stop(*_):
    """SIGTERM or SIGHUP: stop as Ctrl-C does, once (a group signal also reaches us through the supervisor)."""
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, signal.SIG_IGN)
    raise KeyboardInterrupt



def campaign(a):
    header = library_path(a.header)
    if not HEADER.fullmatch(header) or not (ROOT / header).is_file():
        raise Failure(f'{a.header}: not a library header (0N-<folder>/<NN-name>.hpp, aggregates excluded)')
    folder, stem = header.split('/')[0], Path(header).stem
    tester = f'96-Local Testing/{folder}/{stem.removesuffix("_lite")}_tester.py'  # a Lite form's is its header's
    if not (ROOT / tester).is_file():
        raise Failure(f'{tester} does not exist: a header without its tester cannot be mutation-tested')
    version = mewt_version()
    if version != MEWT_VERSION:
        found = 'mewt not found' if version is None else f'mewt {version or "of unknown version"} found'
        print(f"SKIP mutation {header}: {found}, needs {MEWT_VERSION}; python3 '96-Local Testing/04-mutation.py' install")
        return 0
    os.environ['CP_TEST_PREFLIGHT'] = '0'  # a campaign is no tester: no quick pre-flight rerun of it under CP_TEST_MODE
    os.environ['CP_TEST_FAIL_FAST'] = '1'  # a Core tester makes each build when first run and stops at the first failure (user decision 2026-11-17)
    _00_memory_cap.ensure(force=True, need=0)  # the wrapper and mewt; every test runs in its own capped scope, which the gate admits
    for sig in (signal.SIGTERM, signal.SIGHUP):  # a killed background run stops its shards as Ctrl-C does
        if signal.getsignal(sig) is not signal.SIG_IGN:
            signal.signal(sig, stop)
    data, now = (ROOT / header).read_bytes(), current(ROOT, header)
    work = Path(a.workdir).resolve() if a.workdir else None
    if work and work.is_relative_to(ROOT):
        raise Failure(f'{work} lies in the checkout, which every shard copies: choose a workdir outside it')
    meta_path = work and work / 'campaign.json'
    prior = json.loads(meta_path.read_text()) if meta_path and meta_path.is_file() else None
    if prior and (prior['header'], prior['blob']) == (header, now) and not a.whole:
        base, lines = prior['spec']['base'], None  # resume: a campaign keeps its scope once its record is current
    else:
        base, lines = getattr(a, 'scope', None) or scope(header, data, now, a.whole)
        if base == now:
            print(f'PASS {header}: the record already names blob {now[:12]}; --whole reruns the whole file')
            return 0
    sample = a.sample
    spec = dict(severity=a.severity, mutations=a.mutations, base=base, seed=a.seed, sample=sample)
    work = work or Path(tempfile.mkdtemp(prefix=f'cp-mutation-{stem}-'))
    meta_path = work / 'campaign.json'
    if work.is_dir() and any(f.name != '.lock' for f in work.iterdir()) and not meta_path.is_file():
        raise Failure(f'{work} is not empty and holds no campaign.json')
    work.mkdir(parents=True, exist_ok=True)
    lock = open(work / '.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise Failure(f'another run uses {work}') from None
    if meta_path.is_file():
        meta = json.loads(meta_path.read_text())
        if (meta['header'], meta['blob'], meta['spec']) != (header, now, spec):
            raise Failure(f'{work} holds a campaign on {meta["header"]} blob {meta["blob"][:12]} sample {meta["spec"]}, not {header} '
                          f'blob {now[:12]} sample {spec}: start a new --workdir')
    else:
        meta = None
    where = os.environ.get('CP_MUTATION_LOCK') or Path(os.environ.get('XDG_RUNTIME_DIR') or tempfile.gettempdir()) / 'cp-mutation.lock'
    try:
        machine = open(where, 'w')
    except OSError as e:
        raise Failure(f'cannot open the campaign lock {where}: {e.strerror}') from None
    try:
        fcntl.flock(machine, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:  # concurrent campaigns would share memory and CPU: false catches by cap or timeout
        print(f'WAIT another campaign holds {machine.name}; this one starts when it ends', flush=True)
        fcntl.flock(machine, fcntl.LOCK_EX)
    if current(ROOT, header) != now:
        raise Failure(f'{header} changed while this run waited for the campaign lock: run it again')
    os.environ['CCACHE_DIR'] = str(ccache_dir(work))  # mutant objects, which only this campaign reuses, filled and evicted the shared cache
    os.environ['CP_TEST_CACHE_DIR'] = os.environ['CCACHE_DIR'] + '/results'  # and so would their runs' records
    (work / 'header').write_bytes(data)  # the unmutated header for one(), which runs in a shard
    budget = a.memory_mb or available_mb() - 2048
    own = tester_cap(ROOT / tester)
    shards = [work / f's{k}' for k in range(meta['jobs'] if meta else a.jobs)]
    shards[0].mkdir(parents=True, exist_ok=True)
    for s in shards:
        if s.is_dir():
            sync(ROOT, s)
    print(f'MUTATION {header} blob {now[:12]} tester {tester} (cap {own} MB) workdir {work}; memory budget {budget} MB', flush=True)
    usage = subprocess.run([sys.executable, tester, '--help'], cwd=shards[0], capture_output=True, text=True, env=dict(os.environ, COLUMNS='1000')).stdout
    two, rest = '--configuration' in usage, 'checked,ASan-UBSan' + (',native' if 'ASan-UBSan and native' in ' '.join(usage.split()) else '')
    run = lambda mode, *rest: [sys.executable, tester, '--mode', mode, '--seed', str(a.seed), *rest]
    stages = ([('quick', run('quick', '--configuration', 'optimized')), ('full-optimized', run('full', '--configuration', 'optimized')),
               ('full-rest', run('full', '--configuration', rest))] if two else [('quick', run('quick')), ('full', run('full'))])
    if meta is None:
        (shards[0] / 'mewt.toml').write_text(f'[targets]\ninclude = [{json.dumps(header)}]\n\n[test]\n'
                                             f'cmd = {json.dumps(shlex.join(stages[0][1]))}\ntimeout = 600\n')
        mewt(shards[0], 'mutate')
        listing = lambda *f: [(int(m[1]), range(int(m[2]), int(m[3] or m[2]) + 1)) for m in re.finditer(
            r'^\s*\[\w+ (\d+)\] Lines? (\d+)(?:-(\d+))?:', mewt(shards[0], 'print', 'mutants', *f), re.M)]
        types = ['--mutation-types', a.mutations] if a.mutations else []
        keep = set(lines) if lines is not None else None
        generated = len(mewt(shards[0], 'print', 'mutants', '--format', 'ids').split())
        found = listing()
        if len(found) != generated:
            raise Failure(f'parsed {len(found)} of the {generated} mutants mewt lists: the `print mutants` format changed')
        skip = set() if types else {i for i, _ in listing('--mutation-types', ','.join(SKIPPED))}
        bounded = {int(m[1]) for m in re.finditer(r"^\s*\[COS (\d+)\] Line (\d+): '(.*)' -> '(.*)'$", mewt(shards[0], 'print', 'mutants'), re.M)
                   if bounded_counter(data, int(m[2]), m[3], m[4])}
        if bounded:
            print(f'NOTE {len(bounded)} mutants turn < into != on a bounded loop counter, equivalent and skipped: {" ".join(map(str, sorted(bounded)))}', flush=True)
        skip |= bounded
        classes = {s: [i for i, span in listing('--severity', s, *types) if i not in skip and (keep is None or keep.intersection(span))]
                   if not a.severity or s in a.severity.split(',') else [] for s in SEVERITIES}
        chosen = sorted(i for ids in classes.values() for i in ids)
        if not types and not a.severity and keep is None and chosen != sorted(i for i, _ in found if i not in skip):
            raise Failure(f'the severities {", ".join(SEVERITIES)} hold {len(chosen)} of the {generated} mutants: mewt changed its classes')
        strata = stratified(classes, sample, a.seed) if 0 < sample < len(chosen) else None
        meta = dict(header=header, blob=now, spec=spec, lines=None if keep is None else len(keep), seed=a.seed, jobs=len(shards),
                    generated=generated, candidates=len(chosen), stages={}, unconfirmed={},
                    strata=strata and {s: len(ids) for s, ids in strata.items()},
                    selected=sorted(i for ids in strata.values() for i in ids) if strata else chosen)
        for s in shards[1:]:
            shutil.copytree(shards[0], s, symlinks=True)
        meta_path.write_text(json.dumps(meta) + '\n')
    selected = set(meta['selected'])
    deadline = time.monotonic() + 60 * a.budget
    order = random.Random(a.seed).sample(sorted(selected), len(selected))
    complete, stopped = True, None
    for name, cmd in stages:
        cmd = [sys.executable, str(HERE / '04-mutation.py'), 'test', str(work), header, name, '--', *cmd]  # one()
        seen = outcomes(shards)
        pending = [i for i in order if i not in seen or seen[i][0] not in CAUGHT]
        if not pending and name not in meta['unconfirmed'].values():
            continue
        if time.monotonic() >= deadline:
            complete, stopped = False, name
            break
        ran = None
        with gate.held(own, f'{name} baseline', until=deadline) as admitted:  # admitted here, so the time measured excludes the queue
            if admitted and time.monotonic() < deadline:
                ran = measured(capped(cmd, own, 0), shards[0], dict(os.environ, CCACHE_RECACHE='1', CP_MUTATION_BASELINE='1'))  # a mutant compiles, so its limits must cover a compile
        if ran is None:  # the budget ran out in the memory queue
            complete, stopped = False, name
            break
        seconds, code, output, peak = ran
        if code:
            raise Failure(f'{name} baseline failed (exit {code}): {shlex.join(cmd)}\n{tail(output)}')
        timeout = a.timeout or max(60, math.ceil(3 * seconds))
        mb = min(own, max(1024, 3 * peak))  # each test in its own scope: a runaway mutant dies alone
        width = max(1, min(len(shards), budget // mb))
        scoped = [int(x) for x in re.findall(r'^MEMORY peak=(\d+)MB', output, re.M)]  # the baseline's scope: all its builds at once
        need = min(mb, gate.need_of(max(scoped), mb)) if scoped and max(scoped) > 0 else mb
        start = time.monotonic()
        for part in ('', '-alone'):
            if part:  # a timeout among concurrent tests may be a slow survivor: it counts once it recurs with the CPU to itself
                seen = outcomes(shards)
                ids = [i for i in order if meta['unconfirmed'].get(str(i)) == name and seen[i][0] == 'Timeout']
                meta['unconfirmed'] = {k: v for k, v in meta['unconfirmed'].items() if v != name or int(k) in ids}
            builds = (1 if name != 'full-rest' else 2) if two else 3  # a test's builds run at once
            ids, w = (ids, max(1, min(width, len(ids)) // builds)) if part else (pending, width)
            if not ids:
                continue
            print(f'{name}{part}: {len(ids)} mutants on {w} of {len(shards)} shards; baseline {seconds:.1f} s, peak {peak} MB; per mutant '
                  f'timeout {timeout} s, cap {mb} MB; about {math.ceil(len(ids) * seconds / w / 60)} min, budget left '
                  f'{(deadline - time.monotonic()) / 60:.0f} min', flush=True)
            with gate.held(w * need, name + part, until=deadline) as admitted:  # one reservation for the stage: a queued mutant would hit its timeout
                complete = admitted and stage(name + part, {s: ids[k::w] for k, s in enumerate(shards[:w])}, shlex.join(capped(cmd, mb, 0)), timeout, deadline)
            unchanged(header, shards)
            kills = (_00_memory_cap.cgroup_stats() or (0, 0))[1] if os.environ.get('CP_MEMORY_CAPPED', 'none') != 'none' else 0
            if kills:
                raise Failure(f'{name}: the campaign cap killed {kills} process(es) outside the per-mutant scopes; outcomes are unreliable')
            seen = outcomes(shards)
            if part and complete:
                meta['unconfirmed'] = {k: v for k, v in meta['unconfirmed'].items() if v != name}
            elif not part:
                meta['unconfirmed'] |= {str(i): name for i in ids if seen.get(i, ('',))[0] == 'Timeout'}
            meta_path.write_text(json.dumps(meta) + '\n')
            if not complete:
                stopped = name + part
                break
        meta['stages'][name] = meta['stages'].get(name, 0) + round(time.monotonic() - start)
        meta_path.write_text(json.dumps(meta) + '\n')
        if not complete:
            break
    report(meta, {i: v for i, v in outcomes(shards).items() if i in selected}, stopped, work, getattr(a, 'cmd', 'run') == 'run')
    if complete:
        git(ROOT, 'hash-object', '-w', '--', header)  # the recorded blob stays readable for the next diff scope
    return 0 if complete else 3


def sample(a):
    """`sample HEADER` (module docstring): the header's sample, then its Lite form's in a workdir of its own (05-testing.md,
    Coverage: a form is sampled within its header's stage); the worse exit status."""
    header = library_path(a.header)
    form = header if LITE.search(header) else header[:-4] + '_lite.hpp'
    if form == header or not (ROOT / form).is_file():
        return sample_one(a)
    code = 0
    for path in (header, form):
        print(f'\nSAMPLE {path}', flush=True)
        code = max(code, sample_one(argparse.Namespace(**dict(vars(a), header=path, workdir=a.workdir and str(Path(a.workdir) / Path(path).stem)))))
    return code


def sample_one(a):
    """The campaign of one file's mutation sample and the check of its evidence line."""
    header = library_path(a.header)
    if not HEADER.fullmatch(header) or not (ROOT / header).is_file():
        raise Failure(f'{a.header}: not a library header (0N-<folder>/<NN-name>.hpp, aggregates excluded)')
    if core_full(header):
        print(f'PASS {header}: a Core full header takes no mutation sample (05-testing.md, Mutation Testing)')
        return 0
    os.environ['CP_TEST_PREFLIGHT'] = '0'  # as campaign(): no quick pre-flight rerun of this wrapper
    _00_memory_cap.ensure(force=True, need=0)  # before any output: the supervised rerun prints it
    version = mewt_version()
    if version != MEWT_VERSION:
        found = 'mewt not found' if version is None else f'mewt {version or "of unknown version"} found'
        raise Failure(f"{found}, the sample needs {MEWT_VERSION}: python3 '96-Local Testing/04-mutation.py' install")
    data, now = (ROOT / header).read_bytes(), current(ROOT, header)
    work = Path(a.workdir).resolve() if a.workdir else None
    meta = work and work / 'campaign.json'
    prior = json.loads(meta.read_text()) if meta and meta.is_file() else None
    foreign = prior and (prior['header'], prior['blob']) != (header, now)  # a sample of another header or blob
    a.scope = None if prior and not foreign else sample_scope(ROOT, header, data, now)
    try:
        found = sample_line(ROOT, header)
    except ValueError as e:
        raise Failure(str(e)) from None
    if a.scope and a.scope[1] == []:
        if problems := stale(ROOT, [header], existing=True):
            print(f'FAIL {header}: {problems[0][1]}')
            return 1
        print(f'PASS {header}: no line changed since blob {a.scope[0][:12]}, no mutant to sample; '
              + (f'the evidence keeps {found["killed"]} of {found["total"]} killed' if found else 'without a sample line `check` needs --existing'))
        if found and found['blob'] != now[:12]:
            print(f'Its line renewed for the current blob, for {evidence(header)}:\n'
                  + sample_text(header, found['date'], now, found['base'], found['killed'], found['total'], found['equivalent']))
        return 0
    if foreign:
        shutil.rmtree(work)  # this command's own record
    temporary = work is None
    work = work or Path(tempfile.mkdtemp(prefix=f'cp-sample-{Path(header).stem}-'))
    a.workdir, meta = str(work), work / 'campaign.json'
    a.whole = False
    code = campaign(a)
    if code:
        return code
    report_ = json.loads((work / 'report.json').read_text())
    ran = json.loads(meta.read_text())
    selected, base, counts, survivors = len(ran['selected']), ran['spec']['base'], report_['counts'], sorted(report_['survivors'])
    killed = counts.get('TestFail', 0) + counts.get('Timeout', 0)
    if report_['untested'] or killed + len(survivors) != selected:
        raise Failure(f'{selected} sampled mutants: {killed} killed, {len(survivors)} survived, the rest untested or {counts}')
    want = sample_text(header, date.today().isoformat(), now, base, killed, selected, dict.fromkeys(survivors, '<note>'))
    print(f'\nSample line for {evidence(header)} (a survivor gets a test, or its <note> says why no input tells it apart):\n{want}')
    if temporary:
        shutil.rmtree(work, ignore_errors=True)
    problems = []
    if found is None or found['blob'] != now[:12]:
        problems.append(f'{evidence(header)} has no `Mutation sample` line for blob {now[:12]}')
    else:
        if scoped(found['base']) != scoped(base):
            problems.append(f'the line samples {scoped(found["base"])}, this run {scoped(base)}')
        if (found['killed'], found['total']) != (killed, selected):
            problems.append(f'the line records {found["killed"]} of {found["total"]} killed, this run {killed} of {selected}')
        if missing := [i for i in survivors if i not in found['equivalent']]:
            problems.append(f'survivors not named as equivalent: {", ".join(map(str, missing))}')
        if extra := sorted(set(found['equivalent']) - set(survivors)):
            problems.append(f'named as equivalent but killed or not sampled: {", ".join(map(str, extra))}')
    for problem in problems:
        print(f'FAIL {header}: {problem}')
    if not problems:
        print(f'PASS {header}: {killed} of {selected} killed, every survivor named as equivalent in {evidence(header)}')
    return int(bool(problems))


def report(meta, seen, stopped, work, record=True):
    complete = stopped is None
    counts = {}
    for status, _ in seen.values():
        counts[status] = counts.get(status, 0) + 1
    untested = len(meta['selected']) - len(seen) + counts.pop('Skipped', 0)
    timeouts, survived = counts.get('Timeout', 0), counts.get('Uncaught', 0)
    caught = counts.get('TestFail', 0) + timeouts
    other = {k: v for k, v in counts.items() if k not in (*CAUGHT, 'Uncaught')}
    spec = meta['spec']
    sample = ', '.join(x for x in (spec['severity'] and f'severity {spec["severity"]}', spec['mutations'] and f'types {spec["mutations"]}',
                                   meta.get('strata') and f'sample of {meta["candidates"]}: '
                                   + ', '.join(f'{n} {s}' for s, n in meta['strata'].items())) if x)
    where = 'whole file' if spec['base'] is None else f'{meta["lines"]} lines changed since blob `{spec["base"][:12]}`'
    print(f'{"COMPLETE" if complete else "STOPPED by the budget"}: {len(seen)} of {len(meta["selected"])} sampled mutants tested '
          f'({meta["generated"]} generated), {caught} caught ({timeouts} by timeout), {survived} survived, {untested} untested'
          + (f', other outcomes {other}' if other else '') + f'; stage seconds {meta["stages"]}')
    rank = severity_map(work / 's0')
    survivors = sorted((m['line_offset'] + 1, i, m) for i, (status, m) in seen.items() if status == 'Uncaught')
    data = (work / 'header').read_bytes()
    kinds = {i: binaries(work, data, m) for _, i, m in survivors}
    if survivors:
        cell = lambda t: '`' + re.sub(r'\s+', ' ', t).replace('|', '\\|').replace('`', "'")[:90] + '`'
        print('\n| Mutant | Line | Change | Test binaries |\n|---|---|---|---|')
        for line, i, m in survivors:
            print(f'| `{m["mutation_slug"]} {i}` ({rank.get(m["mutation_slug"], "?")}) | {line} | {cell(m["old_text"])} → {cell(m["new_text"])} | {kinds[i]} |')
        if same := sum(kind == 'identical' for kind in kinds.values()):
            print(f'\n{same} of the {len(survivors)} survivors left every test binary identical on a line the tests compile: equal for every instantiation built, to be closed as 05-testing.md (Mutation Testing) says')
    if complete and record:
        print(f'\nRecord: mewt {MEWT_VERSION} on blob `{meta["blob"]}` ({date.today().isoformat()}, seed {meta["seed"]}, {where}'
              + (f', {sample}' if sample else '') + f'): {len(meta["selected"])} mutants, {caught} caught ({timeouts} by timeout), '
              f'{survived} survived, {untested} untested.')
    elif not complete:
        print(f'\nNo record: {untested} sampled mutants are untested and stage {stopped} did not finish; rerun with the same --workdir '
              'to finish the campaign.')
    print(f'Workdir {work} (rerun with --workdir to continue or to retest survivors; delete it once recorded)', flush=True)
    (work / 'report.json').write_text(json.dumps(dict(header=meta['header'], blob=meta['blob'], complete=complete, counts=counts,
                                                      untested=untested, survivors=[i for _, i, _ in survivors], binaries=kinds, stages=meta['stages'])) + '\n')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='mutation campaign on one header')
    r.add_argument('header', help='library header (relative to the repository root or the working directory, or absolute)')
    r.add_argument('--budget', type=float, default=480, help='minutes for all stages (default 480); a stopped run resumes')
    r.add_argument('--jobs', type=int, default=min(6, max(1, (os.cpu_count() or 2) // 2)), help='shards, fixed when the campaign starts')
    r.add_argument('--memory-mb', type=int, default=0, help='memory budget of the concurrent tests (default: MemAvailable minus 2048)')
    r.add_argument('--seed', type=int, default=1, help='tester seed and mutant order')
    r.add_argument('--timeout', type=int, default=0, help='seconds per mutant (default: 3x the stage baseline, at least 60)')
    r.add_argument('--whole', action='store_true', help='every line, not only those changed since the recorded blob')
    r.add_argument('--severity', help=f'comma-separated subset of {",".join(SEVERITIES)} (default: all)')
    r.add_argument('--mutations', help=f'comma-separated mewt mutation slugs (mewt print mutations; default: all but {",".join(SKIPPED)})')
    r.add_argument('--sample', type=int, default=50, help='a campaign tests a seeded sample of at most this many of the mutants '
                   'in its scope, a fifth high, half medium, the rest low (default 50; 0: all)')
    r.add_argument('--workdir', help='campaign directory to create or resume (default: a new temporary directory, kept)')
    m = sub.add_parser('sample', help="a mutation sample of one header, run only when the user asks")
    m.add_argument('header', help='library header (relative to the repository root or the working directory, or absolute)')
    m.add_argument('--workdir', help='campaign directory kept between runs (default: a temporary one, deleted)')
    m.add_argument('--budget', type=float, default=480, help='minutes (default 480)')
    m.add_argument('--jobs', type=int, default=min(6, max(1, (os.cpu_count() or 2) // 2)), help='shards')
    m.add_argument('--memory-mb', type=int, default=0, help='memory budget of the concurrent tests (default: MemAvailable minus 2048)')
    c = sub.add_parser('check', help='sample lines match the current headers')
    c.add_argument('headers', nargs='*')
    c.add_argument('--existing', action='store_true', help='a header without a sample line passes (a pruning edit of /package)')
    c.add_argument('--changed', nargs='?', const='master', metavar='BASE', help='every header changed against BASE (default master)')
    i = sub.add_parser('install', help=f'install mewt {MEWT_VERSION}')
    i.add_argument('--prefix', type=Path, default=Path.home() / '.local')
    i.add_argument('--source', action='store_true', help='build from the pinned source with cargo (the default on arm64)')
    t = sub.add_parser('test', help='the command a campaign runs for its baselines and mutants')
    t.add_argument('workdir')
    t.add_argument('header')
    t.add_argument('stage')
    t.add_argument('command', nargs='+')
    a = p.parse_args(argv)
    try:
        if a.cmd == 'test':
            one(a)
        if a.cmd == 'install':
            build = a.source or platform.machine() in ('aarch64', 'arm64')
            install(a.prefix, *((MEWT_SOURCE_URL, MEWT_SOURCE_SHA256) if build else (MEWT_URL, MEWT_SHA256)), build)
            return 0
        if a.cmd == 'check':
            headers = sorted({*map(library_path, a.headers), *(changed(ROOT, a.changed) if a.changed else ())})
            bad = [h for h in headers if not HEADER.fullmatch(h) or not (ROOT / h).is_file()]
            if bad:
                raise Failure(f'not library headers: {", ".join(bad)}')
            problems = stale(ROOT, headers, a.existing)
            for h, why in problems:
                print(f'FAIL {h}: {why}')
            print(f'{"FAIL" if problems else "PASS"}: {len(headers) - len(problems)} of {len(headers)} mutation samples current')
            return int(bool(problems))
        if a.cmd == 'sample':
            if a.budget <= 0 or a.jobs < 1 or a.memory_mb < 0:
                p.error('--budget and --jobs must be positive, --memory-mb nonnegative')
            a.seed, a.timeout, a.severity, a.mutations, a.sample = 1, 0, None, None, SAMPLE_SIZE
            return sample(a)
        if a.severity and not set(a.severity.split(',')) <= set(SEVERITIES):
            p.error(f'--severity takes a comma-separated subset of {",".join(SEVERITIES)}')
        if a.budget <= 0 or a.jobs < 1 or a.memory_mb < 0 or a.sample < 0:
            p.error('--budget and --jobs must be positive, --memory-mb and --sample nonnegative')
        return campaign(a)
    except Failure as e:
        print(f'FAIL {a.cmd}: {e}', file=sys.stderr, flush=True)
        return 1
    except KeyboardInterrupt:
        print(f'INTERRUPTED {a.cmd}', file=sys.stderr, flush=True)
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
