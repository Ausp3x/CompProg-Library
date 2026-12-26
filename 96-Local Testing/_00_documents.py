"""Check the opening and the shape of the documents that are no header's document (02-structure.md, Other Documents).

  python3 _00_documents.py [--strict] DOC ...   what breaks the rules in these documents, listed as pending or not
  python3 _00_documents.py --kinds              every document of the six kinds with its kind
  python3 _00_documents.py --lost REF DOC [OLD ...]   numbers, code names, dates and links the documents OLD (DOC itself without them)
                                                held at the commit REF and DOC holds less often
  --strict also prints the sentence figures. 03-consistency.py runs `violations` on every document off DOCUMENTS_PENDING.
"""
from __future__ import annotations

import collections
import html
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if 'library_overview_check' not in sys.modules:
    spec = importlib.util.spec_from_file_location('library_overview_check', HERE / '09-overview.py')
    sys.modules[spec.name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sys.modules[spec.name])
overview = sys.modules['library_overview_check']
outline, sentences, words = overview.outline, overview.sentences, overview.words

GUIDE = '00-Guidelines'
LEDGERS = f'{GUIDE}/23-Sweep Ledgers'
ROOTS = ('README.md', 'CONTRIBUTING.md', 'THIRD-PARTY.md', '00-index.md')
PRINTED = '98-Team Notebook/03-notes.md'  # printed in the notebook: neither opening nor labels nor sections of its own
BRIEFS = (f'{GUIDE}/13-Plan/Docs/00-readability.md', f'{GUIDE}/13-Plan/Docs/00-documents.md')  # deleted when SUP51 and SUP53 land

TOOL = ('Overview', 'Contracts', 'Results', 'Feature-to-Test Map', 'Commands and Results', 'Benchmarks', 'Sources', 'Limits and Handoffs', 'History')
NOTES = ('Shared Contracts', 'Lite Forms', 'Ownership Boundaries', 'Row Notes', 'Testing', 'Legacy Obligations', 'Left Out', 'Backlog')
PAGE_END = ('Details', 'Planned', 'Decisions')
SOURCES = ('Row', 'Operation', 'Contract', 'Key', 'Source', 'URL', 'Fetched', 'Filed Copy', 'SHA-256', 'Read', 'Finding', 'Used For', 'Items')
TABLES = {'tool': {'Feature-to-Test Map': ('Feature', 'Test', 'Oracle'), 'Commands and Results': ('Run', 'Result'), 'Sources': ('Source', 'Use')},
          'page': {'Decisions': ('Rule', 'Date')}, 'legacy': {'': ('File', 'What It Holds', 'Replaced By', 'Known Problems')}}
RULES = {'tool': ('Contracts',), 'notes': NOTES[:6], 'page': ('Details',)}  # the sections whose list items carry a label; a guide's all do
SMALL = overview.SMALL | set('about above across after against along around before behind below beneath beside besides beyond but down during except '
                             'inside like near nor off onto out outside past per since so than through throughout till toward until up upon versus via '
                             'when while within without yet'.split())
PACKAGE = re.compile(r'\b(?:SUP|RE|PY|DS|GE|GR|MA|MI|ST|C)\d\d\b')
DECISION = re.compile(r'(?:user|maintainer|contributor) decision')
MARKED = re.compile(r'(?ms)^<!-- .*?begin.*?-->.*?^<!-- .*?end.*?-->$')


def kind(rel):
    """The kind of a document, '' when Other Documents does not hold for it."""
    folder, _, name = rel.rpartition('/')
    if rel in BRIEFS or not rel.endswith('.md'):
        return ''
    if rel == PRINTED:
        return 'printed'
    if rel in ROOTS or rel == '01-prompts.md':
        return 'page'
    if rel == f'{GUIDE}/10-decisions.md' or folder == f'{GUIDE}/History':
        return 'record'
    if folder == GUIDE and re.fullmatch(r'0[1-9]-[^/]*', name):
        return 'guide'
    if folder == LEDGERS and name != '00-index.md' or rel == f'{LEDGERS}/Docs/00-scope-statements.md':
        return 'ledger'
    if re.fullmatch(r'0[1-8]-[^/]*/00-index\.md', rel):
        return 'inventory'
    if name == '00-index.md' and (folder == 'OLD' or folder.endswith('/97-Legacy')):
        return 'archive' if folder == 'OLD' else 'legacy'
    if name == '00-index.md' and (re.fullmatch(r'(?:09|9[5-8])-[^/]*', folder) or folder in (GUIDE, f'{GUIDE}/13-Plan', LEDGERS)):
        return 'page'
    if re.fullmatch(r'0[1-9]-[^/]*/Docs/00-(?:notes|sources)\.md', rel):
        return 'notes' if name == '00-notes.md' else 'sources'
    if re.fullmatch(r'(?:0[1-9]|9[5-8])-[^/]*/Docs/00-[^/]*\.md', rel) or folder in (f'{GUIDE}/13-Plan/Docs', f'{LEDGERS}/Docs'):
        return 'tool'
    return ''


