# 06-compare.py

## Overview

This tool shows whether a changed header is faster or slower than before. It builds the same benchmark with the old and the new header and runs both in turn. It then prints how the two differ on average, and lists every operation that became slower. Use it for each speed change to a full type of `01-Core`, the long, fast version of a type such as `ModInt`. It can also show that a change moved code without changing the compiled program. When such a comparison is needed, and how a result is judged, stands in [05-testing.md](../../00-Guidelines/05-testing.md), under Benchmarks.

**Terms:**

- **Rig:** the benchmark program of one header. It times every operation on fixed inputs.
- **Row:** one operation on one type and one kind of input. The rig prints one line for it.
- **Side:** one version of the headers. The usual sides are the old and the new version.
- **Build:** the rig compiled with one set of compiler options.
- **Pass:** one run of every compiled program.
- **Gate:** the final comparison of a finished header with its old version.
- **Symbol:** a function or a data object in a compiled program.
- **Checksum:** a number computed from all results of a row. Equal checksums show that two sides computed the same.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/06-compare.py' run <rig>` | Compares the header in the working tree with its last commit |
| `python3 '96-Local Testing/06-compare.py' run <rig> --gate` | Makes the final comparison of a finished header |
| `python3 '96-Local Testing/06-compare.py' run <rig> --gate --since <ref>` | Times only the rows whose compiled code changed since `<ref>` |
| `python3 '96-Local Testing/06-compare.py' show <log.json>` | Prints the summary of an earlier run again |
| `python3 '96-Local Testing/06-compare.py' triage <log.json>` | Lists the rows of a recorded run that became slower, grouped by operation and kind of type, the largest loss first |
| `python3 '96-Local Testing/06-compare.py' changed <rig> --since <ref>` | Lists the functions whose compiled code changed |
| `python3 '96-Local Testing/06-compare.py' same <header>` | Shows whether every build of the header compiles to the same program as its last commit |
| `python3 '96-Local Testing/06-compare.py' tokens <file> [ref]` | Shows whether only comments and spaces changed |

## Contracts

### Scope

This document covers [`06-compare.py`](../06-compare.py), the A/B comparison `05-testing.md` (Benchmarks) requires for a speed change to a Core full header, and the rig header [`00-perf.hpp`](../00-perf.hpp) (C03/C16). The tool compares the working header with its previous version on the deciding compiler in three builds and, as a gate, in a fourth as AtCoder and Library Checker compile. It replaces the scratch scripts C03/C16's sweep used, so anyone can rerun the comparison behind a verdict (user decision 2026-11-17).

### Sides

- **Usual Sides:** `base` is `01-Core` exported from a git ref (`--base`, default `HEAD`), `work` the working tree.
- **Further Sides:** `--side NAME=DIR[,MACRO...]` adds a directory of headers that comes first on the include path, with `-DMACRO` options. A prototype with switches is compared this way before the header is written.

### Builds

- **Deciding Compiler:** the first of `--compilers`, default `g++-15` alone (`03-cpp.md`, Toolchain and Judges; user decision 2026-11-30).
- **Three Builds:** each side is built with the deciding compiler three times:
  - scalar: `-O2`;
  - ISA: `-O2 -mavx2 -mbmi2 -mfma`;
  - layout: `-O2 -falign-functions=64 -falign-loops=32`.
- **Gate Builds:** `--gate` adds an `-O2 -march=native -mno-avx512f` build on the deciding compiler, without AVX-512 (`03-cpp.md`, Toolchain and Judges; user decision 2026-11-30). When `--compilers` names further compilers, it adds the scalar build on each.
- **Layout Build of a Gate:** `--gate` leaves out the layout build, a third of a gate's builds and of its passes. A gate judges rows. A losing row's placement is read from its instruction counts and, where a round needs it, from a decision run on that row, which keeps the layout build (user decision 2026-12-02).
- **How They Are Built:** through the test runner's `Builder`, with ccache. Each compile runs in a scope of its own that the memory gate admits by `--build-mb` ([00-parallel.md](00-parallel.md), Concurrent Builds).

