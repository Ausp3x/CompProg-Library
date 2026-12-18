# Topics with Tiers (Restructure R4, SUP39)

Scope: the inventory shape of `01-Core` … `08-Python` after restructure R4 (`10-decisions.md`, 2026-12-11 Library and Plan Restructure: Topics; 2026-12-15 Restructure R4), the cross-folder topic index and the tools that read tiers and topics. The rules are in `02-structure.md` (Topics; Tiers and Core Order; Inventory Contract).

## Contracts

- **Shape.** Every `00-index.md` of `02`–`08` holds `## <Topic>` sections, each one table `| Header | Tier | Operations | Status |` (`08-Python`: `Module`), rows Basic, then Advanced, then Esoteric, each tier in its earlier importance order; topics run in the order of their first row, so a topic with Basic rows comes before one without. `01-Core` keeps `| Header | Basic | Operations | Status |`, its `Basic` cell still choosing what `998-basic.hpp` includes, and its seven topics follow Core order.
- **Conversion.** A script placed each of the 537 rows of that day in exactly one topic (refusing a row placed twice or not at all) and moved every cell unchanged, the tier from its old section; no row, operation, status or prefix changed (checked against `HEAD` row by row by the review).
- **Topics.** 105 names over the eight folders: `01-Core` 7, `02-Data Structures` 21, `03-Geometry` 18, `04-Graphs` 22, `05-Mathematics` 19, `06-Miscellaneous` 20, `07-Strings` 10, `08-Python` 53 (63 modules, each under the topic holding most of the C++ rows it mirrors, its main task on a tie). The 55 names shared by several folders: `Algebra`, `Bits`, `Cliques, Coloring and Subgraphs`, `Combinatorics`, `Compression and Text Indexes`, `Connectivity`, `Contest Utilities`, `Continued Fractions`, `Convex Hull Trick`, `Convolution`, `Disjoint Sets`, `Dynamic Programming`, `Dynamic Trees`, `Enumeration and Search`, `Euler and Hamiltonian Paths`, `Fenwick Trees`, `Flows`, `Functional Graphs`, `Games`, `Graphs and Traversal`, `Hashing and Sketches`, `Heaps`, `Input and Output`, `Interval Sets`, `Knapsack`, `Linear Algebra`, `Linear Recurrences`, `Matching`, `Matroids`, `Modular Arithmetic`, `Multiplicative Functions`, `Numerical Methods`, `Offline Techniques`, `Ordered Sets and Search Trees`, `Palindromes`, `Pattern Matching`, `Periodicity and Lyndon Words`, `Polygons`, `Polynomials`, `Prefix Function and Z`, `Primes and Sieves`, `Primitives`, `Randomization`, `Range Queries`, `Satisfiability`, `Searching`, `Segment Trees`, `Sequences`, `Shortest Paths`, `Succinct Structures`, `Suffix Structures`, `Sweep Line`, `Trees`, `Tries`, `Wavelet Trees and Range Counting`. Four folders keep one `Other …` topic for rows whose task no other row shares.
- **Topic index.** The block between `<!-- topics:begin -->` and `<!-- topics:end -->` of the root `00-index.md` lists every topic once, sorted, with the folders holding its rows linked to their section and counted. `plan.py render`, and every `plan.py` command that re-renders the queue, rewrites it; `plan.py check`, which the validator runs, reports it stale; `plan.py doctor --fix` re-renders it. The site's home page shows the same table, its links on the folder pages' own heading ids.
- **Readers.** `plan.py` `inventories()` reads the tier from the Tier cell (`Core` in `01-Core`) and, with `topics=True`, the topic; `show` prints a row's Operations and Status. `03-consistency.py` checks the shape (`inventory_shape`, also `--inventory FOLDER FILE`): the folder's table head, a row inside a topic, a Tier cell of `Basic`, `Advanced` or `Esoteric`, tier order within each topic, one table per topic, topics with Basic rows first, a topic named once per folder, prefix width and uniqueness. `_11_search.py` takes the tier from the Tier cell, and Core's `Basic` cell as before. `06-site.py` builds folder pages, the nav and the facts line by topic and adds the home page's topic table. `/omission-sweep` chunks name each row's topic, a new-row candidate names its topic, and an adopted row joins its topic's section; `/duplicate-sweep` keeps a topic's rows in one chunk. `worktree.py` and `merge_pr.py` treat the topic block as generated, re-rendering it on a conflict. Readers that take a row's last two cells (`05-extraction.py`, `merge_pr.py`, `gaps.py` through the validator) read both shapes unchanged.
- **Unchanged.** Tiers keep their meaning (`02-structure.md`, Tiers and Core Order), `998-basic.hpp` still includes the Basic rows, the backlog ledger keeps its `| Header | Tier | Operations | Sources |` tables, the notebook selection reads no tier, and `researcher.md` keeps its Esoteric rule for one-problem algorithms.

## Names in Two Rows

