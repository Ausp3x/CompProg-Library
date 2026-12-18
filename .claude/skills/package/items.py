#!/usr/bin/env python3
"""Print the section of duplicates.md naming one package and the recorded decisions that name it (/package step 4); of a
section shared by the batches of a package before 2026-12-14 (`## GE05/GE27/GE44 — ...`) only its table rows locating
an item in one of the package's targets or naming the package, fitted to the
room /package's SKILL.md leaves each of its `!` lines after a compaction (plan.fit; whole lines, then a pointer to
duplicates.md)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILE = ROOT / '00-Guidelines/23-Sweep Ledgers/duplicates.md'
sys.path.insert(0, str(ROOT / '00-Guidelines/13-Plan'))
import plan  # noqa: E402


def main():
    pid = plan.resolve(ROOT, sys.argv[1]) if len(sys.argv) > 1 else ''  # `next`: the id plan.py next prints
    if not plan.ID.fullmatch(pid):
        sys.exit(f'usage: items.py <package id> (got {pid!r})')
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
    rest = f'the `## ` section naming {pid} and `## Recorded Decisions` in {FILE.relative_to(ROOT)} hold them'
    print('\n'.join(plan.fit(out, plan.room_of(Path(__file__).with_name('SKILL.md')), rest,
                             lambda line: line.startswith(('## ', 'Recorded Decisions naming')))))


if __name__ == '__main__':
    main()
