# 01-run.py, 02-integration.py, and the Shared Test Runner

## Overview

The tests of this library take hours when they run one after another. These programs run them side by side. `01-run.py` runs all tests. `02-integration.py` checks that the headers compile alone and together. `07-checks.py` chooses and runs the checks that one piece of work needs. Their results are the same as those of a run in order. Read this document before you change one of them. How each run gets its limit of memory is described in [00-memory-safety.md](00-memory-safety.md). What a test must check is written in [05-testing.md](../../00-Guidelines/05-testing.md).

**Terms:**

- **Tester:** the script that tests one header or one tool.
- **Suite:** all tests that one tester runs.
- **Compile:** one run of the compiler. It turns a source file into machine code.
- **Build:** a test program compiled with one set of options.
- **Unit:** one source file, or one part of it, that is compiled by itself.
- **ccache:** a program that keeps the results of earlier compiles and gives them back when nothing changed.
- **Stage:** one of the checks that `07-checks.py` runs, with a log of its own.
- **Coverage:** which lines and branches of a header the tests reach.
- **Memory gate:** the waiting line for memory. A run starts when the machine has enough free memory for it.
- **Landing:** the moment when finished work moves to the main branch, `master`.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/01-run.py' --mode quick` | Runs the quick tests of the library |
| `python3 '96-Local Testing/02-integration.py' --sanitizers` | Compiles every header alone and together, and runs the tests of `01-Core`, the basic number and matrix types, with extra checks for memory errors |
| `python3 '96-Local Testing/07-checks.py' <id>` | Runs the final checks of one piece of planned work, a package. `<id>` is its name, such as `DS01` |
| `python3 '96-Local Testing/07-checks.py' --headers <paths>` | Runs the final checks of the given headers |
| `python3 '96-Local Testing/07-checks.py' --landing` | Runs the checks that are needed just before landing |
| `python3 '96-Local Testing/07-checks.py' --coverage <header>` | Lists the lines and branches of a header that no test reaches |

## Contracts

### Scope

This document covers [`01-run.py`](../01-run.py), which runs the suites, and [`02-integration.py`](../02-integration.py), which runs the integration builds, as parallel jobs bounded by CPUs and memory. It also covers the shared test runner [`_00_cpp_test_runner.py`](../_00_cpp_test_runner.py), the final checks of [`07-checks.py`](../07-checks.py), and the recorded passes of [`_00_records.py`](../_00_records.py).

- **Package:** SUP16 (reason: [decision log](../../00-Guidelines/10-decisions.md), No polling; parallel test runs), with the test builds of SUP25 and the landing run of SUP48. SUP02 keeps the end-of-plan audit.
- **Same Results:** results and failure logs match a sequential run, and the integration compiles go through `ccache` when it is installed.
- **Rule for Testers:** [05-testing.md](../../00-Guidelines/05-testing.md), Layout and Modes.

### `01-run.py`

- **Jobs:** tasks are rounds × sorted suites, as before. Up to `-j` suites run at once (default: logical CPUs, 16 here). Each runs as its own process group, with stdout and stderr merged into a temporary log file. Every suite still caps itself in its own systemd scope ([00-memory-safety.md](00-memory-safety.md)). The runner drops `CP_MEMORY_CAPPED` from its environment, so neither the suites nor the integration build run inside a cgroup of a parent.
- **Memory Admission:** a suite reserves 11/10 of its last recorded peak plus 64 MB, or the main cap (`CP_TEST_MEMORY_MB`, 4096 MB) when unmeasured (user decision 2026-11-09).
  - It starts only when the reservations of the running suites plus its own fit `--memory-mb` (default: MemAvailable at start minus 2048 MB), and its own reservation fits the current MemAvailable.
  - When nothing is running, the next suite always starts.
  - A smaller suite may start past one that does not fit, so a large reservation at the head does not hold back the suites behind it, while a suite rerunning alone keeps the head.
  - A cold run (the first of a mode, or one after `.run-stats.json` is deleted) therefore reserves the whole cap per suite and runs about three suites at once.
  - A reservation is an estimate, not a cgroup: a suite whose peak grew since its last run can exceed it, its own cap still holds it, and MemAvailable is checked at each start.
