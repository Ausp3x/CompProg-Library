#!/usr/bin/env python3
"""Read-only inventory, ownership, path, provenance and Markdown consistency checks.

  03-consistency.py                    every check; prints JSON: errors, skill_reattach warnings, then counts (exit 1 on an error);
                                       a manifest nothing can read stops it: errors and `stopped` alone
  03-consistency.py --lists            the same with the reported lists in full (mini_first_pending, name_collisions, ...)
  03-consistency.py --braces FILE...   the per-file rules on any files: braces, comment cap, preprocessor, template keyword, free functions,
                                       access labels and profile; on a .py file of 08-Python or 09-Contest Testing the Python 3.10 parse
                                       alone (--comments: also the comment shapes of converted headers)
  03-consistency.py --layout FILE...   the order, spacing and group labels of converted headers alone, on any headers,
                                       with the one order of methods in the structs of each folder
  03-consistency.py --again            the whole run again, though it passed on this tree (the shell hook refuses that without it)
  03-consistency.py --sources SOURCES INVENTORY...   the source-key rules alone: each key's kind, and a contest key in every
                                       planned row of the inventories (09-sources.md, Source Keys)
  03-consistency.py --rows SOURCES INVENTORY...   the status-cell rules (status word, entries, a source, tracked legacy:
                                       paths) and the repeated-operation rule alone, on inventory rows (02-structure.md)
  03-consistency.py --inventory FOLDER INVENTORY   the shape rules of a folder's inventory alone: topics, table head,
                                       tiers and prefixes (02-structure.md, Topics)
  03-consistency.py --backlog BACKLOG INVENTORY...   the backlog prefix rule alone: no row of an inventory (its folder the
                                       file's directory name) takes the prefix of a header or module the backlog names
  03-consistency.py --aggregates FOLDER...   the aggregate rule alone on 02-07 folders (02-structure.md, Aggregates)
  03-consistency.py --row-of PATH...   the inventory target each library source counts against (a Lite form: its header's or module's)
  03-consistency.py --links FILE...    the link rules alone on Markdown files: a local link's file exists and its #fragment names a
                                       heading of the target as GitHub numbers them"""
import ast
import collections
import hashlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tokenize
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '96-Local Testing'))
import _00_records  # noqa: E402

plan_spec = importlib.util.spec_from_file_location('library_plan', ROOT / '00-Guidelines/13-Plan/plan.py')
plan = importlib.util.module_from_spec(plan_spec)
plan_spec.loader.exec_module(plan)
deps_spec = importlib.util.spec_from_file_location('library_dependencies_check', ROOT / '98-Team Notebook/05-dependencies.py')
deps = importlib.util.module_from_spec(deps_spec)
deps_spec.loader.exec_module(deps)
strip_cpp = deps.strip_cpp
spec = importlib.util.spec_from_file_location('library_extraction_check', ROOT / '96-Local Testing/05-extraction.py')
extraction = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extraction)
overview_spec = importlib.util.spec_from_file_location('library_overview_check', ROOT / '96-Local Testing/09-overview.py')
overview = importlib.util.module_from_spec(overview_spec)
sys.modules[overview_spec.name] = overview
overview_spec.loader.exec_module(overview)
import _00_documents as documents  # noqa: E402  after the overview tool, which it shares
layout = overview.layout  # _00_layout.py
SCOPE, declaration = layout.SCOPE, layout.declaration
errors = []
counts = {}

def require(condition, message):
    if not condition:
        errors.append(message)

def read_json(name):
    return json.loads((ROOT / name).read_text())

def listed(*patterns):
    """The existing files git tracks or would track (outside .gitignore and info/exclude) that match the pathspecs, relative to ROOT:
    never an ignored cache, build output, site or linked worktree. A failing git stops the run, so no scan passes empty."""
    run = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z', '--', *patterns], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        raise SystemExit(f'03-consistency.py: git ls-files failed in {ROOT}: {run.stderr.strip()}')
    return sorted({p for p in run.stdout.split('\0') if p and (ROOT / p).is_file()})

