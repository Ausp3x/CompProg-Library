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

The test of `05-testing.md` (Overview Checks) on the 19 documents of `02-Data Structures`, 2026-12-23, readers on Claude Opus 5.6. An item is a sentence, row, or note. `Failed` counts the items the session reworded; every reader counted here found its three planted mistakes. The session reworded every failed item, so none is left open; two documents had one wrong task each (below).

| Document | First Reader: Items | Failed | Tasks | Programs | Second Reader: Items | Failed |
|---|---|---|---|---|---|---|
| 000-monoids | 236 | 15 | 6 of 6 | 4 of 4 | 76 | 2 |
| 001-dsu | 27 | 2 | 6 of 6 | 4 of 4 | 5 | 0 |
| 002-fenwick | 47 | 1 | 6 of 6 | 4 of 4 | 4 | 0 |
| 003-segmenttree | 47 | 5 | 6 of 6 | 4 of 4 | 11 | 0 |
| 004-sparsetable | 28 | 1 | 6 of 6 | 4 of 4 | 4 | 0 |
| 005-prefix_sum | 148 | about 15 | 6 of 6 | 4 of 4 | 27 | 1 |
| 006-sqrt_decomposition | 77 | 10 | 6 of 6 | 4 of 4 | 26 | 2 |
| 007-ordered_set | 142 | 3 | 6 of 6 | 4 of 4 | 6 | 0 |
| 008-monotone_stack | 68 | 3 | 6 of 6 | 4 of 4 | 7 | 0 |
| 009-rollbackdsu | 45 | 3 | 6 of 6 | 4 of 4 | 6 | 1 |
| 012-lazysegmenttree | 108 | 2 | 6 of 6 | 3 of 4 | 7 | 1 |
| 018-persistentsegmenttree | 97 | 5 | 6 of 6 | 4 of 4 | 10 | 0 |
| 021-lichao | 68 | 3 | 6 of 6 | 4 of 4 | 8 | 0 |
| 022-convexhulltrick | 74 | 5 | 6 of 6 | 4 of 4 | 7 | 1 |
| 027-cartesiantree | 24 | 2 | 6 of 6 | 4 of 4 | 5 | 0 |
| 029-weighteddsu | 58 | 6 | 6 of 6 | 4 of 4 | 9 | 0 |
| 030-aggregation_queue | 55 | 1 | 6 of 6 | 4 of 4 | 6 | 0 |
| 032-static_range_queries | 49 | 0 | 6 of 6 | 4 of 4 | not needed | |
| 035-persistentarray | 25 | 2 | 5 of 6 | 4 of 4 | 5 | 0 |

- The first readers of 007, 032, and 035 missed a planted mistake and were replaced; their real findings were fixed too.
- The sixth task of 035 was answered from a planted mistake.
- The third program of 012 stopped at an assertion, because the page did not say that the condition of `maxRight` must accept the neutral value of `MinIndex`. The page now says so in three places. No reader has seen that new wording, which came after the second reader started.
- The session reworded the eight items a second reader failed, and no reader has seen those rewordings either, since there is no third reader.
- The review by `@reviewer` came after the readers. The sentences and rows it corrected, about 80 in 18 documents, were checked against the code, and no reader has seen them.

## Copy Lists Compiled by Hand

`05-extraction.py` instantiates no use of `Monoid`, `ActedMonoid`, `BlockDecomp`, `LiChaoTree`, and `LiChaoTreeCompressed` that fits, so `09-overview.py check` names them. Their copy lists were pasted in order and compiled with a real call of each on 2026-12-23: all five passed.

## Limits and Handoffs

None.

## History

- 2026-12-23: SUP51: the layout parser, the Overview tool, the checks, and the 19 documents of `02-Data Structures`.
