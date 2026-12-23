#!/usr/bin/env python3
"""/package's brief, the one script its `!` line runs: brief.py <package id or next>. It records the run's start
(gaps.start), then prints three parts: plan.py's brief; the section of duplicates.md naming the package with the recorded
decisions that name it (step 4), of a section shared by the batches of a package before 2026-12-14
(`## GE05/GE27/GE44 — ...`) only its table rows locating an item in one of the package's targets or naming the package;
and its migration work (08-migration.py --brief). They share the room SKILL.md leaves after a compaction by need
(plan.share): a short part prints whole, a long one is cut to whole lines with a pointer to the rest (plan.fit). A part
that fails says so in its place."""
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILE = ROOT / '00-Guidelines/23-Sweep Ledgers/duplicates.md'
sys.path[:0] = [str(ROOT / d) for d in ('00-Guidelines/13-Plan', '.claude/skills/finish')]
import gaps  # noqa: E402
import plan  # noqa: E402


def items(pid):
    """(lines, rest, keep) for plan.fit: the package's section and decisions in duplicates.md."""
    text = FILE.read_text()
    section = re.search(rf'^## (?:\w+/)*{pid}(?:/\w+)* .*?(?=^## |\Z)', text, re.M | re.S)  # a section shared before 2026-12-14 too
    out = (section.group(0).rstrip() if section else f'No package section for {pid}.').split('\n')
    if section and '/' in out[0].split()[1]:  # shared: keep the rows of this package's targets (its prefixes) or naming it
        pkg = next((p for p in plan.load(ROOT)['packages'] if p['id'] == pid), {'targets': []})
        own = {int(m[1]) for t in pkg['targets'] for m in [re.match(r'(\d+)', Path(t).name)] if m}
        body = lambda line: line.startswith('|') and not re.fullmatch(r'\|[\s|:-]+\|?', line) and not line.startswith('| Item |')
        out = [line for line in out if not body(line) or plan.row_refs(line) & own or re.search(rf'\b{pid}\b', line)]
    decisions = re.search(r'^## Recorded Decisions\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    blocks = re.findall(r'^- .*?(?=^- |^#|^\||\Z)|^\|[^\n]*', decisions.group(1), re.M | re.S) if decisions else []
    named = [b.rstrip() for b in blocks if re.search(rf'\b{pid}\b', b)]
    out += ['', f'Recorded Decisions naming {pid}:', *('\n'.join(named).split('\n') if named else ['none'])]
    return (out, f'the `## ` section naming {pid} and `## Recorded Decisions` in {FILE.relative_to(ROOT)} hold them',
            lambda line: line.startswith(('## ', 'Recorded Decisions naming')))


def migration(pid):
    """(lines, rest, keep) of 08-migration.py's brief."""
    spec = importlib.util.spec_from_file_location('package_migration', ROOT / '96-Local Testing/08-migration.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.brief(pid, ROOT)


def brief(pid):
    """(lines, rest, keep) of plan.py's brief: its follow-ups, the whole scope of a verified package, are kept too, and the
    lines step 1 reads or whose commands it hands to the user (the first, a claim, a step, the commit hook's) whole."""
    return (plan.show(ROOT, pid).split('\n'), f"run `python3 '{plan.PLAN}/plan.py' show {pid}` for the whole brief before acting on it",
            lambda line: plan.WHOLE if line.startswith((f'{pid} — ', 'Unclaimed: ', 'Claims unknown: ', 'Claimed by you: ', 'Step: ',
                                                                'WARNING: commit hook')) else
            line.startswith(('WARNING', 'STOP', 'Focus: ')) or re.match(r'\d+\. ', line))


def guarded(what, part, *args):
    """part(*args), or a line saying what stopped it: one broken part must not take the others from the brief, nor a
    failing command keep the skill from loading."""
    try:
        return part(*args)
    except SystemExit as e:  # said for the user: an unknown id, a bad role
        lines = str(e)
    except Exception as e:
        lines = f'WARNING: {what} failed ({type(e).__name__}: {e})'
    return lines.splitlines() or [''], 'nothing more to read', lambda line: True


def text(pid, extra=()):
    """The three parts, the lines `extra` after plan.py's brief, within the room SKILL.md leaves: by need, but plan.py's
    brief gets at least what holds every line it keeps, as far as each other part keeps fit()'s least room: those can be
    read in their files."""
    parts = [guarded(what, part, pid) for what, part in
             (('the brief', brief), ('the duplicates.md section', items), ('the migration work', migration))]
    parts[0][0].extend(extra)
    needs, room = [sum(map(plan.cost, p[0])) for p in parts], plan.room_of(Path(__file__).with_name('SKILL.md'))
    sizes, (lines, rest, keep) = plan.share(needs, room), parts[0]
    least = len(rest) + 140 + sum(plan.cost(l) if keep(l) == plan.WHOLE else min(plan.cost(l), plan.LEAST) for l in lines if keep(l))
    least = min(least, needs[0], room - 2 * max(len(p[1]) + 140 for p in parts[1:]))  # fit()'s least room for each other part
    if least > sizes[0]:
        sizes = [least, *plan.share(needs[1:], room - least)]
    return '\n'.join(line for (lines, rest, keep), size in zip(parts, sizes) for line in plan.fit(lines, size, rest, keep))


def main():
    pid = sys.argv[1] if len(sys.argv) > 1 else ''
    if pid == 'next':  # resolved once: a second look at the claims may name another package
        pid = guarded('`next`', plan.resolve, ROOT, pid)
        if not isinstance(pid, str) or not pid:
            return print(pid[0][0] if pid else 'No package is ready')
    if not plan.ID.fullmatch(pid):  # an empty id would match every recorded decision of duplicates.md
        return print(f'Unknown package: {pid}')
    # the record goes where gaps.py --reviewed reads it, the checkout of the current folder
    failed = guarded('the start record', lambda: gaps.start(Path(gaps.git('rev-parse', '--show-toplevel', cwd='.')), pid))
    print(text(pid, failed[0] if failed else ()))


if __name__ == '__main__':
    main()