- **Order:** with `-j` above 1, the longest recorded runtime starts first and unmeasured suites go first of all.
  - With `-j 1`, suites run in task order.
  - `.run-stats.json` (git-ignored, written atomically, malformed content ignored; the main checkout's in every linked worktree, user decision 2026-11-26) keeps `[peak MB, seconds, runs]` per mode and suite, the peak and seconds being the maxima of the last three runs listed after them (user decision 2026-11-24).
  - The runtime is recorded even without systemd scopes, with peak 0 meaning unmeasured.
  - The file affects scheduling and the memory gate's reservations.
  - `CP_RUN_STATS` names another file, which tests use.
  - Since SUP34 the runner merges the records of its passing suites into the file under the memory gate's lock, so two runs in any checkouts of one clone lose neither's records, and two runs of the same suite each add a run to its record (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Memory Admission Gate (SUP33/SUP34)).
  - A run takes at least as long as its longest suite.
- **Equal to a Sequential Run:** a parallel run shows the same as a sequential one:
  - Logs print in task order, each after its `RUN` line; with `-j 1` the running suite streams live.
  - A suite that fails after running beside another reruns alone, so only a failure alone counts. A failure that ran alone is final. A failure beside others thus costs one more run alone, and the later suites it stops lose their progress; a rerun hides only a failure that disappears without parallel load, and a NOTE marks each.
  - Later suites that are still running stop (SIGINT to their groups, SIGKILL after 10 s) and restart after the rerun.
  - The printed rerun is preceded by `NOTE <suite> exited <code> beside other suites; the last lines of that run, then its rerun alone:` and the last 20 lines of the first run, each prefixed `| `.
  - The exit status is the first failing task's, after every earlier task finished; no later task's log is printed.
- **Output:** each suite's stderr is merged into stdout, so redirecting `2>` leaves its FAIL lines in stdout. Suites write to a file, not a terminal, so they print plain lines without in-place progress or colour, as in a redirected sequential run.
- **Interrupts:** SIGINT, SIGTERM and SIGHUP stop every running group together:
  - The suites, or in the last stage the integration build or consistency, each run as its own process group.
  - Their own cleanup runs.
  - A signal is held while a job starts and while jobs stop, until the job is recorded or every group has stopped (SIGKILL included), and is then raised.
  - A signal inherited as ignored stays ignored, so `nohup` still works.
  - A SIGKILL of the runner alone, which it cannot pass on, ends its jobs too: each gets SIGTERM as its parent-death signal (`parent_death()`), and a capped one's supervisor forwards it into its scope, which ends with its command, a process that moved into a session of its own included ([00-memory-safety.md](00-memory-safety.md), Contracts).
  - Of an uncapped job (consistency, or any suite without systemd scopes) only the entry process gets it, so what it started runs on to its own end.
  - A process a suite moved into a session of its own misses the group's SIGINT and lives until its suite exits.
- **Interrupted Runs:** `_00_memory_cap.py` serves this runner in three ways (user decision 2026-10-25):
  - `supervise()` and the reporter that runs each capped command ignore SIGINT themselves, so a capped program's cleanup is not cut short by a SIGKILL 0.25 s after the interrupt, as `subprocess.run` sends.
  - An interrupted pre-flight prints `INTERRUPTED` instead of a FAIL.
  - A second `ensure()` (an imported entry point) prints no second `MEMORY` line.
- **Integration:** runs once after the suites, then consistency, as before; `-j` passes through.

### `02-integration.py`

- **Failures:** a task that failed beside others prints `NOTE <error type> beside other builds; the last lines, then its rerun alone:` and the last 20 lines of the error, each prefixed `| `. It then reruns alone after the pool, in task order. A failure that ran alone is final: later tasks no longer start, and the first such failure in task order is raised. With `-j 1` every task runs in order and stops at the first failure, as before.
- **Compiler Cache:** ccache caches `-c` compiles and `-fsyntax-only` checks, never a one-step compile-and-link (probe with ccache 4.14.1: "Called for linking"). So each linked build compiles every unit with `-c` through `ccache <CXX>` and then links with `<CXX>`; syntax checks also go through ccache. One probe compile checks that ccache works; if it fails, the run prints `SKIP ccache: <reason>` and compiles without it.
- **Build Directory on Disk:** the build directory is a temporary directory under `~/.cache/cp-integration` (`SCRATCH`), and `TMPDIR` names it, so neither the objects nor GCC's temporary assembly files (1.2 GB for the sanitized `07-modint64_cases.cpp`) sit in the RAM-backed `/tmp` against the cap.
  - A command past its limit, or interrupted, is stopped and its descendants killed before it (`timed_run`), so no `cc1plus` runs on outside the reservations, a signal that reaches the integration alone also kills its running commands (`parallel`), and the directory, named with the run's pid, is removed at the end, on SIGTERM or SIGHUP (`build_directory()`), or, after a SIGKILL, by the next run, which removes every directory whose run is gone. ccache's own temporary files (preprocessed text, a few MB a miss) stay in its `temporary_dir` on tmpfs.
  - `-pipe` was measured instead and rejected: the assembler then runs beside the compiler, and the sanitized `07-modint64_cases.cpp` compile peaked at 7,312 MB against 6,225 MB without it (2026-12-19; 6,205 MB in the earlier run that set its reservation).
- **Cache Hits across Runs:** commands run from the build directory, and the generated sources have relative names that depend only on what they contain: one unit per header, named after its path (`02-Data_Structures__01-dsu.cpp`), plus `a.cpp` and `b.cpp`. So their preprocessed text is the same in every run, and adding a header does not rename the others. `CCACHE_NOHASHDIR=1` keeps the per-run directory out of the hash of `-g` builds. Without ccache the commands are the same minus the prefix.
- **Raised Cap:** `02-integration.py` calls `ensure(mb=8192)`, because all its jobs share one scope.
  - With the 4096 MB cap only two linked builds fit at once, and the 412 s of linked builds could not finish within the 116 s of `19-poly`, the longest single task.
  - With 8192 MB, four fit.
  - Its scope's peak reaches the cap in an uncached run, page cache included, which the kernel reclaims: 8,192 MB with no process killed (2026-12-19).
  - Like every capped run, it first waits in the memory gate (`05-testing.md`, Memory Safety) until MemAvailable covers its recorded peak, kept under its `--jobs`, `--sanitizers` and compiler, or the 8192 MB cap while unrecorded.
- **Defaults:** (user decision 2026-10-25)
  - `-j` is the number of logical CPUs: `-j 16` beat `-j 8` on a warm quick run, 892 s against 957 s (2026-10-24).
  - Integration: 8192 MB cap; 512 and 1664 MB reservations, and the measured ones of `SANITIZED` and `WINDOWS` (2026-12-19).

### Tasks of `02-integration.py`

- **Tasks:** each of these checks is one task:
  - a header's syntax check;
  - a multi-TU build and run;
  - a workspace check;
  - the pragma-form compile of all aggregates together on one compiler;
  - a Windows build and run (for a Core full fixture on POSIX headers, today `23-fastio_tester.cpp`, of its header alone, with a NOTE; a fixture's second unit `<stem>_tu.cpp` is built with it here and in the sanitizer build);
  - with `--sanitizers`, a sanitizer build and run of each Core fixture, apart from those of the testers `--sanitized-by NN,...` names, which `07-checks.py` passes for the Core testers it runs in full mode beside it, since those make the same sanitized build themselves.
- **Fixtures Left Out:** a `NOTE` lists the fixtures that `--sanitized-by` leaves out. `SANITIZED_HERE` keeps `09-infint_tester` here, whose tester sanitizes with `INFINT_SCRATCH_HEAP`, so that the arena is sanitized only by this build (user decision 2026-12-24).
- **Weighted Budget:** at most `-j` run at once, inside a weighted budget: a syntax check reserves 512 MB, a linked build 1664 MB.
- **Basis of the Reservations:** those are the measured maxima with a margin: measured one at a time on 2026-10-24, the 179 syntax checks (headers, workspace) peaked at 393 MB and took 313 s in all, at most 3 s each, and the 18 multi-TU and sanitizer builds and runs peaked at 1613 MB (`20-polymini`) and took 412 s in all, at most 116 s (`19-poly`).
- **Larger Reservations:** eight sanitized and four Windows builds reserve more (`SANITIZED` and `WINDOWS`): each compile's scope peak measured alone on 2026-12-19 (GCC 16.2.1, mingw-w64 GCC 16.2.0), with GCC's temporary assembly file in the RAM-backed `/tmp`, which ran 10 to 20% above the compiler's own resident peak, plus about 10%. They stay as upper bounds now that the file is written to disk (Build Directory on Disk), where it is page cache the kernel reclaims; they were not measured again.
- **Reservation of `02-debug_tester`:** the eighth sanitized one, `02-debug_tester`, was measured with the file on disk: 1,380 MB (2026-12-23; reserves 1,792); it is listed for its compile limit too, since it took 183 s beside the others.
- **Measured Peaks:** the other sanitized ones: `07-modint64_cases` 6,205 MB (reserves 6,912), `07-montmodint64_cases` 4,234 (4,736), `07-modint32_cases` 3,530 (3,968), `19-poly_tester` 2,698 (3,072), `20-polymini_tester` 2,477 (2,816), `08-modintmini_tester` 2,381 (2,624), `07-dynmodint64_cases` 1,608 (1,792); Windows: `07-modint64_cases` 3,113 (3,456), `07-montmodint64_cases` 2,048 (2,304), `07-modint32_cases` 1,787 (2,048), `19-poly_tester` 1,739 (1,920).
- **Other Core Compiles:** every other Core compile peaked below 1,300 MB scope or 1,100 MB resident, and the pragma form of every `999-all.hpp` at `-O2` at 1,408 MB resident.
- **Time Limits:** the three static `07-modint` fixtures (`STATIC_MODINT`), which build inverse tables at compile time, get 1800 s per compile in place of the 360 (sanitized) or 600 s (Windows) of the others, since uncached beside the other builds on 2026-12-19 the sanitized 64-bit one passed 900 s (352 s alone) and the Windows one took 610 of 900 s.
- **Limits of Other Sanitized Builds:** the other sanitized builds with a measured reservation get 720 s in place of 360, since `08-modintmini_tester` passed 360 s there (261 s alone) and `19-poly_tester`, `20-polymini_tester`, `07-dynmodint64_cases` and `02-debug_tester` took 257, 248, 192 and 183 s beside the others.
- **Missing Fixtures:** `core_sources()` exits with a FAIL when one of the three static `07-modint` fixtures (`STATIC_MODINT`) is missing, so a renamed fixture cannot drop out of the run unnoticed.
- **Order:** the main thread starts every pending task that fits, the largest reservation first and then the largest source files; light tasks fill whatever budget the heavy ones leave.
- **Size as a Stand-in:** source size is a rough stand-in for build time (the 148-byte wrapper `07-dynmodint32_cases.cpp` compiles for 142 s), and the order affects wall time only: a better one saves little (Benchmarks, Order of the Heavy Builds).
- **Interrupt:** on an interrupt no task starts, and no running task starts its next command.
- **Size of the Budget:** the budget is the cap in force (`CP_MEMORY_CAPPED`: the main, outer or pre-flight cap) minus 512 MB.

### Test Builds

- **`Builder`:** every C++ test build compiles each unit with `-c` through ccache and links with `$CXX` (`_00_cpp_test_runner.py`). A unit in the scratch directory compiles there under its relative name, any other from the tree root, and `CCACHE_NOHASHDIR=1` with `CCACHE_BASEDIR=<tree root>` keep the per-run directory out of the hash, so an unchanged unit hits in every run, shard and scratch copy. A compile that must fail stays a plain command, since ccache stores no failure. A missing or broken ccache prints one `SKIP ccache` and the builds run plain.
- **Concurrent Builds:** `Builder.build_all` compiles a suite's builds at once, and the units of each build too, every unit with an admission of its own of the MB declared for the build (the largest unit's), and `Builder.concurrently` runs its jobs at once, at most one per CPU (`CPUS`), each holding its reserved MB of a budget of the cap in force minus 400 MB.
  - A lone build always starts.
  - A compile declared at `HEAVY_MB` (1,024 MB) or more leaves that budget: it runs through `_00_memory_cap.py --quiet --need <MB>` in a scope of its own, capped at its need plus a quarter of it (at least 512 MB), which the memory gate admits by the declared need, so the heavy compiles of every suite and session fill the machine's measured memory, not one suite's cap (user decision 2026-12-02).
  - While another session waits, a session keeps two of them running or queued, and a tester reserves the memory of its runs only once its builds are done (user decision 2026-12-24; [00-harness-review.md](../../00-Guidelines/13-Plan/Docs/00-harness-review.md), Small Runs and Heavy Compiles).
  - The wrapper is ccache's prefix command (with `--time 0`: `timed_run` times the compile), so a cached unit starts no scope and reserves nothing.
  - Under `CP_TEST_COVERAGE=1` (the instrumented builds of `07-checks.py --coverage`, one measured at 3,181 MB against 2,500 declared) a heavy compile declares 3/2 of its need under a cap of twice its need plus 512 MB, and `ensure()` doubles the main cap, reserves half of it until a run is recorded and keeps a record of its own, and `timed_run(queue=...)` leaves the time a compile waits in the gate out of its limit.
  - A mutant's test, a run with the gate or the scopes off and a build directory whose path holds a space keep every compile inside the cap.
  - A job's printed lines appear together, in job order.
  - The first failure kills the descendants of the running jobs, skips those not started and is raised.
  - In stress mode a job whose peak is unmeasured reserves the whole budget, so those jobs run one at a time (user decision 2026-11-09): every contest suite's builds, and the runs of the nine Core testers that reserve `1 << 40` there, whose builds still compile at once; `07-modint`'s jobs reserve the peaks measured on 2026-12-04 (Benchmarks) and `08-modintmini`'s those of 2026-12-19 (its tester), and `_00_foundation_runner.py` runs everything in order.
  - In a mutant's test (`CP_TEST_FAIL_FAST=1`, set by `04-mutation.py`) `build_all` makes no build: each is made when `timed_run` first runs its output (`ready` for a binary started another way), and the jobs run one at a time in order, so a caught mutant pays for the builds up to its first failing run and a survivor for all of them (user decision 2026-11-17).
- **Units:** a source of a build is a path or a `(path, options)` pair, so one test source gives several units, each compiling the part its `-D<NAME>_PART=k` selects:
  - `07-modint_test_support.hpp` (`TEST_PART`) gives twelve for the static 64-bit type and eight each for the static 32-bit and Montgomery types, and `23-fastio` eleven (SUP48, user decision 2026-12-19).
  - Without the macro the source is one unit with everything, the form `02-integration.py` builds.
  - The state the parts share (the generator, the seed, the check count) is `inline`, and `main` calls the parts in the order the undivided source had, so a seed gives the same inputs and the same checks.
  - Every unit reads the headers again, and the machine slows down under many compiles at once, so a division is kept only where the full mode alone on the machine gets faster: `08-modintmini`, `19-poly` and `20-polymini` got slower and stay whole (Benchmarks, Test Sources Divided into Units).
- **Fewer Configurations:** `sanitized_builds(mode, compiler)` says whether a tester builds its sanitized configurations: not in quick mode, not under the coverage run and not on `g++-14`, where a `NOTE` says so (user decisions 2026-12-20 and 2026-12-24). `covering(variants, tester)` drops the optimized scalar build under the coverage run unless `build_tied(tester)`: a C++ test file of the tester's number, or a test file one includes, names `NDEBUG`, `_GLIBCXX_DEBUG`, `_GLIBCXX_ASSERTIONS` or `__OPTIMIZE__`, or the Python tester runs a check on its optimized binary alone (63 of the 175 testers on 2026-12-24).
- **Result Cache:** `timed_run(cache=True)` remembers a run that exits 0 under the SHA-256 of the binary's digest, its arguments, its input text and the sanitizer options, and answers the same run from that record (`~/.cache/cp-results` or `CP_TEST_CACHE_DIR`, one small file per run, written atomically; one store in 256 deletes the records unused for sixty days; `CP_TEST_CACHE=0` neither reads nor writes, `fresh` runs and writes) (user decisions 2026-12-02).
  - The run ends with one `CACHE <n> runs ...` line.
  - A remembered run still prints its `OVERHALF` line and counts its seconds in its build's `TIMING` line (the record holds them), and its process records no peak or seconds in `.run-stats.json`, nor does `01-run.py` for a suite whose log holds a `CACHE` line: a later run that really runs must not find a reservation measured without the runs.
  - A record another version wrote is run again.
  - A failing run, a death probe and a run without captured text are never stored, and a tester opts in per run, for a binary that reads nothing but its arguments, its input and what `timed_run(reads=...)` adds to the key:
    - The fixture and oracle runs of `07-modint`, the self-test runs of `09-infint`, `19-poly` and `23-fastio`, and since R1 the self-test run of each contest suite (stdin empty) whose include closure `_00_contest_runner.state()` finds reading no clock or `random_device` (`customhash` and `Random` seeds, timing guards; 27 of 161 suites on 2026-12-14) and reading files only through paths an environment variable names, whose contents join the key by SHA-256 (`reads()`), so a fixture's temporary path does not.
  - The scan runs per suite on every run, so a suite that starts reading the clock stops being cached without an edit here.
  - A contest run answered from the cache counts its recorded seconds (`_clock()`).
  - The minis' testers (`10-infintmini`, `11-rational`, `20-polymini`) do not opt in yet.
  - A run opts in only when its verdict depends on nothing outside the key: a clock it only prints (`09-infint`, `19-poly`) and files it writes and reads itself (`23-fastio`) are allowed, and a remembered run prints the times recorded with it.
  - The records are not tied to the tester that reads them, so a tester changed to expect another output compares the remembered output against its new expectation.
  - The digest (`digest()`) is the linked binary without symbols, debug sections, build id and compiler comment (`objcopy --strip-all`), with the path, size and modification time of each shared library the loader resolves for it (`ldd`), so a result ends with an update of `libstdc++` or a sanitizer runtime. An edit that only moves lines or changes comments repeats no run of a build without assertions; a build with assertions holds their line numbers, so only its runs repeat.
  - `Builder` compiles with `-fmacro-prefix-map` for the tree root and for the build directory, so `__FILE__` in an assertion names neither and the digests agree between a checkout, a worktree, a campaign's shards and two runs' build directories. ccache leaves the option's value out of its hash and still hits across copies (`test_real_hits_across_copies_of_the_tree`).
  - The key is the binary, not the assembly digest of `06-compare.py`'s `symbols()` the decision named: that takes a second compile of every unit to assembly (the static 64-bit modint fixture compiles for 186 s), and equal assembly is implied by equal binaries, not the reverse.
- **Build Traces and Order:** under `CP_TEST_TRACE=<file>` `Builder.build` appends one JSON line per linked output: its name from the build directory, its sources, its digest and, when `CP_TEST_TRACE_LINES=<file name>` is set, the lines of that source file its line table holds (`lines_of()`, `objdump --dwarf=decodedline`; empty for a build without `-g`) (user decisions 2026-12-02, for `04-mutation.py`; [00-mutation.md](00-mutation.md), Builds Shared with the Unmutated Header). In a mutant's test `concurrently` runs first the jobs whose third field names an output listed in `CP_TEST_FIRST`, the others in their order.
- **Reservations:** measured peaks (VmHWM sampled each second over the 2026-11-09 baseline, `MEMORY` lines, `getrusage` per compile) plus about 10%. A contest suite reserves 1200 MB per build, 800 MB in quick mode, unless `memory=` declares more (`013-segment_union` 2300, `018-persistentsegmenttree` 2100, `035-subgraph_enumeration` 2000, `013-convolution` 1800, `000-monoids` 1400), and the whole budget in stress mode (Concurrent Builds). A NOTE at 90% of the cap and the failure of a build the cap killed name that parameter. Each Core suite states its own, sanitized and other, in its `concurrently` call.
- **Shared Contest Runner:** `_00_contest_runner.py` replaces the six folder runners; their differences are the parameters of `main`: `oracle`, `extra`, `timeout`, `checked`, `memory`, `native` (an optimized `-march=native` build outside quick mode unless `--configuration` names it, SKIP without FMA; `05-testing.md`, Builds). Every suite compiles with `-Wall -Wextra -Wconversion -Werror`, and `--configuration` selects builds for `04-mutation.py`. `TIMING` adds the longest single command, the limit it ran under and the seconds spent in the oracle callback, so the half-limit rule can be read from a log.
- **Checked Build:** `-O0` in quick mode, so every suite still runs unoptimized in each pre-flight, and `-O1` in full and stress, with the same debug containers and assertions (user decision 2026-11-09).
- **Units of `23-fastio`:** it compiles eleven units per configuration (`FASTIO_PART` 0-10) instead of six. Parts 1-10 hold the integer bases, ten instead of five, so a sanitized unit peaks at 1617 MB instead of 1839 and two to three fit the budget at once. Reservations are per part: parts 0-4, then the rest.
- **Enforcement:** `03-consistency.py` rejects a contest tester without the shared runner, a line that runs the compiler outside `Builder` (`-fsyntax-only` rejection probes and compiler queries apart), and a tester that compiles its builds at once but runs them in order (`_00_foundation_runner.py` apart: its tests take seconds).
- **Quick Bound:** `01-run.py` lists builds over 10 s in quick mode as a NOTE.
- **Over Half a Limit:** every test command runs through `timed_run` (`_00_cpp_test_runner.py`) and prints `OVERHALF <label>: <s> s of its <limit> s limit` when it took over half its limit.
  - A label names the compile's source, the link's output or the run's binary and configuration.
  - `01-run.py` gathers these lines from the suites, a nested tester (`02-debug_compile_tester.py`, echoed by its runner), integration and consistency into its end-of-run NOTE.
  - It relays the last two through a pipe read on a thread, so their output stays in order with stderr when both go to one file, and still prints while an interrupt stops them.

### `07-checks.py`

`07-checks.py <id>` or `--headers PATH...` runs a package's final checks (`05-testing.md`, Package Checks; user decisions 2026-12-02 and 2026-12-12). Its stages are these:

- **What It Reads:** one command derives a package's final checks from its targets and support targets, every library header (`0[1-7]-*/*.hpp`, aggregates `998`/`999` apart) that differs from the merge base with `master` (committed, uncommitted or untracked), and the files that differ from `HEAD`.
- **Tester Stages:** the Python testers of a contest header (`02`–`07`) in quick mode on `g++-14` and one stress round on `g++`, their full modes being stages of the landing run (below); every other target's in full mode on `g++` and on `g++-14` (quick on `g++-14` for a Core full target, user decision 2026-12-12), then one stress round after the `g++` run, whose builds it shares.
- **Coverage and Printing:** per target `<stem> coverage` (`07-checks.py --coverage <target>`, below; no mutation stage since 2026-12-21, [00-mutation.md](00-mutation.md)), after `<stem> printing` (`06-compare.py same --printing` against the newest commit whose header blob the evidence's coverage record covers, [00-compare.md](00-compare.md)) when the target's tokens differ from that base only in printing code and access labels and its Lite form is unchanged (`printing_base()`):
  - A passing comparison skips the coverage stage with a `SKIP` line (user decision 2026-12-20); a failing one prints `NOTE` instead of `FAIL`, and the coverage stage prints `HELD` with the functions that differ while the other stages run: the run ends `HELD`, exit 1, with the command that starts the held stage once the session has found why the code differs (user decision 2026-12-24).
- **Moved Stage:** in the same way `<stem> moved` (`06-compare.py same --moved`) when the header and its Lite form hold the blocks of that commit with the same code and only their order, spacing, labels, or comments changed, and no file of the header's tester did (`moved_base()`): passing, it skips the tester's stages and the coverage stage (user decision 2026-12-23), failing, it holds the coverage stage alike and the tests run.
- **Typename Stage:** `<stem> typename` (`06-compare.py same` against the merge base with `master`) when the header with its Lite form differs from that version only in `class` written as `typename` and in white space (`typename_base()`), which decides the coverage stage alone, as `printing` does (user decision 2026-12-24).
- **Overview Stage:** `<stem> overview` (`09-overview.py check`, [00-layout.md](00-layout.md)) per library header whose document has an Overview, or one stage `every overview` when the template or debug header changed.
- **Migration Stage:** `migration` (`08-migration.py --check`, [00-migration.md](00-migration.md)) for a package id or a changed library file.
- **Extraction Stages:** `05-extraction.py ops` and `testers` filtered to each C++ target, and `ops` alone to each `08-Python` module (its Lite form's 88-line cap, filtered by its path `08-Python/<stem>` so that no C++ row of the same stem matches).
- **Lite Check:** `05-extraction.py lite --check --filter <path>` on each `02`–`08` target row (user decision 2026-12-20).
- **Lite Form Targets:** a Lite form target runs in its header's or module's stages (`header_of`), which cover and cap-check it.
- **Integration Stage:** `02-integration.py` (with `--sanitizers` when a target or changed header lies in `01-Core`, and `--sanitized-by` the Core testers this run takes in full mode).
- **Testers That Include It:** quick mode of every other unchanged tester one of whose C++ files includes a target outside `02`–`07` (a contest target's wait for the landing run) through any chain of headers, or whose Python text (its own or a `_NN_*.py` module's it names) names a header that does, for a source it generates such as an aggregate (33 for `07-modint.hpp`).
- **Changed Testers and Tools:** full mode of every changed tester (its entry, a C++ file of its number or a `_NN_*.py` module of its folder, `edited()` of `_00_inputs.py`; until SUP48 the entry alone) and of every tool tester whose docstring names a changed script (`_00_records.testers_of()`; a changed tool script none names prints `UNNAMED` and fails the run, user decision 2026-12-24).
- **Last Stages:** the workspace check, the validator and its `--braces`; and each `--also NAME=COMMAND`.
- **Side by Side:** at most `--jobs` stages (default 3) run at once, since every tester waits for its memory in the gate itself and the bound only limits the load on the CPUs.
- **Log and Result Line:** each stage writes one log under `~/.cache/cp-checks/<id>/` (`headers-<sha8>` for `--headers`; on disk) and ends with `PASS|FAIL <stage> exit=<code> wall=<s>s compile=<s>s run=<s>s log=<path>`, the last two summed over its `TIMING` lines, followed by each distinct `  OVERHALF ...` line of its log and `  MEMORY peak=<MB>MB`, the largest `MEMORY peak=` it printed; the totals follow, `--only` reruns the stages a regular expression names (exit 1 when it names none) and `--list` prints the commands.
- **Unchanged Files:** before the stages it hashes every file they build or read (the command files, the targets, every library header when integration runs, each Python file's import closure, a tester's same-number files, the headers a tester's text names and every include closure) and prints `HASH <n> files ...`; after them it hashes them again and fails with `FAIL changed during the run: <file>` per changed file, else prints `PASS <n> files unchanged during the run` (user decision 2026-12-12). Files git ignores (build caches, logs) are left out of both hashes.

### `07-checks.py --landing`

The landing run (`05-testing.md`, Landing Run; user decisions 2026-12-24).

- **Stages:** `landing()` derives the stages from the files that differ from `master`, and from `--changed` for files already committed there. A Core or Python header needs nothing here, since its full modes stay in the final checks.
- **Carried Stages:** a stage with a record on the present files (`_00_records.current()`) prints `CARRY`. The record may come from any worktree of the clone but a pull request's, whose code runs only in a sandbox. A SKIP line in it does not count against it, since a machine may lack the hardware, and is printed at the end as a NOTE.
- **Moved Declarations:** for a full mode, a passed `06-compare.py same --moved` counts too, when the evidence covers its base, the tester has not changed, and the command is exactly the one the `moved` stage runs.
- **Proof at a Landing:** `--landed` runs nothing. It compares the records with the files of `HEAD` and names each missing stage; `worktree.py --finish` and `land.py` ask it. `--all` adds the landing stages to the final checks, for `/merge-pr`.

### `07-checks.py --coverage`

`07-checks.py --coverage HEADER [--logs DIR]` is the coverage run (`05-testing.md`, Coverage).

- **Modes:** for a contest header the tester runs in quick mode, and in full mode too when `unexplained()` names a leftover; every other header's runs in full mode alone (`05-testing.md`, Coverage, Quick mode first; Quick and Full Coverage below).
- **Leftovers:** `_00_leftovers.py` decides what an assertion's failure is (`fails()`, from the operands in the order clang counts them) and what the document lists (`cited()`: the line numbers of its newest coverage passage, carried over from the blob it names to the present text, a changed line left out). A document names lines and not outcomes, so on a listed line any one-sided branch counts as listed; the listing still names each.
- **Counts:** the counts of both modes are added up.
- **Builds:** each mode runs the header's testers twice, with `CP_TEST_CACHE=0`, `CCACHE_DISABLE=1`, `CP_TEST_PREFLIGHT=0` and `CP_TEST_COVERAGE=1`, under which a tester builds its checked configuration, its AVX2 and native ones, and the optimized scalar one only where its checks depend on the build (Fewer Configurations), each through a compiler wrapper written into the work directory on every run (`covg++`, `covclang++`) that `CXX` names.
- **Lines:** lines from `g++ --coverage -Wno-error`, at `-O1` where the tester asks for `-O2` or `-O3`, as the branch builds are (the listings are the same), read by the `gcov` of the same version (`-b -c --json-format`), restricted to the header's own path.
- **Warnings of the Line Builds:** `-Wno-error`, since out-of-line copies of libstdc++'s debug-mode functions raise false `-Wuninitialized` warnings and the tester's own builds gate warnings.
- **Bodies without a Counter:** `UNEMITTED` lists the function bodies `bodies()` finds with no counter, requires-expressions apart: an inline function no test calls, a template or member none instantiates, or one that runs only in constant evaluation. `-fkeep-inline-functions` would give the first a counter; it is left out since it made one build over eighty times slower (Benchmarks), and all it adds to the two lists together is an uncalled member written `= default`, six lines of the library, user decision 2026-12-25.
- **Branches:** branches from `clang++ -O1 -fprofile-instr-generate -fcoverage-mapping` (the wrapper drops `-Werror`, `-g` and sanitizers, maps `-O2`/`-O3` to `-O1` and answers `-dumpversion` as `g++` does, so a tester's version probe keeps working), merged by `llvm-profdata` and read by `llvm-cov export` of clang's version, each branch's counts summed over a function's instantiations within a binary and the largest taken across binaries.
- **Shared Ranges:** the regions one function has at one source range (the operands of an assertion, the uses of a macro) stay apart, each listed with its place `(j of n here)` (`regions()`; follow-up 1 on SUP48).
- **Fallback for Branches:** a tester clang cannot build for a reason other than a syntax probe it expects prints `SKIP branches clang++ ...` with the failing compile's lines, and gcov's arcs stand in, marked as such; one killed at the memory cap fails the stage.
- **Tool Versions:** the tool versions are checked against their compilers' (`version()`), so a toolchain update that splits them fails loudly.
- **Python Modules:** a Python module's run uses `python3 -m trace --count --missing --file <counts>` on its testers under CPython, `--file` summing their counts.
- **Lite Forms:** a Lite form's lines are listed in its header's run beside the header's.
- **Listing:** the listing (`COVERAGE`, `COMMAND`, `LINES`, `BRANCHES` lines with one indented row per unreached line or one-sided branch) goes to the stage log and `<logs>/coverage-<stem>.txt`; a failed build or run fails the stage.

### Recorded Passes

`_00_records.py` keeps them (`05-testing.md`, Recorded Passes; user decision 2026-12-24).

- **Store:** the store is `.claude/hooks/.state/passes` of each checkout (git-ignored), one file per command, replaced by the next run of that command, so that a failure removes an older pass. Between worktrees the newest run on the same files and tools decides (`current()`). When `worktree.py` removes a worktree, its records move to the main checkout (`keep()`), since a later landing there may rest on them; a pull request's do not.
- **Files of a Tool Tester:** for a tool tester the files are its own, the scripts its docstring names, whatever these load by import or by path, and the data files they name. The records of the project that every landing adds to (`LOGS`: the plan, the finish log, the source list) are left out, since a test on the real ones reads live state. So are Markdown documents, library headers and `.vscode/settings.json`, which `04-dependencies`, `06-site`, `14-search`, `18-compare` and `25-overview` also read from the real tree: a change there does not start them again.
- **Key and Record:** a record's key is the script, the arguments, `CXX`, and the `CP_*` settings that choose what is tested. The record holds the blob of every file the run reads, the tree id of the checkout with the names of its untracked files (the validator checks some rules on tracked files alone), the versions of the compilers and interpreters (and, for `02-integration.py`, `06-compare.py` and `07-checks.py`, of the linkers, the coverage readers and wine), the SKIP lines, and its `FORMAT`. Raising that number makes every older record count for nothing.
- **Refusals:** `refusal()` compares the files a library tester reads, and for any other script the whole tree. A run with a SKIP line is never refused, nor are benchmarks and `06-compare.py`.

### Tool Testers

- **Command Line:** `_00_tool_tests.py` gives all 25 one command line: the modes, `--seed`, `--rounds` where the tester has rounds, and `-k TEXT`, repeated for more.
- **No Test Chosen:** a run whose `-k` chooses no test of the mode prints a SKIP and does not count as a pass of the changed part.

### Choices of SUP25

These were made while the user was away or as the smallest reading of the brief, and confirmed by the user 2026-11-22.

- **Default Contest Limit:** 720 s per command, with no per-suite raises: on a cold full run on g++ under a 180 s limit, the longest command of 57 of 478 builds passed 90 s and 17 passed 180 s (33 and 5 of them compiles; g++-14 alike), and a build's time under load is not its time alone. A hang takes longer to fail; a limit is a hang detector, so `TIMING` reports the longest command against it.
- **Raised Limits:** limits are raised for measured load (`05-testing.md`, Layout and Modes), since up to 48 processes share 16 threads, each from a cold full run on g++ and g++-14:
  - `035-subgraph_enumeration` 2400 s (its ASan run passed 720 s).
  - `018-editdistance` 1200 s (586 s) and a reused DP table (ASan alone 126 s to 108 s).
  - `007-lca` 1000 s (416 s).
  - The compile limits of `09-infint`, `10-infintmini`, `11-rational`, `19-poly` and `20-polymini` 1200 s (`19-poly`'s sanitized compile passed 400 s, about 100 s alone).
  - `02-integration.py`'s commands 360 s (`19-poly_tester-0.o` 93 s and `20-polymini_tester-0.o` 90 s of 180).
  - Every `07-modint` command 600 s (207 s of 300 on g++-14).
  - `013-segment_union` and `011-functionalgraph` 1500 s (601 and 685 s in the stress round beside the other suites).
  - `009-bridges_articulation` 1500 s (its ASan stress run, split into four parts beside other sessions, took 704 s in all).
- **Warnings Are Errors:** no suite keeps a `-Wno-error=`. 21 suites had one, from 14 headers: names used only in an `assert` once `-DNDEBUG` removes it gained `[[maybe_unused]]`, and `001-point.hpp` (`/=` under UBSan) and `006-segmentedsieve.hpp` (a chained assignment through `lll`) were rewritten with the same result (user decision 2026-11-10). Two tester constructs that made g++ 16 raise `array-bounds` and `stringop-overflow` inside libstdc++ were rephrased. All 21 suites compile with no warning in the optimized, `-O0` checked, `-O1` checked and ASan-UBSan builds on both compilers.
- **`-Wshadow`:** it stays a per-suite `extra` where a suite had it; the brief's flags are the required floor.
- **Optional Cache:** ccache is optional (`TOOLS`, `/setup-check`), and `base_dir` is set so scratch and shard copies hit.
- **Rejection Probes:** they stay plain `-fsyntax-only` commands, since ccache stores no failing compile.
- **Oracle Callbacks:** a build a callback makes counts as that build's run time, and `oracle=` reports it.
- **Benchmark Drivers:** they do not go through `Builder`: they time their own builds at fixed flags.
- **Mutation Retest Width:** a timed-out mutant retests beside others, each with its own CPU cores at the same limit, instead of alone: about 300 s of a 725 s `001-dsu` campaign was alone-retests. `full-rest` and `--configuration` let the last mutation stage run only the configurations the earlier stages did not; a Core tester has no build option and keeps quick then full.
- **Retries of `06-site_tester`:** it retries a strict build lost to a network failure, then reports SKIP ([00-site.md](<../../98-Team Notebook/Docs/00-site.md>), Feature-to-Test Map).
- **Core Dumps:** Capped runs set `RLIMIT_CORE=1`, which skips the piped `core_pattern`: a crashing process otherwise spends 0.1 to 0.2 s in `systemd-coredump` (median of 5, idle, 1 and 100 MB resident) against 0.001 s, and a limit of 0 does not skip the pipe.
- **Foundation Suites:** `01-template` and `02-debug` run their tests in order: a few seconds in all.

### What Each Build Catches

SUP48 (2026-12-24) read the failures each build of a tester had caught in the records kept until then: 1,639 session transcripts and 2,725 stage logs of `~/.cache/cp-checks`. Most `FAIL` lines there are time limits, memory kills or a defect every build shows; the table lists what one build alone showed. A build stays while its row names a failure or a class of defect no other build can show (user decisions 2026-12-24).

| Build | Caught by it alone | Kept |
|---|---|---|
| Checked (debug containers or assertions; `-O0` in quick) | Debug-iterator errors (`07-Strings/016-string_matching`, `06-Miscellaneous/007-permutation`), a warning only `-O0` gives (`03-Geometry/003-polygon`), assertion failures on valid input (`04-Graphs/029-planar_graph`), every precondition probe | Everywhere |
| Optimized (`-O2 -DNDEBUG`) | Warnings only `-O2` gives, a failure of `03-Geometry/005-closestpair` in stress mode | Everywhere but in the coverage run of a tester whose checks do not depend on the build: of eleven kept coverage runs, ten reached no line more with it, and the eleventh, an interrupted run, one |
| Optimized AVX2 (Core) | Wrong results of `07-modint`'s dynamic 32-bit and static 32- and 64-bit types | Everywhere |
| Optimized native (contest) | Floating-point contraction in `05-Mathematics/002-search_algorithms` | Where a suite asks for it |
| Sanitized (ASan, UBSan) | A null pointer passed to `memcpy` (`23-fastio`), a signed overflow (`04-Graphs/003-toposort`), a use after free (`ConsecutivePairs`), a `memcpy` past InfInt's bounds | Full and stress mode on `g++`; not on `g++-14` |
| `g++-14` (the floor) | Compiler messages of its optimized build: an array subscript in `06-Miscellaneous/059-permutation_orders`, a variable set but unused in `07-modint`'s dynamic Montgomery type, two more whose text is lost (`05-Mathematics/016-linear_algebra`, `04-Graphs/006-mst`) | Optimized and checked builds. Dropping the sanitized ones leaves one risk: a memory error only GCC 14's code has |
| Checked AVX2 of `07-modint` | One failed compile, its cause not recorded | Only for `DynModInt`, whose `batchSqrt` holds the one assertion with an AVX2 form and two of its precondition probes |
| Coverage with `g++` and `gcov` | The lines no test reaches | The coverage run |
| Coverage with `clang++` and `llvm-cov` | The branches no test takes; a declaration clang reads as a function (`02-Data Structures/022-convexhulltrick`) | The coverage run |
| Integration: one header alone, aggregates, two units | Header and linkage defects no tester builds for | Every run |
| Integration: Windows | `sys/mman.h` in the fast I/O header, an invalid free in `03-barrett`'s fixture | Every run |
| Integration: sanitized Core fixtures | Nothing but memory and time limits | Only for a fixture whose tester does not sanitize the same build in the same run |
| Mutants | Untested boundaries, no wrong answer (`05-testing.md`, Mutation Testing) | Only when the user asks |

## Results

### Which Testers Write to a Fixed Path (2026-10-24)

The concurrency audit (2026-10-24) checked all 158 discovered testers and their runners and tools. None writes, deletes or locks a fixed path: every build or fixture directory comes from `tempfile`, `mkdtemp` or a uuid. The 01-Core testers run with `cwd=/tmp`, but every output is absolute. The audit found timing risks under load instead, and the rerun alone covers both:

- `00-Tools/01-contest_tester.py`, whose fixtures run under short timeouts.
- Contest commands near a limit: they now run under the limits in Contracts (Choices of SUP25), and `01-run.py` lists any command over half its limit.

## Feature-to-Test Map

The tester is [`00-Tools/05-runner_tester.py`](../00-Tools/05-runner_tester.py). It uses fake suites that sleep and record their intervals, environment and exit codes. Its oracles are the expected log, rebuilt from the suite parameters, and interval overlaps; it never measures speedups.

| Feature | Test |
|---|---|
| Task-order output, byte-identical at `-j 1` and `-j 4`, cold and with learned stats | `test_order_identity`, `test_random_runs` |
| `-j 1` keeps task order when the stats rank a later suite first | `test_warm_sequential_order` |
| First failure's status, logs up to it, later tasks never start | `test_first_failure_status`, `test_earlier_failure_wins` |
| Rerun alone, NOTE block with the first run's tail, later running task stopped and restarted after the rerun, without a NOTE when the stop lands after it wrote its result | `test_retry_alone`, `test_first_failure_status`, `test_stopped_after_finishing`, `test_random_runs` |
| A failure that ran alone is not rerun | `test_alone_failure_final` |
| At most `-j` suites | `test_jobs_bound`, `test_random_runs` |
| Memory admission from learned peaks at the exact budget boundary | `test_memory_admission` |
| A smaller suite starts past one that does not fit | `test_smaller_suite_passes_one_that_does_not_fit` |
| Builds of a suite at once within the cap, output in job order, the first failure stops the rest | `test_concurrently_runs_together_in_job_order`, `test_concurrently_holds_the_cap`, `test_concurrently_stops_at_the_first_failure` |
| A tester that compiles outside `Builder` or skips the contest runner | `test_bypasses` |
| A tester that compiles its builds at once and runs them in order | `test_runs_in_order` |
| The contest checked build is unoptimized in quick mode only | `test_contest_runner_checked_level` |
| Unmeasured suites reserve the cap | `test_unmeasured_reservation`, `test_random_runs` |
| Malformed or missing stats and infinite numbers in them tolerated, a finite record afterwards | `test_stats_tolerance` |
| Records merged with another writer's under the gate's lock, only changed keys written (SUP34); no record for a suite whose log holds a `CACHE` line | `test_stats_merged`, `test_stats_cached_left_out` |
| Stress rounds and seeds, `CP_TEST_MODE`, `CP_MEMORY_CAPPED` removed | `test_stress_seeds_env` |
| Discovery, `_compile_` exclusion, quick filter, `--filter` | `test_quick_discovery` |
| `--filter` implies `--no-integration` | `test_filter_skips_integration` |
| SIGINT stops every suite and runs its cleanup | `test_sigint_stops` |
| SIGTERM stops the integration stage (its own group) and its cleanup runs | `test_integration_stage_stopped` |
| A signal that lands as the integration stage starts stops it, its cleanup run, before the runner exits | `test_signal_held_as_a_stage_starts` |
| `parent_death()`: the signal at once when the parent died between the fork and `prctl`, also under a handler inherited from it; an ignored one stays ignored | `test_parent_death_after_the_fork` |
| A SIGKILL of the runner alone ends its suites, a capped one with its scope (explicit SKIP without systemd scopes), and the integration stage | `test_runner_killed` |
| A second signal during a stop still ends in SIGKILL for suites that ignore SIGINT | `test_second_signal_still_kills` |
| A signal held during the stop for a rerun is raised afterwards, and the rerun never starts | `test_signal_held_during_restart_stop` |
| SIGHUP inherited as ignored (`nohup`) stays ignored | `test_nohup_keeps_sighup_ignored` |
| Real capped suites (`ensure()`): pre-flight under the runner, peaks learned from real `MEMORY` lines; SIGTERM lets a 1 s cleanup finish in each scope (explicit SKIP without systemd scopes) | `test_real_scope` |
| `supervise()` forwards SIGTERM and SIGHUP sent to the supervisor pid alone to the capped child in a real scope: the child's own status is returned and its pid is gone; `systemd-run --scope` execs the scope's reporter, so the capped child is the supervisor's grandchild (explicit SKIP without systemd scopes) | `test_forward_sigterm`, `test_forward_sighup` |
| The same for the pre-flight quick run, whose failure skips the full run | `test_forward_preflight` |
| The same through the ad-hoc CLI (`_00_memory_cap.py -- <command>`): the command's status is returned, and neither the reporter nor the command is left behind | `test_forward_cli` |
| A supervisor killed by SIGKILL (a caller's subprocess timeout) still ends its whole scope, reporter, entry point or CLI command and grandchild, through the parent-death signal and `lead()` | `test_supervisor_death_ends_scope` |
| SIGHUP inherited as ignored (`nohup`) is not forwarded, and the child finishes normally | `test_forward_nohup_keeps_sighup_ignored` |
| `forwarding()` restores the previous SIGTERM and SIGHUP handlers and captures piped output | `test_forwarding_restores_handlers` |
| `parallel()`: weight budget, oversized task alone, command lists in order with timeouts | `test_parallel_budget` |
| `parallel()`: light tasks fill the budget beside heavy ones | `test_parallel_fills_budget` |
| `parallel()`: nothing starts after an interrupt | `test_parallel_interrupt` |
| `parallel()`: the exact budget boundary | `test_parallel_budget_boundary` |
| `parallel()`: a final failure stops later tasks only; an earlier task still runs and its failure is raised | `test_parallel_final_failure_order`, `test_parallel_sequential` |
| `parallel()`: rerun alone with its NOTE, earlier failure raised, `-j 1` sequential with `TimeoutExpired` and `OSError` | `test_parallel_rerun_alone`, `test_parallel_first_failure`, `test_parallel_sequential` |
| `main()` on a small fake repository with real compiles: split `-c` plus link, ccache only for `-c` and `-fsyntax-only`, `CCACHE_NOHASHDIR`, units named by header path, budget from `CP_MEMORY_CAPPED`, every compile but the ccache probe in the build directory under `SCRATCH` with `TMPDIR` naming it, which is removed afterwards, broken ccache probed once then bypassed, no ccache; `core_sources()` finds case fixtures of any prefix and exits on a missing static fixture, and every measured reservation names a real fixture, exceeds `HEAVY` and fits the budget; a second unit `<stem>_tu.cpp` compiled and linked, and a fixture on POSIX headers replaced by its header alone, with its NOTE, in the Windows build | `test_main_builds` |
| `build_directory()`: named with the pid under `SCRATCH`, removed on SIGTERM (exit 143) with the handler restored, a dead run's directory removed and a live run's kept | `test_build_directory` |
| `timed_run` without a queue: past the limit the command's descendants die with it, the output so far comes with the timeout, `input` reaches the command | `test_timed_run_kills_descendants` |
| `Builder`: every unit compiled with `-c` (a generated one under its relative name where it lives, a tree one from the root), `CCACHE_NOHASHDIR` and `CCACHE_BASEDIR` on every compile, one probe, the link without ccache | `test_units_through_ccache_link_not` |
| `Builder` in a mutant's test (`CP_TEST_FAIL_FAST=1`): `build_all` makes no build, each is made when `timed_run` or `ready` first meets its output and counts as that job's compile time, jobs run in order and the build after the first failure is never made; without the switch every build is made up front | `test_fail_fast_builds_when_first_run` |
| `Builder`: a real ccache hit for a shard copy of the tree, a miss for a changed header | `test_real_hits_across_copies_of_the_tree` |
| `Builder`: a failure raises the caller's exception with the command and its output; a timeout is a failure; a missing or broken ccache reported once, then plain builds | `test_failure_reports_command_and_output`, `test_timeout_is_a_failure`, `test_fallback_reported_once` |
| Heavy compiles of one session standing back for another; a tester's runs reserved after its builds, its whole need deciding its place | `test_gate_builds_decide`, `test_gate_builds_stand_back`, `test_gate_whole_decide`, `test_gate_builds_first`, `test_gate_runs_later`, `test_gate_runs_later_e2e`, `test_gate_runs_count_once`, `test_gate_queued` |
| `Builder`: the units of a build compile at once, each with its options, admission and label `unit k of n` | `test_build_units_at_once` |
| `sanitized_builds`, `build_tied` and `covering` by mode, compiler and coverage run; the contest runner's configurations under each | `test_builds_by_run`, `test_contest_runner_configurations` |
| `02-integration.py --sanitized-by`: the named testers' fixtures left out, those of `SANITIZED_HERE` kept; `07-checks.py` passes the Core testers it runs in full mode | `test_main_builds`; `00-Tools/21-checks_tester.py`: `test_stages` |
| The landing run: its stages from a fake tree, `CARRY`, `MISSING` and `UNNAMED`, a record of another content, compiler, or worktree, a `moved` proof in place of a full mode, `--changed`, `--all` | `00-Tools/21-checks_tester.py`: `test_landing_stages`, `test_landing_run`, `test_landing_moved`; refused landings: `10-merge_tester.py` `test_finish_unproved`, `23-land_tester.py` `test_landing_run` |
| `class` written as `typename` alone skips coverage after an identical comparison | `00-Tools/21-checks_tester.py`: `test_typename_base`, `test_stages`; `/merge-pr`: `10-merge_tester.py` |
| Recorded passes: what the key and the record hold, the files a tool tester's record covers (`test_files_of_tools`), none after a change during the run, a failure replacing a pass, SKIP lines; the refusals and `--again` | `00-Tools/21-checks_tester.py`: `test_record`, `test_refusal`; through the hook: `12-hooks_tester.py` `test_repeats` |
| Every tool script stands in the docstring of the tester that covers it, and an unnamed one is reported | `00-Tools/21-checks_tester.py`: `test_tools_named` |
| `-k`, the modes, the seed, and the exit status of the tool testers' shared command line | `ToolTests.test_tool_tests` |
| Quick coverage first: quick alone for an assertion's failure and for what the document lists with a reason, full mode too for a line, a body without a counter, or an operand of an assertion; the document's line numbers carried over to the present blob | `00-Tools/21-checks_tester.py`: `test_coverage_quick`, `test_fails` (against what clang counts at real assertions), `test_cited` |
| Coverage regions that share a source range | `00-Tools/21-checks_tester.py`: `test_regions`, `test_coverage_shared_range` |
| `$CXX` read with `shlex.split`, `g++` when unset or blank | `test_compiler_command_splits` |
| `build_all`: every build at once up to `CPUS`, fewer within the cap, the first failure in build order raised | `test_build_all_at_once`, `test_build_all_within_the_cap`, `test_build_all_first_failure_in_order` |
| A compile declared at `HEAVY_MB` or more: in a scope of its own behind the memory gate, directly and as ccache's prefix command, with the gate's queue left out of its limit; inside the cap in a mutant's test, with the gate off and for a build directory with a space; `_00_memory_cap.py --quiet` (no `MEMORY` line, a kill at the cap still reported) | `test_build_outside_the_cap`, `test_timed_run_leaves_out_the_queue`, `test_gate_cli_need` |
| Result cache: a hit for the same code, arguments, input and sanitizer options whatever the debug information and directory; a miss for other code, another argument, input or sanitizer option, a changed shared library, a run without captured text and a failing run; `CP_TEST_CACHE=0` and `fresh`; a record another version wrote (five malformed forms) run again; a remembered run's `OVERHALF` line, its seconds in `Builder.report` and no peak for the supervisor; no `objcopy`; the sixty-day cleanup; objects deleted after the link | `test_result_cache`; no stats for a run that took cached results: `test_stats_cached_left_out` (`01-run.py`), `test_supervise_records` (a tester run by hand) |
| Build traces (`CP_TEST_TRACE`, `CP_TEST_TRACE_LINES`), `lines_of`, equal digests in another tree and build directory although the code prints `__FILE__`, the order of a mutant's jobs under `CP_TEST_FIRST` | `test_trace_and_first`; with real mewt `00-Tools/11-mutation_tester.py`: `test_e2e_identical_binaries` |
| `07-checks.py`: targets of a package with support targets, changed headers against the merge base, Core full detection, the stages derived from a fake tree (a contest target's tester in quick mode on `g++-14` and stress, every other target's on both compilers and stress after, quick `g++-14` for a Core full target, coverage per target and no mutation stage, the printing stage before coverage when the tokens change only in printing against the commit the records cover, on master too (`printing_base()`), the moved stage before the tester and coverage stages and not beside a changed tester file (`moved_base()`), extraction and its `lite` check per `02`–`08` row, integration with and without `--sanitizers`, testers that include a target or name in their Python text a header that does, changed testers and tool testers by docstring, `--also`, duplicate names), the run (job bound, a stage after the one it waits for, a stage skipped when its printing or moved stage passed and held when it failed, with the functions that differ and the command that starts it, one log and line per stage, seconds summed from `TIMING` lines, a failing stage beside passing ones, the stage's environment) `OVERHALF` and `MEMORY` lines after each stage line), the hash check (a file changed during the run fails naming it), a Lite form target in its header's or module's stages, a module's cap filtered by its path, ignored files out of the hash check, the coverage run on fixtures (lines and branches with their commands, a Lite form's lines in its header's run, unused inline bodies as `UNEMITTED`, a `-Werror` debug-container build, a clang-only failure as SKIP with gcov arcs, a failing build, a Python module through `trace`), the function bodies `bodies()` finds (requires-expressions apart, braced initializers, trailing requires-clauses, literals and comments) and the command line (`--list` with `--only` and `--also`, `--headers`, an `--only` that names no stage, a bad `--jobs`) | `00-Tools/21-checks_tester.py`: `test_targets`, `test_core_full`, `test_changed`, `test_stages`, `test_edited`, `test_printing_base`, `test_moved_base`, `test_run`, `test_run_printing`, `test_hash`, `test_coverage_cpp`, `test_bodies`, `test_coverage_level`, `test_coverage_killed`, `test_coverage_werror`, `test_coverage_unused`, `test_coverage_clang_only`, `test_coverage_failure`, `test_coverage_python`, `test_cli` |
| SIGINT during `build_all` or `concurrently`, to the process alone or twice to its group (Ctrl-C): the running commands die, no queued build or job starts one, `KeyboardInterrupt` ends the process within 5 s | `test_interrupt_stops_builds_and_jobs` |
| `TIMING` lines: a nested build counts as compile time, not run time | `test_report_counts_builds_as_compile` |
| `over_half` and `OVERHALF` lines; `01-run.py` NOTEs for quick builds over 10 s (full and stress too, from a real pre-flight, once per build and command across stress rounds, its `OVERHALF` lines labelled `pre-flight quick`) and for commands over half their limit, the integration stage's included | `test_over_half`, `test_quick_bound_note`, `test_problems_note`, `test_integration_over_half` |
| The pre-flight's `PREFLIGHT` line carries its `TIMING` and labelled `OVERHALF` lines | `test_preflight_echoes_timing` |
| Shared contest runner: parameters (`extra`, `timeout`, checked-build defines, assertion probes), `TIMING` per build, `--configuration` selection and its usage error, `native` (full adds it or prints SKIP, quick only when asked, a usage error when the suite does not ask for it), no `ASan-UBSan` build under the coverage run (`CP_TEST_COVERAGE=1`), `-Werror` on every suite | `test_contest_runner_parameters`, `test_contest_runner_configurations`, `test_contest_runner_warnings_are_errors` |
| The ad-hoc CLI's time limit: `entry()`, a command naming no entry point killed after `TIME_LIMIT` with its background child, status 124 and the FAIL line; `--time N`, `--time 0` and an entry point unlimited; `--time` validation | `test_gate_cli_time`, `test_gate_cli_need` |
| `ensure()` under `CP_TEST_COVERAGE=1`: twice the cap unless `CP_TEST_MEMORY_MB`, no key; a heavy compile's launcher with `--time 0` and its coverage scaling | `test_gate_supervise_and_ensure_need`, `test_gated_coverage` |
| Result cache `reads`: joins the key, none keeps the old key; contest `state()` (clock, `random_device`, unnamed file reads through the include closure) and `reads()` (content hash of a named file) | `test_result_key_reads`, `test_contest_cache_state` |
| `_00_memory_cap`: capped processes write no core dumps; a tester on the shared runner honours `CP_TEST_MODE` | `test_capped_process_skips_core_dumps`, `test_memory_cap_sees_the_shared_runner` |

## Commands and Results

| Run | Result |
|---|---|
| 2026-12-26: `07-checks.py --landing` (SUP48), other sessions' jobs beside it | all 25 tool testers passed whole, five at a time in 2,769 s |
| 2026-12-26: the same after fixes | 11 and then 4 of them ran again and the others carried |
| 2026-12-26, 06:05 to 06:26: the same after the rebase onto SUP47 | 18 ran again, four at a time in 1,228 s, and all passed |
| 2026-12-26: `15-harness_tester.py` | failed once, 0.05 s over a time bound of 8 s on a loaded machine, and passed on each later run |
| 2026-12-26: each tool tester with `--mode full` in the sandbox of `/merge-pr` | 24 pass there. `13-grab_tester.py` was stopped after 29 minutes at its first test of the whole library: `10-grab.py` keeps its index in the main checkout, which the sandbox hides, so the tester built it anew. Since 2026-12-26 the sandbox gives it that index, and the tester passes there in 411 s (SUP19) |

```bash
python3 '96-Local Testing/07-checks.py' --landing
```

### Runs of 2026-12-23 and 2026-12-24 (SUP16 Follow-up 1)

- With seed 1, every run exiting 0, `g++` 16.2.1, the same machine: `00-Tools/05-runner_tester.py --mode full` on `g++` (246 s, peak 559 MB) and `CXX=g++-14` (264 s, 514 MB) and `--mode stress` (253 s, 551 MB), 131 tests each, beside each other; `01-run.py --mode quick --filter '02-Data Structures/00'`, 10 suites; `02-integration.py --sanitizers` in 1,333 s (peak 6,764 MB; started just before the handler reset below).
- Every tool suite in quick mode passes but `06-site_tester.py`, whose two failures on Python-Markdown 3.11.4 are follow-ups on SUP08.
- With the parent-death signal taken out of a copy of `01-run.py`, `test_runner_killed` fails for the suites and for the integration stage; with the handler reset taken out of `parent_death()`, `test_parent_death_after_the_fork` fails.
- One `g++-14` run before failed `test_supervisor_death_ends_scope`: `/proc/<pid>/stat` can show a process being reaped as `X` after `Z` (103 reads over 13,915 killed children), which the tests' `alive()` counted as running; it now excludes both, as `01-contest_tester.py` and `17-reap_tester.py` do.

### Runs of 2026-12-20 (SUP48 Follow-up 1)

SUP48 follow-up 1 (2026-12-20, master `a63976c` with the uncommitted change, after its review): `python3 '96-Local Testing/07-checks.py' SUP48` with two `--also` lanes, `07-checks.py --coverage` of `01-Core/03-barrett.hpp` and of `02-Data Structures/004-sparsetable.hpp` (no sanitized build in either: Barrett's optimized and checked builds scalar and AVX2, the sparse table's optimized and checked, 112 s and 84 s): 25 of 27 stages passed in 1,933 s of wall time (stages together 4,608 s, compile 3,002 s), the 260 hashed files unchanged; `08-plan whole` (`test_gaps_facts_room`, follow-up on SUP44) and `10-merge whole` (`test_sync_packages_conflict`, follow-up on SUP47) failed identically on a clean checkout of `a63976c`.

### Runs of 2026-12-19 (SUP25 Follow-ups 1 and 2)

Runs of 2026-12-19 (SUP25 follow-up 1 review and follow-up 2; `02-integration.py --sanitizers`, `g++` 16.2.1, mingw-w64 16.2.0, `-j 16`, another session testing beside it):

- Uncached (`CCACHE_DISABLE=1`), with the build directory on disk and the 1800 and 720 s limits: exit 0 in 1,553 s with no rerun, no command over half its limit and no process killed (peak 8,192 MB, page cache included).
- After follow-up 2's two reviews (`timed_run` killing a timed-out command's descendants, the pid-named build directory and the stop on SIGTERM):
  - `02-integration.py --sanitizers` exit 0 in 1,213 s with no rerun, no command over half its limit and no process killed (peak 7,078 MB; compiles partly cached, since another session's uncommitted `08-modintmini.hpp` changed what they include), nothing left under `~/.cache/cp-integration`.
  - `00-Tools/05-runner_tester.py --mode full` 121 tests OK on `g++` (129 s) and `CXX=g++-14` (130 s).
  - Earlier that day `test_gate_deadline` and `test_gate_state_file` failed once beside an uncached integration run (SUP33's follow-up on those tests).
  - `01-run.py --mode quick` by folder passed but for `06-site` (SUP08's follow-up), `20-polymini`, `10-merge` and `21-checks`, which failed on other sessions' uncommitted work in the same checkout.

## Benchmarks

### Shared Builder and Cache (2026-11-10)

Runs of 2026-11-10 (SUP25). Machine: i9-11900H, 8 cores / 16 threads, 31 GB RAM, GCC 16.2.1, GCC 14.4.1, ccache 4.14.1, `-j 16`. Before is `2346cad` with three whole-library fixes as patches (the `02-online_tester` `_11_search.py` fixture, `04-dependencies_tester` `cycle_nodes` and the `06-site_tester` retry), measured 2026-11-09, with no suite cached and a 180 s contest limit. Cold means the cache was emptied before that command, warm means the same command again. Seconds of wall time, one sample each, every run exiting 0.

| Command | Before | After, cold | After, warm |
|---|---|---|---|
| `01-run.py --mode quick` | 1036.3 | 872.7 | 140.6 |
| `01-run.py --mode full` | 10512.4 | 3996.3 | 1712.6 |
| `CXX=g++-14 01-run.py --mode full` | not measured | 3602.7 (no g++-14 entries in the cache) | |
| `02-Data Structures/001-dsu_tester.py` quick | 8.9 | 4.9 | 2.1 |
| same, full | 45.7 | 24.8 | 19.1 |
| same, `CXX=g++-14` full | 38.8 | 19.1 | 12.0 |
| same, stress | 132.7 | 82.3 | 71.4 |
| `01-Core/08-modintmini_tester.py` quick | 38.6 | 17.2 | 2.9 |
| same, full | 101.1 | 42.5 | 6.4 |
| same, `CXX=g++-14` full | 117.2 | 47.9 | 7.8 |
| same, stress | 105.0 | 47.4 | 11.0 |
| `05-extraction.py testers --mode full` | 1174.9 | 673.7 | 125.6 |
| `01-run.py --mode stress --rounds 1` | not measured | 8517 (stopped at `07-Strings/008-palindrome_queries`, below) | |
| `03-consistency.py`, idle | 7.1 | 4.4, 4.4, 4.4 (three runs; JSON byte-identical to the unmemoized validator; the working tree's `strip_cpp` equal to `2346cad`'s on 301,289 texts: the tree's C++ files, the `04-dependencies_tester` fixture strings and 300,000 random ones, 0 differences, 2026-11-10) | |

- **Reruns:** None in the cold, warm or g++-14 runs: no suite failed beside others.
- **Over Half a Limit:** The cold runs listed five compiles over half their limit: on g++ `19-poly_tester-0.o` (93 of 180 s) and `20-polymini_tester-0.o` (90 of 180 s) in `02-integration.py`, and on g++-14 three `07-modint` sanitized compiles (167, 206, 207 of 300 s). Those limits are now 360 s and 600 s, and no other command, run or compile, passed half its limit.
- **Quick Bound:** `01-run.py --mode quick -j 1` (every suite alone, warm cache, 2026-11-10, 551 s, exit 0) timed 366 quick builds; two exceeded 10 s, `013-segment_union` checked (10.75 s) and `014-polynomial_algorithms` checked (10.03 s), and the next longest were `013-convolution` checked (8.95 s), Core InfInt `checked-scalar` (8.68 s) and `016-centroiddecomposition` checked (8.46 s). `/finish` cut the two suites' quick inputs (their evidence documents), and their full runs' pre-flights then took 5.95 s and 8.93 s on g++, 7.42 s and 8.73 s on g++-14.
- **Cache Footprint:** A full run takes 866 MB on g++ and 1737 MB with g++-14 added. By 2026-11-12 the shared cache stood at 5.0 of 5.0 GiB with 928 cleanups, beside parallel worktrees; mutation campaigns now cache apart ([00-mutation.md](00-mutation.md), `run`); `/setup-check` warns once the cache holds 90% of its limit (user decision 2026-11-12).
- **Validator:** (2026-11-12, load 8–14, CPU seconds in process, old form against new on the same tree) the setup lint 3.40 against 0.31 with one script changed (0.02 with none), the same pairs; the Markdown locations 6.34 against 0.17 over 189,749 lines, identical strings. The validator's JSON was byte-identical to the old one's on a cold cache and on two warm runs; a whole run took 9.0 s of wall time beside the other sessions' campaigns.
- **Warm-Cache Misses:** A warm full run logs 51 compile misses, all from tool testers' per-run scratch: 34 `13-grab_tester` oracle sources, 12 `05-runner_tester` fixtures and 5 ccache probes. The suites themselves miss none, and a warm quick run misses 17, from the same scratch. Through `Builder` with content-named units (2026-11-10), `13-grab_tester`'s warm quick run misses 19 of 103 compiles (a `CCACHE_DIR` of its own, third run): its fixture trees lie under a per-run temporary directory reached by absolute `-I` paths, and its whole test takes 4.6 s.
- **Quick Suites:** The longest in the warm run are `00-Tools/13-grab` (136 s), `11-mutation` (70 s), `14-search` (65 s) and `08-plan` (63 s), and the highest peaks `04-dependencies` (2103 MB) and `01-Core/19-poly` (842 MB).
- **Tool Suites over 10 s:** `13-grab` 54 s (146 s when its headers changed; 32 s once its oracle builds went through `Builder`, 2026-11-10), `11-mutation` 28 s, `06-site` 16 s, `08-plan` 16 s; `04-dependencies` 6 s (profiled in process, quick mode, alone, warm cache). The time is real compiles (82 builds and runs in `13-grab`), one Python start per CLI call (829 in `08-plan`) and fixtures waiting on real timeouts (`11-mutation`); only exact means sped them up, and no test was removed.
- **Full Suites:** The longest are `01-Core/23-fastio` (3395 s), `09-infint` (3033 s), `19-poly` (1866 s) and `07-modint` (1350 s), and the highest peaks `23-fastio` (3620 MB), `09-infint` (3509 MB) and `05-Mathematics/013-convolution` (2882 MB) (the cold g++-14 run).
- **Stress:** One round with seed 42 on the warm cache passed every suite once the sampled oracle of `07-Strings/008-palindrome_queries` counted `StringHash64` false positives instead of failing on them (user decision 2026-11-10; `07-Strings/Docs/008-palindrome_queries.md`).
- **ASan Trace Depth:** On ten slow suites, `malloc_context_size` 30 (the default), 5 and 1 ran in 720, 739 and 722 s: within noise, so the default stays, since shorter traces cost report detail.
- **Tool Testers:** `01-contest` 8 and 28, `03-notebook` 12 and 12, `04-dependencies` 30 and 32, `05-runner` 7 and 60, `06-site` 62 and 63, `07-judge` 8 and 12, `08-plan` 33 and 40, `09-setup` 66 and 72, `10-merge` 11 and 80, `11-mutation` 51 and 60, `12-hooks` 15 and 15, `13-grab` 68 and 71, `14-search` 50 and 50; `02-online` passes its own checks (`unittest` tests in warm quick and cold full; g++ and g++-14 alike).
- **Extraction:** `05-extraction.py testers`: 172 quick runs on extracted builds, 0 failures; `05-extraction.py ops --filter <header>` passes for each of the 14 headers edited for `-Werror`.

**Conclusion:** the shared builder with ccache stays, and what a warm run still compiles is the scratch of the tool testers.

### Builds and Jobs Side by Side (2026-12-04)

Runs of 2026-12-04 (C03, `/finish C03`; `01-Core/07-modint_tester.py` on `g++` 16.2, the same machine, one sample each, every run exiting 0), for the builds and jobs side by side, the heavy compiles behind the memory gate and the result cache:

| Run | Before (2026-12-01, about 1.3 builds at a time) | After |
|---|---|---|
| `--mode full --seed 1`, no build cached | 3,695 s of compiles and 263 s of runs in 2,993 s of wall time | 1,315 s of wall time with its pre-flight, peak 5,367 of 8,192 MB |
| the same again, builds cached | not measured | 90 s, peak 6,844 MB; with the result cache 42 s, peak 3,842 MB, `CACHE 72 runs ... were not repeated` |
| `--mode stress --seed 1`, no build cached | 1,402 to 1,824 s of runs, one build at a time | 1,318 s of wall time, peak 7,086 MB |
| one type in quick mode, four builds not cached | not measured | 35 s |

The stress jobs reserve `RUN_MB` of `_07_modint_test_runner.py` (900 MB a sanitized build's runs, 350 MB a checked or optimized one's), set from the peaks of that stress run. Tool testers in full mode that day, after the review's fixes: `05-runner` 106 tests (93 s), `08-plan` 73 (86 s), `11-mutation` 70 (169 s), `20-consistency` 11, `21-checks` 4; `18-compare` in [00-compare.md](00-compare.md).

**Conclusion:** the full mode of `07-modint` takes less than half its earlier time, and a repeated run under two minutes.

### Order of the Heavy Builds (2026-12-23)

- Compile times of the heavy builds without a measured reservation, uncached and three at a time beside other sessions: `a.cpp` 41 s scalar and 43 s AVX2 (its task compiles `b.cpp` too), the pragma form 45, 45 and 46 s on `g++`, `g++-14` and `g++-15`, and the sanitized units 5 to 151 s (`09-infint_tester` the longest).
- A simulation of `parallel()` on these times, those of Contracts and assumed ones (300 s for the sanitized `07-modint32_cases` and `07-montmodint64_cases`; for the Windows builds 0.5, 1 and 1.7 times the sanitized compile, 40 draws each, every time scaled by a random factor from 0.8 to 1.25) puts the order by true build time about 1% ahead of the present one with `--sanitizers` and 2 to 3% without, and the order by the bytes of each unit's quoted include closure under 1% ahead with it and 3 to 6% behind without.

**Conclusion:** the order by source size stays.

### First Run of `07-checks.py` on a Package (2026-12-13)

- First run of `07-checks.py` on a package (2026-12-13, C03, `/finish C03`): 63 stages, the 55 it derives without `07-modint full g++-14` (user decision 2026-12-12: that compiler in quick mode, as a lane) and nine `--also` lanes, three at a time. 62 passed in 7,022 s of wall time, with 20,375 s of stage time, 28,310 s of compiling and 5,100 s of running binaries.
- The longest stages were `07-modint full g++` (2,847 s), `cross` (2,188 s), `integration` (2,068 s), `07-modint quick python3.10` (1,803 s, of which 12 s in the tester once the full run's builds were cached), `07-modint stress` (1,780 s) and `extraction testers` (1,266 s).
- The stage `site` failed in a test of `06-site_tester.py` that fails on unchanged files (follow-up on SUP08). The stage lines are in [07-modint.md](<../../01-Core/Docs/07-modint.md>) (Commands and Results).

**Conclusion:** the whole final checks of C03, the largest package, took about two hours that day.

### Peak of One Compile (2026-12-24)

SUP48 (2026-12-24, `g++` 16.2.1, the same machine): the largest peak in MB of one compile in full mode after the static types' fixtures were divided into units (`TEST_PART`), by kind of build; the reservations stand a margin above them.

| Tester | Sanitized | Checked | Optimized |
|---|---|---|---|
| `07-modint`, static types (6,236 undivided) | 1,514 | 1,332 | 1,361 |
| `07-modint`, dynamic types | 1,533 | 1,084 | 975 |

**Conclusion:** the reservations stand a margin above these peaks.

### Test Sources Divided into Units (2026-12-25)

SUP48 (2026-12-25): each tester's full mode on `g++`, alone on the machine (`_00_memory_cap.py --alone`), with an empty ccache and `CP_TEST_CACHE=0`, the last run of each; whole on master `b0965ab`, divided on the worktree. The divided run of `07-modint` was not quite alone: SUP40 worked outside the queue during its first 19 minutes, up to six cores at a time. That can only have slowed it.

| Tester | Whole: wall, CPU | Divided: wall, CPU | Kept |
|---|---|---|---|
| `07-modint` | 2,766 s, 6,378 s | 1,897 s, 10,962 s | divided, with five builds fewer |
| `08-modintmini` | 141 s, 333 s | 179 s, 921 s | whole |
| `19-poly` | 505 s, 1,265 s | 873 s, 3,735 s | whole |
| `20-polymini` | 276 s, 644 s | 359 s, 1,790 s | whole |

**Conclusion:** of these four testers only `07-modint` gets faster, so the other three stay whole.

### Coverage Builds at `-O1` without a Flag (2026-12-25)

- SUP48 (2026-12-25, master `b0965ab`): `07-checks.py --coverage` with the `g++` builds at the tester's own level and at `-O1`, all else equal, up to three runs side by side. The listings, lines and branches, are the same for the first four headers.
- For `013-convolution` the lines are (355, 9 never executed); its `clang++` builds were killed at the 8,192 MB cap in both runs, so `gcov`'s arcs stood in for the branches, and their shapes follow the inlining.
- Without `-fkeep-inline-functions` too, the uncalled functions of `08-modintmini` move from the lines never executed to `UNEMITTED`, and the other three listings stay the same.
- The whole stage of `07-modint` at `-O1` took 90 minutes with the flag, among the final checks, and 31 without it, beside one light job of another session.
- With the flag it listed 258 of 1,215 lines as never executed, among them lines every run executes, and one body under `UNEMITTED`; without it 5 of 1,165 and 27 bodies, each named in the listing with the flag too.
- Of the 27, 19 run only at compile time, one is another standard library's branch, and seven are one-line accessors and `return x;` helpers of which inlining leaves nothing, so a body of that kind can stand there although it runs.

| Header | Own level, the flag | `-O1`, the flag | `-O1` without it |
|---|---|---|---|
| `02-Data Structures/001-dsu` | 53 s | 52 s | 18 s |
| `02-Data Structures/003-segmenttree` | 230 s | 145 s | 49 s |
| `01-Core/03-barrett` | 243 s | 172 s | 49 s |
| `01-Core/08-modintmini` | 788 s | 563 s | 218 s |
| `05-Mathematics/013-convolution` | 562 s | 475 s | not run |

One checked build of `07-dynmodint32` (scalar) took 34 s without the flag and was not done after 3,000 s with it. Of the 14,072 lines the flag gives a counter in the 222 headers, each compiled alone (`-O0`, scalar and AVX2), all lie in a body `bodies()` finds but 47: first lines of such functions, tables built at compile time and the six `= default` members.

**Conclusion:** the line builds run at `-O1` and without `-fkeep-inline-functions` (user decision 2026-12-25).

### Quick and Full Coverage (2026-12-26)

SUP48 (2026-12-26, GCC 16.2.1, clang 23.1.5, two to five runs side by side with other sessions' jobs): the coverage run in quick mode against full mode. Compile and run seconds are summed over the builds of both compilers. A row is a line never executed or a branch with an outcome never taken, in the header and its Lite form.

| Header | Quick: compile, run | Full: compile, run | Rows left, quick and full |
|---|---|---|---|
| `02-Data Structures/022-convexhulltrick` | 251 s, 52 s | 257 s, 361 s | The same 73 |
| `07-Strings/016-string_matching` | 64 s, 67 s | 46 s, 55 s | The same 62 |
| `04-Graphs/005-shortest_path` | 61 s, 14 s | 173 s, 99 s | Quick leaves three more: `!ok` in the header, `!out.negative[v]` in the header and in the Lite form, so full mode runs too |
| `01-Core/08-modintmini` | 193 s, 0.7 s | 98 s, 1 s | The same 11, and the same 4 functions without a counter |
| `01-Core/07-modint` | 15,703 s, 85 s (`g++` alone) | not run | not compared |

The audit of 2026-12-24 compared nine contest headers with their kept full listings, seven of them of the same version. Only `005-shortest_path` lost something in quick mode, the same branches as here.

**Conclusion:** a contest header saves the running time of full mode, which is most of the work where the oracle is slow (022; the difference on 016 is the load of the other jobs), and pays a second run only where quick mode misses something. A Core header saves nothing, since both modes compile the same builds and the compile is nearly all of the time. The four functions of `08-modintmini` would start full mode every time as well. So Core headers and minis keep full mode alone (user decision 2026-12-24: only if two measured Core headers show a gain).

### Final Checks before and after (2026-12-26)

SUP48, before and after (2026-12-25, 23:02 to 23:58): C16's own stages and the integration, `07-checks.py --headers 01-Core/08-modintmini.hpp --jobs 3 --only '^(08-modintmini (full|quick|stress|coverage)|integration)'`, on master `b0965ab` and then with this change, each with an empty ccache and `CP_TEST_CACHE=0`, no other session compiling when they began but a timed run of C04 queued or running as the second started. All stages passed.

| Stage | Before: wall, compile | After: wall, compile |
|---|---|---|
| `full g++` | 328 s, 454 s | 285 s, 382 s |
| `full g++-14` | 353 s, 487 s | 152 s, 254 s |
| `stress` | 19 s, 5 s | 17 s, 4 s |
| `coverage` | 482 s, 636 s | 153 s, 98 s |
| `integration` | 1,498 s | 1,369 s |
| All five | 1,826 s, 1,582 s | 1,520 s, 738 s |

The integration decides C16's wall time; it compiles what it compiled before but the sanitized fixture of `08-modintmini`, which that header's own tester builds beside it. On C03 its two longest stages were measured then: `07-modint` in full mode 2,766 s before and 1,897 s after (Test Sources Divided into Units), its coverage 31 minutes.

C03's whole final checks, `07-checks.py C03`, three stages at a time:

| Date | Stages | Wall | Stages together | Compile | Run |
|---|---|---|---|---|---|
| 2026-12-13 | 63 | 7,022 s | 20,375 s | 28,310 s | 5,100 s |
| 2026-12-26, 02:53 to 04:26 | 70, among them the 25 tool testers whole, since SUP48 changed them all | 5,621 s | 15,970 s | 73,339 s | 6,988 s |

- Conditions on 2026-12-26: a warm ccache for `07-modint` in full mode (584 s) and its result cache in use, both cold for its quick run on `g++-14` (1,661 s) and its coverage (4,304 s), while other sessions ran timed and ordinary runs (its stages waited 2,812 s in the memory gate, at most 870 s at once).
- The compile seconds are summed over units that compile side by side, `07-modint`'s static types among them, which were single units on 2026-12-13. The 45 library stages passed.
- Four tool testers failed on this package's own changes, since fixed; their runs are in the table's figures.

**Conclusion:** the set takes 20% less time although it holds seven stages more. The coverage of `07-modint` alone decides it now.

## Limits and Handoffs

- **Stress Peaks:** The nine Core testers that reserve the whole budget per stress run (Contracts, Concurrent Builds) get their measured peaks from their owners' next stress rounds (user decision 2026-12-19; follow-up on C02, follow-up on C04, follow-up on C05, follow-up on C06, follow-up on C11, follow-up on C12, follow-up on C15). The contest suites' stress builds stay one at a time (user decision 2026-11-09).
- **Warm-Cache Misses:** they stay (user decision 2026-11-22). Stable paths for the tool testers' per-run scratch (Benchmarks, Shared Builder and Cache) would save seconds only.

## History

- 2026-10-24: SUP16 introduced. Baseline and parallel timings measured; runner tester passed quick, full and stress. Review: 7 findings and 2 plausible defects fixed, 5 regression tests added. User decision: install ccache and split the integration builds.
- 2026-10-25: ccache 4.14.1 installed; integration builds split into `-c` plus link, with relative generated sources. Cold and warm cache measured, runner tester passed quick, full, g++-14 and stress, and the full library run passed.
- 2026-10-25: `/finish` audit and diff review: 20 defects fixed (integration interrupt and scheduling, stage signals, unit names, ccache probe, pre-flight interrupt, signal during stop, CLI reporter, evidence numbers, rerun noise, integration tests; then nohup, held signals, NOTE detail, 7 tests); 5 user decisions recorded (plan.py re-ranks, editdistance 360 s, defaults accepted, `_00_memory_cap.py` changes kept, no full baseline).
- 2026-11-10: SUP25 (test speed): shared `Builder` with ccache for every C++ test build, one contest runner, concurrent builds, the 10 s quick bound, `OVERHALF` lines and the end-of-run NOTE; before and after measured cold and warm; whole-library quick, full, g++-14 full and one stress round passed except `008-palindrome_queries` stress, which failed on `2346cad` too and passes since the `/finish` fix. Second independent review of the later edits: 7 findings fixed (the `05-modint` compile limits, output relay on interrupt and stderr order in `01-run.py`, command labels, a nested tester's and a probe's over-half lines, the site retry's SKIP scope).
- 2026-11-12: run speed (user decisions 2026-11-12): `03-consistency.py` derives each Markdown path once and lints through a content-keyed cache (output byte-identical, timings under Validator), campaigns cache apart and this machine's shared cache is 30 GiB; `09-setup_tester.py` and `11-mutation_tester.py` full mode on python3 and with `CXX=g++-14` and stress seeds 1 and 2 passed, and `03-consistency.py` reports no errors.
- 2026-11-12: validator per batch and cache warning (user decisions 2026-11-12): `.claude/hooks/consistency.py` runs from `PostToolBatch`, once per batch with an Edit or Write on a watched path (live: one report for a batch of two edits; the event fires in subagents, probed on Claude Code 2.1.322), and says so when its input carries no `tool_calls` list; `/setup-check` warns at 90% of the cache limit; a `@reviewer` pass, 7 findings fixed (the 002-z stage figures in 00-mutation.md, the setup contract's ccache entries, a `..` path test gap, a silent stop on renamed input, stale wording); one redundant guard removed; `12-hooks_tester.py` (15 tests) and `09-setup_tester.py` (74 tests) full mode on python3 and with `CXX=g++-14` and stress seeds 1 and 2 passed, `15-harness_tester.py` quick passed (105 tests), `03-consistency.py` reports no errors and `--selftest` passed.
- 2026-11-24: SUP34: `01-run.py` merges its stats records under the memory gate's lock; the concurrent-runs limit updated, `test_stats_merged` mapped.
- 2026-11-26: `.run-stats.json` shared with the main checkout by every linked worktree, and timed runs exclusive in the memory gate (user decisions 2026-11-26; `00-Guidelines/13-Plan/Docs/00-harness-review.md`, Exclusive Runs and Shared State).
- 2026-11-27: follow-up 2 (final process change): `test_random_runs` failed once beside seven concurrent stress runs (`--mode stress --seed 1`, round 4), because a passing task stopped for an earlier task's rerun just after writing its result showed two finished runs, which the oracle read as a rerun after a failure. Its oracle now takes the NOTEs from the output and requires every task that failed and ran again to have one unless an earlier task failed, and no other task to have one; `test_stopped_after_finishing` pins the restart without a NOTE. With every fixture suite lingering 0.6 s after its result, the old oracle failed seeds 2, 3 and 4 of seeds 2 to 7 and the new one passed all six; `05-runner_tester.py` passed `--mode full`, with `CXX=g++-14` and `--mode stress --seed 1` (100 tests each).
- 2026-12-04: C03 `/finish C03` (user decisions 2026-12-02): a suite's builds and jobs run one per CPU, a compile declared at 1,024 MB or more waits in the memory gate in a scope of its own, `timed_run(cache=True)` with the result cache, build traces and the job order for `04-mutation.py`, `-fmacro-prefix-map` on every build (the shared ccache rebuilt once), and `07-checks.py`; runs above (Builds and Jobs Side by Side), `05-runner_tester.py` full passed with 106 tests and `21-checks_tester.py` with 4. The `@reviewer` pass on these tools found nine defects, fixed the same day: a remembered run keeps its over-half line and seconds and records no stats, a malformed record is run again, `07-checks.py` finds the testers that generate their including source and fails on an `--only` that names no stage (the others in [00-compare.md](00-compare.md) and [00-mutation.md](00-mutation.md)).
- 2026-12-13: C03 `/finish C03`: first run of `07-checks.py` on a package, 63 stages in 7,022 s, 62 passed and `site` failed on unchanged files (First Run of `07-checks.py` on a Package).
- 2026-12-19: SUP25 follow-up 1 (Limits recheck): the section became Limits and Handoffs and Design became Contracts; cold runs, estimated reservations, wall time, reruns, concurrent runs and the result cache's trust moved to Contracts, the integration memory limit closed (integration waits in the memory gate since SUP33), the tool-suite timings and the ASan trace measurement moved to Commands and Results, and the unmeasured stress peaks were filed on their seven Core owners (user decision 2026-12-19). Its `@reviewer` pass found 7 defects, fixed the same day: the integration glob `05-*_cases.cpp`, stale since SUP45, which dropped the six `07-*` fixtures (now `*_cases.cpp`, with an exit on a missing static fixture), reservations below the measured peaks (now per build, from scope peaks), contest stress runs missing from Contracts, a false result-cache sentence, stale labels and two restated facts; the uncached integration run failing under load is a follow-up on SUP25.
- 2026-12-19: SUP25 follow-up 2 (integration under load): the build directory and `TMPDIR` moved to `~/.cache/cp-integration`, so a killed compile's temporary assembly no longer stays in the RAM-backed `/tmp` against the cap (`-pipe` measured and rejected), and the static fixtures' compiles got 1800 s and the other measured sanitized builds 720 s; two `@reviewer` passes, 9 findings fixed: `timed_run` let a timed-out compiler driver's `cc1plus` run on (it now kills the command's descendants first and waits for no orphan holding its pipes), build directories left by SIGTERM or SIGKILL (now pid-named, removed on SIGTERM and SIGHUP and by the next run), a SIGTERM to the integration alone waiting for its running commands, a test that missed a `TMPDIR` regression, and misstated limit reasons and figures; uncached and final integration runs and `05-runner_tester.py --mode full` on both compilers passed.
- 2026-12-20: SUP48 follow-up 1 (check costs): the printing stage and its skips, `extraction lite` per `02`–`08` target, the coverage run without sanitized builds; final checks 25 of 27, the two failures pre-existing (Commands and Results).
- 2026-12-23: SUP16 follow-up 1 (Limits recheck): a SIGKILL of `01-run.py` alone now ends its jobs (`test_runner_killed`), the heavy build order measured and kept, both moved to Contracts; the eighth sanitized reservation measured and listed, the stale task count dropped; the stress peaks (seven open follow-ups) and the warm-cache misses (user decision 2026-11-22) stay. `@reviewer` at xhigh: 9 findings and no wrong verdict, all fixed, among them `call()` starting its stage where a signal skipped the stage's cleanup, an infinite recorded peak that crashed the runner, and a parent dying before `prctl`. Its second look at the fixes found the handler inherited from `held()` that swallowed the signal until the exec, and two test gaps, fixed too. Runs above.
- 2026-12-25: SUP48: builds that caught nothing alone cut (What Each Build Catches; user decisions 2026-12-24), `07-modint`'s static types compiled as units, coverage branches of one source range kept apart, a coverage stage held after a failed comparison, a changed fixture counted as a changed tester, and the coverage builds of `g++` at `-O1` without `-fkeep-inline-functions` (user decision 2026-12-25); a `clang++` killed at the memory cap now fails the stage. A `@reviewer` pass found 10 defects, no wrong answer, all fixed; a second pass over the later changes found 9, none a wrong answer, fixed too. Final checks 26 of 26 stages in 2,754 s, and the coverage run of `07-modint` apart; times before and after under Benchmarks.
- 2026-12-26: SUP48 follow-ups 1 to 7 (Testing Audit; user decisions 2026-12-24 and 2026-12-26): the landing run, recorded passes, `-k` for every tool tester, quick-first coverage of contest headers, the `typename` stage, and C03's whole final checks measured (5,621 s). `@reviewer` found 11 defects and 3 judgement calls, no wrong answer, all fixed, each with a test: five of them could have let a check go missing (a branch never reached on a listed line, a record that left out files its tools load, a failure in one worktree hidden by an older pass in another). An independent check pass then found 12 more, all fixed. The worst was that `05-runner_tester.py`, which stubs the runs of three real testers and of the integration, left passes for runs that never happened. Found while landing: the skips of a full run's quick pre-flight were recorded as its own, and four tool testers failed in the sandbox of `/merge-pr` (`05`, `09`, `10`, `11`), which offers no memory scope, no ccache, and had a read-only `/var/tmp`.
- 2026-12-26: written in the shape of Other Documents (SUP53).
