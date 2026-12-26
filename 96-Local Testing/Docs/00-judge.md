# 07-judge.py

## Overview

Library Checker is an online judge that shows every accepted program with its running time. This script fetches the fastest ones for a problem. It also builds the judge's tests on your own machine and times programs on them. Use it to see how far one of our headers is from the fastest solution. The command `/speed-sweep`, a written procedure for the AI that works on this library, runs it. To send a solution to the judge, use `04-submit.py` in `97-Online Testing` instead.

**Terms:**

- **Leader:** one of the fastest accepted programs of a problem.
- **Checker:** the judge's program that decides whether an answer is right.
- **Sandbox:** a closed-off place in which a foreign program can neither write to your files nor use the network.
- **AC, WA, RE, TLE:** the judge's verdicts: accepted, wrong answer, runtime error, and time limit exceeded.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/00-Tools/07-judge.py' fastest <problem>` | Lists the fastest programs that differ from each other |
| `python3 '96-Local Testing/00-Tools/07-judge.py' submission <id>` | Shows one submission with its time on each test, and saves its source |
| `python3 '96-Local Testing/00-Tools/07-judge.py' mine <user> <problem>` | Shows a user's newest submissions, and the times of the newest accepted one |
| `python3 '96-Local Testing/00-Tools/07-judge.py' reproduce <problem> <source> --label ours` | Builds the tests and times a program on them |
| `python3 '96-Local Testing/00-Tools/07-judge.py' compare <problem> --user <user> --top 3` | Compares our times with those of the leaders |
| `python3 '96-Local Testing/00-Tools/07-judge.py' --help` | Lists every command and option |

## Contracts

### Scope

[`07-judge.py`](../00-Tools/07-judge.py) fetches the fastest submissions, regenerates the judge's tests, and times solutions for `/speed-sweep` (`00-Guidelines/09-sources.md`, Fastest Submissions; user decision 2026-10-25). Its tester is [`07-judge_tester.py`](../00-Tools/07-judge_tester.py).

- **One Judge:** it serves Library Checker only.
- **Not Covered:** function-only problems and `.py` generators with arguments. Upstream passes `.py` generators no index, and the tool does the same.
- **Test Version:** the tests are those of the cached checkout's commit, which is recorded but not compared with the API's `testcases_version`.

### Fetching

- **API:** GET requests go to `https://v3.api.judge.yosupo.jp`. Every response is stored under `.judge-cache/api/`. A submission's details are reused once its status is final, while lists are refetched unless `--offline` is given. Sources are written to `.judge-cache/sources/<id>.<ext>`.
- **Distinct Code:** `fastest` merges a submission into an earlier kept one when their line multisets have a Jaccard index of at least 0.9. For C++, comments and whitespace are dropped first, while string literals are kept. On 2026-10-25 this merged Rohan_Kapri's #406184 with AZZRCN's anonymous #391745 on hex addition.
- **Cache:** `96-Local Testing/.judge-cache` is git-ignored (`CP_JUDGE_CACHE` overrides it), and `03-consistency.py` skips it.
- **Shared Cache:** every linked worktree uses the main checkout's cache (user decision 2026-11-26). `put` replaces a file atomically, so a reader in another session sees the old file or the new one. The sparse clone and the regenerated tests change only under the cache's `flock` (`cache_lock`).

### Tests

- **Problem Files:** `reproduce` takes the problem from `--repo`, or else from a sparse clone in `.judge-cache/library-checker-problems`, adding the problem's `source_url` path from the API.
- **Like the Judge:** it mirrors upstream `generate.py`:
  - `params.h` is written from `[params]`.
  - Generators, `sol/correct.cpp`, and the checker are built with `g++ -O2 -std=c++17 -I common`.
  - `.in` tests are copied and `.cpp` generators run with the case index, giving `<stem>_NN` cases in `info.toml` order.
  - Reference answers come from `correct`.
