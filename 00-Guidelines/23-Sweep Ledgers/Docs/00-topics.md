# Topics with Tiers (Restructure R4, SUP39)

## Overview

Every folder of the library has a list of its files with their operations. Since this change, each list is divided by topic, such as Segment Trees or Shortest Paths. Before, it was divided by difficulty. The difficulty, called the tier, now stands in a column of its own. The start page of the library lists all topics with the folders that hold them. This document says how the lists were converted and which scripts read them. Read it before you change the shape of a list.

**Terms:**

- **Inventory:** the list of a folder, in its `00-index.md`.
- **Row:** a line of an inventory, for one file with its operations.
- **Tier:** `Basic`, `Advanced`, or `Esoteric`, from what most contests need to what is hard and rarely needed.
- **Topic index:** the table of all topics in the root `00-index.md`.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '00-Guidelines/13-Plan/plan.py' render` | Writes the topic index again, and the list of planned work in `01-prompts.md` |
| `python3 '96-Local Testing/03-consistency.py' --inventory <folder> <file>` | Checks the shape of one inventory. `<file>` may be a draft that is not in the folder yet |

## Contracts

### Scope

- **Range:** the inventory shape of `01-Core` … `08-Python` after restructure R4 (`10-decisions.md`, 2026-12-11 Library and Plan Restructure: Topics; 2026-12-15 Restructure R4), the cross-folder topic index and the tools that read tiers and topics.
- **Rules:** the rules are in `02-structure.md` (Topics; Tiers and Core Order; Inventory Contract).

### Shape of an Inventory

- **Other Folders:** every `00-index.md` of `02`–`08` holds `## <Topic>` sections, each one table `| Header | Tier | Operations | Status |` (`08-Python`: `Module`), in the order of `02-structure.md` (Topics): each tier kept its earlier importance order, and topics run in the order of their first row.
- **Core:** `01-Core` keeps `| Header | Basic | Operations | Status |`, its `Basic` cell still choosing what `998-basic.hpp` includes, and its seven topics follow Core order.
- **Unchanged:** tiers keep their meaning (`02-structure.md`, Tiers and Core Order), `998-basic.hpp` still includes the Basic rows, the backlog ledger keeps its `| Header | Tier | Operations | Sources |` tables, the notebook selection reads no tier, and `researcher.md` keeps its Esoteric rule for one-problem algorithms.

### Topic Index

- **Block:** the block between `<!-- topics:begin -->` and `<!-- topics:end -->` of the root `00-index.md` holds the table of `02-structure.md` (Topics), sorted by topic.
- **Writing It:** every `plan.py` command that re-renders the queue rewrites it as `plan.py render` does, and `plan.py doctor --fix` re-renders it; the site's home page links it to the folder pages' own heading ids.

### Scripts That Read the Lists

- **`plan.py`:** `plan.py` `inventories()` reads the tier from the Tier cell (`Core` in `01-Core`) and, with `topics=True`, the topic; `show` prints a row's Operations and Status.
- **`03-consistency.py`:** `03-consistency.py` checks the shape (`inventory_shape`, also `--inventory FOLDER FILE`): the folder's table head, a row inside a topic, a Tier cell of `Basic`, `Advanced` or `Esoteric`, tier order within each topic, one table per topic, topics with Basic rows first, a topic named once per folder, prefix width and uniqueness.
- **`_11_search.py`:** `_11_search.py` takes the tier from the Tier cell, and Core's `Basic` cell as before.
- **`06-site.py`:** `06-site.py` builds folder pages, the nav and the facts line by topic and adds the home page's topic table.
- **Sweeps:** `/omission-sweep` chunks name each row's topic, a new-row candidate names its topic, and an adopted row joins its topic's section; `/duplicate-sweep` keeps a topic's rows in one chunk.
- **Conflicts:** `worktree.py` and `merge_pr.py` treat the topic block as generated, re-rendering it on a conflict.
- **Other Readers:** readers that take a row's last two cells (`05-extraction.py`, `merge_pr.py`, `gaps.py` through the validator) read both shapes unchanged.

## Results

### How Were the Rows Placed? (2026-12-15)

