# Core Renumber — Evidence (SUP45)

Scope: the one scoped rename of `01-Core` that places every mini right after its full type (`02-structure.md`, Names; user decision 2026-12-15, `10-decisions.md`, 2026-12-15 Restructure R3, A Mini for Every Core Full Type). It moves files and rewrites references; no header, test or tool changes behavior.

## Contracts

- **Mapping.** Old prefix to new: 04-montgomery 05, 05-modint 07, 06-modintmini 08, 07-infint 09, 08-infintmini 10, 09-rational 11, 10-matrix 13, 11-matrixmini 14, 12-bitmatrix 15, 13-bitmatrixmini 16, 14-sparsematrix 17, 15-sparsematrixmini 18, 16-poly 19, 17-polymini 20, 18-bitset 21, 19-fastio 23, 20-barrettmini 04, 21-montgomerymini 06, 23-bitsetmini 22; 01 template, 02 debug, 03 barrett and 24 fastiomini keep theirs, and 12 stays reserved for rationalmini (C40). Planned rows (barrettmini, montgomerymini, matrixmini, bitmatrixmini, sparsematrixmini, bitsetmini, fastiomini) moved only in the inventory and plan.
- **Moved files.** 13 headers, their 10 evidence documents and the 53 files of `96-Local Testing/01-Core` whose prefix is a moved number (`NN-` or `_NN_`: testers, benchmarks, the modint compare rig, case and support files, `_07_modint_test_runner.py`), each by `git mv`, modes kept (`07-modint.hpp` stays read-only). The git-ignored benchmark logs beside them (`07-modint_benchmark.jsonl`, `07-modint_compare.json`, `08-modintmini_benchmark.jsonl`, `09-infint_benchmark.jsonl`, `19-poly_benchmark.jsonl`, `20-polymini_benchmark.jsonl`, `21-bitset_benchmark.jsonl`, `23-fastio_benchmark.json`) moved with them.
- **Rewritten references.** Every tracked file outside the kept ones below: includes, imports, inventories, aggregates, the notebook selection, judge sources, plan targets and evidence, the JSON maps, the search corpus, `99-sources.json`, guides, tools and their testers, and the Core row numbers in prose.
- **Kept as history.** `OLD`, `00-Guidelines/History`, `00-Guidelines/10-decisions.md` and the `## History` sections keep the old numbers in their text (the SUP45 brief); their Markdown links, text and target, point at the renamed files so they stay live. The ledgers `path-map.json`, `path-updates.json` and `core-path-updates.json` keep their keys (historical source keys) and name the new paths as destinations. A record that cites a commit keeps the name the file had at that commit, with the current name beside it.
- **Carried records.** The headers changed only where they name another renamed header: `07-modint.hpp` (its include of `05-montgomery.hpp`), `19-poly.hpp` (its include of `07-modint.hpp`) and a comment of `09-infint.hpp`. The modint Comparison and Coverage records name the renamed blobs, each with a sentence giving the measured blob and the difference.
- **Cross-rename comparisons.** A comparison against a base before this rename cannot build its rig, since `96-Local Testing/06-compare.py` exports a ref's `01-Core` files under their names at that ref. Every comparison after SUP45 has a post-rename base.

## Feature-to-Test Map

| Feature | Check |
|---|---|
| Includes, links, maps, inventory, aggregates, plan targets | `03-consistency.py` (broken includes, local links, map destinations, Core All aggregate, QUICK entries) |
| Plan entries and evidence paths | `plan.py check` |
| Testers, benchmarks and consumers under the new names | `01-run.py --mode quick` per folder |
| Judge sources | `97-Online Testing/01-expander.py` (68 sources, manifest unchanged) |
| Workspace template | `03-workspace.py --check` |
| Extraction and search | `10-grab.py` on `InfInt` and `--find` |
| No chained or missed rename | `@reviewer` audit of the diff against a one-step application of the mapping |

## Commands and Results

All on 2026-12-18, uncommitted tree on `master` at 5798174, GCC 16.2 (`g++`).

```bash
python3 '96-Local Testing/03-consistency.py'                       # passed
python3 '00-Guidelines/13-Plan/plan.py' check                     # plan check: ok
python3 '97-Online Testing/03-workspace.py' --check               # current
python3 '97-Online Testing/01-expander.py'                        # 68 sources expanded; 02-expansion.json unchanged
python3 '09-Contest Testing/10-grab.py' --no-copy --lines InfInt  # extracted from 01-Core/09-infint.hpp
python3 '96-Local Testing/01-run.py' --mode quick                 # 00-Tools 01-05 passed; stopped at 06-site_tester.py (two Python-Markdown 3.11.4 cases; follow-up 4 on SUP08)
python3 '96-Local Testing/01-run.py' --mode quick --filter <F>    # every other folder and tool tester but 21-checks_tester.py: passed (01-Core: 13 suites, after `01-run.py`'s `QUICK` set took the new names)
python3 '96-Local Testing/02-integration.py'                      # passed
```

`21-checks_tester.py` expects no library header changed against `master`, so it ran in a local clone whose `master` commits this tree: `python3 '96-Local Testing/00-Tools/21-checks_tester.py' --mode full`, 14 tests passed.

## Limits and Handoffs

- **Coverage and Mutation Records.** The 26 headers this rename changed only in an include or a comment get no `Coverage run` or `Mutation sample` line here (user decision 2026-12-18). The 24 with a planned or in-progress package record them in that package; `03-Geometry/008-coordinate_transform.hpp` and `03-Geometry/009-triangle.hpp` had none; SUP35 recorded their coverage runs on 2026-12-21, which closed the follow-ups on GE02 and GE23 that asked for them.

## History

- 2026-12-18: SUP45 renumber: 76 moves, about 250 files rewritten; `@reviewer` audit, 9 findings fixed; checks above.
- 2026-12-18: `/finish SUP45`: `21-checks_tester.py` passed on the committed rename; `@reviewer` diff review, 2 findings fixed; coverage and mutation records left to the owning packages (user decision 2026-12-18).