- **When Rebuilt:** the tests are rebuilt when `info.toml` changes (SHA-1 stamp), in a temporary directory that is then renamed into place.
- **Function Problems:** a problem without `sol/correct.cpp` (function-only) is refused. A grader problem that also ships `sol/correct.cpp` runs stdin solutions, which Library Checker accepts beside function submissions.

### Timing

- **Build:** the solution is built with the judge's flags (`CXX`, default `g++`). `-march=native` is used only for an x86-64 target, so a cross compiler builds it too.
- **Launcher:** a static launcher, compiled per run, forks and execs the solution and reports:
  - the monotonic wall time
  - `ru_maxrss` of the solution alone (the launcher is static, so no Python image counts)
  - the exit status
- **Runs and Limits:** each test takes the minimum over `--runs` (default 3). The CPU limit is 2 × the time limit + 1 s.
- **Verdict:** the status is AC through the problem's checker, otherwise WA, RE, or TLE (wall time above the limit, or SIGXCPU/SIGKILL).
- **Memory:** the whole reproduction runs under `_00_memory_cap.ensure(force=True)`, 4096 MB by default (`--mb`).
- **Results File:** results go to `.judge-cache/results/<problem>/<label>.json` with the CPU, compiler, flags, runs, tests commit, and the `untrusted` flag.
- **Exclusive Timing:** the timing loop holds the memory gate's exclusive reservation (`_00_memory_gate.py`, user decision 2026-11-26), so no other gated run of any session shares the machine while it times. The build and test generation run beside other sessions' runs.

### Untrusted Sources

- **Refusal:** `reproduce` refuses a path under `.judge-cache/sources` unless `--untrusted` is given (user decision 2026-10-25). Since 2026-11-26 the user's standing yes covers the top five leaders of every sweep (`09-sources.md`, Fastest Submissions).
- **Sandbox:** both the build and the timing loop (`07-judge.py _time`) then run under `bwrap`, and without `bwrap` the flag is refused:
  - `/` is read-only, with a private `/tmp` and every namespace unshared, so there is no network.
  - `96-Local Testing` and the tests are bound read-only.
  - Only the work directory is writable.
- **Not Limited:** bwrap does not limit CPU time beyond the RLIMIT, or the process count.

### Comparing

`compare` prints a Markdown table with one row for each test:

- our local and judge times, then each leader's judge time and, when recorded, its local time
- `judge gap` (ours ÷ best leader on the judge) and `local gap` (ours ÷ best leader locally)
- `max` (the score) and `sum` rows
- our local max × 1.3 as a judge estimate

## Feature-to-Test Map

[`07-judge_tester.py`](../00-Tools/07-judge_tester.py) has the modes quick, full, and stress.