- **Conversion:** a script placed each of the 537 rows of that day in exactly one topic (refusing a row placed twice or not at all) and moved every cell unchanged, the tier from its old section; no row, operation, status or prefix changed (checked against `HEAD` row by row by the review).
- **Number of Topics:** 105 names over the eight folders: `01-Core` 7, `02-Data Structures` 21, `03-Geometry` 18, `04-Graphs` 22, `05-Mathematics` 19, `06-Miscellaneous` 20, `07-Strings` 10, `08-Python` 53 (63 modules, each under the topic holding most of the C++ rows it mirrors, its main task on a tie).
- **Shared Names:** 55 names are shared by several folders:
  - `Algebra`, `Bits`, `Cliques, Coloring and Subgraphs`, `Combinatorics`, `Compression and Text Indexes`, `Connectivity`, `Contest Utilities`, `Continued Fractions`, `Convex Hull Trick`, `Convolution`, `Disjoint Sets`, `Dynamic Programming`, `Dynamic Trees`, `Enumeration and Search`, `Euler and Hamiltonian Paths`, `Fenwick Trees`, `Flows`, `Functional Graphs`, `Games`, `Graphs and Traversal`, `Hashing and Sketches`, `Heaps`, `Input and Output`, `Interval Sets`.
  - `Knapsack`, `Linear Algebra`, `Linear Recurrences`, `Matching`, `Matroids`, `Modular Arithmetic`, `Multiplicative Functions`, `Numerical Methods`, `Offline Techniques`.
  - `Ordered Sets and Search Trees`, `Palindromes`, `Pattern Matching`, `Periodicity and Lyndon Words`, `Polygons`, `Polynomials`, `Prefix Function and Z`, `Primes and Sieves`, `Primitives`, `Randomization`, `Range Queries`, `Satisfiability`, `Searching`, `Segment Trees`, `Sequences`, `Shortest Paths`, `Succinct Structures`, `Suffix Structures`, `Sweep Line`, `Trees`, `Tries`, `Wavelet Trees and Range Counting`.
- **Other Topics:** four folders keep one `Other …` topic for rows whose task no other row shares.

### Which Names Stand in Two Rows? (2026-12-15)

The validator's `name_collisions` lists a free function two rows name (`02-structure.md`, Operation Names). Three names were listed when R4 began, each below with its decision; the user decided the two open ones on 2026-12-15.

| Name | Rows | Decision |
|---|---|---|
| `distanceApprox` | `03-Geometry/001-point.hpp` (2D points), `03-Geometry/026-geometry3d.hpp` (3D points and lines) | Other argument types, the rule's own example; no change. |
| `longestCommonSubstringHash` | `07-Strings/003-stringhash.hpp` (two `StringHash`, verified), `07-Strings/028-multiple_string.hpp` (k strings, planned) | Other argument types, which the rule allows; kept (user decision 2026-12-15). |
| `artGalleryGuards` | `03-Geometry/018-polygontriangulation.hpp` (Fisk 3-colouring, at most floor(n/3) guards), `03-Geometry/077-calipers_triangulations.hpp` (bare name, its only operation) | One operation listed twice (`03-cpp.md`, One API per Operation): the contest source of both, NTNU's Triangulation page (`95-Resources/14-Web Pages/057-ntnu_algo_triangulation-triangulation.html`, https://web.ntnu.edu.tw/~algo/Triangulation.html, SHA-256 `36cb7ed31613634039fcd5d6d060e7217231a4220cee409ac19450bf287e0875`, section "art gallery problem"), bounds the guards by ceil(n/3) through the 3-colouring of a triangulation. Kept in row 018 beside the triangulation it uses; row 077 left the inventory (its backlog row keeps prefix 077) and its package GE68 was retired (user decision 2026-12-15). |

## Feature-to-Test Map

The testers lie in `96-Local Testing/00-Tools/`.

| Feature | Test |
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

The runs are of 2026-12-15 on this checkout.

| Run | Result |
|---|---|
| `03-consistency.py` | no errors; 536 targets; `name_collisions` 2 (above) |
| `08-plan_tester.py --mode full --seed 1` | PASS, 96 tests, 803 s, peak 1,101 MB |
| `08-plan_tester.py --mode stress --seed 1` | PASS, 96 tests |
| `14-search_tester.py --mode full --seed 1` | PASS, 50 tests |
| `20-consistency_tester.py --mode full --seed 1` | PASS, 20 tests |
| `10-merge_tester.py --mode full --seed 1` and `--mode stress --seed 1` | PASS, 84 tests each |
| `13-grab_tester.py --mode full --seed 1` | PASS, 75 tests |
| `01-run.py --mode quick` | every suite passed but `06-site_tester.py`, for the two tests below, which SUP51 fixed on 2026-12-23 |
| `06-site_tester.py` | every test passed but `test_heading_pipeline_python_markdown` and `test_emphasis_python_markdown`, which compare with the installed Python-Markdown 3.11.4 and fail on the unchanged `HEAD` (`925ac72`) too; the quick failure skips the full run |

```bash
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode stress --seed 1
python3 '96-Local Testing/00-Tools/14-search_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode stress --seed 1
python3 '96-Local Testing/00-Tools/13-grab_tester.py' --mode full --seed 1
python3 '96-Local Testing/01-run.py' --mode quick
python3 '96-Local Testing/00-Tools/06-site_tester.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-15: SUP39: eight inventories converted to topics with a Tier column, readers, testers and rules updated, topic index added; independent review, its findings fixed; `artGalleryGuards` kept in Geometry row 018 and GE68 retired, `longestCommonSubstringHash` kept in both rows (user decisions).
- 2026-12-26: written in the shape of Other Documents (SUP53).
