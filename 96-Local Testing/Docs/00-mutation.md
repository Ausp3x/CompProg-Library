# 04-mutation.py

## Overview

This tool measures how good the tests of a header are. It makes small mistakes in a copy of the header, one at a time, and runs the tests on each copy. A mistake that no test notices points to a gap in the tests. No check of this library needs it. Claude runs it only when a person asks for it. In all its runs it found no wrong answer in the library. Which lines the tests reach is measured by the coverage run instead, which [05-testing.md](../../00-Guidelines/05-testing.md) describes under Coverage.

**Terms:**

- **Mutant:** a copy of the header with one small mistake, such as `<` in place of `<=`.
- **Caught:** a test failed on the mutant, as it should. The tables also say killed.
- **Survivor:** a mutant that passes all tests.
- **Equivalent:** a mutant that gives the same answers as the header on every input. No test can catch it.
- **Campaign:** one run over many mutants of one header.
- **Shard:** a copy of the repository. Several mutants are tested at once, each in a shard of its own.
- **Baseline:** the tests run on the unchanged header. It shows how much time and memory they need.
- **Severity:** how bad the kind of mistake is: high, medium, or low.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/04-mutation.py' install` | Installs the program `mewt`, which makes the mutants |
| `python3 '96-Local Testing/04-mutation.py' sample <header>` | Tests at most 50 mutants, made on the lines that changed since the header's last such run or, without one, since `master` |
| `python3 '96-Local Testing/04-mutation.py' run <header>` | Tests mutants with more choices, such as `--whole` for the whole file |
| `python3 '96-Local Testing/04-mutation.py' check <headers>` | Says whether the last such run, noted in the header's document, still fits the header |

## Contracts

### Scope

This document covers [`04-mutation.py`](../04-mutation.py) and the choice of the program it drives.

- **Packages:** SUP20 (tool selection and the first campaign) and SUP21 (a campaign in every package, since replaced: [decisions](../../00-Guidelines/10-decisions.md), 2026-12-11 Library and Plan Restructure, Coverage Replaces Mutation Testing). The sample is of restructure R1 (user decisions 2026-12-11 and 2026-12-12).
- **Rule:** `05-testing.md`, Mutation Testing.
- **Only on Request:** `04-mutation.py` runs only when the user asks for it in that session (user decision 2026-12-22), a whole-file campaign (`run`) included.
- **No Check Requires It:** the mutation sample was a required stage of the final checks from 2026-12-12 to 2026-12-21. Since then no check requires it, because the whole record holds no wrong answer or undefined behavior found by it (user decision 2026-12-21). `07-checks.py` has no `<stem> mutation` stage, and `/finish` (`gaps.py`) and `/merge-pr` read no `Mutation sample` line.
- **Older Campaigns:** the campaigns of 2026-11-03 to 2026-12-05 below are history, and their `Record:` lines are no longer read.

### How `mewt` Behaves

- **No Network:** at the pinned commit `src/` opens no socket and makes no HTTP request. Its only URLs are two SARIF metadata strings in `src/core/cmds/results.rs`, and `Cargo.toml` has no HTTP crate, although `tokio` is built with `full` features.
- **Mutates in Place:** mewt writes each mutant **into the target file in place** and restores it after each test or on Ctrl-C (`docs/how-it-works.md`), so it never runs in the checkout.
- **Database:** it creates `mewt.sqlite` in its working directory, so every call runs inside a shard.
- **Observed with 4.0.0:** the program does the following:
  - `run` without targets generates no mutants (`mutate` does).
  - `test --ids-file` runs one baseline, then each id, replacing an earlier outcome (`results --all` keeps one row per mutant).
  - A timed-out test is killed with its whole process group (a background `sleep` in the test left no orphan).
  - Multi-line mutants print as `Lines a-b:` in `print mutants`.
  - Severity is fixed per mutation type (`print mutations`).

### `install`

- **Ready Binary:** `install` downloads the release tarball `mewt-x86_64-unknown-linux-gnu.tar.xz` and checks SHA-256 `0e30678a7d090d112b9cf4d2d620053ca9da7c458ed5c2d94010304edded728b`. This is the release's `.sha256`, which shows the download is intact, not that the binary was built from `53b5d07`. It unpacks its regular files flat into `~/.local/opt/mewt-4.0.0/` and links `~/.local/bin/mewt` (user decision 2026-11-03).
- **Installer Script:** it never runs `mewt-installer.sh`, which edits `PATH` and shell rc files.
- **Built from Source:** on arm64, such as the macOS contributors' Ubuntu VM, or with `--source`, `install` checks the source archive's SHA-256 `a18b9c7d56e65f426c3d0013a51199ed42eced6d745de537b01825ee9400e3d7`, unpacks it with tarfile's `data` filter, and builds it with `cargo install --locked` (the optional `/setup-check` row Rust) into the same layout (user decision 2026-11-04). mewt publishes no arm64 Linux binary: its 4.0.0 assets are `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, and `source.tar.gz`.
  - The build needs Rust 1.86 or newer (`RUST_FLOOR`): crates of mewt's `Cargo.lock`, such as `idna_adapter` 1.2.2, refuse 1.85. Ubuntu 26.04 ships 1.93.1.
  - The build needs network access: cargo fetches the crates from crates.io and checks each against the checksum in `Cargo.lock`, which the archive digest covers.
