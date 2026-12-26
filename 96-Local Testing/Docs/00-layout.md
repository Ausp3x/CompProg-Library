# Layout and Overviews

## Overview

The headers of the library keep one order, one spacing, and one kind of label, so that a reader finds things quickly. The document of each header starts with a part for people, the Overview. This document describes the two scripts that check the order and write the Overview. Read it when you change one of them, or when their checks report something. The rules themselves are in [03-cpp.md](../../00-Guidelines/03-cpp.md) (Style, Comments) and [02-structure.md](../../00-Guidelines/02-structure.md) (Header Documents).

**Terms:**

- **Label:** a comment above a group of functions that names what the group is for.
- **Copy list:** the pieces of a header that one pastes by hand, in order. The tool `grab` does the same by itself, but not everyone has it.
- **Lite form:** a short copy of an operation, for pasting into a program and for the printed notebook.
- **Planted mistake:** an error put into a document on purpose. Every new Overview is given to a reader who says what is unclear, and a careful reader finds the error.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/09-overview.py' check <doc>` | Checks a header's document, with its examples and copy lists |
| `python3 '96-Local Testing/09-overview.py' new <header>` | Prints an empty Overview with every section and row, to be filled in |
| `python3 '96-Local Testing/09-overview.py' text <doc>` | Prints the text of the tables as plain lines, which are easy to edit |
| `python3 '96-Local Testing/09-overview.py' write <doc> <file>` | Reads such lines from a file and writes them into the document as tables |
| `python3 '96-Local Testing/09-overview.py' lines` | Rewrites the line numbers of the copy lists in every document |
| `python3 '96-Local Testing/03-consistency.py' --layout <headers>` | Checks order, spacing, and labels of headers |

## Contracts

### Scope

This document covers the layout rules of the headers (order, spacing, labels), the shape of the header documents, and the tools that write and check them: [_00_layout.py](../_00_layout.py), [09-overview.py](../09-overview.py), and [07-overview.css](<../../98-Team Notebook/07-overview.css>). It is the evidence of SUP51.

### `_00_layout.py`

- **Reading a Header:** it parses a header without a compiler, so the validator runs it on GitHub too. It reads the declarations at file scope, in detail namespaces, and in structs, each with its lines, its comments, and its label.
- **Comparing Versions:** `moved(old, new)` compares two versions of a header block by block. It is empty when both hold the same declarations with the same code, whatever their order, blank lines, and labels.

### `09-overview.py`

- **One Copy:** the document holds the only copy of the cells a person writes. `text <doc>` prints them as plain lines, and `write <doc> <file>` puts them back.
- **Where the Rest Comes From:** order, groups, and bounds come from the header, line counts and copy lists from `10-grab.py`.
- **Check without a Compiler:** `violations(path)` is the part of the document check that needs no compiler.
- **Check with a Compiler:** the stage `overview` of `07-checks.py` adds the rest. The examples run and print the results they show, and each copy list compiles.

## Results

### Sample Comparison (2026-12-23)

The user approved a hand-made Overview of `04-Graphs/006-mst.hpp` on 2026-12-23. The tool, given its plain cells, writes the same Which One to Use and function tables and the same prose. What differs, each explained:

- Three line counts of the Lite table (82, 72, 67 against 81, 71, 66). The sample was one too low; the lines were counted by hand.
- Links are one folder deeper, since the document stands in `04-Graphs/Docs`.
- Shared pieces of the copy list stand in the order of their paths.
- `SparseTable` needs no `Max`, since it has no default argument. The sample listed it, so the users of `SparseTable` now list `Max` themselves.

All 43 copy lists compile, and all 45 results of the examples are what `debug` prints. The sample breaks two of its own rules, which the conversion of `006-mst` fixes: the topic "Pairs without a path" has four words where three are allowed, and `primSparse`, `primSparseMaximum`, and `primDense` have red rows although they are short enough to type (55 to 63 lines).

### One-Pass Tests (2026-12-24)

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

### One-Pass Tests of 03-Geometry (2026-12-26)

The same test on the 8 documents of `03-Geometry` that SUP51 converted first, readers on Claude Opus 5.6, three planted mistakes in every copy. The items of a second reader include the planted ones.

| Document | First Reader: Items | Failed | Tasks | Programs | Second Reader: Items | Failed |
|---|---|---|---|---|---|---|
| 005-closestpair | 59 | 1 | 6 of 6 | 4 of 4 | 7 | 0 |
| 007-rotatingcalipers | 79 | 5 | 6 of 6 | 4 of 4 | 12 | 0 |
| 008-coordinate_transform | 109 | 3 | 6 of 6 | 4 of 4 | 8 | 0 |
| 009-triangle | 114 | 3 | 6 of 6 | 4 of 4 | 10 | 0 |
| 011-minkowskisum | 42 | 0 | 6 of 6 | 4 of 4 | not needed | |
| 014-minimumenclosingcircle | 46 | 6 | 6 of 6 | 4 of 4 | 13 | 0 |
| 016-circle_polygon | 44 | 0 | 6 of 6 | 4 of 4 | not needed | |
| 054-fixed_radius_queries | 53 | 3 | 6 of 6 | 4 of 4 | 9 | 0 |

