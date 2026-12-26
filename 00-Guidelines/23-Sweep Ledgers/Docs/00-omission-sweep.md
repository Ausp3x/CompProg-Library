# Omission Sweep 2026-11-08 (SUP23)

## Overview

This sweep looked for algorithms that contests use and that the library did not list. It went through the six folders of contest algorithms, from data structures to strings. It judged 686 candidates, and the user decided what to take. The accepted ones joined the lists of planned work. The reasons for each single candidate were not kept. The same work also set new rules for names and wrote the checks for the lists. Read this document when you want to know by which rules an operation of that time was taken or left out.

**Terms:**

- **Candidate:** an algorithm that a source names and the library may lack.
- **Operation:** one function that the library offers.
- **Row:** a line in a folder's list, for one file with its operations.
- **Package:** a unit of planned work.
- **Validator:** the script that checks the rules of the whole library, `03-consistency.py`.

## Contracts

### Scope

- **Range:** SUP23 re-ran the completeness sweep of `02`–`07` under `01-principles.md` (Priority, 2026-11-05) and applied it.
- **Rule Changes:** the same session carried out the user's follow-up rule changes.
- **Decisions:** the binding decisions are in [omissions.md](../omissions.md) and [duplicates.md](../duplicates.md) (Recorded Decisions) and in [10-decisions.md](../../10-decisions.md) (2026-11-08 One API by Context, Operation Names, Source Keys).

### Rule Changes

They date from 2026-11-08 (user decisions).

- **One API per Context:** one API per operation now applies per context (`03-cpp.md`).
- **One-Problem Algorithms:** one-problem algorithms that a contest catalog names are operations (`01-principles.md`, Completeness), placed in Esoteric (`02-structure.md`, Tiers and Core Order).
- **Operation Names:** operation names follow one vocabulary (`02-structure.md`, Operation Names).
- **Source Keys:** one library source key list (`09-sources.md`, Source Keys), with 216 status cells rewritten to it.
- **Later Work:** SUP26 re-reviewed older duplicates, prunes and omissions ([00-duplicate-rereview.md](00-duplicate-rereview.md)); SUP27 made the renames ([00-operation-renames.md](00-operation-renames.md)).

### Checks of the Status Cells

- **Status Cells:** status cells follow `02-structure.md` (Inventory Contract) and `09-sources.md` (Source Keys): a status word, then links, `missing:` operations, `legacy:` paths or keys.
- **Added by the Check:** the check adds that a `legacy:` path names a file git tracks, with an optional `:<lines>` range and parenthesized detail, and that a key's parenthesized detail holds no nested parentheses.
- **Errors:** anything else is an error, and so is a row with neither a link nor a key or path (user decision 2026-12-19, replacing the `unsourced_rows` report).

### Checks of the Names

These rules hold for the `01`–`07` header rows, which `09-Contest Testing/_11_search.py` (`entries`) parses.

- **Type Names:** a type name (capitalized, or a Core alias such as `mint`) in two rows is an error, and so is a name from `01-template.hpp` or one of the debug row's ungrouped names (the macros `debug` and `trace`, the hook `debugString`) reused in another row, since every contest file includes both headers. The debug row's `formatted kinds` are descriptions, not names.
- **Lower-Case Names:** a lower-case name in two contest rows goes to `name_collisions`, a report, never an error (`02-structure.md`, Operation Names).
- **Other Core Rows:** other Core rows contribute type names only: their functions are members or hidden friends, and mini rows repeat their full rows' names.
- **Members:** across rows, members are not compared, since a member may reuse a template name (`AddChminChmax::chmin`) and collides at no namespace scope. Neither are the entries under a function head (`cartesianTree: parent, leftChild, ...`; `staticRangeLIS: strict, reconstruct`): `_11_search.py` reads them as the function's result fields or variants, part of its qualifier, never names of their own.
- **Names within a Row:** within one row, a name listed twice with the same qualifier is an error, members included (`repeated_operations`); a group head counts once beside its `ctor` entries, which name its type too, so a repeated constructor fails.
- **`--rows`:** `--rows SOURCES INVENTORY...` runs the status-cell and repeated-operation rules alone on any inventory file.

