# Omission Sweep 2026-11-08 (SUP23)

SUP23 re-ran the completeness sweep of `02`–`07` under `01-principles.md` (Priority, 2026-11-05) and applied it. The same session carried out the user's follow-up rule changes. The binding decisions are in [omissions.md](../omissions.md) and [duplicates.md](../duplicates.md) (Recorded Decisions) and in [10-decisions.md](../../10-decisions.md) (2026-11-08 One API by Context, Operation Names, Source Keys).

## Contracts

- **Sweep.** `/omission-sweep 02 03 04 05 06 07` ran the `scan.js` workflow per folder. `@researcher` swept the rows in chunks and ran a family sweep per folder; a library lens and a source lens then judged each candidate.
  - Candidates: 686 (02: 105, 03: 135, 04: 141, 05: 171, 06: 72, 07: 62).
  - The user decided them on 2026-11-08 (`omissions.md`, Recorded Decisions): adopt everything except exact duplicates, second implementations and items another row owns.
- **Apply.** `/omission-sweep apply` made:
  - 243 row edits and 21 new rows.
  - 48 verified rows reopened as `partial`, each with a `missing:` list.
  - 29 packages reopened, each with an "Omission sweep 2026-11-08: implement ..." note.
  - Batches DS54–56, GE52–58, GR77–79, MA55–58, MI36 and ST42–44, with packages DS55, DS54, GE55/GE56, GE52, GE53/GE57/GE58, GR77, MA55, MA58, MI36, ST42, for the new rows.
  - 19 omissions and handoff notes under `## Omission Sweep 2026-11-08` in each folder's `Docs/00-notes.md`.
  - The fetched URLs under `## Fetched 2026-11-08 (Omission Sweep)` in each `Docs/00-sources.md`.
- **Provenance.** The per-candidate trail (686 decisions with their purposes and reasons, and 108 renames) stayed in the session's scratch directory and was not kept. The repository keeps the outcome: rows, package notes, omission bullets and fetched URLs.
- **Rule changes** (user, 2026-11-08):
  - One API per operation now applies per context (`03-cpp.md`).
  - One-problem algorithms that a catalog names are operations (`01-principles.md`, Completeness), placed in Esoteric (`02-structure.md`, Tiers and Core Order).
  - Operation names follow one vocabulary (`02-structure.md`, Operation Names).
  - One library source key list (`09-sources.md`, Source Keys), with 216 status cells rewritten to it.
  - SUP26 re-reviews older duplicates, prunes and omissions; SUP27 does the renames.
- **Clash fixes:**
  - Mathematics 62 `Interval` became `RealInterval`.
  - Mathematics 35 `lll` became `lllReduce`.
  - Graphs 84 dropped its copy of Data Structures 39 `StaticTopTree`, and Mathematics 25 dropped its copy of Miscellaneous 08 `mex`.
  - Mathematics 23 owns the matrix-tree counts.
- **`/finish SUP23` decisions** (user, 2026-11-08):
  - `SortableArray` stays.
  - The Beats preset reverted to a plain BeatsMonoid preset.
  - `LinearRMQ` uses bitmask microblocks.
  - Miscellaneous row 10 adopts `offlineRangeSum`.
  - Labelled and unlabelled constructions are separate contexts.
  - `duplicates.md` items from before 2026-11-08 wait for SUP26.
  - The brace and type-header checks stay keyed on row and package, so a reopened package's headers skip them until it is verified again.
  - A row without an evidence link carries source keys; rows with one, the 49 reopened rows included, need none.
  - A struct member may reuse a name from `01-template.hpp`.
  - Data Structures rows 05 and 06 list their braced-list builds as `ctor (initializer_list)`.

### Validator Checks (`96-Local Testing/03-consistency.py`)

- **Status cells** start with a status word. Every other entry must be one of:
  - a link;
  - a `missing:` operation;
  - a `legacy:` path naming a file git tracks, with an optional `:<lines>` range and parenthesized detail;
  - a key from `09-sources.md` (Source Keys), optionally followed by a parenthesized detail with no nested parentheses.
  Anything else is an error, and so is a row with neither a link nor a key or path (`02-structure.md`, Inventory Contract; user decision 2026-12-19, replacing the `unsourced_rows` report).
- **Names** are checked over the `01`–`07` header rows, parsed by `09-Contest Testing/_11_search.py` (`entries`):
  - A type name (capitalized, or a Core alias such as `mint`) in two rows is an error, and so is a name from `01-template.hpp` or one of the debug row's ungrouped names (the macros `debug` and `trace`, the hook `debugString`) reused in another row, since every contest file includes both headers. The debug row's `formatted kinds` are descriptions, not names.
  - A lower-case name in two contest rows goes to `name_collisions`, a report, never an error (`02-structure.md`, Operation Names).
  - Other Core rows contribute type names only: their functions are members or hidden friends, and mini rows repeat their full rows' names.
  - Across rows, members are not compared, since a member may reuse a template name (`AddChminChmax::chmin`) and collides at no namespace scope. Neither are the entries under a function head (`cartesianTree: parent, leftChild, ...`; `staticRangeLIS: strict, reconstruct`): `_11_search.py` reads them as the function's result fields or variants, part of its qualifier, never names of their own.
  - Within one row, a name listed twice with the same qualifier is an error, members included (`repeated_operations`); a group head counts once beside its `ctor` entries, which name its type too, so a repeated constructor fails.
  - `--rows SOURCES INVENTORY...` runs the status-cell and repeated-operation rules alone on any inventory file.

