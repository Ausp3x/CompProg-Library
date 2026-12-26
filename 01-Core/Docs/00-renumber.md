# Core Renumber

## Overview

The headers of `01-Core` got new numbers once, so that each short version stands right after its full one. This document gives the old and the new number of every header. Use it when an old note or commit names a file that you cannot find. For what each header does today, open the [inventory](../00-index.md).

**Terms:**

- **Mini:** the short version of a Core header, made for typing by hand.
- **Full type:** the long, fast version of the same thing.

### How to Use It

| Command | What It Does |
|---|---|
| `git log --follow -- 01-Core/07-modint.hpp` | Shows the history of a file across its old names |

## Contracts

### Scope

SUP45 did the one scoped rename of `01-Core` that places every mini right after its full type (`02-structure.md`, Names; user decision 2026-12-15, `10-decisions.md`, 2026-12-15 Restructure R3, A Mini for Every Core Full Type). It moved files and rewrote references. No header, test, or tool changed its behavior.

### Mapping

| Header | Old | New |
|---|---|---|
| template | 01 | 01 |
| debug | 02 | 02 |
| barrett | 03 | 03 |
| barrettmini | 20 | 04 |
| montgomery | 04 | 05 |
| montgomerymini | 21 | 06 |
| modint | 05 | 07 |
| modintmini | 06 | 08 |
| infint | 07 | 09 |
| infintmini | 08 | 10 |
| rational | 09 | 11 |
| rationalmini | none | 12, reserved (C40) |
| matrix | 10 | 13 |
| matrixmini | 11 | 14 |
| bitmatrix | 12 | 15 |
| bitmatrixmini | 13 | 16 |
| sparsematrix | 14 | 17 |
| sparsematrixmini | 15 | 18 |
| poly | 16 | 19 |
| polymini | 17 | 20 |
| bitset | 18 | 21 |
| bitsetmini | 23 | 22 |
| fastio | 19 | 23 |
| fastiomini | 24 | 24 |

Planned rows (barrettmini, montgomerymini, matrixmini, bitmatrixmini, sparsematrixmini, bitsetmini, fastiomini) moved only in the inventory and plan.

### Files

- **Moved Files:** 13 headers, their 10 evidence documents, and the 53 files of `96-Local Testing/01-Core` whose prefix is a moved number (`NN-` or `_NN_`): testers, benchmarks, the modint compare rig, case and support files, and `_07_modint_test_runner.py`. Each moved by `git mv`, modes kept (`07-modint.hpp` stays read-only).
- **Benchmark Logs:** the git-ignored logs beside them moved too: `07-modint_benchmark.jsonl`, `07-modint_compare.json`, `08-modintmini_benchmark.jsonl`, `09-infint_benchmark.jsonl`, `19-poly_benchmark.jsonl`, `20-polymini_benchmark.jsonl`, `21-bitset_benchmark.jsonl`, and `23-fastio_benchmark.json`.
- **Rewritten References:** every tracked file outside the kept ones below: includes, imports, inventories, aggregates, the notebook selection, judge sources, plan targets and evidence, the JSON maps, the search corpus, `99-sources.json`, guides, tools and their testers, and the Core row numbers in prose.

### Records

- **Kept as History:** `OLD`, `00-Guidelines/History`, `00-Guidelines/10-decisions.md`, and the `## History` sections keep the old numbers in their text (the SUP45 brief). Their Markdown links, text and target, point at the renamed files so they stay live.
- **Path Maps:** `path-map.json`, `path-updates.json`, and `core-path-updates.json` keep their keys (historical source keys) and name the new paths as destinations.
- **Cited Commits:** a record that cites a commit keeps the name the file had at that commit, with the current name beside it.
- **Carried Records:** the headers changed only where they name another renamed header: `07-modint.hpp` (its include of `05-montgomery.hpp`), `19-poly.hpp` (its include of `07-modint.hpp`), and a comment of `09-infint.hpp`. The modint Comparison and Coverage records name the renamed blobs, each with a sentence giving the measured blob and the difference.
- **Comparisons across the Rename:** a comparison against a base before this rename cannot build its rig, since `96-Local Testing/06-compare.py` exports a ref's `01-Core` files under their names at that ref. Every comparison after SUP45 has a base after the rename.

## Feature-to-Test Map

No tester was written for this one rename. The checks of the whole library covered it.

| Feature | Test |
|---|---|
| Includes, links, maps, inventory, aggregates, plan targets | `03-consistency.py` (broken includes, local links, map destinations, Core All aggregate, QUICK entries) |
| Plan entries and evidence paths | `plan.py check` |
| Testers, benchmarks, and consumers under the new names | `01-run.py --mode quick` per folder |
| Judge sources | `97-Online Testing/01-expander.py` (68 sources, manifest unchanged) |
| Workspace template | `03-workspace.py --check` |
| Extraction and search | `10-grab.py` on `InfInt` and `--find` |
| No chained or missed rename | `@reviewer` audit of the diff against a one-step application of the mapping |

## Commands and Results

All on 2026-12-18, uncommitted tree on `master` at 5798174, GCC 16.2 (`g++`).

| Run | Result |
|---|---|
| `03-consistency.py`, `plan.py check`, `03-workspace.py --check` | passed |
| `01-expander.py` | 68 sources expanded; `02-expansion.json` unchanged |
| `10-grab.py` on `InfInt` | extracted from `01-Core/09-infint.hpp` |
| `01-run.py --mode quick`, whole | `00-Tools` 01-05 passed; stopped at `06-site_tester.py` (two Python-Markdown 3.11.4 cases; follow-up 4 on SUP08) |
| `01-run.py --mode quick --filter <F>`, every other folder and tool tester but `21-checks_tester.py` | passed (01-Core: 13 suites, after `01-run.py`'s `QUICK` set took the new names) |
| `02-integration.py` | passed |
| `21-checks_tester.py --mode full` | 14 tests passed, in a local clone whose `master` commits this tree, since it expects no library header changed against `master` |

```bash
python3 '96-Local Testing/03-consistency.py'
python3 '00-Guidelines/13-Plan/plan.py' check
python3 '97-Online Testing/03-workspace.py' --check
python3 '97-Online Testing/01-expander.py'
python3 '09-Contest Testing/10-grab.py' --no-copy --lines InfInt
python3 '96-Local Testing/01-run.py' --mode quick
python3 '96-Local Testing/01-run.py' --mode quick --filter <F>
python3 '96-Local Testing/02-integration.py'
python3 '96-Local Testing/00-Tools/21-checks_tester.py' --mode full
```

## Limits and Handoffs

- **Coverage Records:** The 26 headers this rename changed only in an include or a comment get no `Coverage run` line here (user decision 2026-12-18). The 24 with a planned or in-progress package record them in that package; `03-Geometry/008-coordinate_transform.hpp` and `03-Geometry/009-triangle.hpp` had none; SUP35 recorded their coverage runs on 2026-12-21, which closed the follow-ups on GE02 and GE23 that asked for them.

## History

- 2026-12-18: SUP45 renumber: 76 moves, about 250 files rewritten; `@reviewer` audit, 9 findings fixed; checks above.
- 2026-12-18: `/finish SUP45`: `21-checks_tester.py` passed on the committed rename; `@reviewer` diff review, 2 findings fixed; coverage records left to the owning packages (user decision 2026-12-18).
- 2026-12-26: written in the shape of Other Documents (SUP53).