def documents(root=ROOT):
    """{path: kind} of every document of the six kinds, and of the root pages, that git tracks or would track."""
    listed = subprocess.run(['git', '-C', str(root), 'ls-files', '-z', '-co', '--exclude-standard', '*.md'], capture_output=True, text=True, check=True)
    return {r: k for r in sorted(set(listed.stdout.split('\0'))) if r and (Path(root) / r).is_file() and (k := kind(r))}


def prose(text):
    """Markdown without code blocks, tables, generated blocks, headings and HTML tags."""
    text = re.sub(r'(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$', '', MARKED.sub('', text))
    return re.sub(r'(?m)^[ \t]*\|.*$|^#.*$|</?[a-z][^>\n]*>|<!--.*?-->', '', text)


def blocks(text):
    """The paragraphs and list items of a text: (its first line's indentation, marker, text, the line above it)."""
    out, above = [], ''
    for part in re.split(r'\n[ \t]*\n|\n(?=[ \t]*(?:[-*]|\d+\.) )', prose(text)):
        lines = [l for l in part.split('\n') if l.strip()]
        if not lines:
            continue
        m = re.match(r'([ \t]*)(?:([-*]|\d+\.) )?', lines[0])
        out.append((len(m[1]), m[2] or '', ' '.join(' '.join(lines).split()), above))
        above = lines[-1].strip()
    return out


def title_case(label):
    """Whether a label is in Title Case, code spans, names with digits or inner capitals and words after a hyphen aside."""
    parts = re.sub(r'`[^`]*`', '`', label).split()
    return all('`' in w or re.search(r'\d', w) or not (c := re.sub(r'^\W+', '', w)) or c[0].isupper() or re.search(r'[A-Z]|\.', c)
               or not c[0].isascii() or c.lower().strip('.,()') in SMALL and 0 < i < len(parts) - 1 for i, w in enumerate(parts))


def _strict(text, say, where, counts):
    for s in sentences(html.unescape(prose(text))):
        n = len(s.split())
        counts.append(n)
        if n > 25:
            say(f'{where}: a sentence has {n} words, more than 25: {s[:80]}')
        if ';' in re.sub(r'`[^`]*`', '', s):
            say(f'{where}: a sentence has a semicolon: {s[:80]}')


def _labels(text, say, where):
    """Each item of an outer list starts with a label, unless its list completes the sentence above it or numbers steps."""
    completes = False
    text = re.sub(r'(?ms)^(```|~~~).*?^\1[ \t]*$', '\n\nA block.\n\n', MARKED.sub('\n\nA block.\n\n', text))
    for indent, mark, t, above in blocks(re.sub(r'(?m)^(?:#+ .*|\|.*)$', '\n\nA block.\n\n', text)):  # each ends the reach of a sentence
        if not mark and not indent:
            completes = t.endswith(':')
        elif not mark:
            continue
        elif not indent and mark in '-*' and not completes:
            m = re.match(r'(?:[-*]) \*\*((?:`[^`]*`|[^*])+?):\*\*(?: |$)', t)
            if not m:
                say(f'{where}: an item starts with a label, `**Label:**`: {t[:70]}')
            elif len(re.sub(r'`[^`]*`', '`', m[1]).split()) > 5 or not title_case(m[1]):
                say(f'{where}: a label has one to five words in Title Case: {m[1][:70]}')


def _order(names, known, say, must=()):
    want = [k for k in known if k in names or k in must]
    if names != want:
        say(f'the sections are {", ".join(want)}, not {", ".join(names) or "none"}')


def _columns(body, columns, say, where):
    for heads in overview.table_heads(body):
        if heads != [c for c in columns if c in heads]:
            say(f'{where}: a table has the columns {", ".join(columns)}, not {", ".join(heads)}')


UNSCOPED = {'01-principles.md', '09-sources.md'}  # the guides without `paths`: one is always loaded, one is read on demand