| Feature | Test |
|---|---|
| Comment and whitespace normalisation, string literals kept, similarity values | `test_similarity`, `test_similarity_random` (50 seeded cases; `--rounds` × 50 in stress) |
| `fastest`: distinct-code merge, table, details fetched once, lists refetched, entries without `submission_time` | `test_fastest_dedupe` |
| `submission`: cached source outside the tracked tree, per-case table, pending statuses (`WJ`, `-`, a stage, `k/n` progress) refetched, `pending` | `test_submission_cache` |
| `--offline`, `problems` | `test_offline`, `test_problems` |
| `mine`, newest AC past a newer WA | `test_mine` |
| `compare`: columns, cells, non-AC marks, judge-only cases, gaps, max and sum, estimate, `--user` | `test_compare` |
| `reproduce`: params.h, generator inputs against a Python oracle, answers, case order, AC, min of three runs, small RSS (8 MB, or 64 MB when `native()` is false and qemu-user's own RSS counts), work directory removed, CLI, timing under an exclusive reservation and preparation under none | `test_reproduce_ok` |
| Atomic `put` (a failed write keeps the old file and leaves no temporary), `cache_lock` excludes another holder, the main checkout's cache by default and `CP_JUDGE_CACHE` | `test_cache_files` |
| WA, RE, TLE by wall time, TLE by CPU limit, build failure, function-only refusal, grader problem with a stdin reference | `test_reproduce_failures` |
| Regeneration only when `info.toml` changes | `test_regeneration_stamp` |
| Fetched-source refusal; `--untrusted` under bwrap: read-only tests and no network, proven from inside the solution; result flag | `test_untrusted` (SKIP without bwrap) |

## Commands and Results

GCC 16.2, GCC 14.4.1, CPython 3.14, i9-11900H, bwrap installed. Each row gives its date.

| Run | Result |
|---|---|
| `python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode quick` (2026-11-15) | 8 tests, 3.1 s, PASS, peak 70 MB |
| `python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode full` (2026-11-26) | 13 tests, 16.3 s, PASS, peak 80 MB |
| `python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode stress --seed 1` (2026-11-26) | 13 tests, 13.7 s, PASS, peak 78 MB |
| `CXX=g++-14 python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode full` (2026-11-26) | 13 tests, 13.6 s, PASS, peak 70 MB |
| `CXX=aarch64-linux-gnu-g++ QEMU_LD_PREFIX=/usr/aarch64-linux-gnu python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode quick` (2026-10-30) | PASS, peak 70 MB (qemu-user) |
| live (2026-10-25): `fastest addition_of_hex_big_integers`, `mine Ausp3x …` (the maintainer's judge account), `reproduce … '97-Online Testing/src/01-Yosupo/02-Big Integers/07-additionhex.cpp' --label ours`, `compare … --user Ausp3x --top 3` | 29 distinct entries with the copy merged; 24 tests AC, local max 50 ms (`small_00`), reproduction peak 548 MB; judge gap 4.89 on `small_00` |

```bash
python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode full
python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode stress --seed 1
CXX=g++-14 python3 '96-Local Testing/00-Tools/07-judge_tester.py' --mode full
```

## Benchmarks

### Does the Launcher Cost Time?

Measured on 2026-10-25 with the same binary, started by the launcher and directly from Python, minimum of 15 runs.

| Test | Launcher | Python |
|---|---|---|
| `small_00` | 39.3 ms | 39.4 ms |
| `medium_00` | 5.56 ms | 5.83 ms |

**Conclusion:** both timed the binary within noise.

## Limits and Handoffs

None.

## History

- 2026-10-25: tool, tester and sandbox built from the C04 re-check prototypes; the launcher replaced Python-side `wait4` after the live run showed the inherited RSS; tester passed in quick, full, stress and on g++-14.
- 2026-10-26: `fastest division_of_big_integers` raised `KeyError: 'submission_time'` during the C04 speed sweep (three 2023 entries carry no time stamp); `date()` now prints an empty day for them, the tester covers it, quick and full reran (user's yes).
- 2026-10-30: SUP18 portability: `-march=native` only for an x86-64 target, the RSS bound widened under qemu-user; quick, full, stress, g++-14 and arm64 quick passed.
- 2026-11-15: the queued status `-` and `k/n` progress count as pending (`pending`), so neither is cached as a verdict; found by the maintainer's first live `04-submit.py` run (#417103 printed as `-`); quick, full, stress and g++-14 full passed.
- 2026-11-15: a grader problem that ships `sol/correct.cpp` is no longer refused (stdin solutions are accepted there; found by SUP03 on `convolution_mod`, user's yes); the tester adds the case; quick, full, stress and g++-14 passed, and `convolution_mod` reproduced 53/53.
- 2026-11-26: shared cache and exclusive timing (final process change, user decisions 2026-11-26): every worktree uses the main checkout's cache through atomic writes and the cache lock, and `reproduce` times under the gate's exclusive reservation; `test_cache_files` added and `test_reproduce_ok` extended.
- 2026-12-26: written in the shape of Other Documents (SUP53).
