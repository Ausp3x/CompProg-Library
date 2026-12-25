# Local Library Verification

This folder tests the library on your own machine. It holds a test program for each header, tests for the tools, and the scripts that run them all. Start with the quick mode below after a change. The rules behind the tests are in [05-testing.md](../00-Guidelines/05-testing.md). To test your own solution during a contest, use `09-Contest Testing` instead.

A tester is a script that builds a header and checks its results against a second, simpler solution. A suite is a tester together with its files. A stage is one part of a longer check.

## Common Tasks

Every command works from the root of the library. The scripts find their files themselves, whatever folder you start them from.

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode quick` | Runs a small part of the suites, then integration and consistency |
| `python3 '96-Local Testing/01-run.py' --mode full` | Runs every operation and configuration. Put `CXX=g++-14` in front to test the oldest supported compiler |
| `python3 '96-Local Testing/01-run.py' --mode stress --seed 42 --rounds 3` | Runs everything with several random seeds |
| `python3 '96-Local Testing/01-run.py' --mode full --filter 04-Graphs` | Runs only the suites whose path holds that text, without integration and consistency |
| `python3 '96-Local Testing/01-run.py' --mode full -j 1` | Runs one suite at a time and shows its output live. `02-integration.py` takes `-j 1` too |
| `python3 '96-Local Testing/<folder>/<NN-name>_tester.py' --mode full --seed 1` | Tests one header |
| `python3 '96-Local Testing/02-integration.py' --sanitizers` | Builds each header alone, the aggregates, two files together, scalar and AVX2, and the workspace |
| `python3 '96-Local Testing/03-consistency.py'` | Checks records, links, the plan, braces, and comments |
| `python3 '96-Local Testing/07-checks.py' <id>` | Runs the final checks of a package side by side |
| `python3 '96-Local Testing/_00_memory_cap.py' -- <cmd>` | Runs any other program with a limit on memory and a time limit of 600 seconds |

## Modes

| Mode | Coverage |
|---|---|
| quick | Smoke subsets of every non-Core suite and the `QUICK` Core suites, tool fixtures, integration and consistency; excludes the big-integer corpora |
| full | Every suite completely, big-integer differential corpora, available scalar and AVX2 paths, integration with ASan/UBSan self-tests |
| stress | The full set repeated for `--rounds` seeds, then integration with sanitizers |

- **What a Mode Covers:** the names say what really runs. No mode claims a suite that does not exist.
- **Missing Testers:** `plan.py doctor` lists verified rows without a tester and testers that are missing from quick mode.
- **Compiler:** `CXX` selects it. The default is `g++`, and `g++-14` is the oldest supported one.
- **Parallel Runs:** `-j` sets how many suites run at once. The default is the number of logical CPUs. `--memory-mb` limits their memory. Its default is the free memory (MemAvailable) minus 2048 MB. The design and measurements are in [00-parallel.md](Docs/00-parallel.md).
- **Without the Last Part:** `--no-integration` skips integration and consistency.
- **Output Files:** test programs and raw benchmark logs are temporary or ignored by git. Nothing is written next to the headers or into the workspace.

## Testers of the Tools

Each stands in `00-Tools/` and runs with `--mode quick` or `--mode full`. `-k TEXT` runs only the tests whose name holds that text.

| Tester | What It Tests |
|---|---|
| `01-contest_tester.py` | The tools of `09-Contest Testing` |
| `02-online_tester.py` | The tools of `97-Online Testing` |
| `03-notebook_tester.py` | The notebook builder |
| `04-dependencies_tester.py` | The include charts |
| `05-runner_tester.py` | The runners and the memory gate |
| `06-site_tester.py` | The documentation site |
| `07-judge_tester.py` | `07-judge.py` |
| `08-plan_tester.py` | The plan and the scripts of `/package` and `/finish` |
| `09-setup_tester.py` | `setup_check.py` and the x86 target gate |
| `10-merge_tester.py` | `/merge-pr` and the merge of `packages.json` in `worktree.py` |
| `11-mutation_tester.py` | `04-mutation.py` |
| `12-hooks_tester.py` | The hook `shell.py` for Bash and commits, the entry of `consistency.py`, and the Stop hook `report.py` |
| `13-grab_tester.py` | `10-grab.py` and the functions of `05-extraction.py` |
| `14-search_tester.py` | `_11_search.py` and `grab --find` ([00-search.md](Docs/00-search.md)) |
| `15-harness_tester.py` | The model guard `harness.py`, its status line warnings, and the weekly audit scan |
| `16-submit_tester.py` | `97-Online Testing/04-submit.py`, against a fake judge |
| `17-reap_tester.py` | `reap.py` of `/reap`, on made-up process tables and fake sessions |
| `18-compare_tester.py` | `06-compare.py` and `00-perf.hpp` |
| `19-sources_tester.py` | `95-Resources/00-sources.py`: filing, the storage check, fetching, and the private backup |
| `20-consistency_tester.py` | `03-consistency.py`: comment shapes and layout of converted headers (`03-cpp.md`, Comments), the shape of inventories, and the shape of other documents |
| `21-checks_tester.py` | `07-checks.py` |
| `22-catalogs_tester.py` | `22-catalogs.py` and its builders, offline |
| `23-land_tester.py` | `land.py` of `/finish`: landing beside live sessions |
| `24-migration_tester.py` | `08-migration.py` |
| `25-overview_tester.py` | `09-overview.py` and `_00_layout.py` |

## Folders

| Path | Contents |
|---|---|
| `01-Core/` to `07-Strings/` | The testers of each folder, their helper files, and benchmarks |
| `00-Tools/` | The testers above, and the two tools `07-judge.py` and `22-catalogs.py` |
| `Docs/` | The documents below |

| Document | What It Describes |
|---|---|
| [00-comments.md](Docs/00-comments.md) | The conversion to the present comment shapes (SUP35) |
| [00-compare.md](Docs/00-compare.md) | The speed comparison `06-compare.py` (C03/C16) |
| [00-documents.md](Docs/00-documents.md) | The check of documents that are no header's (SUP53) |
| [00-extraction.md](Docs/00-extraction.md) | The extraction tools (SUP22) |
| [00-judge.md](Docs/00-judge.md) | The judge tool `07-judge.py` |
| [00-keyword.md](Docs/00-keyword.md) | The change from `class` to `typename` (SUP52) |
| [00-layout.md](Docs/00-layout.md) | The layout of headers and the Overview of their documents (SUP51) |
| [00-memory-safety.md](Docs/00-memory-safety.md) | The limits on memory (SUP06) |
| [00-migration.md](Docs/00-migration.md) | The migration tracker (SUP44) |
| [00-mutation.md](Docs/00-mutation.md) | Mutation runs (SUP20 and SUP21) |
| [00-parallel.md](Docs/00-parallel.md) | Parallel runs, the final checks, and the landing run (SUP16) |
| [00-search.md](Docs/00-search.md) | The search `grab --find` (SUP24) |

## Details

### Commands for Special Cases

- **Arm64:** `ulimit -c 0; CXX=aarch64-linux-gnu-g++ QEMU_LD_PREFIX=/usr/aarch64-linux-gnu python3 '96-Local Testing/01-run.py' --mode quick` runs under qemu-user (binfmt). qemu writes guest cores to the working directory unless `ulimit -c` is 0.
- **Consistency of Chosen Files:** `03-consistency.py` takes one of these flags:
  - `--braces <files>`: the brace rule and the comment cap for arbitrary files
  - `--comments <files>`: the same with the comment shapes of converted headers in place of the cap
  - `--layout <headers>`: order, spacing, and group labels alone
  - `--inventory <folder> <file>`: a folder inventory's shape: topics, table head, tiers, prefixes
- **Mutation:** `python3 '96-Local Testing/04-mutation.py' sample <header>` runs a mutation sample, only when the user asks for one (05-testing.md, Mutation Testing). `run <header>` runs a campaign, `check <header>...` checks the sample lines, and `install` fetches mewt.
- **Extraction:** `python3 '96-Local Testing/05-extraction.py' --mode full` extracts every operation alone and runs every C++ tester on its extracted build (05-testing.md, Extraction).
- **Comparison:** `python3 '96-Local Testing/06-compare.py' run '96-Local Testing/01-Core/<NN-name>_compare.cpp' --gate` compares a header with its previous version ([00-compare.md](Docs/00-compare.md)).
- **Final Checks:** `07-checks.py` prints each stage with its seconds, OVERHALF lines, and memory peak. It takes these flags:
  - `--list`: shows the stages
  - `--headers PATH...`: for given headers
  - `--coverage HEADER`: the coverage run alone
  - `--landing`: the landing run
- **Migration:** `python3 '96-Local Testing/08-migration.py' [--files] [--lite] [--owner ID]` shows each library file's conversion work left and its owning package ([00-migration.md](Docs/00-migration.md)). Its other flags:
  - `--orphans`: only files without an owner
  - `--brief ID`: the brief lines of `/package`
  - `--check [ID] [--changed FILE...]`: the migration stage of `07-checks.py`
- **Header Documents:** `python3 '96-Local Testing/09-overview.py' check <doc>` checks a header document: its Overview, tables, examples, and copy lists. `new`, `text`, `write`, `lines`, `confirm`, and `read` are in [00-layout.md](Docs/00-layout.md).
- **Memory Cap:** `_00_memory_cap.py [--mb N] [--need N] [--time S] -- <cmd>` starts the program once the memory gate admits it. The limit of 600 s does not hold for a command that names a tester or driver, and `--time 0` means none.
- **Judge Data:** `python3 '96-Local Testing/00-Tools/07-judge.py' --help` lists the commands that fetch, reproduce, and compare Library Checker data (`/speed-sweep`).
- **Catalog Index:** `python3 '96-Local Testing/00-Tools/22-catalogs.py' check` checks the local catalog index against its `MANIFEST.tsv`. `list` shows keys and builders, and `build [KEY...]` fetches.

### Files

| Path | Contents |
|---|---|
| `_00_cpp_test_runner.py` | Shared build helper (`Builder`: every C++ test build through ccache), architecture probes, per-build `TIMING` lines |
| `_00_contest_runner.py` | The one driver of the `02`–`07` C++ suites; per-suite differences (`extra`, `timeout`, `checked`, oracle callbacks) are parameters |
| `_00_memory_cap.py` | Memory-capped execution: `ensure()` for entry points, CLI `-- <command>` for ad-hoc programs, under a time limit (`--time`) unless the command names an entry point. Rules: [05-testing.md](../00-Guidelines/05-testing.md), Memory Safety |
| `_00_memory_gate.py` | Memory admission gate every capped run waits in (one reservations file per user under `$XDG_RUNTIME_DIR`, `CP_MEMORY_GATE`). Rules: [05-testing.md](../00-Guidelines/05-testing.md), Memory Safety |
| `_00_layout.py` | Declarations of a header read without a compiler, the order, spacing, and label rules (`03-cpp.md`, Style, Comments), and the block check of `06-compare.py same --moved` |
| `_00_documents.py` | Checks the opening and shape of the documents that are no header's (`02-structure.md`, Other Documents), names the kind of each, and lists what a rewritten one no longer holds ([00-documents.md](Docs/00-documents.md)) |
| `_00_records.py` | Recorded passes: what each test and check passed on, read by the landing run and by the shell hook ([05-testing.md](../00-Guidelines/05-testing.md), Landing Run, Recorded Passes) |
| `_00_tool_tests.py` | The command line of every `00-Tools` tester: modes, seed, and `-k` for chosen tests |
| `_00_leftovers.py` | What a contest header's coverage run in quick mode may leave unreached without a run in full mode ([05-testing.md](../00-Guidelines/05-testing.md), Coverage) |
| `_00_inputs.py` | The files a tester or check builds or reads and the testers that use a header, from the text of a checkout: `07-checks.py`'s hash check and stages, and `/merge-pr`'s choice of gates to rerun |
| `01-run.py` | Suite discovery, modes, `QUICK` registration set, parallel memory-bounded jobs, integration and consistency after an unfiltered run; `.run-stats.json` (git-ignored) keeps each suite's peak and runtime, the maxima of its last three runs, for scheduling and the memory gate |
| `02-integration.py` | Standalone, aggregate, multi-translation-unit, ISA and workspace builds as parallel jobs, through `ccache` when installed; the AVX2 pragma form of [03-cpp.md](../00-Guidelines/03-cpp.md) (Headers) on each installed GCC, and the Core full fixtures cross-built for Windows and run under `wine` where both are installed |
| `03-consistency.py` | Repository record and style validator; imports `plan.py check` |
| `04-mutation.py` | Mutation samples and campaigns, run only when the user asks, with the pinned mewt in scratch shards, `Mutation sample` line checks by hand, mewt install ([00-mutation.md](Docs/00-mutation.md)) |
| `05-extraction.py` | Extraction harness: every operation extracted alone and every C++ tester on its extracted build ([00-extraction.md](Docs/00-extraction.md)) |
| `00-print.hpp` | Printing tests of `05-testing.md` (Coverage): `printOf(x)`, the text of `os << x`, and `viewOf(x)`, the lines a `debugView` hook records through a recording `out` (one line per call); `viewOf<GraphRecorder>(x)` also takes edges, as `Debug::dot` does. A type's tester checks what its hook reports, and `02-debug_tools_tester.cpp` how debug prints each kind of report, real library hooks included, so a change of the format touches one tester (SUP41, 2026-12-22) |
| `06-compare.py`, `00-perf.hpp` | A/B speed comparison of a Core full header against its previous version on the deciding compiler (others only when `--compilers` names them), from a `<NN-name>_compare.cpp` rig with hardware counters; `same`, the function-by-function machine-code comparison of every build of a header's tester and rig ([00-compare.md](Docs/00-compare.md)) |
| `07-checks.py` | The final checks of a package, derived from its targets and support targets, the headers changed against the merge base with master, the testers that include them and the files changed against HEAD, run side by side with one log and one line of seconds per stage, the coverage run, the landing run, and a hash check of every file they read ([00-parallel.md](Docs/00-parallel.md), Final Checks) |
| `08-migration.py` | The migration tracker: for each implemented library file, the conversion work it has left (comment shapes and line length, layout and document, row spelling of `<<`/`>>`, with `--lite` missing Lite forms) and the package that owns it; `03-consistency.py` fails on a file with work left and no owner ([00-migration.md](Docs/00-migration.md)) |
| `09-overview.py` | Writes and checks the Overview of a header's document (`02-structure.md`, Header Documents), runs its examples and copy lists, renumbers its lines, and shows it to a reader in parts ([00-layout.md](Docs/00-layout.md)) |
| `00-Tools/07-judge.py` | Library Checker tool for `/speed-sweep`: fastest distinct submissions, sources and per-case times, test regeneration and judge-flag reproduction, per-case comparison; cache `.judge-cache/` (git-ignored) |
| `00-Tools/22-catalogs.py`, `00-Tools/_22_catalogs/` | Local catalog index for research (`09-sources.md`, Judge Access): problem lists of the judges, file trees of the contest libraries and tables of contents of the wikis and books of every contest key, one builder module per family, fetched politely into a cache; `list`, `build [KEY...]` (`--offline` from the cache), `check`; data `.catalog-index/` (git-ignored) of the main checkout |

### Limits

- **Suite Discovery:** it scans one folder level.
- **CI:** `.github/workflows/checks.yml` runs only the path rules, the template check, and the validator, never the suites.