- **Nothing in the Repository:** no file of the tool is in the repository.
- **Version Check:** `/setup-check` lists mewt as optional, checks that `mewt --version` is exactly the pin in `04-mutation.py`, and prints the install command. `install` warns when its `bin` directory is not first on `PATH`.
- **Permission:** the user added `Bash(mewt *)` to `.claude/settings.json` (2026-11-03). Campaigns do not need it, since the wrapper calls mewt through `subprocess`.

### `sample`

- **Header It Takes:** a C++ header outside Core full (a Core full header, a non-mini `01-Core` header but the template, debug and Debug Lite headers, prints PASS without work; `core_full()`).
  - A header with a Lite form beside it is sampled first, then the form in a workdir of its own (`<workdir>/<stem>`), each printed under `SAMPLE <path>`, and the worse exit status counts.
  - The form's line names its `lite blob` and stands in its header's evidence document (`05-testing.md`, Coverage).
  - A Lite form named alone is sampled alone with its header's tester.
  - It needs mewt 4.0.0 (a missing or other version fails with the `install` command) and runs in a memory-capped scope with `CP_TEST_PREFLIGHT=0`.
- **Lines It Mutates:** the lines changed since the blob the header's `Mutation sample` line names.
  - Once the line names the current blob, a rerun takes the scope the line records, so it samples the same mutants.
  - Without a line, or when git no longer holds the blob (a NOTE says so), the lines changed since the header at the merge base with `master`; the whole file when `master` lacks the header or there is no merge base (a NOTE says so).
  - No changed line, as after an edit of comments only, runs no campaign: it prints PASS when `check --existing` passes, and else FAIL with its reason. When the line names an older blob, it also prints the line renewed for the current one: git may drop a blob that was never committed, and a clone never has it.
- **Campaign:** the parts of `run` below with `--sample 50`, seed 1 and the default timeout, on those lines; `--workdir` keeps it, so a rerun on the same blob retests only what changed (a workdir of another header or blob is emptied first), and without it a temporary workdir is deleted afterwards.
- **Line It Prints:** the line the evidence document keeps, `Mutation sample (YYYY-MM-DD, header blob `<12 hex>`, since blob `<12 hex>`): <killed> of <total> killed[; equivalent: <id> <note>; ...]`, with `<note>` placeholders for the survivors (ids are mewt's; a note holds no `;`). A whole-file sample says `whole file` in place of `since blob ...`.
  - `sample` passes only when the document holds a line for the current blob with this run's scope and counts and names every survivor, and no other id, as equivalent.
  - Otherwise it fails naming the missing line, the differing scope or counts, the unnamed survivors or the named ids that were killed or not sampled.
  - `sample_line()` rejects a malformed line, so a hand edit that breaks the format fails loudly rather than passing.

### `run`

`04-mutation.py run <header>` is a campaign over the whole file or over the changed lines.

- **Header It Takes:** a header `0N-<folder>/<NN-name>.hpp` (aggregates excluded) with its tester `96-Local Testing/<folder>/<NN-name>_tester.py`; SKIP without mewt 4.0.0. The run reruns itself in a memory-capped scope (`ensure(force=True)`) with `CP_TEST_PREFLIGHT=0`, so `CP_TEST_MODE=full` starts no pre-flight campaign. It prints PASS without work when the record names the current blob (`git hash-object`, so line-ending attributes apply) with 0 untested, unless `--workdir` holds a campaign on that blob, which it resumes.
- **Lines It Mutates:** the lines changed since the record's blob (`git cat-file`; `changed_lines()`, user decision 2026-12-20):
  - `difflib` on the comment-stripped tokens of both texts (`cpp_tokens()` of `_00_cpp_test_runner.py`, adjacent string literals joined), every line of a statement (between `;`, `{` and `}`) holding a changed token, and for a pure deletion the statements beside the gap, so a rewrapped or recommented line offers no mutant.
  - A multi-line mutant counts when its span meets a changed line.
  - A mutant that turns `<` into `!=` (mewt's `COS`) in the condition of a `for` loop whose counter evidently starts at or below its bound is equivalent and left out of the candidates with a NOTE naming it (`bounded_counter()`):
    - The counter starts at a constant 0 or 1 against a size or count (a bound naming `size`, `length`, `count`, `n`, `m` and the like, or an integer literal at least the start, never one holding `-`) or at a start an assertion before the loop in its enclosing blocks states `<=` the bound, steps by one (`++i`, `i++`, `i += 1`) and is not assigned, incremented or taken by address in the body.
  - Every line is in scope when there is no record, with `--whole`, when the recorded blob is not in the repository, or when the current record leaves mutants untested.
  - A campaign with more than `--sample` (50) candidates in its scope, whole-file or diff-scoped, tests that many, drawn with `--seed` by severity (`stratified()`): a fifth high, half medium, the rest low, each class uniformly.
  - A share a class cannot fill passes to the next class, and what the last leaves goes back to the first that holds more.
  - `--severity` and `--mutations` narrow the candidates first.
  - Without `--mutations` the Move Removal mutants (`SKIPPED`) are no candidates.
- **Shards and Cache:** a workdir inside the checkout is refused, since every shard would copy it. One campaign runs per machine, also when sessions otherwise test in parallel (a campaign fills every core, and a timed-out mutant counts as caught, so a second campaign beside it would turn survivors into catches; user decision 2026-11-26):
  - A second waits on the lock `CP_MUTATION_LOCK` (default `$XDG_RUNTIME_DIR/cp-mutation.lock`) before it reads the free memory.
  - The run copies the working tree's tracked and untracked, not ignored files (without `OLD/` and `95-Resources/`, about 12 MB) into `--jobs` shards `s0…`, runs `mewt mutate` in `s0` (the listing must hold as many mutants as mewt's id list) and copies it with its database.
  - Each stage deals its pending mutants round-robin to its shards in an order shuffled by `--seed`, so a run the budget stops is a uniform sample.
  - A mutant's verdict is its latest outcome over all shard databases (by mewt's UTC timestamp), so a resumed run that deals it to another shard supersedes the old one.
  - Once it holds the lock, every compile of the campaign goes through its own ccache directory, `$XDG_CACHE_HOME/cp-mutation/<the first 16 hex digits of the workdir path's SHA-256>` (`~/.cache` without `XDG_CACHE_HOME`), and every such directory whose workdir is gone, or whose owner file is empty or relative, is deleted (`ccache_dir()`, user decision 2026-11-12).
  - Mutant objects are reused by nothing outside their campaign, so they stay out of the shared cache ([00-parallel.md](00-parallel.md), Cache Footprint).
  - One `003-segmenttree` mutant caches 180 KiB in the optimized build its quick and full-optimized stages share, and 2.0 MiB checked and 1.6 MiB ASan-UBSan once it reaches full-rest (2026-11-12).
  - A Core mutant compiles every build of its tester (Stages), and its cached objects reach 7.5 MiB.
  - The directory is on disk because a workdir often lies on tmpfs (`/tmp` here), where a Core campaign's objects would hold memory.
  - Hits stay within the campaign: its stages, retests and shards (2026-11-10: 307 of 464 calls hit in a cold `001-dsu.hpp` campaign) and a rerun with the same `--workdir`.
  - With `CCACHE_DIR` set, ccache reads no `~/.config/ccache/ccache.conf`, so each directory keeps ccache's 5 GiB default limit.