### Timing

- **Passes:** every binary runs once per pass, interleaved, pinned to one CPU with `taskset` (`--core`, default 5).
- **Value of a Row:** its minimum cycle count over the passes, with that pass's instruction and misprediction counts. Interleaving and the minimum remove the thermal drift this machine shows under sustained load.
- **Number of Passes:** a decision run takes three passes. `--gate` takes two over every row and a third in each build where a row runs more than `--recheck` (default 2%) slower than `--against`. `--passes` sets the passes over every row (user decision 2026-11-30).
- **Third Pass:** it runs every binary of such a build whole, as the first two did, so a row whose cost depends on what ran before it in the process keeps its history. The earlier third pass ran the losing rows alone and read inverse chains at 0.61 to 0.69 of the base in one gate and 2.9 to 3.4 in the next, on unchanged code (`10-decisions.md`, Before the Freeze; user decision 2026-12-11).
- **What the Log Keeps:** beside each row's minimum, every cycle count it read, one a pass (`cycles`), and the builds the third pass ran (`recheck_builds`).
- **Machine Alone:** the passes hold the memory gate's exclusive reservation (`_00_memory_gate.py`). They start once no other gated run of any session runs and hold every other run back until they end, while the builds before them share the machine (user decision 2026-11-26).

### Unfinished Runs

- **Progress File:** a run writes each row to `<log>.part` as its line arrives, and each binary run it has finished (user decision 2026-12-02).
- **Continuing:** the same command continues a run that was stopped (a closed lid, a kill, a failed checksum fixed since). It rebuilds the binaries, takes every finished binary run from the file, and makes the others.
- **Other Conditions:** a file written under other conditions is kept as `<log>.part.old`. The conditions are the rig, the header blobs of any side, the base commit, the compiler versions, the CPU, the passes, the filter, `--gate`, `--recheck`, and `--against`.
- **Suspended Machine:** a row during whose timing the machine was suspended is left out of that pass and timed once more at the end, as the third pass times its rows. The sign is that the difference of `CLOCK_BOOTTIME` and `CLOCK_MONOTONIC` moved by over half a second between two row lines. Eight such turns in a row fail the run.
- **Time Limit:** a binary past `--timeout` fails the run with its name.

### Shuffled Links

- **What It Adds:** `--shuffle K` adds, for each judged build, K builds compiled with `-ffunction-sections` and linked by `ld.lld` with `--shuffle-sections=*=<seed>` for the seeds 1 to K, named `<build> shuffle<seed>`. Each places the functions in another order (chosen 2026-11-19, built 2026-12-14 in R1).
- **How It Is Read:** they are no judged builds. A row a build and one of its shuffled links disagree on is listed under `layout`, as with the layout build. A loss that every shuffled link keeps is no placement effect.
- **Missing Linker:** without `ld.lld` the run prints `SKIP shuffled links` and builds none.

### Checksums

- **Agreement:** a row's checksum must agree between all sides of a build and between passes, and all binaries must print the same rows. Otherwise the run fails and writes no log.

### Summary

- **Figures:** per side and build, the geometric mean of the ratios to `--against` (default `base`) and the number of rows more than `--loss` (default 3%) slower or faster.
- **Losing Row:** a `losing` row is over the line in at least one judged build, every build but layout. It is listed with its ratio in every build.
- **Layout Row:** a `layout` row is one the scalar and layout builds of a compiler disagree on, a hint at code placement that the row's instruction counts confirm or refute (`05-testing.md`, Benchmarks).
- **Recorded Run:** `show <log.json>` prints the summary of a recorded run again.

### `triage`

`triage <log.json>` reads a gate (user decision 2026-12-02).