## Results

### What Did the Sweep Find? (2026-11-08)

- **Sweep:** `/omission-sweep 02 03 04 05 06 07` swept each folder's rows and families and judged each candidate against the library and its sources.
- **Candidates:** 686 (02: 105, 03: 135, 04: 141, 05: 171, 06: 72, 07: 62).
- **Decision:** the user decided them on 2026-11-08 (`omissions.md`, Recorded Decisions): adopt everything except exact duplicates, second implementations and items another row owns.
- **Provenance:** the repository keeps the outcome: rows, package notes, omission bullets and fetched URLs. The per-candidate trail (686 decisions with their reasons, and 108 renames) was not kept.

### What Changed? (2026-11-08)

`/omission-sweep apply` made these changes:

- **Rows:** 243 row edits and 21 new rows.
- **Reopened Rows:** 49 verified rows reopened as `partial`, each with a `missing:` list.
- **Reopened Packages:** 29 packages reopened, each with an "Omission sweep 2026-11-08: implement ..." note.
- **New Packages:** batches DS54–56, GE52–58, GR77–79, MA55–58, MI36 and ST42–44, with packages DS55, DS54, GE55/GE56, GE52, GE53/GE57/GE58, GR77, MA55, MA58, MI36, ST42, for the new rows.
- **Omissions:** 19 omissions and handoff notes under `## Omission Sweep 2026-11-08` in each folder's `Docs/00-notes.md`.
- **Sources:** the fetched URLs under `## Fetched 2026-11-08 (Omission Sweep)` in each `Docs/00-sources.md`.

### Which Clashes Were Fixed? (2026-11-08)

- **`Interval`:** Mathematics 62 `Interval` became `RealInterval`.
- **`lll`:** Mathematics 35 `lll` became `lllReduce`.
- **Copies:** Graphs 84 dropped its copy of Data Structures 39 `StaticTopTree`, and Mathematics 25 dropped its copy of Miscellaneous 08 `mex`.
- **Matrix-Tree Counts:** Mathematics 23 owns the matrix-tree counts.

### Decisions at `/finish SUP23` (2026-11-08)

The user made these on 2026-11-08 (user decisions).

- **`SortableArray`:** `SortableArray` stays.
- **Beats Preset:** the Beats preset reverted to a plain BeatsMonoid preset.
- **`LinearRMQ`:** `LinearRMQ` uses bitmask microblocks.
- **`offlineRangeSum`:** Miscellaneous row 10 adopts `offlineRangeSum`.
- **Labelled and Unlabelled:** labelled and unlabelled constructions are separate contexts.
- **Older Duplicates:** `duplicates.md` items from before 2026-11-08 went to SUP26.
- **Brace Checks:** the brace and type-header checks stay keyed on row and package, so a reopened package's headers skip them until it is verified again.
- **Source Keys:** a row without an evidence link carries source keys; rows with one, the reopened rows included, need none.
- **Template Names:** a struct member may reuse a name from `01-template.hpp`.
- **Braced Lists:** Data Structures rows 05 and 06 list their braced-list builds as `ctor (initializer_list)`.

## Feature-to-Test Map

The tester is `96-Local Testing/00-Tools/20-consistency_tester.py`. There were also probes. They inject each fault in memory after the unchanged `03-consistency.py` reads the real inventories, so no file changes. The faults listed here are enough to rebuild the probe scripts, which were not kept; `test_rows` keeps the new checks under test.

