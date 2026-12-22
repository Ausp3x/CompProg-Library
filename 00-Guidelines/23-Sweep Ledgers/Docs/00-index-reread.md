# Index Re-read 2026-12-22 (RE05)

RE05 read the full indexes of the nine contest catalogs that the 2026-11-08 omission sweep ([00-omission-sweep.md](00-omission-sweep.md), SUP23) had read only in part, and judged every entry against the inventories of `01`–`08`, the folder notes, [backlog.md](../backlog.md), [omissions.md](../omissions.md) and [duplicates.md](../duplicates.md) under `09-sources.md` (Scope Matching). The full reads stand in for the about 235 failed pages whose logs SUP23 lost (user decision 2026-12-19).

## Contracts

- **Read.** Shallow clones of 2026-12-22 gave every entry and its source. Tests, documentation pages, templates, debug files, Nyaan's `unused/` and its copy of the AtCoder Library, and noshi91's `gomi/` (discarded files) are not entries. OI Wiki counts every page outside its tools, language, contest and introduction sections; CSES counts every task.

| Catalog | State Read | Entries |
|---|---|---|
| maspypy | commit a00811c, 2026-12-21 | 870 |
| Nyaan | commit b3981ad, 2024-09-22 | 361 |
| ei1333 | commit 5b877b0, 2026-11-15 | 323 |
| hitonanode | commit d6b5225, 2026-12-17 | 269 |
| noshi91 | commit 991c68f, 2023-02-26 | 71 |
| suisen | commit c49e847, 2025-01-26 | 361 |
| tko919 | commit 7673e9a, 2026-12-20 | 192 |
| OI Wiki | commit baa9908, 2026-12-19 | 365 |
| CSES | problem list of 2026-12-22 | 400 |

