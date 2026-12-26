---
paths:
  - "96-Local Testing/**"
---

# Library Tests and Benchmarks

These rules hold for `96-Local Testing`, the tests and benchmarks of the library. `09-Contest Testing` compares problem solutions instead.

## Layout and Modes

- **Place:** mirror the library path: `96-Local Testing/02-Data Structures/001-dsu_tester.py` with helper `.cpp` files beside it. One Python entry per header or module.
- **Shared Code:** `_00_cpp_test_runner.py`, whose `Builder` every C++ test build goes through (`Docs/00-parallel.md`), and, for `02`–`07`, `_00_contest_runner.py`, whose per-suite differences are parameters. `03-consistency.py` rejects a library tester or runner (`01`–`07`) that runs the compiler directly, `-fsyntax-only` checks and compiler queries apart.
- **Tests:** they include the real header, run from any working directory, and build in a temporary one.
- **Modes:** `quick` (smoke subset, seconds), `full` (every operation and configuration), `stress` (extended random, exhaustive, and adversarial, seeded, with `--rounds`). Document the actual coverage of each mode, and never label a truncated run `full`. A full or stress run's `PREFLIGHT ... quick passed` line is its quick run, so never run quick separately before it.
- **Quick Bound:** each build's quick run takes at most 10 s alone on the reference machine (i9-11900H), compile time apart (user decision 2026-11-08).
  - Over it, first find a cheaper oracle with the same checks, then smaller quick-mode inputs. Full and stress inputs and oracles stay unchanged, and a check that fits only in full moves there.
  - The runners print `TIMING <build> mode=<mode> compile=<s>s run=<s>s` per build. `01-run.py` lists the quick builds over 10 s as a NOTE in every mode (a full or stress run from its pre-flight). It is never a failure, since it times them beside other suites (Benchmarks, Inputs).
- **Running All Suites:** `01-run.py` discovers testers by glob. Quick mode runs every folder except `01-Core`, whose quick testers are listed in `QUICK`.
  - `01-run.py` and `02-integration.py` run their jobs in parallel. A job that fails beside others reruns alone, and only a failure alone counts.
  - `01-run.py` ends with a NOTE naming each suite that passed only on its rerun and each command over half its limit. A passing exit code does not clear either, and a package fixes them by a cheaper oracle with the same checks, or else a raised limit with its measured reason.
  - A tester writes only to per-process temporary paths, since stress mode runs it concurrently with several seeds.
- **Validator:** `03-consistency.py` scans only files git tracks or would track, and prints errors, `skill_reattach` warnings, and counts (`--lists` prints the reported lists in full). It checks every `01`–`07` header, whatever its status, for:
  - the access labels (`03-cpp.md`, API Contracts, Access);
  - the profile of its place: no intrinsics include, inline assembly, target or optimize pragma or attribute, or POSIX-only call or header in a contest header, mini, or Lite form, and a mini includes only `01-template.hpp` and minis;
  - the Lite form rules;
  - `typename` in template heads (`03-cpp.md`, Style; also on the C++ files of `96-Local Testing`);
  - aggregates that leave Lite forms out and, in `02`–`07`, hold exactly the existing headers of their rows' tiers (`02-structure.md`, Aggregates);
  - on each converted header outside `LAYOUT_PENDING`, also order, spacing, and labels, and the document with its line numbers (Overview Checks; user decision 2026-12-23).
- **Chosen Files:** `03-consistency.py --braces <files>` applies these checks, but those of tiers and documents, to any file. For a `.py` file of `08-Python` or `09-Contest Testing` it runs only the Python 3.10 parse (`04-python.md`, Baseline) and, on a converted module, the comment shapes. It also checks any file for the brace rule, the comment cap, and, on `01-Core` and `02-Data Structures` type headers, the type-header rule.
- **Verified Headers:** on headers whose row and owning package are both `verified`, `03-consistency.py` enforces the `03-cpp.md` closing-brace rule and, on type headers, the type-header rule. The brace rule holds for their C++ testers and benchmarks too, and ignores comments, literals, preprocessor lines, and initializer braces.
- **Missing Artifacts:** in a linked worktree or a clone whose `compprog.role` is not `maintainer` (CI too), ledger records of git-ignored artifacts (archive binaries and caches, benchmark logs) pass when the file is absent, so that a fresh one validates. The maintainer's main checkout keeps requiring them (user decision 2026-11-16).
- **Output:** named tests, in-place progress on a terminal, plain lines when redirected, green PASS and red FAIL, nonzero exit on failure, explicit SKIP for missing hardware or interpreters.
- **Failures:** a failure prints seed, smallest known reproducer, operation and input, expected and actual values, configuration, command, and timeout or crash details. Failures must survive `-DNDEBUG`: never use a removable `assert` as the only oracle. Never ignore a subprocess failure.

## Package Checks