The validator's `name_collisions` lists a free function two rows name (`02-structure.md`, Operation Names). The restructure plan counted six; three were left on this checkout when R4 began, and the user decided both open ones (2026-12-15):

| Name | Rows | Decision |
|---|---|---|
| `distanceApprox` | `03-Geometry/001-point.hpp` (2D points), `03-Geometry/026-geometry3d.hpp` (3D points and lines) | Other argument types, the rule's own example; no change. |
| `longestCommonSubstringHash` | `07-Strings/003-stringhash.hpp` (two `StringHash`, verified), `07-Strings/028-multiple_string.hpp` (k strings, planned) | Other argument types, which the rule allows; kept (user decision 2026-12-15). |
| `artGalleryGuards` | `03-Geometry/018-polygontriangulation.hpp` (Fisk 3-colouring, at most floor(n/3) guards), `03-Geometry/077-calipers_triangulations.hpp` (bare name, its only operation) | One operation listed twice (`03-cpp.md`, One API per Operation): the contest source of both, NTNU's Triangulation page (`95-Resources/14-Web Pages/057-ntnu_algo_triangulation-triangulation.html`, https://web.ntnu.edu.tw/~algo/Triangulation.html, SHA-256 `36cb7ed31613634039fcd5d6d060e7217231a4220cee409ac19450bf287e0875`, section "art gallery problem"), bounds the guards by ceil(n/3) through the 3-colouring of a triangulation. Kept in row 018 beside the triangulation it uses; row 077 left the inventory (its backlog row keeps prefix 077) and its package GE68 was retired (user decision 2026-12-15). |

## Feature-to-Test Map

| Contract | Tests |
|---|---|
| shape rules: table head (Core, Python), Tier cell, tier order in a topic, one table per topic, topics with Basic rows first, repeated topic, row outside a topic, prefix width and repeats, a row before its table head, a topic without a table, Core's Basic cell | `20-consistency_tester.py` `test_inventory_shape` |
| aggregates of `02`–`07`: `998-basic.hpp` the existing headers of the Basic rows, `999-all.hpp` every existing header, each once, never an aggregate or a Lite form | `20-consistency_tester.py` `test_aggregates` |
| a backlog header's or module's prefix taken by another row of its folder | `20-consistency_tester.py` `test_backlog_prefix` |
| a Lite form, C++ or Python, counted against its header's or module's row | `20-consistency_tester.py` `test_row_of` |
| the eight inventories pass | `03-consistency.py`; `20-consistency_tester.py` `test_run` |
| tier from the Tier cell, topic of a row, topic index rendered, stale, fixed, text around the markers kept | `08-plan_tester.py` `test_syn_topic_index`, `test_syn_add` (tiers of a new entry) |
| search tiers from the Tier cell and Core's Basic cell | `14-search_tester.py` `test_rows_fixture`, `test_repo_rows` |
| topic block treated as generated when landing: a conflict re-rendered, text outside it compared | `10-merge_tester.py` `test_sync_topic_index` and the classification cases on `00-index.md` |
| site: tables with the Tier column, folder pages and nav by topic, facts line, home topic table with suffixed ids, anchors on topic headings | `06-site_tester.py` `test_overview_pages`, `test_files_nav_yaml`, `test_header_section_order`, `test_home_page`, `test_inventory_anchor_beside_folder_article`, the random-repository tests |

## Commands and Results

Run 2026-12-15 on this checkout:

- `python3 '96-Local Testing/03-consistency.py'`: no errors; 536 targets; `name_collisions` 2 (above).
- `python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full --seed 1`: PASS, 96 tests, 803 s, peak 1,101 MB. `--mode stress --seed 1`: PASS, 96 tests.
- `... 14-search_tester.py --mode full --seed 1`: PASS, 50 tests.
- `... 20-consistency_tester.py --mode full --seed 1`: PASS, 20 tests.
- `... 10-merge_tester.py --mode full --seed 1` and `--mode stress --seed 1`: PASS, 84 tests each; `... 13-grab_tester.py --mode full --seed 1`: PASS, 75 tests.
- `python3 '96-Local Testing/01-run.py' --mode quick`: every suite passed but `06-site_tester.py`, for the two tests below.
- `python3 '96-Local Testing/00-Tools/06-site_tester.py'`: every test passed but `test_heading_pipeline_python_markdown` and `test_emphasis_python_markdown`, which compare with the installed Python-Markdown 3.11.4 and fail on `HEAD` without this change too (a sparse worktree of `925ac72`, 2026-12-15); the quick failure skips the full run.

## Limits and Handoffs

- The two Python-Markdown comparisons of `06-site_tester.py` fail on Python-Markdown 3.11.4 whatever the inventory shape (follow-up on SUP08).

## History

- 2026-12-15: SUP39: eight inventories converted to topics with a Tier column, readers, testers and rules updated, topic index added; independent review, its findings fixed; `artGalleryGuards` kept in Geometry row 018 and GE68 retired, `longestCommonSubstringHash` kept in both rows (user decisions).