- **Stages:** each stage runs on the sampled mutants not yet caught. The 161 Contest testers, through `_00_contest_runner.py`, run `--mode quick`, then `--mode full --configuration optimized`, then `--mode full --configuration checked,ASan-UBSan`, with `,native` added when the tester's `--help` (read at 1000 columns, so argparse wraps nothing) lists it:
  - The last stage runs the builds the earlier stages did not run in full, so a survivor has passed every configuration in full mode.
  - The 14 Core testers, which cannot select one build, run `--mode quick` then `--mode full`.
  - A campaign sets `CP_TEST_FAIL_FAST=1`, under which a Core tester makes each build when it first runs it and runs its builds one at a time in order ([00-parallel.md](00-parallel.md), Concurrent Builds), so a caught mutant pays only for the builds up to its first failing run (user decision 2026-11-17).
  - The baseline runs the same way, so its time and peak set fitting limits.
  - Each stage first measures its baseline alone with `CCACHE_RECACHE=1`, since a mutant compiles and a cached baseline's limits would not cover that; a failing baseline stops the campaign.
  - Each mutant's test gets the timeout and memory-capped scope of `05-testing.md`, and as many shards run at once as `--memory-mb` (default MemAvailable minus 2048) holds.
  - The campaign reserves memory in the admission gate (`_00_memory_gate.py`, SUP33) in its own process: each baseline its tester's cap before the timed run, each stage part its shards times the need of the baseline's scope peak, and every test it starts passes `--need 0`, so no mutant waits in the queue while its timeout runs; a reservation still queued when `--budget` runs out stops the campaign as a budget stop (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Memory Admission Gate).
  - The mutants that timed out are then retested side by side, each test keeping its own cores (`<stage>-alone`).
  - Those still pending at a stop are kept in `campaign.json` and retested on resume.
- **Stops:** after each stage every shard's header is compared with the checkout, and the campaign scope (the wrapper and mewt only) must show no OOM kill.
  - Either failure stops the run.
  - `--budget` (default 480 minutes), checked also before each stage's baseline, interrupts mewt as Ctrl-C does.
  - SIGTERM or SIGHUP stops the run the same way, once (`_00_memory_cap.supervise` forwards both to the capped campaign).
  - A lock on the workdir refuses a second run on it, and a workdir whose header, blob, seed or sample differs is refused.
  - A rerun with the same `--workdir` resyncs the tree, tests what is untested and retests the survivors from the first stage with the current tester.
- **Output:** counts, the survivors table (mutant, severity, line, change, what its test binaries showed), `report.json` in the kept workdir, and, only for a complete `run`, the `Record:` line with the header's git blob, which is then written to git's object database (`git hash-object -w`) so a later diff scope finds it. A stopped run prints `No record` with its untested count and the stage that did not finish. Exit codes: 0 complete, 3 stopped, 1 failure, 130 interrupted.

### Builds Shared with the Unmutated Header

- **Test Command:** every baseline and mutant runs as `04-mutation.py test <workdir> <header> <stage> -- <tester command>` inside its capped scope (`one()`), which compares the shard's header with the campaign's copy `<workdir>/header` and sets the test runner's variables ([00-parallel.md](00-parallel.md), Result Cache) (user decisions 2026-12-02).
- **Baseline Records:** The stage's baseline (`CP_MUTATION_BASELINE`) runs every binary and stores its result (`CP_TEST_CACHE=fresh`, so its time and peak still set the mutants' limits) in the campaign's own `results` directory beside its ccache objects, and each build through the shared `Builder` writes one record to `<workdir>/trace/<stage>/<blob of the header>`: its output name, sources, digest (the linked binary's code and data without symbols, debug sections, build id and compiler comment, `objcopy`) and the lines of the header its line table holds (`objdump --dwarf=decodedline`, for a build with `-g`).
- **Mutant Records:** A mutant's test writes the same records without lines under its own blob. Its builds that compile a changed line come first (`CP_TEST_FIRST`: the outputs whose line table holds one of the lines `span()` gives, and those without a table built from the same sources), so a caught mutant usually fails in its first build. This only orders:
  - Every build a survivor's test runs is still made, since a line evaluated at compile time changes binaries whose tables do not list it (user decision 2026-12-05, declining both a skip of the builds that never execute a survivor's line and an `-O0` identity probe per build).
  - A binary identical to one the baseline ran with the same arguments and input is not run again.
