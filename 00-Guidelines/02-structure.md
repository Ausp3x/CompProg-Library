---
paths:
  - "0[1-8]-*/00-index.md"
  - "**/Docs/*.md"
  - "00-Guidelines/13-Plan/**"
  - "**/998-basic.hpp"
  - "**/999-all.hpp"
  - "08-Python/998-basic.py"
  - "08-Python/999-all.py"
---

# Structure, Naming, Inventories

## Layout

Algorithm folders are `01-Core` … `07-Strings` and `08-Python`; `09-Contest Testing` holds contest tools; `95-Resources` holds reference PDFs; `96`–`99` hold tests, judge solutions, the notebook with the documentation site, and the workspace; `OLD` is the archive. Do not add top-level folders.

## Names

- Files and folders sort by a numeric prefix and hyphen: three digits for the rows of `02`–`08` and every file named after one (`001-dsu.hpp`, `Docs/001-dsu.md`, `001-dsu_tester.py`) and for filed sources (`95-Resources/00-index.md`, Filing), two digits elsewhere (`07-modint.hpp`, `04-Graphs`, `00-index.md`) (user decision 2026-11-28). The aggregates of every folder, Core included, are `998-basic.hpp` and `999-all.hpp` (`998-basic.py` and `999-all.py` in `08-Python`), so that they sort after every row (user decision 2026-11-28). Folders are Title Case with spaces (`02-Data Structures`, `13-Plan`, `Docs`, `Ledgers`, `History`); files are lowercase (`998-basic.hpp`, `00-notes.md`, `duplicates.md`).
- `08-Python` modules take the same names (`005-name.py`, its Lite form `005-name_lite.py`, its evidence `Docs/005-name.md`), which are no Python identifiers, so the aggregates, testers and tools load a module by path (`04-python.md`) (user decision 2026-12-15). A helper module that tools import by name keeps an importable `_05_name.py`; other scripts take `05-name.py`.
- One main algorithm: lowercase established name without underscores (`001-dsu.hpp`). Several related algorithms: lowercase use-case stem with underscores (`004-sieve_algorithms.hpp`).
- Folder-level files inside a folder take prefix `00` (`00-index.md`, `Docs/00-notes.md`, `00-foundations_benchmark.py`); header-level files take the header's prefix and stem (`Docs/07-modint.md`, `07-modint_tester.py`, `07-modint_benchmark.py`), a Lite form too, with the suffix `_lite` (`005-shortest_path_lite.hpp`; `03-cpp.md`, Lite Forms).
- Explicit exceptions: `CLAUDE.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `LICENSE`, `THIRD-PARTY.md`, `__init__.py`, `OLD` and its contents, `95-Resources` user-provided filenames, `src` and `expanded` under `97-Online Testing`, `template.cpp`, `Articles` (with its image files) and the generated `site` under `98-Team Notebook`, the contents of `00-Guidelines/13-Plan`, `23-Sweep Ledgers`, `Ledgers` and `History`, `.claude`, tool and config names.
- Documents are written for a human reader (user decision 2026-11-22): plain full sentences, each fact once, concise but complete. Run narrative, restated rules, resolved findings and superseded figures go; every contract, decision (with its date and who made it), reason, number and source stays. Headings and the bold run-in labels that open list items (user decision 2026-11-24) are Chicago-style Title Case: major words capitalized; articles, coordinating conjunctions and prepositions lowercase unless first or last; after a prefix such as re-, pre- or auto- the second element stays lowercase (`Commands and Results`, `Feature-to-Test Map`, `Boundedness without Assertions`, `Re-audit Retired`). Code spans, identifiers, file names and package labels keep their case, so a heading naming operations keeps them as written. A prose citation of a section uses its current heading text (user decision 2026-11-22).
- A plan entry's id is its folder's prefix (`C`, `DS`, `GE`, `GR`, `MA`, `MI`, `ST`, `PY`, `SUP` for support and `RE` for research) and the next number of that prefix (`C03`, `SUP37`), assigned once by `plan.py add` and never reused; a claim branch is `<id>-<user>` (`CLAUDE.md`, Git), and old `P001`–`P352` ids are decoded by `00-Guidelines/History/2026-12-14-package-ids.md` (user decision 2026-12-11, One Kind of Package).
- A prefix is a stable identifier. It is assigned once and never reused; a new row takes the next number above every prefix its folder's inventory and backlog section (`23-Sweep Ledgers/backlog.md`) use, so a row moved to the backlog keeps its prefix should it return; 998 and 999 belong to the aggregates. Algorithm folders nest only `Docs/` and `97-Legacy/`. Rows run in importance order within their topic and tier (Topics), not numeric order. Rename or renumber an existing file only as an explicitly scoped task that updates includes, imports, tests, judge sources, notebook selection, maps and inventory together.
- Companion documents live in the folder's `Docs/`: `00-notes.md` (folder-wide contracts, ownership inside the folder and across folders), `00-sources.md` (source ledger: its source keys first, then dated sections in date order, while candidates left out go to `00-notes.md`; user decision 2026-12-20), and one `<NN-name>.md` per header or module with its prefix and stem (`04-python.md`, Evidence) (contracts, feature-to-test map, commands and results, benchmarks, provenance). No other document shape exists: a package's evidence is its headers' documents, and a support pass records its evidence in `Docs/00-<topic>.md` of the folder it owns. Site articles (`07-notebook.md`) are not evidence.
- An evidence document records the latest run only: current contracts, the feature-to-test map, the commands with their most recent results and date, current benchmark tables, sources and open limits. Resolved findings, superseded tables and old hashes are deleted, except a dated table that is the sole evidence for a current threshold or decision: it stays, captioned with its date, until the follow-up filed on its package replaces it (user decision 2026-12-20). `## History` lists every run, the latest included, one line each, sorted by date (`2026-10-07: re-audit, 3 findings fixed, full suite passed on g++ and g++-14`).
- `## Limits and Handoffs` lists only work the package could do within its scope and did not: a missing or partial operation, an untested input class, a run, measurement or source not done, a stale probe, or work handed to another package. Each item names its `user decision <date>`, which `/merge-pr` (DECISIONS) confirms for a contributor. An item a rule hands to another package (`01-principles.md`, Scope Discipline) names instead the follow-up filed there (`follow-up on <id>`), which counts only while that package has an open follow-up. A property inherent in the algorithm or the contract goes under `## Contracts` and needs none. `plan.py` enforces this in `set`, `check` and `follow-up --done` (`13-Plan/00-index.md`; user decisions 2026-11-26, 2026-11-27); `follow-up <id> --done` lists the items citing `follow-up on <id>`, which are then deleted or updated.