- **While Working:** a package runs its testers in `full` mode on the local `g++` (a Core sweep: Benchmarks, Schedule).
- **Final Checks:** once a package's code is finished it runs each check once (user decision 2026-11-26) with `07-checks.py <id>`. It derives them from the package's files (its targets, support targets, and every library header changed against `master`; `--headers <paths>` for given headers), runs them side by side, and prints each stage's wall, compile, and run seconds, its `OVERHALF` lines, and memory peak (user decision 2026-12-02).
- **Stages:** the final checks are:
  - its testers, for a contest header (`02`–`07`): `quick` with `CXX=g++-14` (the floor; the runners read `CXX`) and one `stress` round on the local `g++`, its `full` modes waiting for the Landing Run (user decision 2026-12-24);
  - its testers, for any other target: `full` on the local `g++`, `full` with `CXX=g++-14` without the sanitized builds (Coverage, Builds), `quick` there for a Core full header (user decision 2026-12-12), and one `stress` round;
  - `05-extraction.py ops --filter <header>` (for an `08-Python` module, the cap of its Lite form) and, for a C++ tester, `05-extraction.py testers --filter <tester>`, so that a form grab mishandles fails with the package that brings it (user decision 2026-11-07);
  - on each `02`–`08` row `05-extraction.py lite --check --filter <header>`, which fails each operation that needs a Lite form (`03-cpp.md`, Lite Forms) and has none, rows waiting on another package included, unless a line of its folder's `Docs/00-notes.md` says `no Lite form` and names the header file and the operation in code spans (user decision 2026-12-20);
  - `08-migration.py --check <id>`, which fails while a file the package owns or changes still needs its conversion or row spelling (`03-cpp.md`, Comments, Conversion; user decision 2026-12-20), layout work counted for its owner alone;
  - for each header whose document has an Overview, and for each such document that changed, `09-overview.py check` (Overview Checks);
  - `02-integration.py`, with `--sanitizers` when an `01-Core` header is a target or changed. It leaves out the Core fixtures whose testers run in full mode in the same run and sanitize them (`--sanitized-by`), but for a fixture of its `SANITIZED_HERE`, whose tester sanitizes another form of the header (user decision 2026-12-24);
  - the coverage run (Coverage), skipped for a change that only prints, only moves declarations, or only writes `class` as `typename` (Coverage, Printing Only; Benchmarks), and no mutation sample (Mutation Testing);
  - the quick mode of each other tester that includes a target (a contest target's wait for the Landing Run), and the full mode of each other changed tester;
  - the full mode of each tool tester whose docstring names a changed tool script, and the validator. A changed tool script that no tester names fails the run: the tester that covers it gets its name (user decision 2026-12-24).
- **Unchanged Files:** `07-checks.py` hashes every library and test file its stages build at the start and the end, and fails the run, naming the file, when one changed, so no result mixes two versions (user decision 2026-12-12). Read-only files between edits are an optional habit, not a guard.
- **Results:** the evidence records each result. A later fix reruns the checks of the files it changed: for a header all of them, for a tester its own runs.
- **Tools:** while a tool is edited, only the tests of the changed part run. Every tool tester takes `-k TEXT` (each test whose name contains it; repeat it for more). The whole tester runs once at the end, by hand or in the final checks (user decision 2026-12-24).

## Landing Run

A contest header's slowest checks run once, on the files that land (user decisions 2026-12-24). `07-checks.py --landing` runs them after the last rebase, and `/finish` step 7 says where.

- **Stages:** the run has these:
  - the tester of each contest header (`02`–`07`) that differs from `master`, in `full` mode on `g++` and `g++-14`
  - the `quick` mode of each other tester that includes such a header
  - in `full` mode, each changed contest or tool tester, and each tool tester whose docstring names a changed tool script
- **Carried Passes:** a stage that already passed on the same files prints `CARRY` with its time instead of running again.
- **Moves:** a header whose change only moves declarations takes its `moved` stage in place of its tester (Coverage, Printing Only).
- **Required to Land:** `worktree.py --finish` and `land.py` refuse to land while one of these passes is missing for the files that land. The newest run on these files decides, in whichever worktree it ran, so a later failure cancels an older pass. A commit the maintainer makes directly on `master` is not held to it.
- **Notes:** the run ends with a NOTE for each SKIP line of a pass that counted and for each changed header without a tester (user decision 2026-12-26).
- **Pull Requests:** `/merge-pr` runs the same checks as its gates: `07-checks.py --all` for the headers, and each tool tester as a suite.

## Recorded Passes

- **Record:** each tester, `02-integration.py`, `06-compare.py same`, `07-checks.py`, and the bare validator writes down its own result: the command, the hash of every file it reads, the compiler versions, and its SKIP lines (`_00_records.py`).
  - For a tool tester these files are the tools, test modules, and data files it covers, not the Markdown documents, library headers, and editor settings some testers also look at.
  - A run during which one of those files changed leaves no record.
- **Refused Commands:** the shell hook refuses three commands a session types when these records show that they would find nothing new (user decision 2026-12-24):
  - a check that passed without a SKIP, while nothing it reads has changed;
  - the bare validator on a tree on which it has just passed, the hook's own run after an edit included;
  - a whole tool tester after an edit, before a chosen test (`-k`) has passed on the changed files.
- **As the Tree Stands:** the hook judges a command only as the tree stands: after an edit, a redirection into a file, a rebase, or a chosen test on the same command line, the check runs.
- **Running Again:** `--again` runs the command all the same, for a flakiness check, a review, or work under an experiment. Tools, the commit hook, CI, and `/merge-pr` always run for real.

## Memory Safety

- **Cap:** every tester, benchmark driver, `02-integration.py`, and `06-compare.py` calls `_00_memory_cap.ensure()` at start (the shared runners do it on import; `03-consistency.py` rejects an entry point that does not).
  - It runs the entry point in a transient systemd user scope capped at 4096 MB by default (`CP_TEST_MEMORY_MB` overrides) with swap off. Only a runaway process is killed there, and the runner reports it as a FAIL.
  - A suite that legitimately needs more memory passes `ensure(mb=...)` and records the reason and measured peak in its evidence.
- **Admission Gate:** before its scope starts, every run through `supervise()` (an entry point's `ensure()`, the `_00_memory_cap.py` command line) waits in the memory admission gate (`_00_memory_gate.py`). It waits until MemAvailable, less what the gated runs already running may still grow into, covers its expected peak with 2048 MB to spare. More is spared while swap is short or a capped scope runs without a reservation (`13-Plan/Docs/00-harness-review.md`, Margin and Own Need).
- **Expected Peak:** it is the peak recorded for the entry and mode, else the cap, or less where its heavy builds reserve for themselves (`00-harness-review.md`, Memory Admission Gate; Recorded Peaks). `--need` or `ensure(need=...)` override it, `0` for a wrapper whose heavy children gate themselves or that holds their reservation itself. A tester that passes when run by hand updates its record, and a suite that got lighter lowers it only after three runs (user decision 2026-11-24).
- **Queue:** runs of every session queue in arrival order. Backfill, runs nested in a running reservation, and small runs passing a waiter follow `00-harness-review.md` (Memory Admission Gate; user decision 2026-12-02). A queued run prints `WAIT`, then `ADMIT` when it starts.
- **Timing Alone:** sessions test in parallel, and only timing needs the machine alone. `06-compare.py`'s counter passes, `07-judge.py reproduce`'s timing, every `*_benchmark.py` driver, and a `_00_memory_cap.py --alone` command hold an exclusive reservation (user decision 2026-11-26). It starts once no other gated run is running and holds back every run but its own while it runs.
- **Holding Timed Runs:** the user holds the timed runs of every session with `_00_memory_gate.py hold` and ends that with `release` (user decision 2026-12-24). A held run prints that the user holds it and waits, and ordinary runs go on (`00-harness-review.md`, Exclusive Runs and Shared State).
- **Pre-flight:** full and stress runs first rerun the entry point in quick mode under a 2048 MB cap (`CP_TEST_PREFLIGHT_MB`) and start only if it passes. `CP_TEST_PREFLIGHT=0` skips it for a deliberate rerun, and a tester whose every mode runs the same checks sets it itself (user decision 2026-11-24).
- **Peak Line:** each capped run ends with `MEMORY peak=... cap=... oom_kills=...`. Evidence records the full and stress peaks.
- **Parallel Builds:** a suite's builds compile and run at once, at most one per CPU within its cap (`Builder.build_all`, `Builder.concurrently`), each reserving its measured peak.
  - A compile declared at 1,024 MB or more runs outside that cap in a scope of its own, which the gate admits by its declared peak. So heavy compiles fill the machine's measured memory, not one suite's cap (user decision 2026-12-02; `Docs/00-parallel.md`, Test Builds).
  - A stress run whose peak is unmeasured runs alone, and `_00_foundation_runner.py` runs its few seconds of tests in order.
  - A contest suite passes `memory=` to `main` when one build, compile or run, needs over 1200 MB. A NOTE at 90% of the cap and the failure of a build the cap killed name that parameter.
- **Heavy Compiles:** run at most six (Core full headers, their testers and drivers) at once, fewer beside a running tester or agent.
  - While another session's run waits in the gate, a session has at most two heavy compiles queued or running, and it reserves the memory of a run only once its compile is done (user decision 2026-12-24). A compile that itself stands back counts as waiting only for a session that runs more of them.
  - The limit of two does not hold for a tester that already runs while a timed run waits, since that run waits for its end, nor for a timed run itself, since everyone waits for its end.
  - The gate holds the runners' compiles to it (`00-harness-review.md`, Small Runs and Heavy Compiles), and one a session starts itself with `_00_memory_cap.py --build`.
  - One `_00_memory_cap.py` cap covers its whole process tree (about four `-O2 -g` builds per 6–8 GB). A build the OOM killer ends leaves no binary, so check each exists before running it.
- **Scope End:** a scope ends with its supervisor however the supervisor dies, a caller's timeout SIGKILL included (`lead()`), so a scratch driver never outlives the command that ran it, and every scratch binary also runs under a time limit (`timeout`), so that a looping one cannot hold the machine or delay a timing block (user decision 2026-11-29). What still escapes, and the temporaries a killed run leaves in `/tmp`, `/reap` clears (user decision 2026-11-16).
- **Ad-hoc Programs:** probes, scratch binaries, and one-off benchmarks run through `_00_memory_cap.py [--mb N] -- <command>`, a timed one with `--alone`. Never run a compiled test program uncapped.
  - A command that names no tester, benchmark driver, or other entry point runs there under a 600 s limit (`--time S`, 0 for none), past which it and every process it started are killed with status 124.
  - `.claude/hooks/shell.py` adds a note naming the wrapper to a Bash command that compiles or runs a built binary outside it (`00-harness-review.md`, Checks of a Typed Command).
- **Inputs under NDEBUG:** those given to an optimized (`-DNDEBUG`) build stay inside every documented domain. Only these violate preconditions:
  - the checked build's `--invalid` probes;
  - a memory-safe boundedness check recorded in the evidence: a call past a violated precondition that allocates nothing and is bounded by construction, when it is the only way to test that the operation stays bounded under `NDEBUG` (`03-cpp.md`, Toolchain and Judges; user decision 2026-11-28).

## Coverage

- **Map:** keep a feature-to-test map in the evidence document: every operation in the inventory row maps to at least one test.
- **Calls:** call every operation as user code does: `friend` functions unqualified through ADL, `static` builders as `Type<T>::name`, companion functions as `TypeCompanion::name`.
- **Deleted Forms:** before a same-context form or second implementation (`03-cpp.md`, One API per Operation) is deleted, its test cases are reproduced against the kept operation and mapped in the feature-to-test map.
- **Oracles:** in priority order: independent brute force, bounded exhaustive small domains, algebraic or metamorphic identities, deterministic seeded random stress, saved regressions. Agreement between full and mini or between C++ and Python is supporting evidence only, never the sole oracle. Validate the brute force itself.
- **Generic Operations:** a contest operation generic over a Core type runs its cases with the mini default and with the full type. A slower algorithm and its faster counterpart check each other on their shared domain, and each keeps an independent oracle of its own.
- **Cases:** empty and singleton, boundaries of every documented domain, extreme magnitudes, zero and negative values, duplicates and degeneracies, disconnected graphs, self-loops and multi-edges where allowed, threshold and alignment neighbours, aliasing of inputs and outputs, repeated calls, reset and cache changes, valid no-answer inputs, and each documented precondition failure under a checked build.
- **Builds:** the tests cover these:
  - optimized GNU++20;
  - sanitized (`-g -fsanitize=address,undefined`; the contest runner's `ASan-UBSan`, at `-O1`), in full and stress mode on `g++`, not on `g++-14`, whose own findings all came from its optimized build (user decision 2026-12-24);
  - `-DNDEBUG`, and `LOCAL` and non-`LOCAL` when behavior differs;
  - header alone, `998-basic`, `999-all`, mixed full and mini, two translation units;
  - scalar and each ISA path, with an explicit SKIP where the CPU lacks it, and the C++ path beside inline assembly through constant evaluation on the run-time test's inputs;
  - for a contest suite whose results depend on floating-point contraction, `native=True` passed to the contest runner: an optimized `-march=native` build in full and stress mode, as AtCoder compiles, with a SKIP where the CPU lacks FMA (user decision 2026-11-13);
  - CPython and PyPy for Python.
- **Warnings and `checked`:** every contest suite compiles with `-Wall -Wextra -Wconversion -Werror` (`_00_contest_runner.py`). Elsewhere use `-Wall -Wextra -Wconversion`, and a warning is acceptable only when the bound is stated in the code. The contest runner's `checked` build (debug containers or assertions, no sanitizer) is `-O0` in quick mode, so every suite runs unoptimized too, and `-O1` in full and stress. What each build alone has caught: `00-parallel.md` (What Each Build Catches).
- **Long Compiles:** a test source whose compile takes over about 120 s alone is divided into units, where its tester's full mode alone on the machine gets faster by it. A macro `<NAME>_PART` divides it (`k`: unit `k` alone; undefined: one unit holds all), which its Python tester passes to `Builder.build_all` as `(source, ["-D<NAME>_PART=k"])`, with the same checks in the same order (user decision 2026-12-19).
- **Tolerances:** approximate comparisons use justified absolute or relative tolerances. Never compare exact big integers through floats.
- **Coverage Run:** every header a package adds or changes gets one among its final checks (Package Checks), the stage `<stem> coverage` of `07-checks.py`, unless the change keeps its machine code (Benchmarks) (user decision 2026-12-11). Its tester runs twice, each tool in one role (user decision 2026-12-13):
  - lines from builds with `g++ -O1 --coverage`, read by `gcov` of the same version, the record on the target compiler;
  - branches from builds with `clang++ -O1 -fprofile-instr-generate -fcoverage-mapping`, read by `llvm-cov` of the same version. gcov's branch arcs are ignored, since in a header of templates and inlined copies they cannot be tied to the source. A tester clang cannot build for a clang-only reason (`03-cpp.md`, Toolchain and Judges) takes its branches from them, and the evidence names the reason.
- **Coverage Builds:** the coverage run builds every configuration, ISA paths and `native` included, but two (`CP_TEST_COVERAGE=1`; `sanitized_builds()`, `covering()`, and `build_tied()` of `_00_cpp_test_runner.py`):
  - the sanitized ones, which reach no line the checked build misses and which the plain full runs keep (user decision 2026-12-20);
  - the optimized scalar one of a tester whose checks do not depend on the build: no test file of it names `NDEBUG` or a libstdc++ checking macro, and no check runs on its optimized binary alone (user decision 2026-12-24).
- **Coverage Record:** every line of the header, and both outcomes of each of its branches, is reached in at least one build, or the evidence lists it with one of the reasons below. `07-checks.py --coverage <header>` writes the listing with its exact commands to the stage log and `<logs>/coverage-<stem>.txt`. The evidence records those commands, the listing's `MODES` line, and a line `Coverage run (YYYY-MM-DD, header blob \`<12 hex>\`)` with the listing's reasons.
- **Python Coverage:** a module's run uses the standard library's `trace` module under CPython on its tester. A line only PyPy reaches is listed with that reason (user decision 2026-12-12).
- **Coverage Reasons:** they are these (user decision 2026-12-13):
  - an assertion's failure path;
  - code a build's guards exclude on this CPU;
  - a branch the compiler generates or decides (an exception edge, a constant of the instantiation);
  - a guard reachable only past a violated precondition with assertions off, which `@reviewer` checks against the boundedness rule of `03-cpp.md` (user decision 2026-11-16);
  - code that runs only in constant evaluation and that a static assertion tests;
  - an outcome no input of the domain reaches at run time, listed with the argument or with the input it would need (another target, a locale, an input beyond a tester's memory).
- **Quick Mode First:** the coverage run of a contest header (`02`–`07`) runs its tester in quick mode (user decision 2026-12-24). Every other header runs in full mode alone: Core testers spend their time compiling the same builds in both modes (`00-parallel.md`, Quick and Full Coverage). A contest header adds full mode when quick mode leaves anything but these two:
  - an outcome of an assertion after which the whole assertion can only fail. An operand beside `||` that no test tries does not count as one;
  - a line that the coverage passage of the header's document already lists with one of the reasons above, unless a branch there was never reached at all (user decision 2026-12-26).
- **Leftovers:** in quick mode a function body without a counter always adds full mode. The listing names every leftover either way, and its `QUICK` and `MODES` lines say what decided. A row on a listed line that does not fit the line's reason needs an input like any other.
- **Lite Forms:** one (`03-cpp.md`, Lite Forms) is tested by its header's tester through the same test functions as the operation it copies. They are written once as templates over the type (with an adapter where the form's interface differs) and never copied, so that a later test reaches both. Its precondition probes cover only the assertions it keeps (user decision 2026-12-20).
  - Each of its operations is in the feature-to-test map.
  - Its lines are covered within its header's coverage stage, which writes its own `Coverage run` line into its header's evidence with `lite blob` in place of `header blob`.
  - `grab` prints each of its forms in at most 88 lines (`05-extraction.py ops` checks the count).
- **Printing Only:** a header change whose only new machine code is printing (`<<`, `debugView`, and the protected helpers only they call) runs its tests, the printing test included, and no coverage run (user decision 2026-12-20).
  - `07-checks.py` runs `<stem> printing`, `06-compare.py same <header> --printing` against the newest commit whose header blob the evidence's coverage record names (or a `Machine code` line ties to such a blob). It does so for a header whose comment-stripped tokens differ from that commit only in printing code and access labels and whose Lite form is unchanged.
  - When every build of the base's tester, each compiled with `-fno-inline`, keeps every other function's machine code, the stage prints `Machine code (YYYY-MM-DD, header blob \`<12 hex>\`, base blob \`<12 hex>\`): printing only against <commit>, ...` (or `identical`), and the coverage stage prints SKIP. The evidence records that line, which stands for the coverage record while the record of its base blob stays beside it.
  - Otherwise the coverage stage waits until the session has found why another function's machine code differs, and runs if the difference is real (user decision 2026-12-24). `07-checks.py` prints `HELD` with the functions that differ and the command that starts it.
  - The same line records the rule of Benchmarks for a change that keeps its machine code (user decision 2026-12-18). A Lite form is new code and keeps the coverage stage.
  - **Moves:** a header that with its Lite form holds the blocks of a recorded version in another order, spacing, or labels runs the stage `<stem> moved` instead (`06-compare.py same <header> --moved`, the same rule of Benchmarks). When it passes, the tests and the coverage run are skipped, and the evidence records its `Machine code` lines for the header and the Lite form beside the older coverage records (user decision 2026-12-23).
  - **`typename`:** a header or Lite form that differs from its version on `master` only in `class` written as `typename` and in whitespace needs no coverage run, recorded before or not, once `06-compare.py same` against `master` prints `identical` and the evidence records that line (user decision 2026-12-24).
- **Printing:** the tester of a type with `<<` or `debugView` (`03-cpp.md`, Printing) checks the printed text of one small value of each shape and of an empty value against the literal expected text. It reaches every branch of `<<` and the hook, `INF` and nested levels included (user decision 2026-12-20).

## Overview Checks

The Overview and the shape of a header's document (`02-structure.md`, Header Documents; user decision 2026-12-23) are checked in three places:

- **Validator:** without a compiler it checks the parts, limits, and tables of the Overview, each table equal to what `09-overview.py` writes, the line numbers of its copy list, and the sections, columns, and bold words of the rest. An edit that shifts lines makes it name the document. `09-overview.py lines` rewrites the numbers of every document, and `/finish` and `/merge-pr` run it after every rebase.
- **Stage:** `<stem> overview` of `07-checks.py` (`09-overview.py check <doc>`; for a header without an Overview only the copy lists of other documents that take its pieces) checks that:
  - every example compiles and runs, and each result is what `debug` prints;
  - the pieces of each row of the copy list, pasted in order, compile with a use `05-extraction.py` instantiates (its NOTE names a row no such use fits, which the session then compiles by hand once).

  It also lists each row whose code or contract comment changed since its text was written, to be rewritten or confirmed (`09-overview.py confirm`).
- **One-Pass Test:** it is for every new or rewritten Overview. `09-overview.py read` shows it in small parts, without Copying by Hand, which the tool writes, to a new `general-purpose` agent on the session's model, which opens nothing else and knows nothing of the work. For each sentence, row, and note it says in its own words what it means, marked CLEAR, or STUMBLED where it stopped, reread, guessed, or met a word nothing had explained. The next part appears only after its answers.
  - Three mistakes are planted in its copy: an unknown word, a missing "of what", and a contradiction. A reader that calls one of them CLEAR or opens another file does not count and is replaced once.
  - The session compares every meaning with the header. A wrong one fails, marked CLEAR or not. The reader then solves about ten tasks with the page open, four of them short programs on new inputs whose output is checked.
  - The document passes when no meaning is wrong, no item is STUMBLED, and every task is right. Otherwise the session rewrites each failed item, and a second new agent reads the changed items in their context. There is no third reader: the session rewrites what the second fails and reports the old and new wording.
  - A later change of some items takes one reader for those items alone. The document's History line gives the readers, what they failed, and what no reader has seen.

## Mutation Testing

- **Only on Request:** no session, reviewer, or subagent runs mutants, by `04-mutation.py`, `mewt`, or by hand, unless the user asks for it in that session, and no check or review needs a `Mutation sample` line (user decisions 2026-12-21, 2026-12-22). In the library's whole record mutation testing found no wrong answer or undefined behavior, only untested boundaries of correct code and equivalent mutants, at minutes to hours a header.
- **Test Gaps:** one is shown by naming the input no test covers.
- **Records:** they leave the evidence and notes documents, and git keeps them (user decision 2026-12-21). The campaigns of 2026-11-03 to 2026-12-05 are one `## History` line each in their evidence documents; commit `bfa4ff3` holds their full records.
- **Tool:** `04-mutation.py` stays for a run the user asks for (`Docs/00-mutation.md`). Its own tester `11-mutation_tester.py` runs like any tool's.

## Extraction

- **Command:** `05-extraction.py` checks `10-grab.py` on the library. `--mode quick` samples rows and testers, and `full` takes all. Without libclang it prints SKIP. Evidence: `Docs/00-extraction.md`.
- **`ops`:** it extracts every operation of every implemented `01`–`07` row alone (`Type::member` for a struct's operation) and compiles it with `-fsyntax-only` after the template and debug headers on `$CXX` and `g++-14`. It instantiates each class or function template it reaches with the first candidate arguments (`lng`, the `Sum` and `RangeAddRangeSum` presets, `ulng`; `4`; `false`) that compile after the whole header. It fails on:
  - an extraction keeping code outside its header's include closure;
  - a public function template whose type parameter grab must infer for want of the default `03-cpp.md` (Headers) asks for (pending outside verified rows).
- **`testers`:** it runs each C++ tester's quick mode in a scratch tree, so C++ a tester writes itself extracts too. There every library header but the template and debug headers keeps only its quoted includes and its lines of the declarations the tester's files name from their include closures.
- **Mini First:** `03-consistency.py` rejects these (`03-cpp.md`, Core type parameters):
  - a contest template default naming a Core full type;
  - a mini row that lacks an operation of its full row (beside `internals:` and `missing:`);
  - an operation whose default form extracts a Core full header that is not scalar without a `full-only until` line in its evidence document naming it in a code span. This check reads the cached grab index only, on the rows whose include closure is indexed, and reports how many rows wait; `05-extraction.py ops` always runs it.

  Findings on support targets of packages the mini-first decision opened (`10-decisions.md`, 2026-11-05 Mini-First, Completeness First, Extraction) and on rows or packages not yet verified are counted in `mini_first_pending` (`--lists` names them) instead of failing.

## Benchmarks

- **Record:** benchmarks are separate from correctness. Record CPU, compiler and flags, interpreter, input sizes and distributions, seeds, warmup and repetition counts, medians, memory, and the compared implementation. Verify outputs inside the benchmark so the work cannot be optimized away.
- **Drivers:** they are `<NN-name>_benchmark.py/.cpp` beside the tester (`00-<stem>_benchmark.*` for a folder-wide driver). Raw logs `*_benchmark.json`/`.jsonl` are written beside the driver and are ignored by git. Of the results, commit only the summary table with conditions and medians in the header's evidence document.
- **Inputs:** cover small, typical, large, and adversarial ones and every dispatch threshold. Set no fixed timing gates across machines.
- **Same Machine Code:** a change to a header that moves declarations or changes access labels, include paths, or comments and nothing else (`03-cpp.md`, API Contracts) is neither timed nor rerun through the tests and coverage run it already passed. That holds when every build of its tester, and of a Core full header's benchmark driver, compiles each function to the same machine code on the deciding compiler: the object files' code sections compared by symbol, relocations by target name (user decisions 2026-12-11, 2026-12-18). Any difference makes it a speed change (below).
- **Speed Changes:** one is adopted only on A/B evidence against the previous header in the ISA and scalar builds. It is measured at `-O2` alone, the level the judges compile at, and on the deciding compiler alone, the newest GCC a target judge runs (`03-cpp.md`, Toolchain and Judges; `g++-15` today) (user decision 2026-11-30). The `CXX=g++-14` run of Package Checks tests correctness.
- **Counters:** the evidence is cycle and instruction counts (`perf stat` or perf_event_open counters), since wall-clock varies by about 10% here.
  - The passes run under the exclusive reservation (Memory Safety), and the session starts nothing else meanwhile, since an ungated process (an edit's validator, a hand-run binary) still disturbs the counters.
  - Reject a difference within noise, and rule out layout effects with `-falign-functions=64 -falign-loops=32` or `06-compare.py run --shuffle K` (shuffled links).
  - Time a branchy kernel over a pool of random operands (one repeated pair trains the branch predictor).
  - Re-measure a remaining gap on the final header before fixing it.
- **Full Gate:** the finished header is compared once more against the previous header, in its scalar and ISA builds and in an `-O2 -march=native -mno-avx512f` build, as AtCoder and Library Checker compile. This machine's instruction set without AVX-512, which the library never uses, stands in for their CPUs (`03-cpp.md`, Toolchain and Judges).
  - A row more than 3% slower in one of the three is a losing row.
  - The gate takes two passes over every row, and a third that reruns the whole binaries of each build with a row more than 2% slower. A disturbed measurement shows as a loss and is timed again, and rows depending on earlier state move with the binary (user decisions 2026-11-30, 2026-12-11).
- **Comparison Tool:** `06-compare.py` runs both (Speed Changes, Full Gate) from the header's `<NN-name>_compare.cpp` rig and prints the `Comparison:` line the evidence records (`Docs/00-compare.md`).
  - A change meant to leave the machine code alone (a move, a rename, a comment) is shown so by `06-compare.py same <header>`. It compares every build's assembly function by function and prints `same: IDENTICAL` with the `Machine code` line the evidence records (Coverage, Printing Only).
  - `06-compare.py tokens <header> [ref]` shows an unchanged token sequence (`03-cpp.md`, Style).
- **Judge-Unverified:** the Evidence cell of allocation, alignment, and page-size changes says `judge-unverified`, which `plan.py waiting` lists, until the user's submissions confirm them: local counters cannot see the judge's caches (Zen 3, 512 KB L2).
- **Optimization Candidates:** a Core full header's evidence document keeps `### Optimization Candidates` under `## Benchmarks`, a table `Operation | Candidate | Verdict | Evidence` that names every operation of the inventory row (`01-principles.md`, Profiles).
  - They come from every place that can name one: the catalogs and judge leaders (`@researcher`, `@speedscout`), review limits, earlier evidence and History, a profile of each recorded benchmark, and a walk over each operation.
  - The walk goes through these classes: another algorithm; another reducer or representation per modulus or size class; a branch against a select; a compile-time or cached constant; a dispatch threshold; an ISA kernel; independent chains in place of one dependent chain; inlining and code placement; allocation; parsing and formatting. An operation it leaves empty gets one row, `none found`, naming what was examined.
  - A loss a stage leaves against the previous header is a candidate too: it is removed, shown to lie outside the source, or kept as a trade-off under Mixed Rows. A row lies outside the source when both headers compile it to the same instructions under another code placement (equal instruction counts). No source change can fix it, so it is recorded as placement without a candidate, while a row whose instructions differ needs one (user decision 2026-11-30).
- **Verdicts:** a verdict is `adopted` or `rejected` by the A/B rule above, its Evidence cell naming the compiler (`GCC 15`). One measured on a compiler other than the deciding one is undecided.
  - `rejected` may also rest on one of three arguments, written `argument:` and never a predicted cost: outside the ISA set, a contract change the user declined, or the adopted form's own operations plus more on every input (user decision 2026-11-18).
  - `other owner` hands the numbers to that package's note.
  - Once the rounds have ended (Rounds below), an open candidate gets `follow-up`, its Evidence cell quoting the `plan.py follow-up` line.
- **Mixed Rows:** a candidate that wins some rows and loses others is decided in the order below (user decisions 2026-11-17, 2026-11-30). Every row it leaves more than 3% slower than the previous header is recorded in the evidence as a trade-off (the rows that lose, the rows that win, the date) and reported at `/finish`, headline rows first.
  - **Dispatch:** when something the header can see splits the winners from the losers (a modulus or value class, the word size, a length, a flag cached with the modulus, the operator, an instruction-set macro of `03-cpp.md`, a static against a dynamic type), the header dispatches on it and nothing loses.
  - **Headline Rows:** the evidence document lists once the operations and types most contest code uses. Over these rows of the types the candidate changes, the form whose geometric mean over the row families is more than 3% worse loses.
    - A family is the rows of one operation such as `pow`, construction, `inv`, or `batchInv`, else of one kernel. It gives one value, the geometric mean of one form's cycles against the other's over its rows and the judged builds, a modelled CPU (Other CPUs) counting as one more build.
    - A family none of whose rows changed is left out of the mean, and any other family counts every one of its rows. A row counts as changed when its instruction count differs by more than 0.3% in a build or its cycles move more than 3% the same way in every build (user decision 2026-12-06).
  - **Remaining Rows:** when the headline means are within 3%, the other rows decide the same way, each family counted once.
  - **Simpler Form:** within 3% there too, the form without assembly, without an extra dispatch, and with fewer lines wins.
  - **Question:** when the chosen form leaves a headline family more than 10% slower than the other form would, the user is asked at `/finish`. Any other verdict is only reported (user decision 2026-11-26).
- **Other CPUs:** the counters are this machine's (user decisions 2026-11-17, 2026-11-19). A candidate that removes instructions, mispredicted branches, or steps of a dependent chain is adopted on them, since that carries to any x86 CPU.
  - A candidate that wins only in cycles (latency or port use) is also run through `llvm-mca` on its kernel with `-mcpu=znver3`, `-mcpu=znver4`, and `-mcpu=skylake` (the class of the CPU reported for Codeforces). Each model counts as one more build in the means of Mixed Rows, whether it shows a gain, none, or a loss (user decision 2026-11-30).
  - No header dispatches on a CPU (`03-cpp.md`), and no table size is tuned to one CPU's cache sizes (user decision 2026-11-30).
  - A threshold is recorded with the CPU it was tuned on, and only the maintainer's submissions confirm a judge.
- **Core Mini:** it records its scaling (n, 2n, and 4n against its complexity) and its speed ratio to the full type built without ISA flags on its main rows. These are the operations contest code calls in loops (for a modint construction from integers, the operators in element-wise loops and dependent chains, power, inverse, division, and stream I/O), never internals or a rare operand class alone. Each constant-factor speed-up it takes is listed with its gain and its cost in lines, within the budget of `01-principles.md` (Profiles, Core mini) (user decision 2026-12-19).

### Optimization Sweep

These rules hold for the sweep of a Core full header (user decisions 2026-11-17).

- **Order:** the Core full headers whose hot code it calls are swept first.
- **Matrix First:** before a candidate is timed, the benchmark holds a row for every operation on every dispatch class (modulus or value class, word size, length range), with predictable, random, and worst-case data, in a dependent chain and as independent calls. For data beyond a few kilobytes it holds sizes on both sides of each cache level and records cache misses, and a lookup table of that size has a row that evicts it between calls.
- **Budget:** each row states its expected cost in basic operations (multiplications, divisions, mispredicted branches, and cache misses per element or call). A measured cost more than 10% above it is a candidate.
- **Generated Code:** the compiled code and counters of every hot kernel are read on the deciding compiler, and what they show (a jump where a select was meant or the reverse, a call that was meant to be inlined, a redundant move or extension, a loop left scalar) is a candidate.
- **Final Set:** before the header is written, each adopted candidate is timed removed alone from the full adopted set, and each threshold against its neighbouring values. A piece that no longer wins is dropped, and a candidate adopted afterwards is timed against that set (user decision 2026-11-18).
- **Schedule:** the runs are (user decisions 2026-11-26, 2026-12-02):
  - each candidate gets one `06-compare.py` decision run on the deciding compiler and the tester's quick mode on the local `g++`;
  - each stage that installs code gets the tester's full mode on the local `g++`;
  - the final-set check is one `06-compare.py` run with a side per removed piece or threshold value;
  - at the end come, in this order, the cleanup check, the last round with its gates, and the final review (Rounds), each of which can still change the header, then the full gate as a record (Gate Loop) and once the package's final checks (Package Checks) on the header they left unchanged (user decisions 2026-12-02, 2026-12-07). `/speed-sweep`'s verification follows the landing (Rounds).
- **Judge Leaders:** a header with a Library Checker problem is `verified` only after `/speed-sweep` has compared it with the fastest submissions and every difference it lists is in the table.
- **Cleanup:** a prototype with one switch per candidate stays out of the header (its durable copy: `CLAUDE.md`, Output economy). The installed header has every switch resolved to its verdict and repeated code merged (`03-cpp.md`, Style). It is accepted only when every row of the comparison driver keeps its checksum and its instruction count against the build before the cleanup. A row that differs is explained or the cleanup step is undone (user decision 2026-11-18).
- **Rounds:** a round is one `@reviewer` review whose brief asks for optimization candidates, with the decision runs of what it and the work since the last review named (own ideas, budgets, generated code, losing gate rows) (user decision 2026-12-07).
  - Rounds belong to Core full headers alone (user decision 2026-12-19). A package gets at most 8, run by `/package`, counted across its sessions and recorded as `Rounds: <n>` under the evidence document's `## Benchmarks`.
  - They end early with the first that adopts no candidate moving a headline row family by more than 3%.
  - One final review follows, whose brief asks for no candidates, only wrong answers, undefined behavior, test gaps, evidence that misstates the code, and rule violations. Its findings are fixed, and a fix is checked by its tests and a review of that fix alone.
  - A candidate open when the rounds end gets the verdict `follow-up` and does not keep the package from `verified`. Follow-up work on a verified one gets 3 rounds and its final review.
  - `/speed-sweep <id> scout` is no round. It runs before a Core full package's first round, so that the leaders' ideas are its candidates. What `verify` finds after landing is a follow-up.
- **Gate Loop:** while rounds remain, a gate whose losing rows name a new candidate is followed by decision runs and another gate (user decisions 2026-11-30, 2026-12-02, 2026-12-07).
  - The full gate on the header the package is verified with is a record: its losing rows are recorded as placement or trade-offs and name no candidate. A correctness fix made after it is followed by a gate on the rows whose code changed (`--since` the full gate's header), not by another full gate, and that gate keeps the record current for the rows it timed.
  - A gate after a round times only rows whose compiled code changed. `06-compare.py run <rig> --gate --since <the header the last gate timed>` finds the symbols whose instructions or data differ in the judged builds (`changed` lists them) and times every row whose function can reach one of them or be reached from it, and every row when a differing symbol has neither relation to any row (`00-compare.md`, `run --gate --since`). The other rows keep their verdict, since identical instructions under another placement name no candidate.
  - The evidence records the `Comparison:` line of that full gate (on the verified header, or on the one before such a fix) with the `--since` line after it. A run that lands `partial` may end on a filtered gate, whose evidence names the full gate it rests on, the symbols listed, and the rows timed again.
  - A row added to the rig is timed against the base at once (`--gate --filter` on the new rows), so that no full gate meets a row never compared with the previous header.
- **Stale Evidence:** the evidence records the compiler versions and the blobs of the Core headers the benchmark includes. The comparison is stale only when the deciding compiler's version, the rig, or the blob of one of those headers changes (user decision 2026-11-26). It is then rerun before the next status claim (`/finish` reports a stale `Comparison:` line).