def violations(rel, text, figures=None):
    """What breaks the rules that a script can see, one message each."""
    k, out = kind(rel), []
    say = lambda t: out.append(f'Document: {rel}: {t}')
    if k in ('', 'printed'):
        return out
    if k == 'guide':
        if not text.startswith('---\npaths:\n') and Path(rel).name not in UNSCOPED:
            say('a guide starts with its front matter `paths`, or Claude Code loads it in every session')
        text = re.sub(r'\A---\n.*?\n---\n+', '', text, flags=re.S)
    if not re.match(r'# \S[^\n]*\n\n', text):
        say('the document starts with its title and an empty line')
        return out
    title, rest = text.split('\n', 1)
    tops = outline(rest, 2)
    names, body, counts = [h for h, _ in tops[1:]], dict(tops), []
    if k == 'tool':
        if tops[0][1].strip():
            say('nothing stands between the title and `## Overview`')
        opening = body.get('Overview', '')
    else:
        opening = tops[0][1]
    first = re.split(r'(?m)^(?:[-*] |\d+\. |\||#|\*\*Terms:\*\*|```|<!--)', opening.strip(), maxsplit=1)[0]
    if not first.strip():
        say('the opening stands directly under the ' + ('heading `## Overview`' if k == 'tool' else 'title'))
    if words(first) > 150:
        say(f'the opening has {words(first)} words before its first list, table or heading, more than 150')
    if k == 'guide' and len(sentences(first)) > 3:
        say(f'the opening of a guide has {len(sentences(first))} sentences, more than three')
    for h, b in tops if k == 'page' else [('', opening)]:
        seen = re.sub(r'`[^`]*`|\]\((?:<[^>]*>|[^)]*)\)', ' ', prose(b))
        if h not in ('Details', 'Decisions') and (m := re.search(r'\d{4}-\d\d-\d\d', seen) or PACKAGE.search(seen) or DECISION.search(seen)):
            say(f'{h or "the opening"} names no date, package or decision' + (' (a page has `## Details` and `## Decisions` for them)' if h else '') + f': {m[0]}')
    if k != 'page':
        _strict(opening, say, 'opening', counts)
    else:
        for h, b in tops:
            if h not in ('Details', 'Decisions'):
                _strict(b, say, h or 'opening', counts)
                for heads in overview.table_heads(b):
                    if heads[0] == 'Command' and heads != ['Command', 'What It Does']:
                        say(f'{h or "opening"}: a table of commands has the columns Command, What It Does, not {", ".join(heads)}')
        if [h for h in names if h in PAGE_END] != names[len(names) - sum(h in PAGE_END for h in names):] or \
                [h for h in names if h in PAGE_END] != [h for h in PAGE_END if h in names]:
            say(f'a page ends with {", ".join(PAGE_END)}, those it has, in this order')
    if counts and sum(counts) / len(counts) > 15:
        say(f'the strict sentences have {sum(counts) / len(counts):.1f} words on average, more than 15')
    if figures is not None:
        figures[rel] = (len(counts), sum(counts) / max(1, len(counts)), max(counts, default=0))

    if k == 'tool':
        _order(names, TOOL, say, ('Overview', 'Contracts', 'Limits and Handoffs', 'History'))
        parts = outline(body.get('Contracts', ''), 3)
        if parts[0][1].strip() or [h for h, _ in parts[1:2]] != ['Scope']:
            say('Contracts starts with `### Scope`')
        if 'Benchmarks' in body and (len(outline(body['Benchmarks'], 3)) < 2 or outline(body['Benchmarks'], 3)[0][1].strip()):
            say('Benchmarks holds one `###` for each question and nothing above the first')
        for h, b in outline(body.get('Benchmarks', ''), 3)[1:]:
            if not re.search(r'(?m)^\*\*Conclusion:\*\* ', b):
                say(f'Benchmarks: {h}: no line starts with **Conclusion:**')
        for h, b in outline(opening, 3)[1:]:
            if h != 'How to Use It':
                say(f'the Overview has one heading, `### How to Use It`, not {h}')
            else:
                _columns(b, ('Command', 'What It Does'), say, h)
        limits = body.get('Limits and Handoffs', '').strip()
        if 'Limits and Handoffs' in body and limits != 'None.' and (not limits or any(not re.match(r'- |\s', l) for l in limits.split('\n') if l)):
            say('Limits and Handoffs is a list, or the word `None.`')
        dates = [re.match(r'- (\d{4}-\d\d-\d\d)', l) for l in body.get('History', '').split('\n') if l and not l.startswith(' ')]
        if 'History' in body and not dates:
            say('History has no entry')
        elif not all(dates):
            say('each bullet of History starts with its date')
        elif [d[1] for d in dates] != sorted(d[1] for d in dates):
            say('History runs from the oldest date to the newest')
    elif k == 'notes':
        if not re.fullmatch(r'# 0\d [^—]+ — Notes', title):
            say('the title is `# NN Folder — Notes`')
        _order(names, NOTES, say)
        found = []
        for h, b in outline(body.get('Left Out', ''), 3)[1:]:
            if not (m := re.fullmatch(r'.+ \((\d{4}-\d\d-\d\d)\)', h)):
                say(f'Left Out: a heading is `### <Packages or Sweep> (<date>)`: {h}')
            else:
                found.append(m[1])
            for l in re.findall(r'(?m)^\*\*([^*]+):\*\*\s*$', b):
                if l not in ('Added', 'Left Out', 'Kept'):
                    say(f'Left Out: {h}: the lists are Added, Left Out and Kept, not {l}')
            for indent, mark, t, _ in blocks(b):
                if mark in ('-', '*') and not indent and not re.match(r'[-*] \*\*(?:`[^`]*`|[^*]|\*(?!\*))+:\*\* \S', t):
                    say(f'Left Out: {h}: an item is `**<operation>:** <reason>`: {t[:70]}')
        if found != sorted(found):
            say('Left Out runs in date order')
        _columns('\n'.join(outline(body.get('Ownership Boundaries', ''), 3)[0][1:]), ('Folder', 'What It Owns', 'What Stays Here'), say, 'Ownership Boundaries')
    elif k == 'sources':
        if not re.fullmatch(r'# 0\d [^—]+ — Sources', title):
            say('the title is `# NN Folder — Sources`')
        if names[:1] != ['Source Keys']:
            say('`## Source Keys` is the first section')
        _columns(body.get('Source Keys', ''), ('Key', 'Source', 'What Was Read'), say, 'Source Keys')
        dates = []
        for h, b in tops[2:]:
            if not (m := re.fullmatch(r'(?:Fetched|Read|Returned from the Backlog) (\d{4}-\d\d-\d\d) \(.+\)', h)):
                say(f'a heading is `## Fetched YYYY-MM-DD (<sweep or package>)`, or with Read or Returned from the Backlog: {h}')
            else:
                dates.append(m[1])
            _columns(b, SOURCES, say, h)
        if dates != sorted(dates):
            say('the dated sections run in date order')
    elif k == 'inventory':
        scope = [l for l in opening.split('\n') if l.strip()]
        if len(scope) != 1 or not scope[0].startswith('Scope:'):
            say('the opening is one line that starts with `Scope:`')
    for name, columns in TABLES.get(k, {}).items():
        if name in body:
            _columns(body[name], columns, say, name or 'opening')

    for h, b in tops:
        if h == 'History' or k == 'page' and h == 'Decisions':
            continue
        for _, _, t, _ in blocks(b):
            if len(t.split()) > 100:
                say(f'{h or "opening"}: a paragraph or item has {len(t.split())} words, more than 100: {t[:70]}')
        if k == 'guide' and h or h in RULES.get(k, ()):
            _labels(b, say, h)
    return out