- **Families:** it shows the losing rows of `--side` as families, one per operation and class of type, largest loss first. The class is the type's name up to its first lower-case letter, so `S32`, `S32b`, and `S32pow2` are one class.
- **What a Family Shows:** its row count of the family's rows, the span of its cycle and instruction ratios per judged build, and its types.
- **Earlier Gate:** `--previous <log.json>` adds the rows that are new, gone, and grown by more than `--loss` against the gate before.
- **Headline Operations:** `--headline <regex>` of the headline operations the evidence document lists adds the means the Mixed Rows rule compares. They run over the rows whose instructions differ by over 0.3% or whose cycles move over `--loss` the same way in every judged build, each operation counted once.

### Record

- **Log:** `<rig stem>.json` beside the rig (git-ignored).
- **Comparison Line:** the last summary line starts with `Comparison:`. It holds the date, the blobs of the rig and of every `01-Core` header the rig includes, the base commit, the compiler versions, the CPU, the passes with the number of rows the third one timed, and the row and losing-row counts.
- **Partial Gate:** a run that did not time every row says so before its row count (`only the rows changed since <--since>` or `only the rows matching <--filter>`). `gaps.py` reports such a line as `NOT THE FULL GATE`, since only a gate over every row closes a package (`05-testing.md`, Gate Loop).
- **Where It Goes:** into the header's evidence document under `## Benchmarks`. `/finish` (`gaps.py`, Comparison record) reports it stale when a compiler version or one of those blobs has changed (`05-testing.md`, Stale Evidence).

### `changed`

`changed <rig> --since <directory or git ref>` names what a gate after a round must time again (`05-testing.md`, Benchmarks, Gate Loop; user decision 2026-12-02). It only reports.

- **What It Compares:** it compiles the rig to assembly with the headers of `--since` and of the working tree in the scalar, ISA, and native builds. The layout build holds the scalar build's instructions under another alignment.
- **What It Lists:** every symbol, function or object, whose digest differs, with the builds it differs in and its demangled name (`c++filt`).
- **Digest:** a symbol's digest covers its instructions and data, so moving a header's lines changes nothing, while a changed jump target, constant, or table does:
  - local labels are numbered in order of appearance, and a constant label stands for its content;
  - alignment, section, and unwind directives and the line marker around an inline assembly statement are left out;
  - the line number an assertion passes to `__assert_fail` is masked (x86-64);
  - `-fmacro-prefix-map` gives both header directories one name in `__FILE__`.
- **Numbered Arrays:** an array GCC numbers for an initializer list (`C.35159.337`) stands for its content like a pool label.

### `run --gate --since`

`run --gate --since <directory or git ref>` chooses the rows to time itself (user decision 2026-12-02). Without `--gate` it is refused, since a decision run builds no native build.

- **What It Reads:** the symbols of `changed` and, from the working tree's assembly, which symbols each symbol names (calls, jumps, addresses, and data).
- **Function of a Row:** with the filter `--where` the rig lists the offset of the code that would time each row. `nm` turns it into the function the row runs in: its `Rows::net` instance, or the function GCC inlined that into. A `.cold` part counts as its function.
- **Timed Rows:** a row is timed in each of these cases:
  - a differing symbol can be reached from its function;
  - a differing symbol can reach its function, as the driver that sets a modulus before its rows does;
  - its function reaches an object (a symbol typed `@object`, or a `.comm` block) that a differing symbol reaches or that names one. This is state the one may write and the other read, as `setMod` and a product do, while a function both call is no relation.
- **Unrelated Symbol:** when a differing symbol can neither be reached from the function of any row nor reach one (a static initializer), every row is timed and the symbol is named.
- **Rows Left Out:** the other rows keep their instructions, which is what the rule asks. Where GCC has inlined every row of a type into one function, the choice is that whole type, as the manual rule had it.
- **All Rows Chosen:** the rig's `wanted()` holds under `--where`, and a run in which every row counts is the full gate, one process a binary, with a full gate's `Comparison:` line.
- **No Row Chosen:** nothing is timed, and the run still prints the `Comparison:` line, with 0 passes and 0 rows. The evidence records it after the full gate's, as that of any `--since` gate (follow-up 4 on SUP48).