- The first reader of 016 and the second one of 005 called a planted mistake clear and were replaced. In 005 the mistake stood before the text that it contradicts, so a contradiction is now planted after that text.
- The first reader of 009 counted the lines of its own answers with `grep` after its last answer. It saw only the counts, so its reading stands.
- The folder's review changed 15 more items: two each in 005, 007, 008, 009, and 054, one in 011, and four in 014. Two new readers read them, one for the first four documents and one for the other three, each with three planted mistakes. They found every planted mistake and failed no item.
- One failed item was a wrong cost: `Triangle2::circumradius2` reduces a fraction, which takes O(log(C)) and not O(1).
- All 185 results in the examples of the 8 pages are what `debug` prints.

### Copy Lists Compiled by Hand (2026-12-24)

`05-extraction.py` instantiates no use of `Monoid`, `ActedMonoid`, `BlockDecomp`, `LiChaoTree`, and `LiChaoTreeCompressed` that fits, so `09-overview.py check` names them. Their copy lists were pasted in order and compiled with a real call of each on 2026-12-24: all five passed.

In `03-Geometry` it names the lists of `closestPairApprox` (005), `cross` (008, 009, 014, 016, 054), `angleApprox` (009), `minkowskiSum` and `minkowskiSumLite` (011), `minimumEnclosingCircleApprox` (014), and `polygonWinding` and `circleArcsInPolygonApproxLite` (016). They passed in the same way on 2026-12-26.

## Feature-to-Test Map

The docstring of [25-overview_tester.py](../00-Tools/25-overview_tester.py) maps each feature of `09-overview.py` and `_00_layout.py` to its test. The rest is tested elsewhere:

| Feature | Test |
|---|---|
| Labels, links, `LAYOUT_PENDING`, and the real tree | [20-consistency_tester.py](../00-Tools/20-consistency_tester.py) |
| The owner of the layout work | [24-migration_tester.py](../00-Tools/24-migration_tester.py) |
| The stages `moved` and `overview` | [21-checks_tester.py](../00-Tools/21-checks_tester.py) |

## Commands and Results

2026-12-24, Linux x86-64, Intel Core i9-11900H, GCC 16.2.1, GCC 14.4.1, and CPython 3.14.7.

| Run | Result |
|---|---|
| `07-checks.py --headers` with the 13 changed headers | 191 of 192 stages passed. `000-monoids full g++-14` failed: its compiler needed more memory than the quick run allows, and no answer was wrong |
| The stages of `000-monoids` after the fix ([000-monoids.md](<../../02-Data Structures/Docs/000-monoids.md>), Commands and Results), integration, and the tools that changed last | 11 of 11 stages passed |
| Testers of the tools, whole | passed: 03 (14 tests), 04 (33), 06 (69), 08 (108), 09 (107), 10 (100), 12 (55), 13 (100), 14 (52), 18 (29), 20 (35), 21 (17), 23 (23), 24 (10), 25 (28) |
| Examples of the 19 documents | 617 of 617 results match |
| Quick gate, `01-run.py --mode quick` | passed: 199 suites, none run a second time |

2026-12-26, the same machine and compilers, with GCC 15.3.0 for the machine code: the eight headers of `03-Geometry`.

| Run | Result |
|---|---|
| `07-checks.py --headers` with the 8 changed headers | 77 of 77 stages passed: the machine code of all eight stayed the same, so their tests and coverage runs were not needed |
| Examples of the 8 documents | 185 of 185 results match |
| Quick gate, `01-run.py --mode quick` | passed: 199 suites |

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
- 2026-12-26: written in the shape of Other Documents (SUP53).
- 2026-12-26: SUP51: the function table keeps the overloads of a function together, at the place of the first one (`groups_of`; `test_groups`). Before, the tool sorted them by their own lines and its page check then refused the table.
- 2026-12-26: SUP51: three cases that `03-Geometry` was the first to have. A labelled struct in a file with labels: its groups stand before the file's group when it stands first there, and its Lite row under the file's label (`group_order`, `lite`; `test_groups`). A helper of another file's detail namespace that no public piece needs, and two pieces that need each other, have a shared row (`copy_model`; `test_copy_model`). A file of which a list takes over 1,000 lines, as `09-infint.hpp`, is pasted whole (`pieces_of`; `test_long_file`); its 151 pieces had made one check run for five minutes.