def ignored(paths):
    """Recorded paths that are absent and git-ignored: archive binaries, caches and benchmark logs that only the maintainer's
    main checkout holds and requires; a linked worktree, a contributor's clone and CI lack them (05-testing.md, Layout and Modes)."""
    missing = [p for p in paths if not (ROOT / p).exists()]
    dirs = subprocess.run(['git', 'rev-parse', '--git-dir', '--git-common-dir'], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    role = subprocess.run(['git', 'config', '--get', 'compprog.role'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if not missing or len(dirs) != 2 or ((ROOT / dirs[0]).resolve() == (ROOT / dirs[1]).resolve() and role == 'maintainer'):
        return set()
    out = subprocess.run(['git', 'check-ignore', '-z', '--stdin'], cwd=ROOT, input='\0'.join(missing), capture_output=True, text=True).stdout
    return set(out.split('\0')) - {''}

def cells(line):
    return [x.strip() for x in re.split(r'(?<!\\)\|', line.strip())[1:-1]]

def brace_violations(path):
    """03-cpp.md closing-brace rule: a multi-line function, control or lambda block closes as ';}' on its
    last statement's line and nests as '}}'; struct/class/union/enum bodies close with '};' alone and
    namespaces with '} // namespace name' alone; 'else' starts a new line. Initializer braces (after '=',
    '(', ',', '[', '{', 'return', a range-for ':' or directly attached to a type name) are not blocks.
    Limits: braces inside preprocessor conditionals must balance per branch; raw strings need a plain delimiter."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    original = path.read_text().split('\n')
    lines = strip_cpp('\n'.join(original)).split('\n')
    stack, out, stmt = [], [], ''  # stmt: text since the last ';', '{' or '}', across lines
    for i, line in enumerate(lines):
        stmt += ' '  # a line break separates tokens: ')\nstruct' is not ')struct'
        for j, ch in enumerate(line):
            if ch in ';{}':
                stmt, head = '', stmt
            else:
                stmt += ch
            if ch == '{':
                before = line[:j]
                prev = before.rstrip()
                adjacent = len(prev) == len(before) and bool(prev) and (prev[-1].isalnum() or prev[-1] in '_>]')
                kind = 'block'
                if re.search(r'\bnamespace\b', head):
                    kind = 'namespace'
                elif re.search(r'(?:^|[>\s])(?:struct|class|union|enum)\s+[^(){}=;]*$', head):
                    kind = 'type'
                elif adjacent or not prev or prev[-1] in '=(,[{' or re.search(r'\breturn$', prev) \
                        or (prev[-1] == ':' and not re.search(r'\b(?:case|default)\b', head)):
                    kind = 'init'
                stack.append((i, kind))
            elif ch == '}':
                if not stack:
                    out.append(f'Closing brace: {rel}:{i + 1}: unmatched closing brace')
                    continue
                opened, kind = stack.pop()
                if opened == i or kind == 'init':
                    continue
                after = line[j + 1:]
                if kind == 'namespace':
                    if not re.fullmatch(r'\s*} // namespace( \S+)?', original[i].rstrip()):
                        out.append(f'Closing brace: {rel}:{i + 1}: namespace must close as "}} // namespace name" on its own line')
                elif kind == 'type':
                    if line.strip() != '};':
                        out.append(f'Closing brace: {rel}:{i + 1}: struct/class/union/enum body must close as "}};" on its own line')
                elif not line[:j].strip() or line[j - 1] in ' \t':
                    out.append(f'Closing brace: {rel}:{i + 1}: multi-line block must close as ";}}" on its last statement line')
                elif re.match(r'\s*else\b', after):
                    out.append(f'Closing brace: {rel}:{i + 1}: "else" starts a new line after ";}}"')
    if stack:
        out.append(f'Closing brace: {rel}:{stack[-1][0] + 1}: unclosed brace')
    return out

CONVERTED = ('01-Core/01-template.hpp', '01-Core/02-debug.hpp', '01-Core/02-debug_lite.hpp', '01-Core/07-modint.hpp', '01-Core/08-modintmini.hpp',
             '01-Core/998-basic.hpp', '01-Core/999-all.hpp', '08-Python/998-basic.py', '08-Python/999-all.py',
             '02-Data Structures/001-dsu.hpp',
             '02-Data Structures/998-basic.hpp',
             '02-Data Structures/000-monoids.hpp',
             '02-Data Structures/012-lazysegmenttree.hpp',
             '02-Data Structures/012-lazysegmenttree_lite.hpp',
             '02-Data Structures/999-all.hpp',
             '02-Data Structures/002-fenwick.hpp',
             '02-Data Structures/003-segmenttree.hpp',
             '02-Data Structures/003-segmenttree_lite.hpp',
             '02-Data Structures/004-sparsetable.hpp',
             '02-Data Structures/005-prefix_sum.hpp',
             '02-Data Structures/005-prefix_sum_lite.hpp',
             '02-Data Structures/006-sqrt_decomposition.hpp',
             '02-Data Structures/007-ordered_set.hpp',
             '02-Data Structures/007-ordered_set_lite.hpp',
             '02-Data Structures/008-monotone_stack.hpp',
             '02-Data Structures/009-rollbackdsu.hpp',
             '02-Data Structures/018-persistentsegmenttree.hpp',
             '02-Data Structures/018-persistentsegmenttree_lite.hpp',
             '02-Data Structures/021-lichao.hpp',
             '02-Data Structures/021-lichao_lite.hpp',
             '02-Data Structures/022-convexhulltrick.hpp',
             '02-Data Structures/022-convexhulltrick_lite.hpp',
             '02-Data Structures/027-cartesiantree.hpp',
             '02-Data Structures/029-weighteddsu.hpp',
             '02-Data Structures/030-aggregation_queue.hpp',
             '02-Data Structures/032-static_range_queries.hpp',
             '02-Data Structures/032-static_range_queries_lite.hpp',
             '02-Data Structures/035-persistentarray.hpp',
             '03-Geometry/001-point.hpp', '03-Geometry/002-line_segment.hpp',
             '03-Geometry/003-polygon.hpp', '03-Geometry/004-convexhull.hpp', '03-Geometry/003-polygon_lite.hpp',
             '03-Geometry/004-convexhull_lite.hpp', '03-Geometry/001-point_lite.hpp',
             '03-Geometry/002-line_segment_lite.hpp', '03-Geometry/998-basic.hpp', '03-Geometry/999-all.hpp',
             '03-Geometry/005-closestpair.hpp', '03-Geometry/005-closestpair_lite.hpp',
             '03-Geometry/008-coordinate_transform.hpp', '03-Geometry/008-coordinate_transform_lite.hpp',
             '03-Geometry/009-triangle.hpp', '03-Geometry/009-triangle_lite.hpp',
             '03-Geometry/011-minkowskisum.hpp', '03-Geometry/011-minkowskisum_lite.hpp',
             '03-Geometry/016-circle_polygon.hpp', '03-Geometry/016-circle_polygon_lite.hpp',
             '03-Geometry/007-rotatingcalipers.hpp', '03-Geometry/007-rotatingcalipers_lite.hpp',
             '03-Geometry/014-minimumenclosingcircle.hpp', '03-Geometry/014-minimumenclosingcircle_lite.hpp',
             '03-Geometry/054-fixed_radius_queries.hpp', '03-Geometry/054-fixed_radius_queries_lite.hpp',
             '04-Graphs/001-graph.hpp', '04-Graphs/001-graph_lite.hpp', '04-Graphs/002-traversal.hpp',
             '04-Graphs/002-traversal_lite.hpp', '04-Graphs/003-toposort.hpp', '04-Graphs/003-toposort_lite.hpp',
             '04-Graphs/004-dsu.hpp', '04-Graphs/005-shortest_path.hpp', '04-Graphs/005-shortest_path_lite.hpp',
             '04-Graphs/006-mst.hpp', '04-Graphs/006-mst_lite.hpp',
             '04-Graphs/007-lca.hpp', '04-Graphs/007-lca_lite.hpp', '04-Graphs/008-scc.hpp', '04-Graphs/008-scc_lite.hpp',
             '04-Graphs/009-bridges_articulation.hpp', '04-Graphs/009-bridges_articulation_lite.hpp',
             '04-Graphs/010-euleriantrail.hpp', '04-Graphs/010-euleriantrail_lite.hpp',
             '04-Graphs/017-treeisomorphism.hpp', '04-Graphs/017-treeisomorphism_lite.hpp', '04-Graphs/028-cycle_basis.hpp',
             '04-Graphs/028-cycle_basis_lite.hpp', '04-Graphs/029-planar_graph.hpp', '04-Graphs/029-planar_graph_lite.hpp',
             '04-Graphs/998-basic.hpp', '04-Graphs/999-all.hpp',
             '05-Mathematics/001-mod_arithmetic.hpp', '05-Mathematics/003-equation_solvers.hpp',
             '05-Mathematics/998-basic.hpp', '05-Mathematics/999-all.hpp',
             '06-Miscellaneous/001-random.hpp', '06-Miscellaneous/002-customhash.hpp', '06-Miscellaneous/004-compression.hpp',
             '06-Miscellaneous/014-cyclefinding.hpp', '06-Miscellaneous/050-interactive.hpp',
             '06-Miscellaneous/055-fractional_programming.hpp', '06-Miscellaneous/055-fractional_programming_lite.hpp',
             '06-Miscellaneous/998-basic.hpp', '06-Miscellaneous/999-all.hpp',
             '07-Strings/002-z.hpp', '07-Strings/004-trie.hpp', '07-Strings/004-trie_lite.hpp', '07-Strings/005-manacher.hpp',
             '07-Strings/007-suffixarray.hpp', '07-Strings/007-suffixarray_lite.hpp', '07-Strings/009-runlength.hpp',
             '07-Strings/010-suffixautomaton.hpp', '07-Strings/010-suffixautomaton_lite.hpp', '07-Strings/011-suffixtree.hpp',
             '07-Strings/011-suffixtree_lite.hpp', '07-Strings/012-sais.hpp', '07-Strings/013-palindromictree.hpp',
             '07-Strings/013-palindromictree_lite.hpp', '07-Strings/014-lyndon.hpp', '07-Strings/014-lyndon_lite.hpp',
             '07-Strings/015-minrotation.hpp', '07-Strings/016-string_matching.hpp', '07-Strings/016-string_matching_lite.hpp',
             '07-Strings/017-bitap.hpp', '07-Strings/021-wildcardmatching.hpp', '07-Strings/021-wildcardmatching_lite.hpp',
             '07-Strings/023-dynamicstringhash.hpp', '07-Strings/023-dynamicstringhash_lite.hpp', '07-Strings/029-bwt.hpp',
             '07-Strings/029-bwt_lite.hpp', '07-Strings/998-basic.hpp', '07-Strings/999-all.hpp',
             )  # files under the comment shapes of 2026-12-04 (03-cpp.md, Comments, Conversion): a package adds what it converts

# converted headers that wait for SUP51 (07-modint.hpp: SUP36): order, spacing, labels (03-cpp.md, Style, Comments) and the document (02-structure.md, Header Documents)
LAYOUT_PENDING = ('01-Core/07-modint.hpp', '01-Core/08-modintmini.hpp', '03-Geometry/001-point.hpp',
                  '03-Geometry/001-point_lite.hpp', '03-Geometry/002-line_segment.hpp',
                  '03-Geometry/002-line_segment_lite.hpp', '03-Geometry/003-polygon.hpp',
                  '03-Geometry/003-polygon_lite.hpp', '03-Geometry/004-convexhull.hpp',
                  '03-Geometry/004-convexhull_lite.hpp', '03-Geometry/005-closestpair.hpp',
                  '03-Geometry/005-closestpair_lite.hpp', '03-Geometry/007-rotatingcalipers.hpp',
                  '03-Geometry/007-rotatingcalipers_lite.hpp', '03-Geometry/008-coordinate_transform.hpp',
                  '03-Geometry/008-coordinate_transform_lite.hpp', '03-Geometry/009-triangle.hpp',
                  '03-Geometry/009-triangle_lite.hpp', '03-Geometry/011-minkowskisum.hpp',
                  '03-Geometry/011-minkowskisum_lite.hpp', '03-Geometry/014-minimumenclosingcircle.hpp',
                  '03-Geometry/014-minimumenclosingcircle_lite.hpp', '03-Geometry/016-circle_polygon.hpp',
                  '03-Geometry/016-circle_polygon_lite.hpp', '03-Geometry/054-fixed_radius_queries.hpp',
                  '03-Geometry/054-fixed_radius_queries_lite.hpp', '04-Graphs/001-graph.hpp',
                  '04-Graphs/001-graph_lite.hpp', '04-Graphs/002-traversal.hpp', '04-Graphs/002-traversal_lite.hpp',
                  '04-Graphs/003-toposort.hpp', '04-Graphs/003-toposort_lite.hpp', '04-Graphs/004-dsu.hpp',
                  '04-Graphs/005-shortest_path.hpp', '04-Graphs/005-shortest_path_lite.hpp', '04-Graphs/006-mst.hpp',
                  '04-Graphs/006-mst_lite.hpp', '04-Graphs/007-lca.hpp', '04-Graphs/007-lca_lite.hpp',
                  '04-Graphs/008-scc.hpp', '04-Graphs/008-scc_lite.hpp', '04-Graphs/009-bridges_articulation.hpp',
                  '04-Graphs/009-bridges_articulation_lite.hpp', '04-Graphs/010-euleriantrail.hpp',
                  '04-Graphs/010-euleriantrail_lite.hpp', '04-Graphs/017-treeisomorphism.hpp',
                  '04-Graphs/017-treeisomorphism_lite.hpp', '04-Graphs/028-cycle_basis.hpp',
                  '04-Graphs/028-cycle_basis_lite.hpp', '04-Graphs/029-planar_graph.hpp',
                  '04-Graphs/029-planar_graph_lite.hpp', '05-Mathematics/001-mod_arithmetic.hpp',
                  '05-Mathematics/003-equation_solvers.hpp', '06-Miscellaneous/001-random.hpp',
                  '06-Miscellaneous/002-customhash.hpp', '06-Miscellaneous/004-compression.hpp',
                  '06-Miscellaneous/014-cyclefinding.hpp', '06-Miscellaneous/050-interactive.hpp',
                  '06-Miscellaneous/055-fractional_programming.hpp',
                  '06-Miscellaneous/055-fractional_programming_lite.hpp', '07-Strings/002-z.hpp',
                  '07-Strings/004-trie.hpp', '07-Strings/004-trie_lite.hpp', '07-Strings/005-manacher.hpp',
                  '07-Strings/007-suffixarray.hpp', '07-Strings/007-suffixarray_lite.hpp',
                  '07-Strings/009-runlength.hpp', '07-Strings/010-suffixautomaton.hpp',
                  '07-Strings/010-suffixautomaton_lite.hpp', '07-Strings/011-suffixtree.hpp',
                  '07-Strings/011-suffixtree_lite.hpp', '07-Strings/012-sais.hpp',
                  '07-Strings/013-palindromictree.hpp', '07-Strings/013-palindromictree_lite.hpp',
                  '07-Strings/014-lyndon.hpp', '07-Strings/014-lyndon_lite.hpp', '07-Strings/015-minrotation.hpp',
                  '07-Strings/016-string_matching.hpp', '07-Strings/016-string_matching_lite.hpp',
                  '07-Strings/017-bitap.hpp', '07-Strings/021-wildcardmatching.hpp',
                  '07-Strings/021-wildcardmatching_lite.hpp', '07-Strings/023-dynamicstringhash.hpp',
                  '07-Strings/023-dynamicstringhash_lite.hpp', '07-Strings/029-bwt.hpp',
                  '07-Strings/029-bwt_lite.hpp',)
UNGROUPED = re.compile(r'01-Core/(?:01-template|02-debug(?:_lite)?)\.hpp|0\d-[^/]+/99[89]-[^/]+')  # never held to the layout: no groups of functions

# documents that wait for SUP53 to take the opening and the shape of their kind (02-structure.md, Other Documents); it goes when it is empty
DOCUMENTS_PENDING = ('00-Guidelines/00-index.md', '00-Guidelines/01-principles.md', '00-Guidelines/02-structure.md',
                     '00-Guidelines/03-cpp.md', '00-Guidelines/04-python.md', '00-Guidelines/05-testing.md', '00-Guidelines/06-online.md',
                     '00-Guidelines/07-notebook.md', '00-Guidelines/08-contest-tools.md', '00-Guidelines/09-sources.md',
                     '00-Guidelines/10-decisions.md', '00-Guidelines/13-Plan/00-index.md', '00-Guidelines/13-Plan/Docs/00-contribution.md',
                     '00-Guidelines/13-Plan/Docs/00-harness-audit.md', '00-Guidelines/13-Plan/Docs/00-harness-review.md',
                     '00-Guidelines/13-Plan/Docs/00-landing.md', '00-Guidelines/13-Plan/Docs/00-mechanical-checks.md',
                     '00-Guidelines/13-Plan/Docs/00-plan.md', '00-Guidelines/23-Sweep Ledgers/00-index.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-duplicate-rereview.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-index-reread.md', '00-Guidelines/23-Sweep Ledgers/Docs/00-omission-sweep.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-operation-renames.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-profile-library-ideas.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-scope-research.md',
                     '00-Guidelines/23-Sweep Ledgers/Docs/00-scope-statements.md', '00-Guidelines/23-Sweep Ledgers/Docs/00-topics.md',
                     '00-Guidelines/23-Sweep Ledgers/backlog.md', '00-Guidelines/23-Sweep Ledgers/duplicates.md',
                     '00-Guidelines/23-Sweep Ledgers/omissions.md', '00-Guidelines/23-Sweep Ledgers/process.md',
                     '00-Guidelines/History/2026-09-27-core-migration.md', '00-Guidelines/History/2026-09-27-inventory-audit.md',
                     '00-Guidelines/History/2026-09-27-migration.md', '00-Guidelines/History/2026-09-27-monolith-transfer.md',
                     '00-Guidelines/History/2026-12-14-package-ids.md', '01-Core/00-index.md', '01-Core/Docs/00-notes.md',
                     '01-Core/Docs/00-renumber.md', '01-Core/Docs/00-sources.md', '01-prompts.md', '02-Data Structures/00-index.md',
                     '02-Data Structures/Docs/00-notes.md', '02-Data Structures/Docs/00-sources.md', '03-Geometry/00-index.md',
                     '03-Geometry/Docs/00-notes.md', '03-Geometry/Docs/00-sources.md', '04-Graphs/00-index.md',
                     '04-Graphs/97-Legacy/00-index.md', '04-Graphs/Docs/00-notes.md', '04-Graphs/Docs/00-sources.md',
                     '05-Mathematics/00-index.md', '05-Mathematics/Docs/00-notes.md', '05-Mathematics/Docs/00-sources.md',
                     '06-Miscellaneous/00-index.md', '06-Miscellaneous/Docs/00-notes.md', '06-Miscellaneous/Docs/00-sources.md',
                     '07-Strings/00-index.md', '07-Strings/Docs/00-notes.md', '07-Strings/Docs/00-sources.md', '08-Python/00-index.md',
                     '08-Python/Docs/00-notes.md', '08-Python/Docs/00-sources.md', '96-Local Testing/00-index.md',
                     '96-Local Testing/Docs/00-comments.md', '96-Local Testing/Docs/00-compare.md',
                     '96-Local Testing/Docs/00-extraction.md', '96-Local Testing/Docs/00-judge.md', '96-Local Testing/Docs/00-keyword.md',
                     '96-Local Testing/Docs/00-layout.md', '96-Local Testing/Docs/00-memory-safety.md',
                     '96-Local Testing/Docs/00-migration.md', '96-Local Testing/Docs/00-mutation.md',
                     '96-Local Testing/Docs/00-parallel.md', '96-Local Testing/Docs/00-search.md', 'OLD/00-index.md',
                     )

def comment_of(line, mark='//'):
    """(code, comment text or None) of a C++ line: the first `//` (or `mark`, `/*`) outside a string or character literal."""
    i, quote = 0, None
    while i < len(line):
        c = line[i]
        if quote:
            if c == '\\':
                i += 1
            elif c == quote:
                quote = None
        elif c == '"' or (c == "'" and not re.search(r"(?<![\w.])\.?\d[\w.']*$", line[:i])):  # not a digit separator: those stand inside a number
            quote = c
        elif line.startswith(mark, i):
            return line[:i], line[i + 2:].strip()
        i += 1
    return line, None

COMPONENT = re.compile(r'[TSUQM]: ')
BOUND = re.compile(r'[TSUQM]\s*:(?!:)')  # a complexity line, well-formed or not; never a qualified name (M::mod())
LABEL = re.compile(r' (?:amortized|expected|at compile time|per [^,;\[\]]+?|for [^;]+?)(?=$|[,;] (?:[TSUQM]: |O\(|NA\b)| (?:amortized|expected|at compile time|per |for ))')
REFERENCE = re.compile(r'(?:^|; )([TSUQM]): as ([A-Za-z_]\w*)(?=$|; )')

def complexity_error(text):
    """None when a complexity comment follows 03-cpp.md (Complexity Comments), else what breaks it. Components separated by `; `, each `X: bound, bound`
    or the reference `X: as name`; a bound is `O(expr)` or `NA`, then labels; in expr the operators `+ - * /` stand between spaces, `^` is attached, a
    function takes parentheses."""
    def expr(i):
        i = term(i)
        while text.startswith((' + ', ' - ', ' * ', ' / '), i):
            i = term(i + 3)
        return i
    def term(i):
        i = atom(i)
        return atom(i + 1) if text.startswith('^', i) else i
    def atom(i):
        if text.startswith('(', i):
            i = expr(i + 1)
        elif m := re.compile(r'[A-Za-z_][\w.]*|\d+').match(text, i):
            i = m.end()
            if not text.startswith('(', i) or m[0][0].isdigit():
                return i
            if text.startswith('()', i):
                return i + 2
            i = expr(i + 1)
            while text.startswith(', ', i):
                i = expr(i + 2)
        else:
            raise ValueError(i)
        if not text.startswith(')', i):
            raise ValueError(i)
        return i + 1
    i = 0
    while True:
        if not (m := COMPONENT.match(text, i)):
            return f'a component (`T: `, `S: `, `U: `, `Q: `, `M: `) expected at `{text[i:i + 24]}`'
        i = m.end()
        if m := re.compile(r'as [A-Za-z_]\w*').match(text, i):
            i = m.end()
            if i == len(text):
                return None
            if not (text.startswith('; ', i) and COMPONENT.match(text, i + 2)):
                return f'`; ` and a component expected after a reference at `{text[i:i + 24]}`'
            i += 2
            continue
        while True:
            if text.startswith('NA', i):
                i += 2
            elif text.startswith('O(', i):
                try:
                    i = expr(i + 2)
                except ValueError as e:
                    return f'expression breaks at `{text[e.args[0]:e.args[0] + 24]}` (operators between spaces, `^` attached, functions with parentheses)'
                if not text.startswith(')', i):
                    return f'expression breaks at `{text[i:i + 24]}` (operators between spaces, `^` attached, functions with parentheses)'
                i += 1
            else:
                return f'`O(...)` or `NA` expected at `{text[i:i + 24]}`'
            while m := LABEL.match(text, i):
                i = m.end()
            if i == len(text):
                return None
            if text.startswith('; ', i) and COMPONENT.match(text, i + 2):
                i += 2
                break
            if not text.startswith(', ', i) or COMPONENT.match(text, i + 2):
                return f'`, ` and a bound, `; ` and a component or a label (amortized, expected, at compile time, per ..., for ...) expected at `{text[i:i + 24]}`'
            i += 2

MOTTO = '知彼知己，百战不殆'  # the one comment of 01-template.hpp, which opens every submission (06-online.md)

def module_lines(text):
    """Of an 08-Python module, as comment_rule_violations reads a header: (code, comment or None) per line, whether each line lies in a
    function body (the comments that end it included) or is a comment inside open brackets, the lines of the docstrings and of every other
    string that is a statement, which 04-python.md (Comments) replaces, and the indentation of the statement each line belongs to."""
    lines, tree = text.splitlines(), ast.parse(text)
    indent = [len(l) - len(l.lstrip()) for l in lines]
    parts, body, docs, leads = [(l, None) for l in lines], [0] * len(lines), [], indent[:]
    depth, first = 0, None  # the open brackets, the first line of the statement in progress
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        row = t.start[0] - 1
        if t.type == tokenize.COMMENT:
            parts[row] = lines[row][:t.start[1]], t.string[1:].strip()
            body[row] |= depth > 0
        elif t.type == tokenize.NEWLINE:
            leads[first:row + 1] = [indent[first]] * (row + 1 - first)
            first = None
        elif t.type not in (tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            first = row if first is None else first
            depth += t.type == tokenize.OP and (t.string in '([{') - (t.string in ')]}')
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end = node.end_lineno
            while end < len(lines) and (not lines[end].strip() or indent[end] > node.col_offset and not parts[end][0].strip()):
                end += 1
            body[node.lineno:end] = [1] * (end - node.lineno)
        if isinstance(node, ast.Expr) and (isinstance(node.value, ast.JoinedStr) or isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)):
            docs.append(node.lineno)
    return parts, body, sorted(docs), leads

def bounded(path, seen=None):
    """(declaration, complexity line) of each declaration that carries one in a header and the headers it includes, or in a module: for `as name`."""
    mark, ends = ('#', ':') if path.suffix == '.py' else ('//', '{;')
    seen = set() if seen is None else seen
    if path in seen or not path.is_file():
        return []
    seen.add(path)
    lines, out = path.read_text().splitlines(), []
    for i, line in enumerate(lines):
        if m := re.match(r'\s*#include "([^"]+)"', line):
            out += bounded((path.parent / m[1]).resolve(), seen)
        elif re.match(rf'\s*{mark} [TS]: ', line):
            text, depth, decl = ' '.join(l.strip() for l in lines[i + 1:i + 12] if not l.strip().startswith(mark)), 0, ''
            for c in text:
                if not depth and c in ends:
                    break
                depth += (c == '(') - (c == ')')
                decl += c
            out.append((decl, line.strip()[len(mark) + 1:]))
    return out

NAMED = r'[A-Za-z_]\w*\*?(?:<\w+>)?(?:\.\w+)?(?:\[[^=]*?\])*(?: bit \w+)?'  # what a data line defines: a name, `PREFIX_*`, a member, an entry, a bit
CLAUSE = re.compile(rf'{NAMED}(?:, {NAMED})* = ')

def braces(text, stack, stmt):
    """Follow the braces of ``text`` on ``stack`` (True for one that opens no namespace or type: a body or an initializer) and return the
    statement left open after it, given the one open before it."""
    for ch in text:
        if ch == '{':
            stack.append(not SCOPE.search(stmt))
        elif ch == '}' and stack:
            stack.pop()
        stmt = '' if ch in ';{}' else stmt + ch
    return stmt

CONTINUES = re.compile(r'\?|:(?!:)|&&|\|\||[-+|^*/%&] |<=>|[<>]=? |<<|>>|==|!=')  # how a statement's continuation line starts (03-cpp.md, Style)
LIST_OPENS = re.compile(r'(?:[=(,{:]|\breturn) ?$|[\w>\]]$')  # the code before the brace of a list of values; a block's brace follows `) `, a keyword or a name and a space
CASE_OPENS = re.compile(r'\b(?:case\b[^;{}?]*|default\s*):\s?$')


def list_depth(code, depth):
    """The braces of a list of values still open after the line `code` (literals blanked), `depth` of them open before it."""
    for k, ch in enumerate(code):
        if ch == '{' and (depth or LIST_OPENS.search(code[:k]) and not CASE_OPENS.search(code[:k])):
            depth += 1
        elif ch == '}' and depth:
            depth -= 1
    return depth


def comment_rule_violations(path):
    """03-cpp.md (Comments, Complexity Comments; user decisions 2026-12-04) for a converted header. A comment is the trailing tag `// guard`, the
    namespace closer, a group label `// --- NAME ---` alone on its line, or one `//` line (never a block comment) directly above a declaration outside every function body: a complexity line in the strict notation, each reference `X: as name`
    naming a declaration whose complexity line in the header or its includes holds the component X; a contract line of `; `-separated clauses labelled D, R, E, N in that
    order, alone or directly below the complexity line; or a data line of `; `-separated equations `name = ...` whose first name the next line
    declares (outside every parenthesis and function body: a parameter or a use is no declaration of it). A line holds at most 120 characters; contract and data lines write `^(-1)`, multiply with ` * ` and end without a full stop; no comment
    names a date, a package or a file. The header's evidence document lists under `### Internals` what the comments no longer hold: each item names a
    declaration or the start of a statement the header holds with a note after its colon, and tags and Guard items pair one to one; a Lite
    form's are the items of its header's document under a declaration named `...Lite`.
    A line that is no preprocessor line holds at most 135 characters without its indentation, a continuation of a statement (a line that starts
    with a binary operator, `?` or `:`, or follows a line ending in a comma, an assignment or an open parenthesis, outside a list of values
    wrapped over several lines) counted from the indentation of the statement's first line (03-cpp.md, Style; user decisions 2026-12-06 and
    2026-12-12).
    A module of 08-Python takes the same shapes with `#`, without the namespace closer and any docstring, and the same line length (04-python.md);
    01-template.hpp holds its motto line and no other comment."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    lines = path.read_text().splitlines()
    out, decls, body, stack, stmt = [], None, [], [], ''
    lead, before, listed = 0, '', 0  # the indentation of the statement in progress, the code line before, the open braces of a wrapped list of values
    python = path.suffix == '.py'
    bracket = ' or an open bracket' if python else ''
    mark, header = ('#', 'module') if python else ('//', 'header or its includes')
    if python:
        try:
            parts, body, docs, leads = module_lines(path.read_text())
        except (SyntaxError, tokenize.TokenError):
            return []  # python_violations reports it
        parts.append(('', None))
        out += [f'Comment shape: {rel}:{i}: a docstring or a string as a statement: what it held goes to the contract line or the Contracts (04-python.md, Comments)' for i in docs]
    else:
        parts = [comment_of(l) for l in lines] + [('', None)]
        bare = strip_cpp('\n'.join(lines)).split('\n')[:len(lines)]
        for line in bare:  # body[i]: the braces open at line i that open no namespace or type
            body.append(sum(stack))
            stmt = braces(line, stack, stmt + ' ')
    for i, (code, text) in enumerate(parts[:-1]):
        at, below = f'{rel}:{i + 1}', parts[i + 1]
        if not python and comment_of(code, '/*')[1] is not None:
            out.append(f'Comment shape: {at}: a block comment: a comment is one `//` line')
        if (now := code.strip()) and (python or not now.startswith('#')):
            own = len(lines[i]) - len(lines[i].lstrip())
            if python:
                lead = leads[i]
            elif not (before and not listed and (CONTINUES.match(now) or before.endswith((',', '=', '(')))):
                lead = own
            listed = 0 if python else list_depth(bare[i].rstrip(), listed)
            before, width = now, len(lines[i].rstrip()) - min(lead, own)
            if width > 135:
                out.append(f'Line length: {at}: {width} characters from the indentation of its statement (max 135); break the line (03-cpp.md, Style)')
        if text is None:
            continue
        if path.name == '01-template.hpp':
            if lines[i] != f'// {MOTTO}':
                out.append(f'Comment shape: {at}: the template holds no comment but its motto line (03-cpp.md, Comments)')
            continue
        if m := re.search(r'\b\d{4}-\d{2}-\d{2}\b|' + plan.ID.pattern + r'|[\w-]+\.(?:md|hpp|py|cpp|json|pdf)\b', text):
            out.append(f'Comment reference: {at}: `{m[0]}`: a comment names no date, package or file')
        if code.strip():
            if text != 'guard' and not (code.strip() == '}' and text.startswith('namespace ') and not python):
                out.append(f'Comment shape: {at}: the only trailing comment is `{mark} guard`; a contract or data line stands above its declaration')
            continue
        if body[i]:
            out.append(f'Comment shape: {at}: a function body{bracket} holds no comment but the trailing `{mark} guard`')
        if (size := len(mark) + 1 + len(text)) > 120:
            out.append(f'Comment length: {at}: {size} characters (max 120); shorten it or move the fact to the evidence document')
        if text.startswith('---'):
            if not (m := re.fullmatch(r'--- (.*?) ---', text)) or not layout.NAME.fullmatch(m[1]):
                out.append(f'Comment shape: {at}: a group label is `{mark} --- NAME ---`, one to four words of capitals, digits and hyphens')
            continue
        contract = lambda t: t is not None and re.match(r'[DREN]: ', t)
        if below[0].strip()[:1] in ('', '}', '#') and not (BOUND.match(text) and contract(below[1])):
            out.append(f'Comment shape: {at}: a comment stands directly above its declaration, a complexity line above it or its contract line')
        if BOUND.match(text):
            if why := complexity_error(text):
                out.append(f'Complexity comment: {at}: {why}')
            for part, name in REFERENCE.findall(text):
                decls = bounded(path) if decls is None else decls
                if not any(re.search(rf'\b(?:struct|class|union)\s+{name}\b|\b{name}\s*\(', d) and re.search(rf'(?:^|; ){part}: (?!as )', b) for d, b in decls):
                    out.append(f'Complexity comment: {at}: `{part}: as {name}` names no declaration whose complexity line in this {header} holds {part}')
            continue
        clauses = text.split('; ')
        if m := re.search(r'\^-|\b\d+ [a-z]\b|[\w)\]][*/][\w(]|\.$', text):
            out.append(f'Comment shape: {at}: `{m[0]}`: the notation of complexity lines (`b^(-1)`, `2 * m`, `x / y`) and no full stop')
        if contract(text):
            labels = [c[0] for c in clauses if contract(c)]
            if len(labels) != len(clauses) or labels != sorted(set(labels), key='DREN'.index):
                out.append(f'Comment shape: {at}: a contract line is `D: ...; R: ...; E: ...; N: ...`, each clause once and in this order')
        elif all(CLAUSE.match(c) for c in clauses):
            name = re.match(r'\w+', text)[0]
            def outside(at):
                braces(below[0][:at], inner := [], '')
                return not any(inner) and below[0].count('(', 0, at) == below[0].count(')', 0, at)
            if not any(outside(m.start()) for m in re.finditer(rf'\b{name}' + r'\b' * (text[len(name)] != '*'), below[0])):
                out.append(f'Comment shape: {at}: the next line does not declare `{name}`')
        else:
            out.append(f'Comment shape: {at}: neither a complexity line, a contract line (`D: `, `R: `, `E: `, `N: `) nor a data line (`name = ...`)')
    # the notes the header's comments no longer hold: `### Internals` of the evidence document, each tag with its Guard item
    # a Lite form shares its header's document: its items are those naming a `...Lite` declaration, the header's the others
    doc, flat = path.parent / 'Docs' / (path.stem.removesuffix('_lite') + '.md'), lambda t: ' '.join(t.split())
    lite, mine = path.stem.endswith('_lite'), True
    tagged = [(i + 1, flat(c)) for i, (c, t) in enumerate(parts[:-1]) if t == 'guard' and c.strip()]
    section = re.search(r'^### Internals\n(.*?)^##', doc.read_text() + '\n## ', re.S | re.M) if doc.is_file() else None
    if not section:
        return out + ([f'Internals: {rel}: `### Internals` of Docs/{doc.name} gives each `{mark} guard` its reason, and is missing'] if tagged else [])
    code, guards = flat(' '.join(c for c, _ in parts)), []
    for line in section[1].split('\n'):
        if m := re.match(r'- `([^`]+)`', line):
            if mine := lite == bool(re.search(r'\wLite\b', m[1])):
                out += [f'Internals: Docs/{doc.name}: `{m[1]}`: {rel} declares no `{n}`' for n in re.findall(r'[A-Za-z_]\w*', m[1]) if not re.search(rf'\b{n}\b', code)]
        elif not mine:
            continue
        elif m := re.match(r'  - (Guard, )?`([^`]+)`(: \S)?', line):
            if m[2] not in code:
                out.append(f'Internals: Docs/{doc.name}: {rel} holds no statement `{m[2]}`')
            elif m[1]:
                guards.append(m[2])
            if not m[3]:
                out.append(f'Internals: Docs/{doc.name}: the item `{m[2]}` has no note after its colon')
    count = lambda n, unit: f'{n or "no"} {unit}' + 's' * (n > 1)
    same = lambda c: sum(c == d for _, d in tagged)  # identical tagged lines (one guard in several functions) take one Guard item each
    out += [f'Internals: {rel}:{i}: this `{mark} guard` has {count(n, "Guard item")} under `### Internals` of Docs/{doc.name}' for i, c in tagged if (n := sum(g in c for g in guards)) != same(c)]
    out += [f'Internals: Docs/{doc.name}: the Guard item `{g}` is on {count(n, "line")} of {rel} tagged `{mark} guard`' for g in dict.fromkeys(guards)
            if (n := sum(g in c for _, c in tagged)) == 0 or n > 1 and (n != guards.count(g) or len({c for _, c in tagged if g in c}) > 1)]
    return out

def comment_violations(path):
    """03-cpp.md comment cap for verified headers: at most two consecutive comment-only lines, three where the first is a complexity line (`// T:` or `// S:`), and at most 8% counted comment-only lines, but always one; a complexity line and the comment line directly below one are not counted (user decisions 2026-11-14 and 2026-12-01); the 8% share exempts 02-Data Structures/000-monoids.hpp."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    lines = path.read_text().splitlines()
    out, run, start = [], 0, 0
    bound = [bool(re.match(r'\s*//\s*[TS]:', l)) for l in lines]
    for i, line in enumerate(lines + ['']):
        if re.match(r'\s*//', line):
            run += 1
            start = i if run == 1 else start
        else:
            if run > 2 and run > 2 + bound[start]:
                out.append(f'Comment cap: {rel}:{start + 1}: {run} consecutive comment lines (max {2 + bound[start]}); move the contract to the evidence document')
            run = 0
    comment = sum(bool(re.match(r'\s*//', l)) and not bound[i] and not (i and bound[i - 1]) for i, l in enumerate(lines))
    nonblank = sum(bool(l.strip()) for l in lines)
    if nonblank and comment > max(1, 0.08 * nonblank) and rel != '02-Data Structures/000-monoids.hpp':
        out.append(f'Comment cap: {rel}: {comment} counted comment-only lines, of {nonblank} ({100 * comment // nonblank}%, max 8%)')
    return out


DEBUG = ('02-debug.hpp', '02-debug_lite.hpp')  # debug and Debug Lite: macros, free functions, no complexity lines, isatty (03-cpp.md)


def free_function_violations(path):
    """03-cpp.md type-header rule (01-Core headers except template and debug; 02-Data Structures rows that start with a struct): no public function outside a struct, its <Type>Companion or <family>_detail."""
    if path.name in ('01-template.hpp', *DEBUG):
        return []
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    text = strip_cpp(path.read_text())
    out, stack, head, line, start = [], [], [], 1, 1

    def balanced(s, i, opening, closing):
        depth = 0
        for j in range(i, len(s)):
            depth += (s[j] == opening) - (s[j] == closing)
            if depth == 0:
                return j + 1
        return len(s)

    def signature(decl):
        """Drop template parameter lists and requires-clauses, which may contain parentheses."""
        out = ''
        i = 0
        while i < len(decl):
            m = re.match(r'template\s*<', decl[i:])
            r = re.match(r'requires\s*\(', decl[i:])
            if m and (i == 0 or not (decl[i - 1].isalnum() or decl[i - 1] == '_')):
                i = balanced(decl, i + m.end() - 1, '<', '>')
            elif r and (i == 0 or not (decl[i - 1].isalnum() or decl[i - 1] == '_')):
                i = balanced(decl, i + r.end() - 1, '(', ')')
            else:
                out += decl[i]
                i += 1
        return out.strip()

    for c in text:
        if c == '\n':
            line += 1
        if any(k != 'ns' for k in stack):
            if c == '{':
                stack.append('in')
            elif c == '}':
                stack.pop()
            continue
        if c in '{;':
            decl = signature(re.sub(r'\s+', ' ', ''.join(head)).strip())
            before = decl.split('(')[0]
            kind = 'in'
            namespace = re.match(r'namespace\s+(\w+)', decl)
            if c == '{' and namespace:
                kind = 'detail' if namespace.group(1).endswith('_detail') else 'ns'
            elif '(' in decl and '=' not in before and not re.match(r'(static_assert|using|typedef)\b', decl) and not re.match(r'\w+\s*\(.*\)\s*->', decl) and not re.search(r'\b(struct|class|union|enum|concept)\b', before):
                out.append(f'Free function: {rel}:{start}: {decl[:80]}; make it a friend, a static member, a <Type>Companion member or move it to <family>_detail')
            if c == '{':
                stack.append(kind)
            head = []
            continue
        if c == '}':
            stack.pop()
            head = []
            continue
        if not c.isspace() and not ''.join(head).strip():
            start = line
        head.append(c)
    return out

def type_header(path):
    """03-cpp.md type header: a 01-Core header, or a 02-Data Structures header whose inventory row starts with a struct."""
    if path.suffix != '.hpp' or path.resolve().parent.parent != ROOT or path.parent.name not in ('01-Core', '02-Data Structures'):
        return False
    if path.parent.name == '01-Core':
        return path.name not in ('01-template.hpp', *DEBUG)
    index = path.parent / '00-index.md'
    row = next((cells(l) for l in index.read_text().splitlines() if l.startswith(f'| `{path.name}`')), None) if index.exists() else None
    return bool(row) and bool(re.match(r'[A-Z]', row[-2]))

# Macros a header's conditional may test: compiler- and platform-defined names and the two the judges and the
# local build define. SWITCHES lists the recorded test-build hooks; a measurement switch is never one of them.
PLATFORM_MACRO = re.compile(r'__\w+|_WIN32|_WIN64|_MSC_VER|LOCAL|NDEBUG|ONLINE_JUDGE')
SWITCHES = {('01-Core/09-infint.hpp', 'INFINT_SCRATCH_HEAP')}

def preprocessor_violations(path):
    """03-cpp.md (Toolchain, Headers; user decision 2026-11-18): a conditional tests only compiler and platform macros, so no
    measurement switch lands; `long` appears only in `long long` and `long double`. Comments and literals are not code."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    out = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        code = re.sub(r'"(\\.|[^"\\])*"|<[\w./]+>', '""', re.sub(r'//.*', '', line))
        if m := re.match(r'\s*#\s*(?:if|ifdef|ifndef|elif)\b(.*)', code):
            bad = sorted(n for n in set(re.findall(r'[A-Za-z_]\w*', m[1])) - {'defined'} if not PLATFORM_MACRO.fullmatch(n) and (rel, n) not in SWITCHES)
            if bad:
                out.append(f'Preprocessor switch: {rel}:{i}: conditional on {", ".join(bad)}; a header tests only compiler and platform macros')
        elif re.search(r'(?<!\blong\s)\blong\b(?!\s+(?:long|double)\b)', code):
            out.append(f'Integer spelling: {rel}:{i}: `long` is 32-bit on Codeforces; use lng, ulng, lll or ulll')
    return out


CLASS_PENDING = ('01-Core/07-modint.hpp',)  # declares template parameters with `class` until SUP36 converts it (user decision 2026-12-24)

def keyword_violations(path):
    """03-cpp.md (Style; user decision 2026-12-24): a template parameter is declared with `typename`, never `class`, a template template
    parameter included, in a macro too. Comments and literals are not code; `template<...> class X` declares a class."""
    raw = path.read_text()
    if not re.search(r'\bclass\b', raw):  # most files: spares the blanking below
        return []
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    text = re.sub(r'"(\\.|[^"\\\n])*"', '""', strip_cpp(raw, directives=True)).replace('\\\n', ' \n')  # a directive keeps its literals
    return [f'Template keyword: {rel}:{i}: `class` declares a template parameter; write `typename` (03-cpp.md, Style)'
            for i in dict.fromkeys(text.count('\n', 0, m.end()) + 1 for m in
                                   re.finditer(r'(?:[<,]|[>)](?=\s*class\s*(?:\.\.\.)?\s*\w*\s*[,>=]))\s*class\b', text))]


PROTOCOL = {'begin', 'end', 'rbegin', 'rend', 'size', 'empty', 'data', 'swap', 'get', 'hash', 'debugView'}  # 03-cpp.md, API Contracts, Access; Printing


def struct_scopes(path):
    """({line of the struct's opening: (name, indentation, [(line, label)], [(line, kind, name, body)])}, [(line, kind, name, body)],
    lines, {line: line}) of a header: for every struct, class and union body its access labels and the declarations at its own depth,
    then the declarations at namespace scope (kind and name of declaration(); body: it opens a brace), the lines, and for each struct
    defined at namespace scope the line that closes it, keyed by its first line; lines count from 1. A brace inside
    parentheses, after `=`, `(`, `,`, `[`, `{`, `return` or `requires`, or attached to a name, opens a list of values or a requires-expression that
    stays in the declaration."""
    original = path.read_text().split('\n')
    text = strip_cpp('\n'.join(original))
    scopes, outer, stack, head, line, start, spans, opened = {}, [], [], '', 1, 1, {}, {}
    for c in text:
        line += c == '\n'
        top = stack[-1] if stack else ('ns', None)
        if top[0] in ('other', 'init'):  # a body or a list of values: skipped, nested braces included
            stack.append(top) if c == '{' else stack.pop() if c == '}' else None
            continue
        inside = top[0] == 'type'
        if c == ':' and inside and re.fullmatch(r'\s*(public|private|protected)\s*', head):
            scopes[top[1]][2].append((start, head.strip()))
            head = ''
            continue
        if c == '{' and not SCOPE.search(head) and (head.count('(') > head.count(')') or re.search(r'(?:[=(,\[{]|\breturn|\brequires\b(?:\s*\([^()]*\))?)\s*$|[\w>\]]$', head)):
            stack.append(('init', None))
            head += '{}'
            continue
        if c in '{;' and head.strip():
            (scopes[top[1]][3] if inside else outer).append((start, *declaration(head), c == '{'))
        if c == '{':
            m = re.search(r'(?:^|[\s>])(struct|class|union)\s+(?:\[\[[^\]]*\]\]\s*)?(\w*)[^(){};=]*$', head)
            if m and not re.search(r'\benum\s+(?:class|struct)\s*$', head[:m.start(1)]):
                k = next(i for i in range(line - 1, -1, -1) if re.search(rf'\b{m[1]}\b', original[i]))
                scopes[line] = (m[2] or None, len(original[k]) - len(original[k].lstrip()), [], [])
                opened.update({line: start} if not inside else {})
                stack.append(('type', line))
            else:
                stack.append(('ns', None) if re.search(r'\bnamespace\b', head) else ('other', None))
        elif c == '}' and stack:
            if (l := stack.pop()[1]) in opened:
                spans[opened.pop(l)] = line
        if c in '{;}':
            head = ''
            continue
        if not c.isspace() and not head.strip():
            start = line
        head += c
    return scopes, outer, original, spans


def access_violations(path):
    """03-cpp.md (API Contracts, Access; user decision 2026-12-11): a struct holds no access label but one `protected:`, which stands after
    exactly one blank line at the struct's own indentation and is followed only by helpers: member functions other than constructors,
    destructors, operators, conversion functions and protocol names, and the friend declarations they need. Fields, constants, nested
    types and aliases stay public above it."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    scopes, _, lines, _ = struct_scopes(path)
    out = []
    for opened, (name, indent, labels, members) in sorted(scopes.items()):
        guarded = [n for n, l in labels if l == 'protected']
        for n, label in labels:
            if label != 'protected' or n != guarded[0]:
                out.append(f'Access label: {rel}:{n}: `{label}:`; a struct holds no access label but one `protected:` before its helpers '
                           '(03-cpp.md, API Contracts, Access)')
        if not guarded:
            continue
        n = guarded[0]
        text = lines[n - 1]
        if len(text) - len(text.lstrip()) != indent:
            out.append(f'Access label: {rel}:{n}: `protected:` stands at the indentation of its struct ({indent} spaces)')
        if not (n >= 3 and not lines[n - 2].strip() and lines[n - 3].strip()):
            out.append(f'Access label: {rel}:{n}: `protected:` follows exactly one blank line')
        for at, kind, member, body in members:
            if at < n:
                continue
            if kind in ('alias', 'type', 'data'):
                out.append(f'Access label: {rel}:{at}: a {dict(alias="type alias", type="nested type", data="field or constant")[kind]} under '
                           '`protected:`; fields, constants, nested types and aliases stay public (03-cpp.md, API Contracts, Access)')
            elif member and (member in PROTOCOL or member == 'operator' or kind == 'function' and member.lstrip('~') == name) and (
                    kind == 'function' or body):  # a hidden friend defined here is public too; a friend declaration is a helper's
                out.append(f'Access label: {rel}:{at}: `{member}` under `protected:`; constructors, destructors, operators, conversion functions '
                           'and protocol names are public (03-cpp.md, API Contracts, Access)')
    return out


ISA = re.compile(r'#\s*include\s*<\w*intrin\.h>|#\s*pragma\s+GCC\s+(?:target|optimize)\b|\b(?:asm|__asm__|__asm)\b|'
                 r'\b(?:__attribute__\s*\(\(\s*|gnu::)(?:target|optimize|__target__)\s*\(')
POSIX = re.compile(r'/dev/u?random|\bgetrandom\b|\bmmap\b|#\s*include\s*<(?:unistd|fcntl|pthread|dirent|termios|dlfcn|poll|sys/[\w/]+|'
                   r'netinet/\w+|arpa/\w+)\.h>')


def profile_violations(path):
    """Where a header sits decides what it may hold (01-principles.md, Profiles; 03-cpp.md, Toolchain and Judges, Headers, Lite Forms):
    a contest header (02-07), a mini or a Lite form holds no intrinsics include, inline assembly or target pragma or attribute and no
    POSIX-only call or header; a mini (`*mini.hpp`) includes only 01-template.hpp and other minis, a Lite form only 01-template.hpp; a Lite form
    `<prefix>-<stem>_lite.hpp` sits beside `<prefix>-<stem>.hpp` and names every struct and function it defines at namespace scope
    with the suffix `Lite` (operators apart; Debug Lite keeps debug's names and, like debug, may include unistd.h for isatty), a type
    another Lite form of its folder defines too identical to that copy (user decision 2026-12-14); an aggregate (998-, 999-) includes no
    Lite form."""
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    folder, name, out = path.parent.name, path.name, []
    lite = name.endswith('_lite.hpp') and re.match(r'0[1-7]-', folder)
    mini = name.endswith('mini.hpp') and folder == '01-Core'
    raw = path.read_text()
    code = strip_cpp(raw, directives=True).split('\n')
    kept = [comment_of(comment_of(l)[0], '/*')[0] for l in raw.split('\n')]  # literals kept: a path in a string is a use
    if re.match(r'0[2-7]-', folder) or lite or mini:
        for i, (c, k) in enumerate(zip(code, kept), 1):
            if m := ISA.search(c):
                out.append(f'Profile: {rel}:{i}: `{m[0].strip()}`; a contest header, mini or Lite form holds no ISA-specific code or '
                           'assembly (01-principles.md, Profiles)')
            if (m := POSIX.search(k)) and not (name in DEBUG and m[0].endswith('<unistd.h>')):  # debug's isatty
                out.append(f'Portability: {rel}:{i}: `{m[0].strip()}`; library code outside a Core full header relies on no POSIX-only '
                           'call or header (03-cpp.md, Toolchain and Judges)')
    includes = [inc for inc, _ in deps.includes(raw)]
    if mini:
        for inc in includes:
            if not re.fullmatch(r'(?:\.\./01-Core/)?(?:01-template|\d\d-\w+mini)\.hpp', inc):
                out.append(f'Mini include: {rel}: `{inc}`; a mini includes only 01-template.hpp and other minis (01-principles.md, Profiles)')
    if re.match(r'99[89]-', name):
        for inc in includes:
            if inc.endswith('_lite.hpp'):
                out.append(f'Aggregate: {rel}: includes the Lite form `{inc}`; aggregates leave Lite forms out (03-cpp.md, Lite Forms)')
    if lite:
        if not (path.parent / name.replace('_lite.hpp', '.hpp')).is_file():
            out.append(f'Lite form: {rel}: no {name.replace("_lite.hpp", ".hpp")} beside it; a Lite form shares its header\'s row (03-cpp.md, Lite Forms)')
        for inc in includes:
            if not re.fullmatch(r'(?:\.\./01-Core/)?01-template\.hpp', inc):
                out.append(f'Lite form: {rel}: includes `{inc}`; a Lite form includes only 01-template.hpp (03-cpp.md, Lite Forms)')
        for at, kind, defined, _ in struct_scopes(path)[1]:
            if kind in ('type', 'function') and defined and defined != 'operator' and not defined.endswith('Lite') and name not in DEBUG:
                out.append(f'Lite form: {rel}:{at}: `{defined}` lacks the suffix `Lite` (03-cpp.md, Lite Forms)')
        if name not in DEBUG:
            out += lite_name_violations(path, rel)
        mine = lite_types(path)
        for other in sorted(path.parent.glob('*_lite.hpp')):
            for t, text in lite_types(other).items() if other != path else ():
                if t in mine and mine[t] != text:
                    out.append(f'Lite form: {rel}: `{t}` differs from its copy in {other.name}; the Lite forms of a folder define a shared type '
                               'byte for byte alike (03-cpp.md, Lite Forms)')
    return out


def lite_types(path):
    """{name: text} of each struct, class or union a header defines at namespace scope, its text from its first line (a template head
    included) to the line that closes it."""
    _, outer, lines, spans = struct_scopes(path)
    return {name: '\n'.join(lines[at - 1:spans[at]]) for at, kind, name, body in outer if kind == 'type' and body and name and at in spans}


LITE_FIELDS = {'op', 'e', 'mapping', 'composition', 'id'}  # the fields that replace a stored monoid `m` (03-cpp.md, Lite Forms)
# Lite forms whose name findings wait on a filed follow-up, with their count: counted in lite_names_pending while the count holds,
# errors when it changes, and an error once the file has none left.
LITE_NAMES_PENDING = {}
lite_names_pending, lite_names_seen = [], set()


def ungroup(text):
    """text without its bracketed groups, innermost first: what stays at depth 0."""
    while (shorter := re.sub(r'<[^<>(){}\[\]]*>|\([^()]*\)|\{[^{}]*\}|\[[^\[\]]*\]', '', text)) != text:
        text = shorter
    return text


def closing(text, i):
    """The index of the bracket closing the one at text[i] (round and curly brackets nest alike), or None when the text ends first."""
    depth = 0
    for k in range(i, len(text)):
        depth += (text[k] in '({') - (text[k] in ')}')
        if not depth:
            return k
    return None


def statements(lines, at):
    """The declarations that start on line at (1-based) of stripped lines, each up to its `;` at depth 0; a function body ends the scan."""
    text, out, i, start = '\n'.join(lines[at - 1:]), [], 0, 0
    while i < len(text):
        c = text[i]
        if c in '({':
            head = text[start:i]
            while (shorter := re.sub(r'<[^<>]*>', '', head)) != head:
                head = shorter
            if c == '{' and '(' in head and '=' not in head:
                break  # a function body
            if (k := closing(text, i)) is None:
                break
            i = k
        elif c == ';':
            out.append(text[start:i])
            if not text[i + 1:].split('\n')[0].strip():  # nothing more starts on the line
                break
            start = i + 1
        i += 1
    return out


def data_fields(scope, lines):
    """{name: (line, type names)} of the non-static data members a struct scope of struct_scopes() declares at its own depth (lines:
    stripped), the type names being the capitalized identifiers of its declaration."""
    names = {}
    for at in sorted({at for at, kind, _, _ in scope[3] if kind == 'data'}):
        for stmt in statements(lines, at):
            stmt = re.sub(r'\[\[.*?\]\]', '', stmt, flags=re.S)
            flat = ungroup(stmt)
            if flat.strip() and not re.match(r'\s*(?:static|constexpr|using|typedef|friend|template)\b', flat) and declaration(flat)[0] == 'data':
                types = set(re.findall(r'\b[A-Z]\w*', stmt))
                for piece in flat.split(','):
                    if m := re.search(r'(\w+)\s*(?::\s*\w+\s*)?$', piece.split('=')[0]):
                        names[m[1]] = (at, types)
    return names


def parameter_names(text):
    """The names of a parameter list's parameters in order, from its text between the parentheses (an unnamed one gives its type's
    last word, which matches no other name)."""
    return [p[1] for piece in ungroup(text).split(',') if (p := re.search(r'(\w+)\s*(?:=.*)?$', piece.strip()))]


def functions(decls, lines, labels=()):
    """{name: [(parameter names, line)]} of the functions among declarations of struct_scopes() (a struct's members below its
    `protected:` label left out, and constructors, operators and debugView), one entry per overload; lines: stripped."""
    hidden = min((at for at, label in labels if label == 'protected'), default=None)
    out, nth = collections.defaultdict(list), collections.Counter()
    for at, kind, name, _ in decls:
        if kind not in ('function', 'friend') or not name or name == 'operator' or name == 'debugView' or (hidden and at > hidden):
            continue
        text = '\n'.join(lines[at - 1:])
        found = list(re.finditer(rf'\b{name}\s*\(', text))
        nth[at, name] += 1
        if len(found) >= nth[at, name] and (i := closing(text, (m := found[nth[at, name] - 1]).end() - 1)) is not None:
            out[name].append((parameter_names(text[m.end():i]), at))
    return out


def constructors(scope, lines):
    """[(line, parameter names, [(field, argument, line)])] of the constructors a struct scope of struct_scopes() declares, each
    initializer's argument as written (`std::move(x)` read as `x`); a constructor whose text cannot be read is left out."""
    out, nth = [], collections.Counter()
    for at, kind, ctor, _ in scope[3]:
        if kind != 'function' or ctor != scope[0]:
            continue
        text = '\n'.join(lines[at - 1:])
        found = list(re.finditer(rf'\b{ctor}\s*\(', text))
        nth[at] += 1
        if len(found) < nth[at] or (i := closing(text, (m := found[nth[at] - 1]).end() - 1)) is None:
            continue
        params = set(parameter_names(text[m.end():i]))
        j, inits = i + 1, []
        while j < len(text) and text[j] not in '{;:':  # noexcept(...), requires ..., -> ...
            j = (closing(text, j) if text[j] == '(' else j) or len(text)
            j += 1
        if j < len(text) and text[j] == ':' and text[j:j + 2] != '::':
            j += 1
            while (item := re.match(r'\s*([\w:<>]+)\s*([({])', text[j:])) and (k := closing(text, j + item.start(2))) is not None:
                arg = text[j + item.end(2):k].strip()
                inits.append((item[1], (mv[1] if (mv := re.fullmatch(r'(?:std::)?move\(\s*(\w+)\s*\)', arg)) else arg),
                              at + text[:j + item.start(1)].count('\n')))
                j = k + 1 + after.end() if (after := re.match(r'\s*,', text[k + 1:])) else len(text)
        out.append((at, params, inits))
    return out


def struct_heads(path):
    """{name: (template parameter defaults {parameter: type names}, base type names)} of the structs a header defines outside any
    struct, read from the text between a declaration's start and its opening brace."""
    _, outer, original, _ = struct_scopes(path)
    text, out = strip_cpp('\n'.join(original)).split('\n'), {}
    for at, kind, name, body in outer:
        if kind == 'type' and body and name:
            head = '\n'.join(text[at - 1:at + 20]).split('{')[0]
            tmpl, _, rest = head.partition(f'struct {name}') if f'struct {name}' in head else head.partition(f'class {name}')
            defaults = {d[1]: set(re.findall(r'\b[A-Z]\w*', d[2])) for d in re.finditer(r'(\w+)\s*=\s*([^,>]+(?:<[^>]*>)?)', tmpl)}
            out[name] = (defaults, set(re.findall(r'\b[A-Z]\w*', rest.split(':', 1)[1])) if ':' in rest else set())
    return out


def lite_name_violations(path, rel):
    """A Lite form keeps its full type's names (03-cpp.md, Lite Forms; user decision 2026-12-21). For a struct `XLite` whose header
    beside defines a struct `X`: a field is a field of `X` or of a base of `X`, or one of LITE_FIELDS when `X` stores a monoid `m`,
    unless `X` holds a struct of its include closure (directly or through a template parameter's default), which the form may
    inline under names of its own; and a member initializer of a field names a parameter called as the field, case apart (`n(N)`),
    or as a parameter `X`'s own initializers of that field use. Every Lite struct's initializers are checked, a struct without an
    `X` against the field's name alone. A public function `fooLite` or `XLite::f` whose full `foo` or `X::f` has an overload of as
    many parameters names them as one such overload does."""
    header = path.parent / path.name.replace('_lite.hpp', '.hpp')
    fields, passed, heads, lib = {}, {}, {}, set()
    todo, seen = [header], set()
    while todo:  # the full header first, then its include closure
        if (h := todo.pop(0).resolve()) in seen or not h.is_file():
            continue
        seen.add(h)
        h_lines, h_heads = strip_cpp(h.read_text()).split('\n'), struct_heads(h)
        heads.update({k: v for k, v in h_heads.items() if k not in heads})
        lib |= set(h_heads)
        for scope in struct_scopes(h)[0].values():
            if scope[0] and scope[0] not in fields:
                fields[scope[0]] = data_fields(scope, h_lines)
                uses = collections.defaultdict(set)
                for _, params, inits in constructors(scope, h_lines):
                    for field, arg, _ in inits:
                        uses[field] |= set(re.findall(r'\b\w+\b', arg)) & params
                passed[scope[0]] = uses
        todo += [h.parent / inc for inc, _ in deps.includes(h.read_text())]
    lines, out, (lite_scopes, lite_outer, _, _) = strip_cpp(path.read_text()).split('\n'), [], struct_scopes(path)
    if header.is_file():  # a public function keeps the full function's parameter names where their counts agree
        h_scopes, h_outer, _, _ = struct_scopes(header)
        h_lines = strip_cpp(header.read_text()).split('\n')
        full_fns = {'': functions(h_outer, h_lines), **{sc[0]: functions(sc[3], h_lines, sc[2]) for sc in h_scopes.values() if sc[0]}}
        for owner, (decls, labels) in [('', (lite_outer, ())), *((sc[0], (sc[3], sc[2])) for sc in lite_scopes.values() if sc[0])]:
            for fn, lists in functions(decls, lines, labels).items():
                if fn == owner:
                    continue
                wanted = full_fns.get(owner.removesuffix('Lite') if owner else '', {}).get(fn.removesuffix('Lite') if not owner else fn, [])
                for names, at in lists:
                    same = [w for w, _ in wanted if len(w) == len(names)]
                    if same and names not in same:
                        out.append(f'Lite form: {rel}:{at}: `{(owner + "::") if owner else ""}{fn}({", ".join(names)})` names the parameters of '
                                   f'`{fn.removesuffix("Lite") if not owner else fn}({", ".join(same[0])})` otherwise; a Lite form keeps its full '
                                   "type's names (03-cpp.md, Lite Forms)")
    for scope in lite_scopes.values():
        if not (name := scope[0]) or not name.endswith('Lite'):
            continue
        base, own = name.removesuffix('Lite'), data_fields(scope, lines)
        full = base in fields and header.is_file() and base in struct_heads(header)
        if full:
            defaults, bases = heads.get(base, ({}, set()))
            known = set(fields[base]).union(*(fields.get(b, {}) for b in bases)) | (LITE_FIELDS if 'm' in fields[base] else set())
            held = set().union(*(types for _, types in fields[base].values()))
            if not (held | set().union(*(defaults.get(t, set()) for t in held))) & (lib - {base}):
                out += [f'Lite form: {rel}:{at}: field `{field}` of `{name}` is no field of `{base}`; a Lite form keeps its full '
                        "type's names (03-cpp.md, Lite Forms)" for field, (at, _) in own.items() if field not in known]
        for _, params, inits in constructors(scope, lines):
            for field, arg, at in inits:
                if field in own and arg in params and arg.lower() != field.lower() and not (full and arg in passed[base].get(field, ())):
                    out.append(f'Lite form: {rel}:{at}: `{name}` initializes `{field}` from the parameter `{arg}`; a constructor parameter '
                               "takes the name of the field it initializes or the full type's (03-cpp.md, Lite Forms)")
    if rel in LITE_NAMES_PENDING:
        package, count = LITE_NAMES_PENDING[rel]
        lite_names_seen.update([rel] if out else [])
        if len(out) == count:
            lite_names_pending.extend(f'{m} (follow-up on {package})' for m in out)
            return []
        out = [f'Lite form: {rel}: {len(out)} name findings where LITE_NAMES_PENDING expects {count} ({package})', *out]
    return out


def header_violations(path):
    """The rules every library header keeps whatever its status: access labels and the profile of its place."""
    return access_violations(path) + profile_violations(path) if path.suffix == '.hpp' else []


def grouped_violations(path, rel):
    """The order, spacing and group labels of a header (_00_layout.py), but for the template, debug and the aggregates."""
    return layout.layout_violations(path, rel) if path.suffix == '.hpp' and not UNGROUPED.fullmatch(rel) else []


def method_order_violations(files):
    """The one order of methods in the structs of each folder (_00_layout.py, method_order), over {name: path} of headers."""
    kept = {rel: f for rel, f in files.items() if f.suffix == '.hpp' and not UNGROUPED.fullmatch(rel)}
    return [f'Layout: {rel}:{line}: {text}' for folder in sorted({f.parent for f in kept.values()})
            for f, line, text in layout.method_order([f for _, f in sorted(kept.items()) if f.parent == folder])
            for rel in [next(k for k, v in kept.items() if v == f)]]


def python_violations(path):
    """Python of 08-Python and 09-Contest Testing parses as Python 3.10, the floor of the judges' interpreters (04-python.md, Baseline;
    08-contest-tools.md); ast's feature_version rejects newer syntax, not newer library calls."""
    if path.suffix != '.py' or not {'08-Python', '09-Contest Testing'} & set(path.parts):
        return []
    rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    try:
        ast.parse(path.read_text(), rel, feature_version=(3, 10))
    except SyntaxError as exc:
        return [f'Python beyond 3.10 (04-python.md, Baseline): {rel}:{exc.lineno}: {exc.msg}']
    return []


def source_kinds(text):
    """The (key, kind) rows of the Source Keys table of 09-sources.md text, and an error per kind other than contest or reference."""
    rows = re.findall(r'^\| ([A-Z][A-Z0-9]*) \| ([^|]*?) \|', text.split('## Source Keys', 1)[1].split('\n## ', 1)[0], re.M)
    return rows, [f'Source key kind must be contest or reference (00-Guidelines/09-sources.md, Source Keys): {k}: {kind}'
                  for k, kind in rows if kind not in ('contest', 'reference')]


def planned_source_errors(target, status, contest_keys):
    """A planned row's status cell names a contest key, a legacy path or a link; a row is the unit, so a partial row's missing
    entries carry no keys of their own (00-Guidelines/09-sources.md, Source Keys)."""
    items = extraction.split(status, ';')
    if not items or items[0] != 'planned' or any(item.startswith('legacy:') for item in items[1:]):
        return []
    named = {m[1] for item in items[1:] for e in extraction.split(item, ',') if (m := re.match(r'([A-Z][A-Z0-9]*)\b', e))}
    return [] if named & contest_keys else [f'Planned row names no contest source key; move it to the backlog ledger or cite a contest '
                                            f'catalog (00-Guidelines/09-sources.md, Source Keys): {target}: {status}']


TIERS = ('Basic', 'Advanced', 'Esoteric')


CORE_BASIC = ('yes', 'no', 'yes when implemented', 'yes until mini exists')  # 01-Core's Basic cell


def inventory_shape(name, text):
    """([(target, cells)], errors) of a folder's 00-index.md: topic sections, each with one table whose head is the
    folder's and stands above its rows, whose rows have a tier (Core: a Basic cell of CORE_BASIC) and run Basic, Advanced,
    Esoteric, topics with Basic rows first (02-structure.md, Topics; Inventory Contract), prefixes of the folder's width and
    unique (02-structure.md, Names)."""
    core, topic, topics, tables, rows, out = name == '01-Core', None, [], [], [], []
    head = '| Header | Basic | Operations | Status |' if core else f'| {"Module" if name == "08-Python" else "Header"} | Tier | Operations | Status |'
    for line in text.splitlines():
        if line.startswith('## '):
            topic = line[3:]
            out += [f'Repeated topic {topic} (02-structure.md, Topics): {name}'] * (topic in topics)
            topics.append(topic)
        if not line.startswith('|') or line.startswith('|---'):
            continue
        parts = cells(line)
        if parts[0] in ('Header', 'Module'):
            out += [f'Inventory table head must be {head} (02-structure.md, Inventory Contract): {name}: {topic}'] * (line != head)
            out += [f'One table per topic (02-structure.md, Inventory Contract): {name}: {topic}'] * (topic in tables)
            tables.append(topic)
            continue
        match = re.fullmatch(r'`(\d{2,3}-[^`]+\.(?:hpp|py))`', parts[0])
        if not match:
            continue
        target, number = f'{name}/{match[1]}', re.search(r'\d+', match[1])[0]
        out += [f'Row outside a topic section (02-structure.md, Topics): {target}'] * (topic is None)
        out += [f'Row before its table head (02-structure.md, Inventory Contract): {target}'] * (topic is not None and topic not in tables)
        out += [f'Tier cell must be one of {", ".join(TIERS)}: {target}'] * (len(parts) != 4 or not core and parts[1] not in TIERS)
        out += [f'Basic cell must be one of {", ".join(CORE_BASIC)} (02-structure.md, Inventory Contract): {target}'] * (
            core and len(parts) == 4 and parts[1] not in CORE_BASIC)
        out += [f'Row prefix needs {2 if core else 3} digits (02-structure.md, Names): {target}'] * (len(number) != (2 if core else 3))
        rows.append((target, parts, int(number), topic))
    out += [f'Topic without a table (02-structure.md, Inventory Contract): {name}: {s}' for s in dict.fromkeys(topics) if s not in tables]
    # Prefixes are stable IDs: unique within a folder; new rows take the next free number.
    out += ['Repeated target prefix: ' + name] * (len({r[2] for r in rows}) != len(rows))
    for t in dict.fromkeys(topics) if not core else ():
        ranks = [TIERS.index(p[1]) for _, p, _, s in rows if s == t and len(p) == 4 and p[1] in TIERS]
        out += [f'Tier order Basic, Advanced, Esoteric within topic {t}: {name}'] * (ranks != sorted(ranks))
    basic = [any(s == t and p[1] == 'Basic' for _, p, _, s in rows) for t in dict.fromkeys(topics)]
    out += [f'A topic with Basic rows comes before one without (02-structure.md, Topics): {name}'] * (not core and basic != sorted(basic, reverse=True))
    return [(t, p) for t, p, _, _ in rows], out


if len(sys.argv) > 3 and sys.argv[1] == '--inventory':  # the shape rules alone, on a folder name and an inventory file
    found = inventory_shape(sys.argv[2], Path(sys.argv[3]).read_text())[1]
    print('\n'.join(found) if found else 'no inventory shape violations')
    raise SystemExit(bool(found))


def row_of(target):
    """The inventory target a library source counts against: a Lite form its header's or module's (03-cpp.md, Lite Forms)."""
    stem, dot, suffix = target.rpartition('.')
    return stem.removesuffix('_lite') + dot + suffix


if len(sys.argv) > 2 and sys.argv[1] == '--row-of':
    print('\n'.join(map(row_of, sys.argv[2:])))
    raise SystemExit


def fenced_lines(p):
    """(line index, line) of a Markdown file outside code fences, the fence lines left out."""
    fence = False
    for i, line in enumerate(p.read_text().splitlines()):
        if re.match(r'\s*(```|~~~)', line):
            fence = not fence
        elif not fence:
            yield i, line


ANCHORS = {}


def anchors(p):
    """GitHub's heading ids of a Markdown file: link text kept, lowercased, all but word characters, hyphens and spaces
    dropped, spaces as hyphens, a repeated id suffixed -1, -2, ...; None for a missing or non-Markdown file."""
    if p not in ANCHORS:
        ids, seen = (set() if p.suffix == '.md' and p.is_file() else None), collections.Counter()
        for _, line in fenced_lines(p) if ids is not None else ():
            if m := re.match(r'#+ (.*)', line):
                a = re.sub(r'[^\w\- ]', '', re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', m[1]).strip().lower()).replace(' ', '-')
                ids.add(f'{a}-{seen[a]}' if seen[a] else a)
                seen[a] += 1
        ANCHORS[p] = ids
    return ANCHORS[p]


def link_errors(p, rel):
    """Local links of a Markdown file whose file is missing or whose #fragment names no heading of the target; and their count."""
    out, count = [], 0
    for i, line in fenced_lines(p):
        text = re.sub(r'`[^`]*`', '', line)
        for url in [u for _, u in re.findall(r'\[([^\]]+)\]\((<[^>]+>|[^\s)]+)\)', text)] + re.findall(r'<a href="([^"]+)"', text):  # Markdown links and those of HTML tables
            url, _, frag = unquote(url.strip('<>')).partition('#')
            if '://' in url or url.startswith('mailto:'):
                continue
            where, target = f'{rel}:{i + 1}', p.parent / url if url else p
            if url:
                count += 1
                if not target.exists():
                    out.append('Broken link: ' + where + ' -> ' + url)
                    continue
            if frag and (ids := anchors(target)) is not None and frag not in ids:
                out.append('Broken link fragment: ' + where + ' -> ' + url + '#' + frag)
    return out, count


if len(sys.argv) > 2 and sys.argv[1] == '--links':  # the link rules alone, on Markdown files
    found = [e for f in sys.argv[2:] for e in link_errors(Path(f), f)[0]]
    print('\n'.join(found) if found else 'no broken links')
    raise SystemExit(bool(found))


def backlog_prefix_errors(backlog, targets):
    """02-structure.md (Names): a header or module the backlog ledger names keeps its prefix, so no other row of its folder
    (among `targets`, paths from the root) takes it."""
    out, section = [], None
    for line in backlog.splitlines():
        section = line[3:].strip() if line.startswith('## ') else section
        if section and (match := re.match(r'\| `(\d{3})-[^`]+\.(?:hpp|py)`', line)):
            name = line[3:line.index('`', 3)]
            if taken := [t for t in targets if t.startswith(f'{section}/{match[1]}-') and t != f'{section}/{name}']:
                out.append(f'Prefix of a backlog header reused (02-structure.md, Names): {section}/{name}: {", ".join(taken)}')
    return out


def aggregate_errors(folder):
    """02-structure.md (Aggregates): the quoted includes of a 02-07 folder's 998-basic.hpp are the headers of its Basic
    rows that exist, those of its 999-all.hpp every header that exists, each once, never an aggregate or a Lite form."""
    index = (folder / '00-index.md').read_text(encoding='utf-8') if (folder / '00-index.md').is_file() else ''
    tiers = dict(re.findall(r'^\| `(\d{3}-[^`]+\.hpp)` \| (\w+) \|', index, re.M))
    files = {p.name for p in folder.glob('*.hpp') if not p.name.startswith(('998-', '999-')) and not p.name.endswith('_lite.hpp')}
    out = []
    for name, want in (('998-basic.hpp', {f for f in files if tiers.get(f) == 'Basic'}), ('999-all.hpp', files)):
        path = folder / name
        incs = re.findall(r'^#include "([^"\n]+)"', path.read_text(encoding='utf-8'), re.M) if path.is_file() else []
        out += [f'Aggregate {folder.name}/{name} lacks {f} (02-structure.md, Aggregates)' for f in sorted(want - set(incs))]
        out += [f'Aggregate {folder.name}/{name} includes {f}, which it must not (02-structure.md, Aggregates)' for f in sorted(set(incs) - want)]
        out += [f'Aggregate {folder.name}/{name} includes {f} twice (02-structure.md, Aggregates)' for f in sorted({x for x in incs if incs.count(x) > 1})]
    return out


STATUSES = ('planned', 'partial', 'existing-unverified', 'legacy-reference', 'verified')


def status_errors(target, cell, source_keys, tracked):
    """02-structure.md (Inventory Contract): a status word, then entries that are each a link, a `missing:` operation, a
    `legacy:` path naming a file git tracks (an optional `:<lines>` range and parenthesized detail) or a source key with an
    optional parenthesized detail; at least one entry is not `missing:`."""
    items, out = extraction.split(cell, ';'), []
    if not items or items[0] not in STATUSES:
        out.append(f'Status cell must start with a status word: {target}: {cell}')
    if all(item.startswith('missing:') for item in items[1:]):
        out.append(f'Status cell names no evidence link, source key or legacy: path (02-structure.md, Inventory Contract): {target}')
    for item in (x for x in items[1:] if not x.startswith('missing:')):
        for entry in extraction.split(item, ','):
            if item.startswith('legacy:'):
                if re.sub(r':[\d–-]+$', '', re.sub(r'^legacy:\s*| \(.*\)$', '', entry).strip('` ')) not in tracked:
                    out.append(f'Status legacy: entry names no tracked file: {target}: {entry}')
            elif not re.fullmatch(r'(?:see )?\[[^\]]*\]\([^)]*\)', entry) and not (
                    (m := re.fullmatch(r'([A-Z][A-Z0-9]*)(?: \([^()]*\))?', entry)) and m[1] in source_keys):
                out.append(f'Unknown source key (00-Guidelines/09-sources.md, Source Keys): {target}: {entry}')
    return out


def repeated_operations(cell):
    """The names an Operations cell lists twice with the same qualifier (03-cpp.md, One API per Operation). A group head
    counts once beside its `ctor` entries, which name its type too."""
    search = extraction.grab.SEARCH
    heads = [e for head, _ in search.groups(cell) if head for e in search.entries(head + ': zz') if not e[0].endswith('zz')]
    return [n for (n, q), c in (collections.Counter(search.entries(cell)) - collections.Counter(heads)).items() if c > 1]


if len(sys.argv) > 2 and sys.argv[1] == '--rows':  # the status-cell and repeated-operation rules alone, on a 09-sources.md and inventories
    keys, found = source_kinds(Path(sys.argv[2]).read_text())
    tracked = set(listed())
    for f in sys.argv[3:]:
        for line in Path(f).read_text().splitlines():
            if line.startswith('| `') and len(parts := cells(line)) >= 3:
                found += status_errors(f'{f}: {parts[0]}', parts[-1], {k for k, _ in keys}, tracked)
                found += [f'Operation listed twice in one row (03-cpp.md, One API per Operation): {f}: {parts[0]}: {n}'
                          for n in repeated_operations(parts[-2])]
    print('\n'.join(found) if found else 'no status-cell or repeated-operation violations')
    raise SystemExit(bool(found))

# A clone works anywhere: tracked files name no absolute home directory: /home/<name> starting a token or after a flag
# (-I/home/...), '=', ':', ',', ';' or '/' (file:///home/...); a relative 'a/home/...', '~/home/...' and https://host/home/... are none.
def home_path(data):
    for m in re.finditer(rb'/home/\w', data):
        token = re.split(rb'[\s\'"`<>()\[\]]', data[max(0, m.start() - 256):m.start()])[-1]
        if (not token or token[:1] == b'-' or token[-1:] in b'=:,;/') and not re.search(rb'://[^/]', token):
            return True
    return False

if len(sys.argv) > 2 and sys.argv[1] == '--home':  # the home-path rule alone, on files
    found = [f for f in sys.argv[2:] if home_path(Path(f).read_bytes())]
    print('\n'.join(found) if found else 'no home paths')
    raise SystemExit(bool(found))

if len(sys.argv) > 2 and sys.argv[1] == '--aggregates':  # the aggregate rule alone, on 02-07 folder directories
    found = [e for f in sys.argv[2:] for e in aggregate_errors(Path(f))]
    print('\n'.join(found) if found else 'no aggregate violations')
    raise SystemExit(bool(found))

if len(sys.argv) > 2 and sys.argv[1] == '--backlog':  # the backlog prefix rule alone, on a backlog.md and inventories <folder>/00-index.md
    found = backlog_prefix_errors(Path(sys.argv[2]).read_text(), [f'{Path(f).parent.name}/{cells(l)[0].strip("`")}' for f in sys.argv[3:]
                                                                  for l in Path(f).read_text().splitlines() if l.startswith('| `')])
    print('\n'.join(found) if found else 'no backlog prefix violations')
    raise SystemExit(bool(found))

if len(sys.argv) > 2 and sys.argv[1] == '--sources':  # the source-key rules alone, on a 09-sources.md and inventory files
    keys, found = source_kinds(Path(sys.argv[2]).read_text())
    contest = {k for k, kind in keys if kind == 'contest'}
    for f in sys.argv[3:]:
        for line in Path(f).read_text().splitlines():
            if line.startswith('| `') and len(parts := cells(line)) >= 3:
                found += planned_source_errors(f'{f}: {parts[0]}', parts[-1], contest)
    print('\n'.join(found) if found else 'no source-key violations')
    raise SystemExit(bool(found))

if len(sys.argv) > 1 and sys.argv[1] in ('--braces', '--comments'):  # --comments: also the rules of converted headers, on any file
    found = []
    for f in (Path(arg).resolve() for arg in sys.argv[2:]):
        rel = str(f.relative_to(ROOT) if f.is_relative_to(ROOT) else f)
        shapes = comment_rule_violations if sys.argv[1] == '--comments' or rel in CONVERTED else comment_violations
        found += python_violations(f) + (shapes(f) if shapes is comment_rule_violations else []) if f.suffix == '.py' else (
            brace_violations(f) + preprocessor_violations(f) + (keyword_violations(f) if rel not in CLASS_PENDING else []) + (free_function_violations(f) if type_header(f) else [])
            + shapes(f) + header_violations(f) + (grouped_violations(f, rel) if rel in CONVERTED and rel not in LAYOUT_PENDING else []))
    print('\n'.join(found) if found else 'no closing-brace, comment-cap, preprocessor, integer-spelling, template-keyword, free-function, access-label, profile, '
                                       'layout or Python-version violations')
    raise SystemExit(bool(found))

if len(sys.argv) > 2 and sys.argv[1] == '--layout':
    files = {str(f.resolve().relative_to(ROOT) if f.resolve().is_relative_to(ROOT) else f): f for f in map(Path, sys.argv[2:])}
    found = [e for rel, f in files.items() for e in grouped_violations(f, rel)] + method_order_violations(files)
    print('\n'.join(found) if found else 'no layout violations')
    raise SystemExit(bool(found))

# The bare run records its pass, by which .claude/hooks/shell.py refuses to repeat it on the same tree (05-testing.md, Recorded Passes).
started = None if set(sys.argv[1:]) - {_00_records.AGAIN} else _00_records.begin('96-Local Testing/03-consistency.py', sys.argv[1:], ROOT)
inventories = {}
for folder in sorted(ROOT.iterdir()):
    if not re.match(r'0[1-8]-', folder.name) or not folder.is_dir():
        continue
    rows, found = inventory_shape(folder.name, (folder / '00-index.md').read_text())
    errors.extend(found)
    for target, parts in rows:
        require(target not in inventories, 'Repeated inventory target: ' + target)
        inventories[target] = parts
    counts[folder.name] = len(rows)

errors.extend(backlog_prefix_errors((ROOT / '00-Guidelines/23-Sweep Ledgers/backlog.md').read_text(), inventories))

errors.extend(plan.check(ROOT))
if plan.shape(plan.load(ROOT)):  # nothing below can read such a manifest
    print(json.dumps({'errors': errors, 'stopped': True}, indent=2))
    raise SystemExit(1)
migration_spec = importlib.util.spec_from_file_location('library_migration_check', ROOT / '96-Local Testing/08-migration.py')
migration = importlib.util.module_from_spec(migration_spec)
migration_spec.loader.exec_module(migration)
errors.extend(migration.orphans(ROOT))  # every file with conversion work left has an owning package (user decision 2026-12-20)
package_map = plan.load(ROOT)
support_targets = {t for p in package_map['packages'] for t in p['support_targets']}

for target in CONVERTED:  # whatever its status: a converted header keeps the comment shapes, which replace the cap
    errors.extend(comment_rule_violations(ROOT / target) if (ROOT / target).is_file() else [])  # a package's file not yet landed
    if target not in LAYOUT_PENDING and (ROOT / target).is_file():  # with the document its rows and line numbers stand in
        errors.extend(grouped_violations(ROOT / target, target))
        if target.endswith('.hpp') and not UNGROUPED.fullmatch(target) and not target.endswith('_lite.hpp'):
            errors.extend(overview.violations((ROOT / target).parent / 'Docs' / f'{Path(target).stem}.md'))
errors.extend(method_order_violations({t: ROOT / t for t in CONVERTED if t not in LAYOUT_PENDING and (ROOT / t).is_file()}))
for target in LAYOUT_PENDING:
    require(target in CONVERTED and not UNGROUPED.fullmatch(target) and (ROOT / target).is_file(), f'LAYOUT_PENDING lists {target}, which is no converted header with groups of functions; remove it')
kinds = documents.documents(ROOT)
for target in kinds:
    errors.extend(documents.violations(target, (ROOT / target).read_text(encoding='utf-8')) if target not in DOCUMENTS_PENDING else [])
for target in DOCUMENTS_PENDING:
    require(target in kinds, f'DOCUMENTS_PENDING lists {target}, which is no document of Other Documents (02-structure.md); remove it')
for target in listed('0[1-7]-*/*.hpp', '96-Local Testing/*.hpp', '96-Local Testing/*.cpp'):  # git's `*` crosses folders
    if '97-Legacy' not in Path(target).parts and (ROOT / target).is_file() and target not in CLASS_PENDING:
        errors.extend(keyword_violations(ROOT / target))
for target in CLASS_PENDING:
    require((ROOT / target).is_file() and bool(keyword_violations(ROOT / target)), f'CLASS_PENDING lists {target}, which declares no template parameter with `class`; remove it')
# Closing-brace rule for headers whose inventory row and owning package are both verified, and their C++ testers.
owner = {t: p['id'] for p in package_map['packages'] for t in p['targets']}
package_status = {p['id']: p['status'] for p in package_map['packages']}
brace_checked = 0
for target, parts in inventories.items():
    if not target.endswith('.hpp') or not parts[-1].startswith('verified') or package_status.get(owner.get(target)) != 'verified':
        continue
    errors.extend(comment_violations(ROOT / target) if target not in CONVERTED else [])
    if type_header(ROOT / target):
        errors.extend(free_function_violations(ROOT / target))
    for f in [ROOT / target, *(ROOT / t for t in plan.tests_for(ROOT, target) if t.endswith(('.cpp', '.hpp')))]:
        errors.extend(brace_violations(f))
        brace_checked += 1

# Memory safety: every test entry point runs memory-capped, directly or through a shared runner (05-testing.md).
tests_root = ROOT / '96-Local Testing'
capped_runners = {p.stem for p in tests_root.rglob('_*runner*.py') if '_00_memory_cap.ensure(' in p.read_text()}
for p in [*tests_root.glob('*/*_tester.py'), *tests_root.glob('*/*_benchmark.py'), tests_root / '02-integration.py']:
    text = p.read_text()
    via = set(re.findall(r'^from (\w+) import', text, re.M))
    require('_00_memory_cap.ensure(' in text or bool(via & capped_runners),
            'Uncapped test entry point (call _00_memory_cap.ensure()): ' + str(p.relative_to(ROOT)))
# Every C++ test build goes through Builder (05-testing.md, Layout and Modes); benchmarks time their own builds.
spec = importlib.util.spec_from_file_location('library_test_builds', tests_root / '_00_cpp_test_runner.py')
test_builds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_builds)
for p in [*tests_root.glob('0[1-7]-*/*_tester.py'), *tests_root.glob('0[1-7]-*/_*.py')]:
    text = p.read_text()
    for reason in test_builds.bypasses(text, p.name.endswith('_tester.py') and not p.is_relative_to(tests_root / '01-Core')):
        require(False, f'Test build outside Builder in {p.relative_to(ROOT)}: {reason}')
    require(not test_builds.runs_in_order(text) or p.name == '_00_foundation_runner.py',
            f'Builds compiled at once but run one at a time (Builder.concurrently): {p.relative_to(ROOT)}')

# Mini first (03-cpp.md, Headers; 02-structure.md, Inventory Contract): findings on support targets of open 2026-11-05
# batches and on rows or packages not yet verified are reported in mini_first_pending; the rest are errors.
strict, core_full = extraction.final(ROOT), extraction.core_full(ROOT)
mini_first_pending = []

def mini_first(target, message):
    errors, pending = extraction.mini_first_split([(target, message)], strict)
    for e in errors:
        require(False, e)
    mini_first_pending.extend(pending)

full_names = extraction.full_type_names(ROOT, core_full)
for target in inventories:
    if re.match(r'0[2-7]-', target) and target.endswith('.hpp') and (ROOT / target).is_file():
        for name in extraction.full_defaults((ROOT / target).read_text(), full_names):
            mini_first(target, f'Template default names a Core full type: {target}: {name} ({full_names[name.split("::")[-1]]})')
operation_names = extraction.operation_names

for target, parts in inventories.items():
    m = re.fullmatch(r'01-Core/\d\d-(\w+)mini\.hpp', target)
    full = next((t for t in inventories if m and re.fullmatch(rf'01-Core/\d\d-{m[1]}\.hpp', t)), None)
    lacking = sorted(operation_names(inventories[full][-2]) - operation_names(parts[-2], parts[-1])) if full else []
    if lacking:
        mini_first(target, f'Mini row lacks operations of {full} (list them, after internals: or missing:): {target}: ' + ', '.join(lacking))

# Status cells (status_errors). Each key is a contest catalog or a reference; a planned row names a contest key or a legacy
# path, since a candidate only references show waits in the backlog ledger (01-principles.md, Completeness).
key_rows, kind_errors = source_kinds((ROOT / '00-Guidelines/09-sources.md').read_text())
source_keys = {k for k, _ in key_rows}
contest_keys = {k for k, kind in key_rows if kind == 'contest'}
errors += kind_errors
tracked = set(listed())
for target, parts in inventories.items():
    errors += planned_source_errors(target, parts[-1], contest_keys) + status_errors(target, parts[-1], source_keys, tracked)

# Operation names (02-structure.md): a type name, or a name of the template or debug header every contest file includes,
# in two rows is an error; a free function in two rows is reported in name_collisions. Core functions are members or hidden
# friends, and a mini row repeats its full row's operation names, so Core rows give only their type names (`mint (alias
# ...)` included), but for the template's names and the debug row's ungrouped ones (its macros and printing hook; the
# `formatted kinds` it lists are no names). A name listed twice in one row is an error (repeated_operations).
GLOBAL_ROWS = {'01-Core/01-template.hpp', '01-Core/02-debug.hpp'}
name_rows, type_names = collections.defaultdict(set), set()
for target, parts in inventories.items():
    if re.match(r'0[1-7]-', target) and target.endswith('.hpp'):
        twice = repeated_operations(parts[-2])
        require(not twice, f'Operation listed twice in one row (03-cpp.md, One API per Operation): {target}: ' + ', '.join(twice))
        top = {n for head, ops in extraction.grab.SEARCH.groups(parts[-2]) if not head
               for n, _ in extraction.grab.SEARCH.entries('; '.join(ops))} if target == '01-Core/02-debug.hpp' else None
        for n, q in extraction.grab.SEARCH.entries(parts[-2]):
            if n[0].isupper() or q.startswith('alias'):
                type_names.add(n)
            if '::' not in n and n != 'ctor' and not n.startswith('operator') and (
                    n in type_names or not target.startswith('01-Core/') or target == '01-Core/01-template.hpp' or top and n in top):
                name_rows[n].add(target)
py_type_rows = collections.defaultdict(set)  # an 08-Python type mirrors a C++ row and belongs to one module
for target, parts in inventories.items():
    if target.startswith('08-Python/') and target.endswith('.py'):
        for n, q in extraction.grab.SEARCH.entries(parts[-2]):
            if n[0].isupper() and '::' not in n:
                py_type_rows[n].add(target)
for n, rows in sorted(py_type_rows.items()):
    require(len(rows) == 1, f'Python type name in two modules (02-structure.md, Operation Names): {n}: ' + ', '.join(sorted(rows)))
name_collisions = []
for n, rows in sorted(name_rows.items()):
    if len(rows) > 1 and (n in type_names or rows & GLOBAL_ROWS):
        require(False, f'Type, template or debug name in two inventory rows (02-structure.md, Operation Names): {n}: ' + ', '.join(sorted(rows)))
    elif len(rows) > 1:
        name_collisions.append(f'{n}: ' + ', '.join(sorted(rows)))

# An operation whose default form extracts a Core full header records `full-only until` (03-cpp.md, Core type
# parameters); checked from the cached grab index only, since building it takes minutes (05-extraction.py builds it), and
# its result reused while its inputs are unchanged (git-ignored .extraction-cache.json; half the validator's run, SUP33).
try:
    ix, late = extraction.grab.Index(ROOT, quiet=True, build=False), 'no libclang'
except extraction.grab.GrabError as e:  # a header saved meanwhile
    ix, late = None, str(e)
if ix is None or ix.ci is None:
    counts['full_only_check'] = f'SKIP: {late}'
else:
    found = [(t, inventories[t][-2]) for t in inventories if re.match(r'0[2-7]-', t) and t.endswith('.hpp') and (ROOT / t).is_file()]
    fresh = [(t, c) for t, c in found if not ix.closures.get(t, {t}) & set(ix.stale)]  # rows whose include closure is indexed
    for header, op, reached in extraction.full_only_cached(ix, fresh, core_full, ROOT / '96-Local Testing/.extraction-cache.json'):
        mini_first(header, f'Default form extracts a Core full header without a `full-only until` record: {header}: {op} ({", ".join(reached)})')
    counts['full_only_check'] = 'checked' if len(fresh) == len(found) else \
        f'checked {len(fresh)} of {len(found)} rows; {len(found) - len(fresh)} wait for unindexed headers (run 09-Contest Testing/10-grab.py once)'

# grab never emits a header's #define or #undef (03-cpp.md, Headers)
for target in inventories:
    if re.match(r'0[1-7]-', target) and target.endswith('.hpp') and target not in extraction.grab.EXCLUDED and (ROOT / target).is_file():
        for k, line in enumerate((ROOT / target).read_text().splitlines(), 1):
            require(not re.match(r'\s*#\s*(define|undef)\b', line), f'#define or #undef in a library header (03-cpp.md, Headers): {target}:{k}')
        errors.extend(preprocessor_violations(ROOT / target))

coverage = read_json('00-Guidelines/Ledgers/library-checker-coverage.json')
require(len(coverage['records']) == coverage['problem_families'], 'Judge family count')
require(len({r['problem'] for r in coverage['records']}) == len(coverage['records']), 'Duplicate judge family')
for record in coverage['records']:
    require(bool(record['targets']) and set(record['targets']) <= inventories.keys(), 'Unmapped judge family: ' + record['problem'])

archive = read_json('00-Guidelines/Ledgers/archive-map.json')
actual_archive = {str(p.relative_to(ROOT)) for p in (ROOT / 'OLD').rglob('*') if p.is_file()}
recorded_archive = {r['path'] for r in archive['files']}
absent_archive = ignored(recorded_archive - actual_archive)
require(actual_archive | absent_archive == recorded_archive, 'Archive manifest coverage mismatch')
require(archive['summary']['files'] == archive['summary']['classified'] == len(archive['files']), 'Archive summary count mismatch')
require(archive['summary']['classifications'] == dict(collections.Counter(r['classification'] for r in archive['files'])), 'Archive classification totals mismatch')
require(archive['summary']['canonical_inventory_targets_referenced'] == len({t for r in archive['files'] for t in r['targets']}), 'Archive referenced-target count mismatch')
for record in archive['files']:
    if record['path'] not in absent_archive:
        f = ROOT / record['path']
        require(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == record['sha256'], ('Archive hash mismatch: ' if f.is_file() else 'Archive file missing: ') + record['path'])
    require(set(record['targets']) <= inventories.keys(), 'Archive target mismatch: ' + record['path'])

monolith = read_json('00-Guidelines/Ledgers/monolith-map.json')
for source, meta in monolith['sources'].items():
    require(hashlib.sha256((ROOT / source).read_bytes()).hexdigest() == meta['sha256'], 'Monolith source hash: ' + source)
for entry in monolith['entries']:
    if 'verification' in entry:
        require((ROOT / entry['verification']).is_file(), 'Monolith verification path missing: ' + entry['verification'])
    if 'body_sha256' not in entry:
        continue
    source = (ROOT / entry['source']).read_bytes().splitlines(keepends=True)
    body = b''.join(source[entry['start_line'] - 1:entry['end_line']])
    require(hashlib.sha256(body).hexdigest() == entry['body_sha256'], 'Original excerpt hash: ' + entry['source'] + ':' + str(entry['start_line']))
    if 'target_body_start_line' in entry and not ('97-Legacy' in entry['target'] and not (ROOT / entry['target']).exists()):
        target = (ROOT / entry['target']).read_bytes().splitlines(keepends=True)
        body = b''.join(target[entry['target_body_start_line'] - 1:entry['target_body_end_line']])
        require(hashlib.sha256(body).hexdigest() == entry['body_sha256'], 'Transferred excerpt hash: ' + entry['target'])

markdown_count = 0
links = 0
for rel in listed('*.md'):  # what git tracks or would track: no ignored cache, generated site (06-site_tester.py) or worktree
    p = ROOT / rel
    markdown_count += 1
    lines = p.read_text().splitlines()
    fence = False
    previous_table = None
    for i, line in enumerate(lines):
        if re.match(r'\s*(```|~~~)', line):
            fence = not fence
            previous_table = None
            continue
        if fence:
            continue
        where = f'{rel}:{i + 1}'
        require(line == line.rstrip(), 'Trailing whitespace: ' + where)
        if re.match(r'^#+ ', line):
            require(i == 0 or not lines[i-1], 'No blank before heading: ' + where)
            require(i + 1 == len(lines) or not lines[i+1], 'No blank after heading: ' + where)
        if line.startswith('|'):
            width = len(cells(line))
            require(previous_table is None or previous_table == width, 'Inconsistent table width: ' + where)
            previous_table = width
        else:
            previous_table = None
    require(not fence, 'Unclosed code fence: ' + str(p))
    found, count = link_errors(p, rel)
    errors.extend(found)
    links += count

for target in listed(*(f'{folder}/*' for folder in counts if (ROOT / folder).is_dir())):
    p = ROOT / target
    if '97-Legacy' in p.parts or p.suffix not in ('.hpp', '.py'):
        continue
    if p.suffix == '.hpp':  # access labels and the profile of its place, whatever its status (03-cpp.md, API Contracts and Lite Forms)
        errors.extend(header_violations(p))
    if (sibling := row_of(target)) != target:  # a Lite form shares its header's or module's row; a missing one is its own error
        require(target not in inventories and (sibling in inventories or not (ROOT / sibling).is_file()),
                f'Lite form with a row of its own or beside an uninventoried header (03-cpp.md, Lite Forms): {target}')
    elif not (p.name.startswith(('998-', '999-')) or p.name == '__init__.py'):
        require(target in inventories or target in support_targets, 'Uninventoried active source: ' + target)
    if p.suffix == '.hpp':
        for inc in re.findall(r'^#include "([^"]+)"', p.read_text(), re.M):
            require((p.parent / inc).is_file(), 'Broken direct include: ' + target + ' -> ' + inc)
for target, package in LITE_NAMES_PENDING.items():  # a pending entry leaves once its follow-up has fixed the names
    require(target in lite_names_seen, f'LITE_NAMES_PENDING lists {target} ({package}), which has no Lite name finding left; remove it')
for target in listed('08-Python/*.py', '09-Contest Testing/*.py'):
    errors.extend(python_violations(ROOT / target))

# Current path maps preserve historical source keys while their destinations stay live.
for name, key in [('Ledgers/path-map.json', 'headers'), ('Ledgers/path-updates.json', 'old_to_current'),
                  ('Ledgers/path-updates.json', 'changed'), ('Ledgers/core-path-updates.json', 'old_to_current'),
                  ('Ledgers/core-path-updates.json', 'moved_artifacts')]:
    mapping = read_json('00-Guidelines/' + name)[key]
    absent = ignored(mapping.values())
    for old, target in mapping.items():
        require(target in inventories or (ROOT / target).is_file() or target in absent, 'Unresolved current map destination: ' + name + ': ' + target)

notebook_spec = importlib.util.spec_from_file_location('library_notebook_check', ROOT / '98-Team Notebook/01-notebook.py')
notebook = importlib.util.module_from_spec(notebook_spec)
notebook_spec.loader.exec_module(notebook)
try:
    notebook.validate(read_json('98-Team Notebook/02-selection.json'), notebook.sources())
except (OSError, ValueError) as exc:
    require(False, 'Invalid notebook selection: ' + str(exc))

# All current quoted local includes resolve, including test fixtures and judge adapters.
for rel in listed(*(f'{folder}/*' for folder in [*counts, '96-Local Testing', '97-Online Testing/src', '99-Workspace'] if (ROOT / folder).is_dir())):
    p = ROOT / rel
    if '97-Legacy' in p.parts or p.suffix not in ('.hpp', '.cpp'):
        continue
    search = [p.parent] + ([ROOT / '01-Core', ROOT / '96-Local Testing'] if p.name.endswith('_compare.cpp') else [])  # a rig of 06-compare.py: each side's headers come first on its include path
    for inc, _ in deps.includes(p.read_text()):
        require(any((d / inc).is_file() for d in search), 'Unresolved include: ' + rel + ': ' + inc)

core_headers = {p.name for p in (ROOT / '01-Core').glob('*.hpp') if p.name[:2].isdigit() and int(p.name[:2]) < 98 and not p.name.endswith('_lite.hpp')}  # a Lite form is no Core type
all_text = (ROOT / '01-Core/999-all.hpp').read_text()
all_includes = re.findall(r'^#include "([^"\n]+)"', all_text, re.M)
require(set(all_includes) == core_headers and len(all_includes) == len(set(all_includes)), 'Core All aggregate coverage/duplicates')
for name in ('998-basic.hpp', '999-all.hpp'):
    incs = re.findall(r'^#include "([^"\n]+)"', (ROOT / '01-Core' / name).read_text(), re.M)
    require({'07-modint.hpp', '08-modintmini.hpp'} <= set(incs), 'Missing modular family in Core aggregate: ' + name)
for folder in sorted(ROOT.glob('0[2-7]-*')):
    for message in aggregate_errors(folder):
        require(False, message)

# Moved suites must remain discoverable with one Python entry per verified header.
runner = ast.parse((ROOT / '96-Local Testing/01-run.py').read_text())
quick = next(ast.literal_eval(n.value) for n in runner.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'QUICK' for t in n.targets))
expected = {'01-template_tester.py', '02-debug_tester.py', '03-barrett_tester.py', '05-montgomery_tester.py', '07-modint_tester.py', '08-modintmini_tester.py', '19-poly_tester.py', '21-bitset_tester.py'}
require(expected <= quick, 'Renamed/new verified suites missing from quick discovery')
for entry in quick:
    require((ROOT / '96-Local Testing/01-Core' / entry).is_file(), 'Quick entry missing: ' + entry)

# Generated expansions are optional, but any recorded manifest must be internally current.
expansion = ROOT / '97-Online Testing/02-expansion.json'
if expansion.exists():
    outputs = json.loads(expansion.read_text())['outputs']
    sources = {str(p.relative_to(ROOT / '97-Online Testing')) for p in (ROOT / '97-Online Testing/src').rglob('*.cpp') if not p.name.endswith('.expanded.cpp')}
    require(set(outputs) == sources, 'Expansion source manifest mismatch')
    for source, record in outputs.items():
        p = ROOT / '97-Online Testing' / record['output']
        require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == record['sha256'], 'Expanded output missing/modified: ' + str(p))

# Validate missing-workspace reporting without touching the real generated snapshot.
import tempfile
spec = importlib.util.spec_from_file_location('library_integration_check', ROOT / '96-Local Testing/02-integration.py')
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)
with tempfile.TemporaryDirectory(prefix='cp-consistency-') as name:
    integration.ROOT = Path(name)
    argv = sys.argv
    try:
        sys.argv = ['02-integration.py']
        try:
            integration.main()
        except RuntimeError as exc:
            require('Required workspace snapshot missing:' in str(exc), 'Wrong missing-workspace failure: ' + str(exc))
        else:
            require(False, 'Missing workspace falsely passes integration')
    finally:
        sys.argv = argv

# Every tool a tracked script runs by name is declared, with its floor and packages, in the setup check.
spec = importlib.util.spec_from_file_location('library_setup_check', ROOT / '.claude/skills/setup-check/setup_check.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)
for path, name in setup.undeclared(ROOT, ROOT / '96-Local Testing/.setup-lint-cache.json'):  # git-ignored; parses changed scripts only
    require(False, f'Undeclared tool {name} in {path}: declare it in setup_check.py TOOLS')
# Core full optimization candidates (05-testing.md, Benchmarks): a table that exists is held complete; a verified header
# without one is listed as pending (user decision 2026-11-17).
sweep_pending, sweep_faults, sweep_named = plan.sweeps(ROOT)
errors.extend(sweep_faults)
for target, named in sweep_named.items():
    lacking = sorted(operation_names(inventories[target][-2]) - named)
    require(not lacking, f'Optimization Candidates table lacks operations of its row (05-testing.md, Benchmarks): {target}: ' + ', '.join(lacking))
# After a compaction Claude Code re-attaches each invoked skill's first 5,000 tokens, its `!` output included (SUP33, SUP34):
# plan.py holds the room arithmetic the skills' scripts fit their output to, and its rule (plan.reattach) lists each skill
# whose `!` lines get under MIN_FACTS characters, any other near the whole room, a line running several scripts, and an unfitted brief.
skill_reattach = plan.reattach(ROOT)
# LICENSE is the CC0-1.0 legal code verbatim (creativecommons.org legalcode.txt, identical in SPDX).
require(hashlib.sha256((ROOT / 'LICENSE').read_bytes()).hexdigest() == 'a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499',
        'LICENSE differs from the CC0-1.0 legal code')
# A source the work used is filed: documents cite its filed path, never a file in the inbox, and its manifest entry
# lists documents that name it (95-Resources/00-index.md, Storage).
spec = importlib.util.spec_from_file_location('library_sources_check', ROOT / '95-Resources/00-sources.py')
sources = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sources)
for hit in sources.citations(ROOT):
    require(False, 'Cites a file in 95-Resources/00-Inbox; file it with 00-sources.py file and cite the filed path '
                   '(95-Resources/00-index.md, Storage): ' + hit)
for hit in sources.drifted(ROOT):
    require(False, 'Manifest 95-Resources/99-sources.json (95-Resources/00-index.md, Filing): ' + hit)
# A clone works anywhere: tracked files name no absolute home directory (home_path).
tracked = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0')
for path in tracked:
    p = ROOT / path
    if path and not path.startswith(('OLD/', '95-Resources/')) and p.is_file() and b'\0' not in (data := p.read_bytes()):
        require(not home_path(data), 'Absolute home path in ' + path)

# Errors, warnings and counts by default; --lists prints the reported lists in full (mini_first_pending alone runs to about 46 KB).
full = '--lists' in sys.argv[1:]
shown = {name: v if full else len(v) for name, v in (('optimization_sweep_pending', sweep_pending), ('mini_first_pending', mini_first_pending),
                                                     ('name_collisions', name_collisions),
                                                     ('lite_names_pending', lite_names_pending))}
print(json.dumps({'errors': errors, 'skill_reattach': skill_reattach, **shown, 'targets': counts, 'total_targets': len(inventories),
                  'entries': dict(collections.Counter(plan.track(p) for p in package_map['packages'])),
                  'package_status': dict(collections.Counter(p['status'] for p in package_map['packages'])), 'judge_families': len(coverage['records']),
                  'archive_files': len(archive['files']), 'absent_ignored_archive': len(absent_archive), 'monolith_entries': len(monolith['entries']),
                  'markdown_files': markdown_count, 'local_links': links, 'brace_checked_files': brace_checked}, indent=2))
_00_records.end(started, bool(errors))
raise SystemExit(bool(errors))
