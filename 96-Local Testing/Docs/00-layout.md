# Layout and Overviews — Evidence (SUP51)

Scope: the layout rules of the headers (order, spacing, labels; `03-cpp.md`, Style and Comments), the shape of the header documents (`02-structure.md`, Header Documents), and the tools that write and check them: [_00_layout.py](../_00_layout.py), [09-overview.py](../09-overview.py), and [07-overview.css](<../../98-Team Notebook/07-overview.css>).

## Contracts

- `_00_layout.py` parses a header without a compiler, so the validator runs it on GitHub too: the declarations at file scope, in detail namespaces, and in structs, each with its lines, its comments, and its label.
- `moved(old, new)` compares two versions of a header block by block. It is empty when both hold the same declarations with the same code, whatever their order, blank lines, and labels.
- `09-overview.py` writes the tables of an Overview. The document holds the only copy of the cells a person writes; `text <doc>` prints them as plain lines and `write` puts them back. Order, groups, and bounds come from the header, line counts and copy lists from `10-grab.py`.
- `violations(path)` in `09-overview.py` is the part of the document check that needs no compiler. The stage `overview` of `07-checks.py` adds what does: the examples run and print the results they show, and each copy list compiles.

## Sample Comparison

The user approved a hand-made Overview of `04-Graphs/006-mst.hpp` on 2026-12-23. The tool, given its plain cells, writes the same Which One to Use and function tables and the same prose. What differs, each explained:

- Three line counts of the Lite table (82, 72, 67 against 81, 71, 66). The sample was one too low; the lines were counted by hand.
- Links are one folder deeper, since the document stands in `04-Graphs/Docs`.
- Shared pieces of the copy list stand in the order of their paths.
- `SparseTable` needs no `Max`, since it has no default argument. The sample listed it, so the users of `SparseTable` now list `Max` themselves.

All 43 copy lists compile, and all 45 results of the examples are what `debug` prints. The sample breaks two of its own rules, which the conversion of `006-mst` fixes: the topic "Pairs without a path" has four words where three are allowed, and `primSparse`, `primSparseMaximum`, and `primDense` have red rows although they are short enough to type (55 to 63 lines).

## Feature-to-Test Map

The docstring of [25-overview_tester.py](../00-Tools/25-overview_tester.py) maps each feature to its test. Labels, links, `LAYOUT_PENDING`, and the real tree stand in [20-consistency_tester.py](../00-Tools/20-consistency_tester.py), the owner of the layout work in [24-migration_tester.py](../00-Tools/24-migration_tester.py), and the stages `moved` and `overview` in [21-checks_tester.py](../00-Tools/21-checks_tester.py).

## One-Pass Tests

The test of `05-testing.md` (Overview Checks) on the 19 documents of `02-Data Structures` after their rework of 2026-12-24, readers on Claude Opus 5.6. It replaces the test of 2026-12-23 on the first version of the pages. An item is a sentence, row, or note. `Failed` counts the items the session reworded, without the planted mistakes. Every reader counted here found each planted mistake: three in a first reader's copy, one in a later reader's, two in the last copy of 000.

A last reader read what changed after the user's review of 000: its shared functions, its names, and the sentences that several pages share.

| Document | First Reader: Items | Failed | Tasks | Programs | Second Reader: Items | Failed | Last Reader: Items | Failed |
|---|---|---|---|---|---|---|---|---|
| 000-monoids | 287 | 6 | 6 of 6 | 4 of 4 | not needed | | 58 | 0 |
| 001-dsu | 33 | 0 | 6 of 6 | 4 of 4 | not needed | | not needed | |
| 002-fenwick | 55 | 1 | 6 of 6 | 4 of 4 | 5 | 0 | not needed | |
| 003-segmenttree | 68 | 5 | 6 of 6 | 4 of 4 | 11 | 0 | not needed | |
| 004-sparsetable | 43 | 0 | 6 of 6 | 4 of 4 | not needed | | not needed | |
| 005-prefix_sum | 191 | 9 | 6 of 6 | 4 of 4 | 18 | 0 | not needed | |
| 006-sqrt_decomposition | 96 | 2 | 6 of 6 | 4 of 4 | 12 | 0 | not needed | |
| 007-ordered_set | 182 | 2 | 6 of 6 | 4 of 4 | 8 | 1 | 4 | 0 |
| 008-monotone_stack | 87 | 0 | 6 of 6 | 4 of 4 | not needed | | not needed | |
| 009-rollbackdsu | 60 | 2 | 6 of 6 | 4 of 4 | 23 | 0 | 3 | 0 |
| 012-lazysegmenttree | 155 | 5 | 6 of 6 | 4 of 4 | 16 | 0 | 5 | 0 |
| 018-persistentsegmenttree | 148 | 4 | 6 of 6 | 4 of 4 | 9 | 0 | not needed | |
| 021-lichao | 94 | 0 | 6 of 6 | 4 of 4 | not needed | | 6 | 0 |
| 022-convexhulltrick | 98 | 2 | 6 of 6 | 4 of 4 | 7 | 0 | 3 | 0 |
| 027-cartesiantree | 34 | 1 | 6 of 6 | 4 of 4 | not needed | | not needed | |
| 029-weighteddsu | 81 | 0 | 6 of 6 | 4 of 4 | not needed | | 7 | 0 |
| 030-aggregation_queue | 70 | 1 | 6 of 6 | 4 of 4 | 12 | 0 | not needed | |
| 032-static_range_queries | 61 | 1 | 6 of 6 | 4 of 4 | 3 | 0 | not needed | |
| 035-persistentarray | 32 | 0 | 6 of 6 | 4 of 4 | not needed | | not needed | |

