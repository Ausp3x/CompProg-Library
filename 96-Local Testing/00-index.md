# Local Library Verification

Layout, modes, coverage and evidence rules: [05-testing.md](../00-Guidelines/05-testing.md). `plan.py doctor` reports verified rows without a tester and testers not registered for quick mode.

## Commands

From the library root (scripts resolve paths independently of the working directory):

```bash
python3 '96-Local Testing/01-run.py' --mode quick                 # smoke subsets (table below), then integration and consistency
python3 '96-Local Testing/01-run.py' --mode full                  # every operation and configuration; add CXX=g++-14 for the floor check
python3 '96-Local Testing/01-run.py' --mode stress --seed 42 --rounds 3
python3 '96-Local Testing/01-run.py' --mode full --filter 04-Graphs   # a filter implies --no-integration
ulimit -c 0; CXX=aarch64-linux-gnu-g++ QEMU_LD_PREFIX=/usr/aarch64-linux-gnu python3 '96-Local Testing/01-run.py' --mode quick   # arm64 under qemu-user (binfmt); qemu writes guest cores to the working directory unless ulimit -c is 0
python3 '96-Local Testing/<folder>/<NN-name>_tester.py' --mode full --seed 1
python3 '96-Local Testing/02-integration.py' --sanitizers         # header-alone, aggregates, two translation units, scalar/AVX2, workspace
python3 '96-Local Testing/01-run.py' --mode full -j 1             # one suite at a time, live output (same for 02-integration.py -j 1)
python3 '96-Local Testing/03-consistency.py'                      # records, links, plan, brace and comment rules
python3 '96-Local Testing/03-consistency.py' --braces <files>     # brace rule and comment cap for arbitrary files
python3 '96-Local Testing/03-consistency.py' --comments <files>   # the same with the comment shapes of converted headers in place of the cap
python3 '96-Local Testing/03-consistency.py' --layout <headers>   # order, spacing, and group labels alone
python3 '96-Local Testing/03-consistency.py' --inventory <folder> <file>  # a folder inventory's shape: topics, table head, tiers, prefixes
python3 '96-Local Testing/04-mutation.py' sample <header>         # a mutation sample, only when the user asks for one (05-testing.md, Mutation Testing); run <header> a campaign, check <header>... the sample lines, install fetches mewt
python3 '96-Local Testing/05-extraction.py' --mode full           # every operation extracted alone and every C++ tester on its extracted build (05-testing.md, Extraction)
python3 '96-Local Testing/06-compare.py' run '96-Local Testing/01-Core/<NN-name>_compare.cpp' --gate   # a header against its previous version (Docs/00-compare.md)
python3 '96-Local Testing/07-checks.py' <id>          # a package's final checks side by side, each stage with its seconds, OVERHALF lines and memory peak (--list shows them; --headers PATH... for given headers, --coverage HEADER for the coverage run alone, --landing for the landing run)
python3 '96-Local Testing/08-migration.py' [--files] [--lite] [--owner ID]   # each library file's conversion work left and its owning package; --orphans: only files without one; --brief ID: /package's brief lines; --check [ID] [--changed FILE...]: 07-checks.py's migration stage (Docs/00-migration.md)
python3 '96-Local Testing/09-overview.py' check <doc>     # a header document: its Overview, tables, examples, copy lists; new, text, write, lines, confirm, read: Docs/00-layout.md
python3 '96-Local Testing/_00_memory_cap.py' [--mb N] [--need N] [--time S] -- <cmd>    # run any other program memory-capped, once the memory gate admits it; 600 s limit unless it names a tester or driver (--time 0: none)
python3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode full
python3 '96-Local Testing/00-Tools/02-online_tester.py'
python3 '96-Local Testing/00-Tools/03-notebook_tester.py'
python3 '96-Local Testing/00-Tools/04-dependencies_tester.py' --mode full
python3 '96-Local Testing/00-Tools/05-runner_tester.py' --mode full
python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode full
python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode full
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full
python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full    # setup_check.py and the x86 target gate
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full    # /merge-pr and worktree.py's packages.json merge
python3 '96-Local Testing/00-Tools/11-mutation_tester.py' --mode full # 04-mutation.py
python3 '96-Local Testing/00-Tools/12-hooks_tester.py' --mode full    # the Bash and commit hook shell.py, consistency.py's entry and the Stop hook report.py
python3 '96-Local Testing/00-Tools/13-grab_tester.py' --mode full     # 10-grab.py and 05-extraction.py's functions
python3 '96-Local Testing/00-Tools/14-search_tester.py' --mode full   # _11_search.py and grab --find (Docs/00-search.md)
python3 '96-Local Testing/00-Tools/15-harness_tester.py' --mode full  # the model guard harness.py, its status line warnings and the weekly audit scan
python3 '96-Local Testing/00-Tools/16-submit_tester.py' --mode full   # 97-Online Testing/04-submit.py against a fake judge
python3 '96-Local Testing/00-Tools/17-reap_tester.py' --mode full     # /reap's reap.py on synthetic tables and fake sessions
python3 '96-Local Testing/00-Tools/18-compare_tester.py' --mode full  # 06-compare.py and 00-perf.hpp
python3 '96-Local Testing/00-Tools/19-sources_tester.py' --mode full  # 95-Resources/00-sources.py: filing, the Storage check, fetch and the private backup
python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode full  # 03-consistency.py's comment shapes and layout for converted headers (03-cpp.md, Comments), inventory shape, and the shape of other documents
python3 '96-Local Testing/00-Tools/21-checks_tester.py' --mode full  # 07-checks.py
python3 '96-Local Testing/00-Tools/22-catalogs_tester.py' --mode full  # 22-catalogs.py and its builders, offline
python3 '96-Local Testing/00-Tools/23-land_tester.py' --mode full  # .claude/skills/finish/land.py: landing beside live sessions
python3 '96-Local Testing/00-Tools/24-migration_tester.py' --mode full  # 08-migration.py
python3 '96-Local Testing/00-Tools/25-overview_tester.py' --mode full  # 09-overview.py and _00_layout.py
python3 '96-Local Testing/00-Tools/07-judge.py' --help             # Library Checker fetch, reproduce and compare (/speed-sweep)
python3 '96-Local Testing/00-Tools/22-catalogs.py' check          # the local catalog index against its MANIFEST.tsv (list: keys and builders; build [KEY...]: fetch)
```