## Operation Names

- An operation takes the established name of its task or algorithm in the catalogs (`hungarian`) in `03-cpp.md` (Style) case, with no `get` prefix except a point read named `get`. A word means the same thing in every folder.
- A variant keeps its operation's name and appends what distinguishes it: `Approx` (floating-point result) or `Exact` (big-integer or rational result beside a modular or floating default); `Real` (real-valued domain, `binSearchRealBracket`); `Mod` (result modulo a parameter); `Count`, `All` or `Witness` (only the count, every solution, a reconstruction); `Table` (every value up to a bound); `InRange` (a subrange query); `Sorted` (presorted input); `Dense` or `Sparse` (input representation); `Offline` or `Online`; `Weighted` (weighted input beside an unweighted operation); `2`, `3` or `D` (dimension). A further algorithm for the same task appends its bound when that is the difference (`garsiaWachsQuadratic`), `Naive` when it is the direct definition (`convolutionNaive`), `Simple` when it is another lighter algorithm `01-principles.md` (Priority) keeps (`dominatorTreeSimple`), and otherwise its short name (`convexHullGraham`, `closestPairRandomized`), unless its own name is the established one (`huntSzymanski`, `edmondsKarp`).
- A type name belongs to one inventory row of `01`–`07`, a `08-Python` type to one module (it may mirror a C++ row, `04-python.md`, Style), and a name `01-template.hpp` defines to that row alone (a member may reuse it), since every header includes it; a free function another row also names must take other argument types (`distanceApprox` on 2D and 3D points). `03-consistency.py` rejects the first three and reports the fourth.
- An existing name that breaks these rules changes only in a scoped rename that updates rows, code, tests, call sites, `08-Python` mirrors, judge sources and notebook selection together.

## Topics

- An inventory groups its rows by topic: each `## <Topic>` section holds every row of one task or family whatever its tier, so that the segment-tree rows of `02-Data Structures` (plain, lazy, dynamic, beats, 2D, persistent, problem-specific) sit together (user decision 2026-12-11). Inside a topic the rows run Basic, then Advanced, then Esoteric, each tier in importance order; a topic with Basic rows comes before one without. Core's topics follow Core order.
- A topic is named in Title Case after its task (`Segment Trees`, `Shortest Paths`), once per folder; a task in several folders has the same topic name in each (`Bits` in Core, Miscellaneous and Python). A Python module takes the topic holding most of the C++ rows it mirrors (`Docs/00-notes.md` of `08-Python`), on a tie the topic of its main task. Rows whose task no other row of the folder shares may sit in one topic named `Other …` (`Other Geometry`). A new row joins its task's topic or opens one.
- The root `00-index.md` lists every topic with the folders holding its rows and their counts, linked to each section; `plan.py render` writes the table, `plan.py check` (and so the validator) fails while it is stale, and the site's home page shows the same table.

## Tiers and Core Order