### `same`

`same <header> [--base REF|DIR] [--printing|--moved]` gives the evidence `05-testing.md` (Benchmarks) asks of a change that only moves declarations or access labels: the same machine code in every build. It takes a header of any library folder.

- **Builds:** on the deciding compiler it compiles every build of the header's tester in `--mode` (default `full`, so the sanitized builds too) and the judged builds of its rig (scalar, ISA, and native, as `changed` compiles them). It compares each build function by function.
- **Tester and Rig:** the tester is `96-Local Testing/<folder>/<stem>_tester.py` unless `--tester` names another. A rig exists only in `01-Core`, and `--rig none` leaves it out. `--also SCRIPT` adds a script's builds, run without arguments (a benchmark driver).
- **Two Versions:** the headers of `--base` and those of the working tree. `--base` is a git ref (default `HEAD`), whose library headers of `01`–`07` are laid over the working tree's, or a directory of `01-Core` headers for an `01-Core` header.
- **How the Tester Runs:** in a copy of the files git lists under `01`–`07` and `96-Local Testing`, the same path on both sides, with ccache off and the compiler replaced by `06-compare.py cxx`:
  - each compile writes its assembly without debug and link options, digested per symbol as `changed` digests a rig;
  - it leaves an empty object or a program that exits 0 printing nothing, so no test runs;
  - a job of the tester whose checks fail on that output ends alone while the others go on;
  - a query (`-fsyntax-only`, a version) reaches the compiler unchanged.
- **Sanitized Builds:** more is made equal before the digest:
  - the sanitizers' location records lose their line and column words, and ASan's frame descriptions their variables' lines;
  - every numbered data label stands for its content, and the alignment of data counts with the label it stands above, so that constants may swap places but not change their alignment;
  - the number of a closure type in a sanitizer's type name goes, with the padding and the two sizes in ASan's table that follow its length;
  - ASan's table of globals counts as a set.
- **Line per Build:** `IDENTICAL <source> <flags>: N functions`, or `DIFFER` with the differing functions, a build made on one side only, or one failing on one. A compile that fails alike on both sides, a rejection the tester checks, prints `IDENTICAL` with `the compile fails on both sides`.
- **Last Lines:** the result, `same: IDENTICAL|PRINTING ONLY|DIFFERENT|INCOMPLETE, <d> of <B> builds differ, <F> functions identical, <P> printing functions differ, <compiler> <version>, base <commit>, header blob <12 hex>[, header blobs ...]`, and then the evidence line. The exit is 1 unless IDENTICAL or PRINTING ONLY.
- **Evidence Line:** for IDENTICAL or PRINTING ONLY against a git ref, ``Machine code (YYYY-MM-DD, header blob `<12 hex>`, base blob `<12 hex>`): identical|printing only against <commit>, ...``:
  - a `Coverage run` line must name its base blob for the record to accept it (`plan.alike`; `gaps.py`). `04-mutation.py check`, by hand, reads `Mutation sample` lines the same way;
  - an identical one keeps a Core header's `Comparison:` line current (`05-testing.md`, Coverage, Printing Only).
- **Incomplete:** INCOMPLETE names a script that did not run to its end, whose later builds went uncompared.
- **Limits of the Comparison:** `same` sees only the builds a script makes before it stops. A check that fails on the empty output ends that job's later builds, which the other side loses too, so they compare equal by absence. A job whose builds follow its first run therefore reports fewer builds than the tester makes (`03-barrett` makes all of its own). It compares code and data, not what a test would print.

### `same --printing`