- **Verdicts.** [index-reread.tsv](../index-reread.tsv) holds one verdict for each of the 3,212 entries: `owned` with the row (944 of the 2,815 say `cited` instead: a folder's `Docs/00-sources.md` or a sweep ledger already records the page and the operations compared), `adopted` with the row it joined, `omitted` with the record, or `infra` (no operation). A later sweep needs to judge only the entries a catalog has added since the commits above.
- **Depth.** Three readers judged one share each. They opened the source of every adopted operation. An `owned` verdict rests on the entry's path and public names matched to an inventory row, and `owned cited` on an earlier record of the same page whose names were compared; neither is a claim that the whole file was read again. CSES statements were fetched for every adopted task.
- **Apply.** The adopted operations are in their inventory rows, in the plan note of each open owning package and in a follow-up on each verified one (`Omission sweep 2026-12-22 (RE05)`). Operations that came back from the backlog left it. Data Structures row 075 returned with package DS68. The sources are in each folder's `Docs/00-sources.md` (Fetched 2026-12-22), the omissions in each folder's `Docs/00-notes.md` (Omission Sweep 2026-12-22).
- **Re-citations.** The Fetched 2026-11-08 rows that cited an index page for an operation now cite the operation's own page, and so do twelve other rows with the same fault. Rows that record the reading of an index keep its URL. Three claims were dropped because the catalog has no such file: maspypy `angularSweep`, tko919 `TreeWaveletMatrix` and ei1333 `multipointPrefixProductEval`; other sources still support each operation.
- **Backlog Entries Closed.** `maspypyOther` (every file of maspypy `other/` is now judged) and `convexSum` (Mathematics row 027 `minConvexSumUnderLinearConstraint` owns it). `composeXPlusOne` and `schroderNumbers` were misreadings: the maspypy files compute x^n f(x + 1/x) and the Schröder function of an iterated composition, and joined Mathematics row 040 under names that say so.

## User Decisions

These were made on 2026-12-22 while the user was away. The user reviewed them the same day, confirmed them and changed the two that Left Out names.

- **Small CSES Tasks.** Every CSES task no row answers was adopted, one-line formulas and introductory tasks included, because leaving out an operation a contest source names is the user's choice (`01-principles.md`, Scope Discipline, user decision 2026-12-22). The alternative is to omit the introductory group (Miscellaneous rows 008 and 057, Graphs row 095) with a recorded reason.
- **Worked Examples.** Two OI Wiki pages, `basic/construction` and `dp/probability`, name no operation but their fully solved problems, so all of those were adopted (Miscellaneous rows 057 and 060, Graphs row 095, Mathematics row 026). On every other page a solved problem was taken as an application of the algorithm the page teaches, as GR04 did for rerooting, and not adopted. A search of the inventories found no row of their own for these: Hero Meet Devil and ZJOI 2019 Mahjong (`dp/dp-of-dp`); Lightning Conductor (`dp/opt/quadrangle`); BalticOI 2004 Sequence, Buy Low Sell High and Landscaping (`dp/opt/slope-trick`); Gosha is Hunting and Teleporters (`dp/opt/wqs-binary-search`); ABC396E (`ds/dsu`); JOISC 2014 Constellations (`geometry/2d`); the Seoul 2018 television show (`graph/2-sat`); P1129, Lawyers, Bricks and P3355 (`graph/graph-matching/bigraph-match`); Nauuo and Binary Tree (`graph/hld`); HDU 4087 and P1045 (`math/binary-exponentiation`); cube colouring (`math/combinatorics/polya`); P5675 and P2599 (`math/game-theory/impartial-game`); Fox and Jumping (`math/number-theory/bezouts`); P17229, New Elements, Bob and Continued Fractions, Crime and Punishment and Euler Sum (`math/number-theory/continued-fraction`); YAPTCHA (`math/number-theory/factorial`); ARC116 C and P3768 (`math/number-theory/hyperbola`); P5221 (`math/number-theory/mobius`); Four Divisors (`math/number-theory/prime-counting`); CF27E and ZOJ 2562 (`math/number-theory/prime`); UVa 11526 and Chain Reaction (`math/number-theory/sqrt-decomposition`); Pocky (`math/probability/exp-var`); NOI2008 Volunteers (`math/simplex`); SDOI2011 Interception, Ynoi2016 and HNOI2010 City (`misc/cdq-divide`); Talent Show and Desert King (`misc/frac-programming`); P12294 and Minimal Subset Difference (`misc/fsm`); P1135 (`search/bfs`). The search went by title and likely names, so a row may answer some of them under another name. The alternatives are to adopt these too, or to drop the ones adopted from the two pages.
- **Backlog Returns.** Operations that the user sent to the backlog on 2026-12-12 as unowned handoffs, and maspypy's two composition files, returned because a contest library implements exactly them.
- **Randomized Queue.** Data Structures row 076 takes noshi91's randomized queue, which a note had left out as having no contest family.
- **Left Out.** `Fenwick::maxRight` with an index in its predicate and OI Wiki's bubble, selection, shell and heap sort stay out. `ImplicitRedBlackTree::maxRight` (no catalog implements it on a red-black tree) and range minimum and maximum of `PiecewiseConstantSlide` had been left out too; the user adopted them into Data Structures rows 020 and 071.
- **Package DS68.** A new package owns the returning Data Structures row 075, instead of DS63 taking it.

## Sources

Each folder's `Docs/00-sources.md`, section Fetched 2026-12-22 (Index Re-read), with the filed copies.

## History

- 2026-12-22: nine indexes read in full, 3,212 entries judged, operations applied, index citations replaced.
- 2026-12-22: `@reviewer` found 17 defects, all fixed: 4 wrong or missing owners and names in the ledger, 3 contracts wider than their source, 1 signature collision, 1 operation without a source, source rows that listed a whole group, and wording.
- 2026-12-22: final checks. Pass: `03-consistency.py`, `plan.py check` and `doctor`, `00-sources.py check RE05`, the testers `03-notebook`, `08-plan`, `14-search` and `19-sources`. `06-site_tester.py` has only the two failures filed since Python-Markdown 3.11.4 (`test_emphasis_python_markdown`, `test_heading_pipeline_python_markdown`). `13-grab_tester.py` failed only `test_repo_into_cli`, which passes on a copy with its own index, and `20-consistency_tester.py` failed only `test_run`, whose two validator runs differ in nothing but index-dependent counts: other sessions were rewriting the shared grab index (follow-up on SUP22).
- 2026-12-22: the entries only Core answered were judged again (user decision; `02-structure.md`, Tiers and Core Order): 25 verdicts became `adopted`, 1 `omitted` (OI Jordan form) and 17 got their contest owner. Nyaan `fps-circular` had been read as cyclic convolution; it is the trigonometric series.