- Basic, Advanced and Esoteric are the values of each inventory row's Tier cell outside Core, never sections, directories or filename labels. Basic is what a strong contestant uses in most contests; Advanced is used in harder rounds; Esoteric is research-level or rarely needed, and holds every standalone one-problem algorithm; a one-problem composition of a row's own operations stays in that row. A header belongs to exactly one tier.
- Core keeps a fixed order in which every full type has a mini right after it (user decision 2026-12-15): 01 template, 02 debug, 03 barrett, 04 barrettmini, 05 montgomery, 06 montgomerymini, 07 modint, 08 modintmini, 09 infint, 10 infintmini, 11 rational, 12 rationalmini, 13 matrix, 14 matrixmini, 15 bitmatrix, 16 bitmatrixmini, 17 sparsematrix, 18 sparsematrixmini, 19 poly, 20 polymini, 21 bitset, 22 bitsetmini, 23 fastio, 24 fastiomini. 12 stays free for rationalmini, which C40 adds. A full type goes without a mini only by a `No mini (user decision <date>)` record in its evidence; the template, debug and Debug Lite are not full types. Add a Core type only for a demonstrated shared need.
- Core Poly owns the accelerated polynomial/FPS engine; Mathematics may intentionally duplicate scalar FFT/NTT/FPS, Matrix and linear-recurrence functionality.

## Aggregates

- `998-basic.hpp` includes every Basic header of its folder, never a Lite form; Core Basic includes minis where they exist plus full types that Basic consumers need.
- `999-all.hpp` includes every implemented header of its folder once, full and mini, transitively; never aggregates, Lite forms, tests or planned files.
- Algorithms include their direct dependencies, never an aggregate.
- Python `998-basic.py` and `999-all.py` load their modules by path and re-export explicit public names only; loading them performs no work beyond the definitions.

## Inventory Contract

Each algorithm folder has `00-index.md` with this exact shape:

1. Title line `# NN Folder — Inventory`.
2. One `Scope` paragraph of at most four sentences: what the folder owns and what neighbouring folders own instead.
3. Topic sections `## <Topic>` (Topics), each one table with columns `Header | Tier | Operations | Status` (Core: `Header | Basic | Operations | Status`; Python: `Module | Tier | Operations | Status`).
4. No other section: ownership rules beyond the Scope paragraph, contracts, proofs, source ledgers and audit narrative live in companion documents (`Docs/00-notes.md` owns ownership rules), not in the index.

Row rules:

- `Header`: the filename in a code span.
- `Tier`: `Basic`, `Advanced` or `Esoteric` (Tiers and Core Order). Core's `Basic` cell instead says whether its `998-basic.hpp` includes the header (`yes`, `no`, `yes when implemented`, `yes until mini exists`).
- `Operations`: every public struct, function, operator and named variant the row must provide (a Core full type's cell also names its backend variants, profiles in `01-principles.md`), as short identifier-like names separated by `;`, grouped by struct where several exist (`DSU: find, unite, same, size, count, groups`). Give a domain qualifier in parentheses only when it changes the algorithm (`kth (persistent)`). A struct's constructors are `ctor` (`ctor (vector)`) and its operators their symbols (`+=`, `==`, `<<` and `>>` for contest output and input), so the extraction check (`05-testing.md`, Extraction) finds each entry in the header. The `debugView` hooks and Lite forms are not listed (`03-cpp.md`, Printing; Lite Forms). Name variants explicitly instead of writing "and extensions", "where meaningful" or "research". A planned research item lists the concrete operations it would provide or does not appear.
- A mini row (`*mini.hpp`) lists every operation of its full type's row under the same operation names (its types, companion, concepts and detail namespace keep mini names, `03-cpp.md`, API Contracts), except the full type's backend internals (ISA kernels, reduction contexts, arenas and the backend variants its dispatch chooses among), which it names after `internals:` at the end of its Operations cell.
- `Status`: exactly one of `planned`, `partial`, `existing-unverified`, `legacy-reference`, `verified`, followed by evidence links for verified/partial rows; rows without an evidence link carry `legacy:` paths or source keys (`09-sources.md`, Source Keys), while a verified row's archive accounting lives in `Ledgers/archive-map.json` and its evidence document. `partial` lists the missing operations after `missing:`. In an `existing-unverified` Core row, `required:` groups list operations the existing header does not yet provide; they stay planned until implementation and evidence establish otherwise.

All-solution and enumeration APIs return compact parameterizations or explicitly bounded enumerations and are charged by output size.

## Archive

`OLD` keeps original bytes of superseded code and notebooks and is excluded from aggregates, discovery and notebook selection. A `97-Legacy/` excerpt is a working copy of an `OLD` range; deleting it (`01-principles.md`, Scope Discipline) means `git rm`, dropping its row from the legacy index and removing an empty folder; its verified row has accounted for its features and `OLD` keeps the bytes. Accounted for means each archived feature maps to a kept operation or is recorded as not adopted, never that an old name, signature or convention survives (`03-cpp.md`, One API per Operation).