def lost(old, new):
    """[(fact, before, after)] of the numbers, dates, code names and links that new holds less often than old."""
    a, b = overview.facts(old), overview.facts(new)
    return [(f, n, b[f]) for f, n in sorted(a.items()) if b[f] < n]


def main(argv):
    if argv[:1] == ['--kinds']:
        for k, group in sorted(collections.Counter(documents().values()).items()):
            print(f'{k}: {group}')
        print('\n'.join(f'{k}\t{r}' for r, k in documents().items()))
        return 0
    if argv[:1] == ['--lost']:
        ref, doc, *old = argv[1:]
        at = lambda r: subprocess.run(['git', '-C', str(ROOT), 'show', f'{ref}:{r}'], capture_output=True, text=True, check=True).stdout
        found = lost('\n'.join(map(at, old or [doc])), (ROOT / doc).read_text(encoding='utf-8'))
        print('\n'.join(f'{f}: {n} -> {m}' for f, n, m in found) or 'nothing lost')
        return 0
    figures, found = {} if '--strict' in argv else None, []
    for a in (a for a in argv if a != '--strict'):
        rel = str(Path(a).resolve().relative_to(ROOT))
        if not kind(rel):
            found.append(f'Document: {rel}: Other Documents does not hold for it')
        found += violations(rel, Path(a).read_text(encoding='utf-8'), figures)
    for rel, (n, average, most) in (figures or {}).items():
        print(f'{rel}: {n} strict sentences, {average:.1f} words on average, at most {most}')
    print('\n'.join(found) or 'no violations of Other Documents')
    return bool(found)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