- A first reader of 022 missed a planted mistake and was replaced. Its seven real findings were fixed before the replacement read the page.
- 000 had no second reader: its last reader read the six failed items and everything the user's comments changed.
- 027 needed no second reader: its failed item, the note about constructors, no longer stands there.
- The second reader of 007 failed one item, and the last reader found its new wording clear. Old: "**Token:** what `m.insert(x)` returns." New: "**Token:** what the function `insert` of an `OrderedMultiSet` returns. It stands for the one element just added, even if other elements are equal. Pass it to `erase` to remove exactly this element."

A final review (three `@reviewer` agents, 2026-12-24) asked what is still missing in the order, the groups, and the pages. New readers then read every item it changed on all 19 pages, and one last reader read what they failed, one word changed in a shared term, and the wording that replaced a planted mistake. Each of them read several pages:

| Document | New Reader: Items | Failed | Last Reader: Items | Failed |
|---|---|---|---|---|
| 000-monoids | 46 | 0 | not needed | |
| 001-dsu | 7 | 0 | 1 | 0 |
| 002-fenwick | 14 | 0 | 1 | 0 |
| 003-segmenttree | 27 | 1 | 2 | 1 |
| 004-sparsetable | 11 | 1 | 2 | 0 |
| 005-prefix_sum | 17 | 1 | not needed | |
| 006-sqrt_decomposition | 12 | 2 | 2 | 1 |
| 007-ordered_set | 11 | 1 | 4 | 0 |
| 008-monotone_stack | 17 | 1 | 3 | 0 |
| 009-rollbackdsu | 7 | 1 | 1 | 0 |
| 012-lazysegmenttree | 26 | 2 | 2 | 0 |
| 018-persistentsegmenttree | 23 | 2 | 2 | 0 |
| 021-lichao | 12 | 2 | 3 | 0 |
| 022-convexhulltrick | 15 | 1 | 3 | 0 |
| 027-cartesiantree | 7 | 0 | not needed | |
| 029-weighteddsu | 18 | 0 | not needed | |
| 030-aggregation_queue | 13 | 1 | 1 | 0 |
| 032-static_range_queries | 25 | 0 | not needed | |
| 035-persistentarray | 9 | 0 | not needed | |

- The first of the new readers of 000 missed a planted mistake and was replaced.
- The last reader failed two items, which no one has read in their new wording. 003, old: "the positions for `setManySorted` must be in increasing order." New: "no position for `setManySorted` may be less than the one before it." 006, old: "The positions that they get count in the whole list, not in the block." New: "These functions get positions in the whole list, not in the block."
- All 617 results in the examples of the 19 pages are what `debug` prints.

## Copy Lists Compiled by Hand

`05-extraction.py` instantiates no use of `Monoid`, `ActedMonoid`, `BlockDecomp`, `LiChaoTree`, and `LiChaoTreeCompressed` that fits, so `09-overview.py check` names them. Their copy lists were pasted in order and compiled with a real call of each on 2026-12-24: all five passed.

## Commands and Results

2026-12-24, Linux x86-64, Intel Core i9-11900H, GCC 16.2.1, GCC 14.4.1, and CPython 3.14.7.

| Run | Result |
|---|---|
| `07-checks.py --headers` with the 13 changed headers | 191 of 192 stages passed. `000-monoids full g++-14` failed: its compiler needed more memory than the quick run allows, and no answer was wrong |
| The stages of `000-monoids` after the fix ([000-monoids.md](<../../02-Data Structures/Docs/000-monoids.md>), Commands and Results), integration, and the tools that changed last | 11 of 11 stages passed |
| Testers of the tools, whole | passed: 03 (14 tests), 04 (33), 06 (69), 08 (108), 09 (107), 10 (100), 12 (55), 13 (100), 14 (52), 18 (29), 20 (35), 21 (17), 23 (23), 24 (10), 25 (28) |
| Examples of the 19 documents | 617 of 617 results match |
| Quick gate, `01-run.py --mode quick` | passed: 199 suites, none run a second time |

```bash
python3 '96-Local Testing/07-checks.py' --headers <the 13 headers>
python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode full
python3 '96-Local Testing/00-Tools/25-overview_tester.py' --mode full
python3 '96-Local Testing/01-run.py' --mode quick
```

## Limits and Handoffs

None.

## History

- 2026-12-23: SUP51: the layout parser, the Overview tool, the checks, and the 19 documents of `02-Data Structures`.