## Feature-to-Test Map

| Feature | Test | Oracle |
|---|---|---|
| Source keys and status grammar (2026-11-08) | Probe faults: an unknown key; an old lower-case key; a `sources:` label; `planned, YC` (no `;`); a key after a link; a key inside a `legacy:` list; a detail followed by more text | Each fault reported; the clean tree gives 0 errors |
| Status cells, sources and `legacy:` paths | `20-consistency_tester.py` `test_rows` (`--rows` on a fixture): a wrong status word, only `missing:`, an unknown key with a detail, `` legacy: `OLD/nope.cpp` ``, `legacy: ../../etc/hostname`. Controls: a link; a key; `` legacy: `OLD/algorithms.cpp:31–574` (Mo, x), OLD/algorithms.cpp ``. Probes on the real tree: Data Structures 001 as `partial; missing: foo`; `OLD/nope.cpp`; the bare `algsbetter.cpp`; the git-ignored `OLD/Team Notebook/src/algs.exe`; `../../../../etc/hostname`; the same control | Each fault named once; the controls pass |
| Operation listed twice | `test_rows`: `ctor (size)` twice under `Fenwick`; `f; g; f (x); f`. Controls: `DSU: ctor, find, size`; `A as B and C: ctor`. Probes: `size` again under `DSU` in Data Structures 001; `primDense` again in Graphs 006; `ctor (vector)` twice in Data Structures 001. Control: one more `ctor (vector)` | Each fault named once; the controls pass; the clean tree gives none |
| Type, template and debug names | Probes: `Interval` in Mathematics 062; `lll` in Mathematics 035; `chmin` and `InfIntMini` in Data Structures 005; `mint`, `u256`, `iint`, `lng` and `Fenwick` in Mathematics 001; `trace` in Mathematics 001; `debugString` in Miscellaneous 008 | Each reported as an error |
| `name_collisions` | Probe fault: `mex` in Mathematics 001 | Listed with its other rows. The clean tree lists 2, both on different argument types: `distanceApprox` (2D and 3D points) and `longestCommonSubstringHash` (two strings and k strings) |
| Plan and inventories | `plan.py check`, `03-consistency.py` | No errors |

The probes run `03-consistency.py` unchanged on the real inventories, with the faults injected in memory after the inventories are read, so no file changes. The probe scripts were not kept; the faults listed here are enough to rebuild them. `test_rows` keeps the new checks under test.

## Commands and Results (2026-12-19)

- `python3 '96-Local Testing/03-consistency.py'`: errors [], `name_collisions` 2.
- `python3 '00-Guidelines/13-Plan/plan.py' check`: ok. `plan.py doctor`: no inconsistencies.
- Injected-fault probes: 15 faults reported, 2 controls passing, the clean tree clean (Feature-to-Test Map).
- `96-Local Testing/00-Tools/` testers:
  - `20-consistency_tester.py`: 24 tests, PASS. An earlier run failed `test_run` once, because another session rebuilt the grab index between its two validator runs and `mini_first_pending` moved.
  - `08-plan_tester.py`: 99 tests, PASS.
  - `12-hooks_tester.py`: 47 tests, PASS.
  - `14-search_tester.py`: PASS.
  - `03-notebook_tester.py`: 13 tests, PASS.
  - `06-site_tester.py`: 65 tests, 3 skipped and 2 failures in `test_heading_pipeline_python_markdown` on Python-Markdown 3.11.4, a site-renderer case this run does not touch; follow-up on SUP08 (its follow-ups 2 to 4).

## Sources

Each folder's `Docs/00-sources.md`, section Fetched 2026-11-08 (Omission Sweep).

## Limits and Handoffs

- Failed fetches were logged per folder (03: 39, 04: 67, 05: 80, 06: 24, 07: 25; 02 not logged), but the logs were not kept. The maspypy, Nyaan, ei1333 and hitonanode index pages were read only in part, and some Fetched rows cite an index URL rather than the operation's own page. RE05 re-reads those four indexes in full against `02`–`07` and re-cites those rows (user decision 2026-12-19).

## History

- 2026-11-08: sweep 02–07 applied, rule follow-ups made, /finish SUP23 (review: 12 defects fixed, 8 decisions asked; diff review: 8 fixed, 3 decisions asked).
- 2026-12-19: Limits recheck (follow-up 1): the old limits done, moved to Contracts or deleted as done elsewhere, the name, status-cell and `legacy:` checks tightened with `--rows` and `test_rows`, index re-reads handed to RE05; review: 8 findings fixed, 3 decisions asked.
