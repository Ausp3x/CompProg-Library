# Local Library Verification

This folder tests the library on your own machine. It holds test programs for the headers, tests for the tools, and the scripts that run them all. After a change, run the tester of the header or tool you changed. The rules behind the tests are in [05-testing.md](../00-Guidelines/05-testing.md). To test your own solution during a contest, use `09-Contest Testing` instead.

**Words on This Page:**

- **Tester:** a script that builds a header and checks its results against a second, simpler solution. A suite is a tester together with its files.
- **Row:** a header as listed in its folder's `00-index.md`, with its status. A verified row is one whose tests are complete.
- **Aggregates:** the headers `998-basic.hpp` and `999-all.hpp`, which include a whole folder.
- **Integration:** builds that use many headers at once, to see whether they fit together.
- **Consistency:** a check of the files themselves, without running them, such as links, lists, and style.
- **Package:** a unit of planned work with an id such as `C04`. The plan in `00-Guidelines/13-Plan` lists them.
- **Claude Code:** the AI assistant that works on this library. A name with a slash, such as `/finish`, is one of its commands.

## Common Tasks

Every command works from the root of the library. The scripts find their files themselves, whatever folder you start them from.

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode quick` | Runs a short version of every suite, then integration and consistency |
| `python3 '96-Local Testing/01-run.py' --mode full` | Runs every operation and configuration. Put `CXX=g++-14` in front to test the oldest supported compiler |
| `python3 '96-Local Testing/01-run.py' --mode stress --seed 42 --rounds 3` | Runs everything with several random seeds |
| `python3 '96-Local Testing/01-run.py' --mode full --filter 04-Graphs` | Runs only the suites whose path holds that text, without integration and consistency |
| `python3 '96-Local Testing/01-run.py' --mode full -j 1` | Runs one suite at a time and shows its output live. `02-integration.py` takes `-j 1` too |
| `python3 '96-Local Testing/<folder>/<NN-name>_tester.py' --mode full --seed 1` | Tests one header |
| `python3 '96-Local Testing/02-integration.py' --sanitizers` | Builds each header alone, each aggregate, two source files together, and the two starting files for a contest solution in `99-Workspace`. Some builds use AVX2, and some do not. `--sanitizers` adds test programs that also stop at memory errors and undefined behaviour |
| `python3 '96-Local Testing/03-consistency.py'` | Checks links, lists, the plan, and the style of code and comments |
| `python3 '96-Local Testing/07-checks.py' <id>` | Runs all final checks of the package with this id side by side |
| `python3 '96-Local Testing/_00_memory_cap.py' -- <cmd>` | Runs any other program with a limit on memory and a time limit of 600 seconds |

## Modes

- **Quick:** a short version of every suite, then integration and consistency. In `01-Core` it takes only the suites that `01-run.py` lists under `QUICK`.
- **Full:** every suite completely.
- **Stress:** the full mode again for each of several seeds. `--rounds` says how many.

What each mode covers exactly is in the table under [Exact Coverage](#exact-coverage).

- **Missing Testers:** `python3 '00-Guidelines/13-Plan/plan.py' doctor` lists verified rows that have no tester, and testers that are missing from quick mode.
- **Compiler:** `CXX` selects it. The default is `g++`, and `g++-14` is the oldest supported one.
- **Parallel Runs:** `-j` sets how many suites run at once. The default is the number of logical CPUs. `--memory-mb` limits their memory. Its default is the free memory (MemAvailable) minus 2048 MB. The design and measurements are in [00-parallel.md](Docs/00-parallel.md).
- **Suites Alone:** `--no-integration` leaves out integration and consistency.
- **Output Files:** test programs and raw benchmark logs are temporary or ignored by git. Nothing is written next to the headers or into the workspace.

## Folders

| Path | Contents |
|---|---|
| `01-Core/` to `07-Strings/` | The testers of each folder, their helper files, and benchmarks |
| `00-Tools/` | The testers of the tools (below), and two tools of its own. `07-judge.py` fetches the fastest solutions of the judge Library Checker, builds its tests here, and compares running times. `22-catalogs.py` saves the lists of problems and algorithms of contest sites |
| `Docs/` | The documents below |

| Document | What It Describes |
|---|---|
| [00-comments.md](Docs/00-comments.md) | How the comments of the headers were brought into their present forms |
| [00-compare.md](Docs/00-compare.md) | `06-compare.py`, which compares the speed of a header with its older version |
| [00-documents.md](Docs/00-documents.md) | The check of pages, guides, and all other documents that do not describe a header |
| [00-extraction.md](Docs/00-extraction.md) | `10-grab.py`, which copies code out of the library for a solution, and the test that every copy compiles |
| [00-judge.md](Docs/00-judge.md) | `07-judge.py`, which fetches fast solutions and tests of the judge Library Checker and compares them here |
| [00-keyword.md](Docs/00-keyword.md) | The change from `class` to `typename` in templates |
| [00-layout.md](Docs/00-layout.md) | The order of functions in a header, and the introduction (Overview) of its document |
| [00-memory-safety.md](Docs/00-memory-safety.md) | How tests are kept from using up the memory |
| [00-migration.md](Docs/00-migration.md) | `08-migration.py`, which lists the headers that do not follow the newest rules yet |
| [00-mutation.md](Docs/00-mutation.md) | Mutation runs: small mistakes are planted in a header to see whether its tests notice |
| [00-parallel.md](Docs/00-parallel.md) | How tests run side by side, and the checks before work joins the main branch |
| [00-search.md](Docs/00-search.md) | `grab --find`, which searches the library for an operation |

## Testers of the Tools

You need these only when you change a tool. Each stands in `00-Tools/` and runs with `--mode quick`, `--mode full` (the default), or `--mode stress`. `-k TEXT` runs only the tests whose name holds that text.

| Tester | What It Tests |
|---|---|
| `01-contest_tester.py` | The tools of `09-Contest Testing` |
| `02-online_tester.py` | Two tools of `97-Online Testing`. `01-expander.py` turns a solution into a single file to submit, and `03-workspace.py` writes the templates of `99-Workspace` |
| `03-notebook_tester.py` | The program that builds the printed notebook |
| `04-dependencies_tester.py` | The charts that show which header includes which, and the rules for includes in `plan.py` |
| `05-runner_tester.py` | The scripts that start the suites, and the gate that lets a run wait until enough memory is free |
| `06-site_tester.py` | The documentation site |
| `07-judge_tester.py` | `07-judge.py`, described in [00-judge.md](Docs/00-judge.md) |
| `08-plan_tester.py` | The plan, and the scripts of `/package` and `/finish`, which carry out and close a package |
| `09-setup_tester.py` | `setup_check.py`, which looks for missing programs, and the check that a build is for an x86 processor |
| `10-merge_tester.py` | `/merge-pr`, which checks and lands a pull request, and `worktree.py`, which merges two versions of the plan |
| `11-mutation_tester.py` | `04-mutation.py`, described in [00-mutation.md](Docs/00-mutation.md) |
| `12-hooks_tester.py` | The hooks, which are scripts that Claude Code runs around its actions: `shell.py` for commands and commits, `consistency.py` after edits, `report.py` before a final report |
| `13-grab_tester.py` | `10-grab.py`, which copies code out of the library. Also the helper functions of `05-extraction.py`, the script that tries `10-grab.py` on every operation |
| `14-search_tester.py` | `_11_search.py`, the search behind `grab --find` |
| `15-harness_tester.py` | `harness.py`, which stops Claude Code when it runs on the wrong AI model, its warnings, and a weekly scan of the settings |
| `16-submit_tester.py` | `97-Online Testing/04-submit.py`, against a fake judge |
| `17-reap_tester.py` | `reap.py`, which ends processes that a closed session left running, on made-up processes |
| `18-compare_tester.py` | `06-compare.py`, described in [00-compare.md](Docs/00-compare.md), and its helper `00-perf.hpp` |
| `19-sources_tester.py` | `95-Resources/00-sources.py`, which files papers and saved pages and backs them up |
| `20-consistency_tester.py` | `03-consistency.py`: its rules for comments, for the order in a header, for the lists of headers, and for documents |
| `21-checks_tester.py` | `07-checks.py`, which runs the final checks |
| `22-catalogs_tester.py` | `22-catalogs.py`, which saves the lists of problems and algorithms of contest sites. The tests themselves never use the network |
| `23-land_tester.py` | `land.py`, which lets finished work join the main branch while other sessions still work |
| `24-migration_tester.py` | `08-migration.py`, described in [00-migration.md](Docs/00-migration.md) |
| `25-overview_tester.py` | `09-overview.py` and `_00_layout.py`, described in [00-layout.md](Docs/00-layout.md) |

## Details

### Exact Coverage

| Mode | Coverage |
|---|---|
| quick | Smoke subsets of every non-Core suite and the `QUICK` Core suites, tool fixtures, integration and consistency; excludes the big-integer corpora |
| full | Every suite completely, big-integer differential corpora, available scalar and AVX2 paths, integration with ASan/UBSan self-tests |
| stress | The full set repeated for `--rounds` seeds, then integration with sanitizers |

The names say what really runs. No mode claims a suite that does not exist.

### Commands for Special Cases

- **Arm64:** `ulimit -c 0; CXX=aarch64-linux-gnu-g++ QEMU_LD_PREFIX=/usr/aarch64-linux-gnu python3 '96-Local Testing/01-run.py' --mode quick` runs under qemu-user (binfmt). qemu writes guest cores to the working directory unless `ulimit -c` is 0.
- **Consistency of Chosen Files:** the flags of `03-consistency.py` used most are these, each used alone:
  - `--braces <files>`: the brace rule and the comment cap for arbitrary files
  - `--comments <files>`: the same with the comment shapes of converted headers in place of the cap
  - `--layout <headers>`: order, spacing, and group labels alone
  - `--inventory <folder> <file>`: a folder inventory's shape: topics, table head, tiers, prefixes
- **Mutation:** `python3 '96-Local Testing/04-mutation.py' sample <header>` runs a mutation sample, only when the user asks for one (05-testing.md, Mutation Testing). `run <header>` runs a campaign, `check <header>...` checks the sample lines, and `install` fetches mewt.
- **Extraction:** `python3 '96-Local Testing/05-extraction.py' --mode full` extracts every operation alone and runs every C++ tester on its extracted build (05-testing.md, Extraction).
- **Comparison:** `python3 '96-Local Testing/06-compare.py' run '96-Local Testing/01-Core/<NN-name>_compare.cpp' --gate` compares a header with its previous version ([00-compare.md](Docs/00-compare.md)).
- **Final Checks:** `07-checks.py` prints each stage with its seconds, OVERHALF lines, and memory peak. Its flags used most:
  - `--list`: shows the stages
  - `--headers PATH...`: for given headers
  - `--coverage HEADER`: the coverage run alone
  - `--landing`: the landing run
- **Migration:** `python3 '96-Local Testing/08-migration.py' [--files] [--lite] [--owner ID]` shows each library file's conversion work left and its owning package ([00-migration.md](Docs/00-migration.md)). More of its flags:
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