| Feature | Test | Oracle |
|---|---|---|
| Source keys and status grammar (2026-11-08) | Probe faults: an unknown key; an old lower-case key; a `sources:` label; `planned, YC` (no `;`); a key after a link; a key inside a `legacy:` list; a detail followed by more text | Each fault reported; the clean tree gives 0 errors |
| Status cells, sources and `legacy:` paths | `20-consistency_tester.py` `test_rows` (`--rows` on a fixture): a wrong status word, only `missing:`, an unknown key with a detail, `` legacy: `OLD/nope.cpp` ``, `legacy: ../../etc/hostname`. Controls: a link; a key; `` legacy: `OLD/algorithms.cpp:31–574` (Mo, x), OLD/algorithms.cpp ``. Probes on the real tree: Data Structures 001 as `partial; missing: foo`; `OLD/nope.cpp`; the bare `algsbetter.cpp`; the git-ignored `OLD/Team Notebook/src/algs.exe`; `../../../../etc/hostname`; the same control | Each fault named once; the controls pass |
| Operation listed twice | `test_rows`: `ctor (size)` twice under `Fenwick`; `f; g; f (x); f`. Controls: `DSU: ctor, find, size`; `A as B and C: ctor`. Probes: `size` again under `DSU` in Data Structures 001; `primDense` again in Graphs 006; `ctor (vector)` twice in Data Structures 001. Control: one more `ctor (vector)` | Each fault named once; the controls pass; the clean tree gives none |
| Type, template and debug names | Probes: `Interval` in Mathematics 062; `lll` in Mathematics 035; `chmin` and `InfIntMini` in Data Structures 005; `mint`, `u256`, `iint`, `lng` and `Fenwick` in Mathematics 001; `trace` in Mathematics 001; `debugString` in Miscellaneous 008 | Each reported as an error |
| `name_collisions` | Probe fault: `mex` in Mathematics 001 | Listed with its other rows. The clean tree lists 2, both on different argument types: `distanceApprox` (2D and 3D points) and `longestCommonSubstringHash` (two strings and k strings) |
| Plan and inventories | `plan.py check`, `03-consistency.py` | No errors |

## Commands and Results

The runs are of 2026-12-19. The testers lie in `96-Local Testing/00-Tools/`.

| Run | Result |
|---|---|
| `03-consistency.py` | errors [], `name_collisions` 2 |
| `plan.py check` | ok |
| `plan.py doctor` | no inconsistencies |
| Injected-fault probes | 15 faults reported, 2 controls passing, the clean tree clean (Feature-to-Test Map) |
| `20-consistency_tester.py` | 24 tests, PASS |
| `08-plan_tester.py` | 99 tests, PASS |
| `12-hooks_tester.py` | 47 tests, PASS |
| `14-search_tester.py` | PASS |
| `03-notebook_tester.py` | 13 tests, PASS |
| `06-site_tester.py` | 65 tests, 3 skipped and 2 failures in `test_heading_pipeline_python_markdown` on Python-Markdown 3.11.4, a site-renderer case this run does not touch, fixed on 2026-12-23 (SUP51) |

```bash
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
python3 '00-Guidelines/13-Plan/plan.py' doctor
```

## Sources

Each folder's `Docs/00-sources.md`, section Fetched 2026-11-08 (Omission Sweep).

## Limits and Handoffs

None.

## History

- 2026-11-08: sweep 02–07 applied, rule follow-ups made, /finish SUP23 (review: 12 defects fixed, 8 decisions asked; diff review: 8 fixed, 3 decisions asked).
- 2026-12-19: Limits recheck (follow-up 1): the old limits done, moved to Contracts or deleted as done elsewhere, the name, status-cell and `legacy:` checks tightened with `--rows` and `test_rows`, index re-reads handed to RE05; review: 8 findings fixed, 3 decisions asked.
- 2026-12-22: the partly read indexes, the lost logs of failed fetches and the rows that cited an index URL settled by RE05 ([00-index-reread.md](00-index-reread.md)).
- 2026-12-26: written in the shape of Other Documents (SUP53).