| Mode | Coverage |
|---|---|
| quick | Smoke subsets of every non-Core suite and the `QUICK` Core suites, tool fixtures, integration and consistency; excludes the big-integer corpora |
| full | Every suite completely, big-integer differential corpora, available scalar and AVX2 paths, integration with ASan/UBSan self-tests |
| stress | The full set repeated for `--rounds` seeds, then integration with sanitizers |

`CXX` selects the compiler (`g++` locally, `g++-14` for the floor). `--filter` selects suite path substrings; `--no-integration` skips integration and consistency. `-j` (default: logical CPUs) and `--memory-mb` (default: MemAvailable minus 2048 MB) bound the parallel suites; design and measurements: [00-parallel.md](Docs/00-parallel.md). Test binaries and raw benchmark logs are temporary or git-ignored; nothing is written next to canonical headers or the workspace.

## Layout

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
| `Docs/` | Support-pass evidence ([00-layout.md](Docs/00-layout.md), SUP51; [00-memory-safety.md](Docs/00-memory-safety.md), SUP06; [00-parallel.md](Docs/00-parallel.md), SUP16; [00-judge.md](Docs/00-judge.md), the judge tool; [00-mutation.md](Docs/00-mutation.md), SUP20 and SUP21; [00-compare.md](Docs/00-compare.md), C03/C16; [00-extraction.md](Docs/00-extraction.md), SUP22; [00-search.md](Docs/00-search.md), SUP24; [00-migration.md](Docs/00-migration.md), SUP44; [00-comments.md](Docs/00-comments.md), SUP35; [00-keyword.md](Docs/00-keyword.md), SUP52) |
| `00-Tools/` | Regression testers, one per tool, each listed with what it covers under Commands |
| `00-Tools/07-judge.py` | Library Checker tool for `/speed-sweep`: fastest distinct submissions, sources and per-case times, test regeneration and judge-flag reproduction, per-case comparison; cache `.judge-cache/` (git-ignored) |
| `00-Tools/22-catalogs.py`, `00-Tools/_22_catalogs/` | Local catalog index for research (`09-sources.md`, Judge Access): problem lists of the judges, file trees of the contest libraries and tables of contents of the wikis and books of every contest key, one builder module per family, fetched politely into a cache; `list`, `build [KEY...]` (`--offline` from the cache), `check`; data `.catalog-index/` (git-ignored) of the main checkout |
| `01-Core/` … `07-Strings/` | Per-header testers, helper `.cpp` files and benchmark drivers |

Known limits: suite discovery scans one folder level; CI (`.github/workflows/checks.yml`) runs only the path rules, the template check and the validator, never the suites. The mode names describe actual coverage; a suite that does not exist is not claimed by any mode.