- **Check by `mewt`:** mewt's own check of the unmutated header at the start of each shard's stage writes no trace and is answered from the baseline's results.
- **What a Survivor Shows:** A survivor's row ends with what its builds showed (`binaries()`): `identical` when in every stage each build of the baseline was made with the same digest and some build compiles a changed line, which is evidence for the five checks of `05-testing.md` (Mutation Testing) and no argument alone (user decision 2026-12-05); `identical, line not compiled` when no build's table holds the line (code no test instantiates: a test gap like any other survivor); `differ`; `not traced` for a tester that links without the shared `Builder` or whose baseline wrote no digest.
- **Equal across Shards:** Binaries compare equal across shards because `Builder` compiles with `-fmacro-prefix-map` for the tree root and the build directory, so `__FILE__` in an assertion holds neither.

### `check`

- **When It Fails:** `check <headers>` fails unless each header's evidence document has a `Mutation sample` line whose survivors (total less killed) are each named as equivalent and whose blob stands for the header: it is the current one, has the same comment-stripped tokens (`tokens()`), or is the base blob of a `Machine code` line for the current one, directly or through other such lines (`06-compare.py same`, identical or printing only, which `07-checks.py` records in place of the coverage stage; `05-testing.md`, Coverage, Printing Only; `plan.alike()`), and prints `PASS|FAIL: <x> of <y> mutation samples current`.
  - A Core full header passes. A Lite form's lines are its `lite blob` ones, `Machine code` lines included.
  - `--existing` passes a header without a line (a pruning edit of `/package`), and `--changed [BASE]` adds the headers changed since `BASE`.
  - A `Record:` line is no longer read (`stale()`).

### What a Result Means

- **Headers Only:** `08-Python` modules, the aggregates and the tools get no campaign.
- **Caught by Rule:** a timeout repeated on the mutant's own CPU cores, or a kill at the per-mutant cap, counts as caught by rule; it shows a large slowdown or memory blow-up, not proven nontermination.
- **Limits of `check`:** `check`, run by hand, compares the blob or its tokens and that every survivor is named; that each one-line note is a true equivalence argument only `@reviewer` checks.
- **Size of the Sample:** a sampled campaign leaves most mutants untested by design and is a spot check. The sample of 50 hits a fault class with 95% probability only when the class holds about 5.8% of the candidates (1 − 0.05^(1/50)); within one severity the same bound is 26% of the high mutants (10 drawn), 11% of the medium (25) and 18% of the low (15).
- **Stopped Campaigns:** stages run in seeded random order, so a stopped campaign samples uniformly, but its survivor rate is an estimate with sampling error (about ±3 points at 260 tested).
- **Changes Elsewhere:** the diff scope trusts that unchanged lines keep their verdicts: a change elsewhere (a tester or a dependency) does not reopen them; `--whole` does.
- **Kill in Debug Mode:** the `find-past` kill of `001-dsu.hpp`'s `COS 106` depends on the checked build using `_GLIBCXX_DEBUG`. Under `-D_GLIBCXX_ASSERTIONS` the runner's death check (any SIGABRT whose stderr contains `assert`) passes and the mutant survives.
- **Licence:** mewt is AGPL-3.0: running it imposes nothing, but it must never be vendored into the repository.
- **What `identical` Proves:** `identical` proves equal behaviour only for the instantiations the tests build:
  - A token in a branch no build instantiates, on a line another part of which is compiled, is also printed `identical`, and so is a comparison with a template argument at a value no test instantiates (`M < 65537` against `M <= 65537`, found by the review of 2026-12-04).
  - The five checks therefore stay for every survivor (user decision 2026-12-05).
  - The line tables come from the builds with `-g` (in a Core tester the checked and sanitized ones), and a tester that links outside the shared `Builder` gets `not traced` and the five checks as before.
- **Build Order:** the build order rests on line tables, which list no line that only runs at compile time; such a mutant keeps the tester's own order. No build is skipped on that evidence (Builds Shared with the Unmutated Header).
- **Life of the Cache:** a campaign's cache lasts as long as its workdir and is deleted at the next campaign after the workdir is gone (the run's last line advises deleting a recorded workdir). A campaign in a new workdir starts cold: `001-dsu.hpp` took 436 s cold against 350 s warm (2026-11-10).

## Results

### Which Program Makes the Mutants (2026-11-03)