`--printing` is for a header whose only new code prints (user decision 2026-12-20; `07-checks.py`'s `<stem> printing` stage).

- **Builds:** it runs the tester of `--base` on both sides, since the work tester's new printing test compiles against one header only. It compiles every unit with `-fno-inline`, so a function inlining `<<` keeps its own code.
- **When a Build Passes:** a build whose differing functions are all printing code passes as `PRINTING <source> <flags>`, the repeated builds of one source and flags alike on each side.
- **Printing Code:** `printing()` accepts a demangled stream `operator<<` or `debugView`, their parts and lambdas, or a function every caller of which in the symbols' references of either side is printing code.
- **What It Proves:** the rest is unchanged only for what the base tester's builds instantiate. So `07-checks.py` runs it only when the tokens outside printing code and access labels are unchanged against the newest commit whose blob the evidence covers (`printing_base`).

### `same --moved`

`--moved` is for a header whose declarations only moved (user decision 2026-12-23; `07-checks.py`'s `<stem> moved` stage).

- **Blocks First:** before it builds anything it compares the header and its Lite form with `--base` (a git ref) block by block (`_00_layout.moved`). They must hold the same declarations with the same code, whatever their order, spacing, group labels, and comments. What [00-layout.md](00-layout.md) never lets move keeps its place.
- **Output:** it prints `moved: the same blocks as <ref>`, or `moved: DIFFERENT, <n> findings` with one line each and exit 1. Then it runs the comparison above.
- **Lite Form:** an identical run prints a second `Machine code` line for the Lite form, with `lite blob` in place of `header blob`, so that its coverage record stays current too.

### `tokens`

- **What It Compares:** `tokens <file> [ref|file]` compares the comment-stripped tokens of a file, adjacent string literals joined, with those of a git ref (default `HEAD`) or another file. `cpp_tokens()` of `_00_cpp_test_runner.py` reads them, which `04-mutation.py` also uses for changed lines (user decision 2026-12-20).
- **Output:** `tokens: IDENTICAL <file> against <base>, <n> tokens` (exit 0), or `tokens: DIFFER` with the first differing token, its line on each side, and five tokens around it (exit 1).
- **Use:** it is the evidence of a conversion's comments and layout step (`03-cpp.md`, Style, Line Length). It builds nothing and runs uncapped.

### Memory

- **Cap of a Run:** `06-compare.py` is an entry point of `_00_memory_cap.py` (`ENTRY_NAMES`; user decision 2026-11-23, SUP33). Its `ensure(mb=2 * BUILD_MB + 1024)` runs it in a scope capped at 14,624 MB, which the memory admission gate opens for its recorded peak. That is two builds at once: one build of the modint rig peaks at 6.6 GB since 2026-11-26 (C03/C16).
- **Scope of a Build:** since 2026-12-04 each build runs in a scope of its own outside that cap. The gate admits it by the peak `.run-stats.json` holds for this rig, compiler, and build, plus the gate's margin (`build_mb()`; at least 1,024 MB). A passing build records its peak, so a small rig's builds no longer wait for the modint rig's memory (follow-up 3 on SUP48).
- **Build without a Record:** it reserves `BUILD_MB` = 6,800 MB. `--build-mb` overrides both, also after a failure at the cap, whose message names it.
- **What the Cap Covers:** only a run whose builds stay inside (the gate or the scopes off). An unrecorded run reserves `OWN_MB` = 4,096 MB for itself, not the cap (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Memory Admission Gate).

### Writing a Rig

- **File:** a rig is `96-Local Testing/01-Core/<NN-name>_compare.cpp`. It includes `00-perf.hpp` and the header under test by its file name (`#include "07-modint.hpp"`), so each side's copy is found first.
- **One Call per Row:** it calls `Rows::run(type, name, per, gen, f, chk)` once per row:
  - `gen` prepares the input from `rows.rng` outside the timed region;
  - `f` is the kernel;
  - `chk` digests its output into the checksum;
  - `per` is the number of units of work in one `f()`, so the counts print per element or per call.
- **Same Data:** the row's generator is seeded from its name, so every side and build sees the same data.
- **Repetitions:** a row runs 3 warm-up and 15 timed repetitions and prints the repetition with the fewest cycles as `type|row|cycles|instructions|misses|checksum`.
- **Filter:** the first program argument is a comma-separated filter matched against `type row`. The filter `--where` times nothing and prints `type|row|offset` per row, the place in the binary of the code that would time it (`run --gate --since`).
- **Difference of Two Kernels:** `Rows::net(type, name, per, gen, f, base, chk)` prints the counters of `f` less those of `base`, timed in the same repetition. The difference of two minima is noisier than a plain row.
- **Evicting Row:** `Rows::net` serves the evicting row of a lookup table. `base` touches 64 KB (1024 cache lines, more than a 48 KB first-level cache holds) before every call, and `f` does the same and then calls the operation. So the row is the operation's cost with its table out of the first-level cache.
- **Choice of Rows:** rows follow the benchmark matrix (`05-testing.md`, Matrix First). A branchy kernel reads a pool of random operands, and a dependent chain and independent calls are separate rows. An input whose cost depends on a data class (zero, residue or non-residue, sign) has a predictable row and a mixed one.

### Reading the Results

- **This Machine Only:** the counters are user-space hardware counters of this machine (`perf_event_open`; `kernel.perf_event_paranoid` at most 2). They say nothing about a judge's CPU: `05-testing.md` (Other CPUs) states what carries over.
- **Very Cheap Rows:** a row cheaper than about one cycle per unit moves by several percent with code placement alone. The layout build and the `layout` list are the tool's only defence, and such a row is read with its instruction count.
- **Shorter History:** a row whose cost depends on what ran before it in the process (a type's inverse or root tables, stream and allocator state) is timed under a shorter history by every run with a row filter, `--filter` and `--since` (Timing gives the readings this caused). The gate's third pass keeps the full history, and the log's `cycles` show each pass's value.
- **No Verdict:** the tool does not decide. Verdicts follow `05-testing.md` (Benchmarks, Mixed Rows) and are recorded by hand in the candidates table.

## Feature-to-Test Map

The tester is [`18-compare_tester.py`](../00-Tools/18-compare_tester.py), whose docstring lists every test. The quick tests use fixtures and fake binaries. The full run builds a small rig with the real compiler against the real tree.

| Feature | Test |
|---|---|
| a side slowed eightfold is listed as losing and gets the gate's third pass over its whole binaries | `test_e2e` |
| `--since` times the two rows of three whose code a changed header moves | `test_e2e_since` |
| `--shuffle` builds its shuffled links | `test_e2e_shuffle` |
| `same` finds `03-barrett.hpp` with moved lines identical in every build and a changed constant different | `test_e2e_same` |

## Commands and Results

| Run | Result |
|---|---|
| 2026-12-22: `18-compare_tester.py`, full, g++ 16.2 | PASS, 28 tests, 418 s beside other builds, peak 3,421 MB |
| 2026-12-14: `18-compare_tester.py`, full, g++-14 14.4.1 | PASS, 26 tests, 241 s beside other builds, peak 3,545 MB |
| 2026-12-14: `same` on `03-barrett.hpp`, g++-15 | `same: IDENTICAL`, 8 builds, 391 functions, 26 s |
| 2026-12-14: the same with three lines added above the header | identical in all 8 |
| 2026-12-14: the same with `>> 63` for `>> 64` in `Barrett32::reduce` | 6 of 8 differ |
| 2026-11-23: `--help` (SUP33; the cap of 2026-11-26) | `MEMORY ... cap=14624MB`: runs capped |

```bash
python3 '96-Local Testing/00-Tools/18-compare_tester.py' --mode full
CXX=g++-14 python3 '96-Local Testing/00-Tools/18-compare_tester.py' --mode full
python3 '96-Local Testing/06-compare.py' same '01-Core/03-barrett.hpp'
python3 '96-Local Testing/06-compare.py' --help
```

## Limits and Handoffs

None.

## History

- 2026-11-17 (C03, `/finish C03`): written from the sweep's scratch scripts.
- 2026-11-18 (C03, `/finish C03`): `--gate` adds the `-march=native` build as its own group (user decision); `Rows::net` for evicting rows; 10 tests passed.
- 2026-11-22 (C03/C16 `/finish`): `18-compare_tester.py` passed, 10 tests.
- 2026-11-23 (SUP33): runs capped and gated as an entry point of `_00_memory_cap.py` (user decision); `18-compare_tester.py` rerun, see Commands and Results.
- 2026-11-26 (final process change): the counter passes run under the memory gate's exclusive reservation (user decision 2026-11-26); `test_exclusive_passes` added.
- 2026-11-30 (C03, `/finish C03`, user decisions): `g++-15` alone by default; `losing` is a row over the line in one judged build (before: in the scalar, ISA and layout builds together, which hid losses of the ISA build alone); the gate takes two passes and a third over the rows more than 2% slower; `--build-mb`; `test_recheck` added, 12 tests passed on `g++` and `g++-14`.
- 2026-11-30 (C03, `/finish C03`): the gate's native build compiles with `-mno-avx512f` (user decision).
- 2026-12-02 (C03, `/finish C03`, user decision): `changed` lists the symbols whose compiled code differs from an earlier header, for the filtered gate after a round; `test_symbols` and `test_e2e_changed` added.
- 2026-12-04 (C03, `/finish C03`, user decisions 2026-12-02): a gate builds no layout build; rows are written to `<log>.part` as they are timed, the same command continues a stopped run, and a row timed across a suspend is timed again; `run --since` times exactly the rows whose reachable code differs (`00-perf.hpp` lists each row's place with `--where`); `triage` groups a log's losing rows and compares them with the gate before; heavy builds are admitted by the memory gate, not by the tool's cap. Tests `test_progress`, `test_suspend`, `test_affected`, `test_triage` and `test_e2e_since` added.
- 2026-12-05 (C03, `/finish C03`): first real use of `run --gate --since`. An array GCC numbers stands for its content, `wanted()` holds under `--where`, and a run in which every row counts is the full gate; `test_symbols` and `test_e2e_since` extended. Limit recorded: rows that depend on the process history under a row filter.
- 2026-12-14 (R1, decisions 2026-11-19 and 2026-12-11): `same` (`same`); the gate's third pass runs whole binaries and the log keeps one value a pass; `--shuffle` (Shuffled Links). Tests `test_normalized`, `test_same_lines`, `test_cxx`, `test_e2e_same`, `test_builds_of`, `test_summary_shuffle` and `test_e2e_shuffle` added, `test_recheck`, `test_measure` and `test_e2e` extended.
- 2026-12-22 (SUP33 follow-up): an unrecorded run reserves `OWN_MB` instead of its cap (Memory).
- 2026-12-23 (C03, user decision 2026-12-23): `same` no longer reports a build as different when a closure type's number gains a digit. The debug view hook of `07-modint.hpp` adds one lambda, which turned `._anon_999` into `._anon_1000` in one sanitized build of its tester; the type's name grew by a byte, and its record in ASan's table of globals carried the size, so the two functions that register the table differed (`normalized`; `test_normalized`).
- 2026-12-24 (SUP48 follow-ups 3 and 4): a build reserves its recorded peak instead of the modint rig's 6,800 MB (Memory), and a `--since` gate that times nothing prints its `Comparison:` line with 0 rows (`run --gate --since`). Tests: `test_build_mb` added, `test_e2e_since` extended.
- 2026-12-26: written in the shape of Other Documents (SUP53).
- 2026-12-26 (SUP51): `same` no longer reports a sanitized build as different when two constants of one section change places. The `.align` line of the constant after it, or the header of a named table after it, was read as part of a constant's content. Alignment now counts with the label it stands above, so a changed alignment still differs, but for a frame description of ASan, whose length depends on line numbers. The old reading hid that the moves of `03-Geometry/008` and `009` compile to the same code (`normalized`; `test_normalized`).