| Candidate | Version and pin | Licence | Fit with `g++` | Verdict |
|---|---|---|---|---|
| [mewt](https://github.com/trailofbits/mewt) (Trail of Bits) | 4.0.0, release commit `53b5d07` (tag `v4.0.0`, 2026-06-18) | AGPL-3.0 | Source-level: tree-sitter C++ grammar, extensions `cpp cc cxx c hpp hxx`; the test command is any shell command, so the compiler is irrelevant | Used |
| [muton](https://github.com/trailofbits/muton) | 3.1.0, `00b4aca` | AGPL-3.0 | Same engine as mewt, targets TON (FunC/Tact/Tolk) only | Not applicable |
| [Mull](https://github.com/mull-project/mull) | 0.36.0 (tag `095f43f`), read at main `62222ff` | Apache-2.0 | Finds mutations through the Clang AST and injects them through an LLVM IR pass plugin (`docs/HowMullWorks.rst`), so the code must be built with clang, which is not a library target (`03-cpp.md`) and is not installed | Rejected |
| Trail of Bits [`mutation-testing` skill](https://github.com/trailofbits/skills/tree/main/plugins/mutation-testing) | plugin 1.9.2, `trailofbits/skills@d016e08` | CC-BY-SA-4.0 | Drives mewt or muton; the skill is Markdown (`allowed-tools: Read Write Bash Grep`), and its `tests/` and `evals/` scripts run only by hand | Read, not installed (user decision 2026-11-03); its equivalence procedure (`references/equivalent-mutants.md`) is the five checks of `05-testing.md` |

## Feature-to-Test Map

The tester is [`11-mutation_tester.py`](../00-Tools/11-mutation_tester.py), whose modes are quick, full, and stress. Rows of other testers name their file.

| Feature | Test |
|---|---|
| `blob`, `current` (line-ending attributes), `evidence`, `record`, `recorded`, `library_path`, `stale` (incomplete records, `--existing`, `Machine code` lines tying the current blob to a sampled one, one against an unsampled base, one of another blob, a Lite form's), `check` (absolute paths, `--existing`), `changed`, `changed_lines` (tokens: a rewrap, a comment, joined literals, a statement's lines), `bounded_counter` (each kind of loop, start, bound, cast, assertion and body write, mewt's unindented line, other operators), `scope` (a current record of an unstaged edit, a current but incomplete record) | `test_blob_*`, `test_current_line_endings`, `test_evidence_path`, `test_recorded_cases`, `test_record_cases`, `test_library_path`, `test_stale_reasons`, `test_check_*`, `test_changed_sets`, `test_lines_*`, `test_bounded_counter`, `test_scope_cases`, `test_run_record_current`, `test_fake_incomplete_record` |
| The sample: `core_full`, `sample_line` (well-formed lines, equivalence items, malformed lines, a `;` in a note), `sample_scope` (the line's blob, the scope a current line records, an unknown blob, the merge base, a header master lacks), refusals (Core full, missing mewt), the command end to end with a fake mewt (the printed line, a missing line, other counts, unnamed survivors, ids named but killed, PASS once pasted, no changed line, a rerun on the recorded scope, `sample` and `check` agreeing after a comment edit, a clone without the line's blob, a Lite form sampled after its header fails), a header then its Lite form in workdirs of their own with the worse status | `test_core_full`, `test_sample_line_cases`, `test_sample_scope`, `test_sample_refusals`, `test_fake_sample_command`, `test_fake_sample_repeats`, `test_fake_sample_form`, `test_stale_tokens`, `test_sample_lite_form` |
| `sync`: a shard gets the tracked and untracked, not ignored files, never `OLD/` or `95-Resources/` | `test_sync_uncopied` |
| `install` (layout, digest, missing executable, traversal names, prefix, `PATH` warning) and `mewt_version` | `test_install_*`, `test_version_cases` |
| `install` source build (arm64 or `--source` choice, cargo floor, cargo failure, unsafe archive members, built layout) | `test_install_cli_build_choice`, `test_install_build_cargo_floor`, `test_install_build_cargo_fails`, `test_install_build_archive_refusals`, `test_install_build_layout` |
| `stage`, `outcomes`, `interrupt`, `unchanged`, `tester_cap`, `capped`, `available_mb` (fake mewt: argv, ids files, every nonempty shard at once, deadline SIGINT, a passed deadline launching nothing, failure log; latest outcome over shards, malformed times) | `test_stage_*`, `test_outcomes_latest`, `test_interrupt_kill`, `test_unchanged_cases`, `test_memory_helpers` |
| Stage parameters: timeout (3× baseline, 60 s floor, `--timeout`), per-mutant cap (1024 MB floor, 3× peak, the tester's own cap), fewer shards than `--jobs` under `--memory-mb`, every test and baseline through the campaign's own ccache directory | `test_fake_stage_parameters` |
| `ccache_dir` (`XDG_CACHE_HOME` or `~/.cache`, one directory per workdir path, those of deleted workdirs removed, live and foreign ones kept) | `test_ccache_dir` |
| The test command `test` (`one()`): the baseline's trace, fresh results and line tables, a mutant's trace and build order, no trace for mewt's own check, the command's exit status; `span` (one line, several, an insertion, a comment, the last line) and `first` (line tables, builds without one by their sources) | `test_one_cli`, `test_span`, `test_first`, `test_fake_stage_parameters` (every baseline and mutant command, the `results` directory, `<workdir>/header`) |
| `binaries` (identical, line not compiled, a differing or missing build, two stages, a build made twice under one name, no digest, no trace, a mutant record without or with a wrong offset) and the survivors' column | `test_binaries`, `test_e2e_identical_binaries` (real mewt and compiler on a tester through the shared `Builder`: each survivor's kind against a hand oracle, identical binaries recognized in both shards and never run, only the two baselines run the unmutated binary) |
| `full-rest` adds `native` exactly when the tester's `--configuration` help lists it, at any terminal width | `test_fake_native_rest` |
| The `SKIPPED` types (Move Removal) left out of the candidates unless `--mutations` names them | `test_fake_skipped_types` |
| `--sample` (seeded sample by severity shares within `--severity`, `strata` in `campaign.json`, record wording, in a diff scope too; the shares, short classes and the spare passed on and back) | `test_fake_sample`, `test_stratified`, `test_fake_resume_recorded`, `test_e2e_sample`, `test_e2e_core_severity` |
| Timed-out mutants retested side by side as far as each test keeps its own cores | `test_fake_retest_width` |
| Timeouts retested in their own stage, kept across a stop, dropped when no longer a timeout | `test_fake_timeouts_alone`, `test_fake_unconfirmed_resume`, `test_e2e_timeout_alone` |
| Resume of a recorded campaign, machine lock (`CP_MUTATION_LOCK`, `XDG_RUNTIME_DIR`, temp directory, missing directory), header changed during the wait, no pre-flight under `CP_TEST_MODE=full` | `test_fake_resume_recorded`, `test_fake_machine_lock`, `test_fake_header_changed_during_wait`, `test_fake_no_preflight` |
| Signals: `stop()` once, nohup kept, SIGTERM or SIGHUP during a baseline and mid-stage, inside a cap and to the top-level supervisor | `test_stop_handler`, `test_fake_signal_handlers`, `test_fake_baseline_signal`, `test_e2e_signals` |
| `run` before the campaign (non-header, missing tester, SKIP, workdir refusals including another seed or sample and a workdir in the checkout, the workdir lock, argument errors) | `test_run_*` |
| Real mewt campaigns: three-stage escalation against a hand oracle, resume after pasting the record and strengthening the tester, diff scope, Core full default severity, a runaway mutant killed alone in its 1024 MB scope, budget stop before the baseline and mid-stage with `No record` then completion, stored blobs, campaign-cap kill and failing baseline, no file left in the caller's directory | `test_e2e_*` |
| `_00_memory_cap` forwarding of SIGTERM and SIGHUP (supervisor, pre-flight, CLI reporter, nohup) | `00-Tools/05-runner_tester.py`: `test_forward_*`, `test_forwarding_restores_handlers` |
| `/setup-check` mewt row: optional (mutation runs on request; user decisions 2026-12-21, 2026-12-22), exact pin, other or missing version, each distribution's install line | `00-Tools/09-setup_tester.py`: `test_probe_mewt`, `test_tools_required_set`, `test_install_mewt`, `test_cli_mewt_optional`, `test_cli_fake_path`, `test_cli_random` |
| `/setup-check` optional Rust row (cargo floor from `04-mutation.py`, older or unknown version, install lines) | `00-Tools/09-setup_tester.py`: `test_tools_rust`, `test_probe_cargo`, `test_cli_fake_required_pass` |
| `/merge-pr` gate `checks`: the changed headers (aggregates, deleted and master-only headers excluded) through `07-checks.py --headers`, with no mutation sample (user decision 2026-12-21) | `00-Tools/10-merge_tester.py`: `test_gates_checks`, `test_gates_checks_failing`, `test_gates_checks_master_only` |
| `/finish` facts section Coverage records of changed headers (`gaps.py`), which asks for no sample line (user decision 2026-12-21) | `00-Tools/08-plan_tester.py`: `test_gaps_coverage` |

## Commands and Results

No library header changed in SUP20 or SUP21, so the `CXX=g++-14` floor run and `02-integration.py` do not apply. The tool testers do not read `CXX`.

| Run | Result |
|---|---|
| `001-dsu.hpp` campaign, 2026-11-10 (SUP25 `/finish`, final code, a `CCACHE_DIR` of its own, emptied before the first run) | Exit 0 in 436.4 s cold and 350.2 s warm (build-cache counts in [00-parallel.md](00-parallel.md)); each 140 mutants, 134 caught (5 by timeout), 6 survived (the same six as the 2026-11-04 campaign), 0 untested |
| `014-polynomial_algorithms.hpp` and `09-infint.hpp` campaigns, 2026-11-03 | Exit 3 (stopped by the budget): 260 and 122 mutants tested, their survivors unclassified quick-mode survivors (full records: commit `bfa4ff3`) |
| `07-checks.py --landing`, 2026-12-26 (SUP21 follow-ups): `11-mutation_tester.py`, `09-setup_tester.py` and `21-checks_tester.py`, full | PASS; the first two 82 and 107 tests |
| `install --source` in an Ubuntu 26.04.1 container, x86-64, cargo 1.93.1, 2026-12-26 | Built in 207 s, container peak 3,397 MiB; `mewt --version` prints 4.0.0 |
| `install --source` in an Ubuntu 26.04.1 container, arm64 under qemu-user, cargo 1.93.1, 2026-12-26 | Built an aarch64 binary in 2,495 s, container peak 5,873 MiB; `mewt --version` prints 4.0.0 |
| `cargo install --locked` on the checked source archive, images `rust:1.86` and `rust:1.85`, x86-64, 2026-12-26 | Rust 1.86.0 builds it in 247 s, container peak 2,696 MiB; Rust 1.85.1 is refused by crates that need 1.86 |
| `setup_check.py --lint`, `03-consistency.py`, 2026-12-26 | clean |

```bash
S=<session scratch directory>
python3 '96-Local Testing/04-mutation.py' run '02-Data Structures/001-dsu.hpp' --whole --workdir $S/mut-dsu4 --jobs 6
python3 '96-Local Testing/04-mutation.py' run '05-Mathematics/014-polynomial_algorithms.hpp' --workdir $S/mut-pa2 --jobs 6 --budget 40
python3 '96-Local Testing/04-mutation.py' run '01-Core/09-infint.hpp' --workdir $S/mut-infint --jobs 6 --budget 60
CP_TEST_PREFLIGHT=0 python3 '96-Local Testing/05-Mathematics/014-polynomial_algorithms_tester.py' --mode full --seed 1 --configuration optimized   # and all; quick with optimized
python3 '96-Local Testing/00-Tools/11-mutation_tester.py' --mode full --seed 1
python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full --seed 1
python3 '96-Local Testing/04-mutation.py' install --source --prefix /out   # in each Ubuntu container
cargo install --locked --path mewt-4.0.0 --root /out   # in each rust container, on the unpacked source archive
python3 '96-Local Testing/00-Tools/11-mutation_tester.py' --mode stress --seed 1 --rounds 3
python3 '.claude/skills/setup-check/setup_check.py' --lint
python3 '96-Local Testing/03-consistency.py'
```

## Benchmarks

### What a Campaign Costs (2026-11-12)

Stage split, beside other sessions' campaigns at load 8–22. The table gives the quick, full-optimized, and full-rest seconds of every single-run record. Records summed over retests are left out.

| Campaign | Quick | Full-optimized | Full-rest |
|---|---|---|---|
| [001-dsu.md](../../02-Data%20Structures/Docs/001-dsu.md) | 11 | 3 | 50 |
| [003-segmenttree.md](../../02-Data%20Structures/Docs/003-segmenttree.md) | 170 | 15 | 105 |
| [004-convexhull.md](../../03-Geometry/Docs/004-convexhull.md), two records | 20; 746 | 3; 20 | 41; 510 |
| [001-point.md](../../03-Geometry/Docs/001-point.md), two records | 46; 913 | 4; 31 | 70; 576 |
| [002-line_segment.md](../../03-Geometry/Docs/002-line_segment.md), three records | 330; 58; 627 | 58; 29; 241 | 146; 62; 627 |
| ST01's first whole-file `002-z` campaign (494 mutants, 6 shards) | 1,128 | 422 | 2,467 |

- The last stage held 27–78% of each campaign's wall time and the quick stage 17–62%.
- In 002-z's last stage, by the newest outcome per mutant in the shard databases, a survivor's test took a median 109 s (50 survivors) and a kill 20 s (39 kills), against 13.6 s per quick kill: a survivor costs the full suite on two builds.
- Its survivor retest kept 5 shards busy throughout (52 tests, 5,788 test-seconds in 1,235 s).
- In the first run the shards' last recorded tests ended between 1,164 and 2,328 s into the stage, a lower bound since the retest overwrote the rows of mutants dealt to the same shard.

**Conclusion:** the last stage's tail is diagnosed first (Limits and Handoffs).

### Two Faster Forms (2026-11-12)

- A precompiled `01-template.hpp` saves 15% of an `003-segmenttree` tester compile at `-O2` and in the checked build and 2% under ASan, at 156–210 MB per configuration.
- A quick stage at `-O1` would save 19–36% of a quick test's compile and run on five testers, so at most about 22% of a campaign, and a kill there would come from a build the suite does not run. `-O0` ranged from 6% slower to 56% faster, with runs up to 13 times longer.

**Conclusion:** both were measured and not adopted (user decision 2026-11-12).

## Limits and Handoffs

- **ARM:** no physical arm64 machine built mewt (user decision 2026-12-26). The arm64 build of Commands and Results ran under emulation.
- **Last Stage:** the tail is not explained (user decision 2026-11-12). In the next campaign the user asks for on this machine, compare each shard's last outcome time in that stage (its `mewt.sqlite`) with the stage's end, and read the `full-rest` and `full-rest-alone` lines (`N mutants on w of K shards`). They show whether the fixed split of the mutants across shards (`ids[k::w]` in `04-mutation.py`) or the alone retests at reduced width leave shards idle (Benchmarks). No stage changes before that.

## History

- 2026-11-03: SUP20: tool survey; mewt 4.0.0 campaign on `001-dsu.hpp`; three test gaps (10 mutants) closed in `001-dsu_tester.cpp`; 6 equivalent survivors; review and `/merge-pr 2` fixes recorded in `finish-log.tsv`.
- 2026-11-03: SUP21: `04-mutation.py` (shards, escalation, diff scope, Core sampling, per-mutant memory scopes, record check, install), `/setup-check`, `/package` step 6, `@reviewer`, `/finish` and `/merge-pr` hooks; testers 11-mutation (new), 09-setup and 10-merge (extended) pass; dsu reproduced SUP20; 014-polynomial_algorithms and 07-infint measured by budgeted samples; 15 `@reviewer` findings fixed; dsu rerun with the final tool.
- 2026-11-04: SUP21 `/finish`: full audit (4 defects, 10 limits, 8 nits) fixed; user decisions 2026-11-04 (500-mutant sample, timeouts retested alone, one campaign per machine, signal forwarding in `_00_memory_cap.py`, migrations and gate by evidence owner and commit subjects, mewt required, dsu record in `001-dsu.md`); polynomial baselines remeasured; step-5 review (4 defects, 2 evidence errors, 3 nits) fixed; dsu rerun with the alone retests; testers 11-mutation (54 tests), 09-setup, 10-merge and 05-runner pass.
- 2026-11-04: SUP21 follow-up: arm64 and `--source` build of mewt from the checked source archive with cargo, the optional Rust row of `/setup-check`, `mewt.sqlite` ignored, SUP17/SUP18/SUP19's contribution evidence updated (user decisions 2026-11-04); source build run on x86-64; testers 11-mutation (59 tests) and 09-setup pass.
- 2026-11-10: SUP25 (test speed): the last stage runs only the configurations the earlier stages did not, baselines pay a real compile (`CCACHE_RECACHE=1`), timed-out mutants retest side by side; `001-dsu.hpp` campaign 423 s against 823 s, then in `/finish` 436 s cold and 350 s warm with the same result; `11-mutation_tester.py` 60 tests in full on g++ and g++-14.
- 2026-11-12: run speed (user decision 2026-11-12): each campaign compiles through its own ccache directory under `~/.cache/cp-mutation`, deleted at the first campaign after its workdir is gone; review findings fixed; `test_ccache_dir` added, `test_fake_stage_parameters` extended; `11-mutation_tester.py` full and stress passed (61 tests); no library campaign ran, since five campaigns of other sessions held the machine lock.
- 2026-11-12: campaign cost measured (stage split, a precompiled template, `-O1` and `-O0` quick stages); neither change adopted, the last stage's tail is diagnosed first (user decision 2026-11-12); a `@reviewer` pass corrected the 002-z figures; `04-mutation.py` unchanged.
- 2026-11-20: sample rule (user decision 2026-11-20, C03/C16 `/finish`): every whole-file campaign tests at most 250 mutants by severity shares (125 high, 75 medium, 50 low), replacing the 500 uniform sample and the Core full default of high and medium severity with its extra 250 low; `stratified()`, `strata` in `campaign.json`, record wording `sample of <candidates>: a high, b medium, c low`; `test_stratified` added, `test_fake_sample`, `test_e2e_core_severity` and `test_e2e_sample` rewritten.
- 2026-11-22: C03/C16 `/finish` ran `11-mutation_tester.py`: 63 tests pass.
- 2026-11-23: SUP33: the campaign's baselines and stages reserve memory in the admission gate; `11-mutation_tester.py` full passed (64 tests) on both compilers.
- 2026-11-26: sample rule (user decision 2026-11-26): every campaign, diff-scoped included, tests at most 50 mutants by severity shares (10 high, 25 medium, 15 low), replacing the sample of 250 (125, 75, 50) of whole-file campaigns and the complete diff-scoped ones; `stratified()` shares and the `--sample` default changed, `test_stratified`, `test_fake_sample`, `test_fake_resume_recorded` and the default specs rewritten; `11-mutation_tester.py` full passed (64 tests). No library campaign was rerun.
- 2026-11-26: Move Removal mutants (`SKIPPED`) are no candidates unless `--mutations` names the type (user decision 2026-11-26); `test_fake_skipped_types` added; `11-mutation_tester.py` full passed (65 tests); the filter checked on real mewt with a header that holds a `std::move`.
- 2026-12-04: C03/C16 `/finish`, tools of 2026-12-02 (user decisions 2026-12-02): the test command `one()`, traces, build order by line tables, the result cache and the survivors' `Test binaries` column (`traced`, `span`, `first`, `binaries`); `objcopy` and `objdump` declared in `/setup-check`; `test_span`, `test_first`, `test_binaries`, `test_one_cli` and `test_e2e_identical_binaries` added, `test_fake_stage_parameters` extended.
- 2026-12-05: C03/C16 `/finish` (user decisions): identical binaries are evidence for the five checks and no argument alone; the survivor skip is dropped and the build order alone stays.
- 2026-12-14: restructure R1 (user decisions 2026-12-11, 2026-12-12): `04-mutation.py sample` and its `Mutation sample` line, the stage `<stem> mutation` of `07-checks.py` for every C++ header outside Core full, `check` and `stale()` reading the sample line in place of `Record:`, whole-file campaigns optional; `11-mutation_tester.py` gained `test_core_full`, `test_sample_line_cases`, `test_sample_scope`, `test_sample_refusals` and `test_fake_sample_command`.
- 2026-12-20: tidy (SUP44): the campaign records of 2026-11-03 to 2026-11-10 and the cost table of the 500 sample condensed to the Run table and the History lines above (full records: commit `bfa4ff3`); Limits and Handoff merged; the stopped campaigns' handoff dropped, since campaigns are optional (`05-testing.md`, Mutation Testing).
- 2026-12-26: written in the shape of Other Documents (SUP53). `/setup-check` lists mewt as optional since the user decisions of 2026-12-21 and 2026-12-22, which the text about `install` did not say yet.
- 2026-12-26: SUP20 follow-ups 1 and 2: `RUST_FLOOR` corrected from 1.85 to 1.86, since crates of mewt's `Cargo.lock` refuse 1.85; source builds run on Ubuntu 26.04, x86-64 and emulated arm64; the network need moved to Contracts. The dead `#mutation-testing` links had gone on 2026-12-18 (SUP46).
- 2026-12-26: SUP21 follow-ups 1 and 2: the `Mutation sample` line records its scope, which a rerun on the same blob repeats; `check` accepts a line whose blob differs from the header only in comments and layout, and `sample` then prints the line renewed; `check` reads a Lite form's `Machine code` lines; `test_stale_tokens`, `test_fake_sample_repeats` and `test_fake_sample_form` added; 7 `@reviewer` findings fixed. No library header was sampled.
