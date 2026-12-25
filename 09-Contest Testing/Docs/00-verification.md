# Contest Test Tools

## Overview

These tools test a solution during a contest. They run it on many small inputs, compare its answers with those of a slow solution, and save the first input that fails. They also handle interactive problems and problems with a score, and they can make a failing input smaller.

This document says exactly what the tools do in every case, and how they were tested. To learn how to use them, read the [folder's page](../00-index.md) first. `grab` is not covered here. It has its own documents on [copying](<../../96-Local Testing/Docs/00-extraction.md>) and [searching](<../../96-Local Testing/Docs/00-search.md>).

**Terms:**

- **Candidate:** the solution that is tested.
- **Reference:** a second program whose answer is compared with the candidate's, such as a slow solution that is easy to trust.
- **Hook:** a small program that you write for your problem and that a tool calls, such as a checker.
- **Case:** one input together with everything that was run on it.
- **Bundle:** in this document, the folder in which a failed case is saved.

### How to Use It

Run these in the folder `09-Contest Testing`, or give the full paths of the tools.

| Command | What It Does |
|---|---|
| `python3 01-stress.py 02-gen.py optim.cpp brute.py` | Tests `optim.cpp` against `brute.py` until an answer differs. |
| `python3 09-quick.py 02-gen.py optim.cpp brute.py` | Does the same with fewer options. |
| `python3 01-stress.py unused solution.cpp --mode interactive --interactor 05-interactor.py --replay hidden.in` | Runs one case of an interactive problem. |
| `python3 01-stress.py 02-gen.py heuristic.cpp baseline.cpp --mode scored --validator 06-validator.py --scorer 07-scorer.py --objective maximize` | Compares the scores of two solutions. |
| `python3 08-shrink.py failing.in --propose my_proposer.py --valid my_input_validator.py --probe my_failure_probe.py` | Makes a failing input smaller. |

## Contracts

### Scope

This document covers the runner [`01-stress.py`](../01-stress.py), its short form [`09-quick.py`](../09-quick.py), the shrinker [`08-shrink.py`](../08-shrink.py), and the examples: [`02-gen.py`](../02-gen.py), [`03-gen.cpp`](../03-gen.cpp), [`04-checker.py`](../04-checker.py), [`05-interactor.py`](../05-interactor.py), [`06-validator.py`](../06-validator.py), and [`07-scorer.py`](../07-scorer.py). It does not cover the generators and checkers for graphs, algebra, geometry, or stateful problems that may be written later. Rules: [08-contest-tools.md](../../00-Guidelines/08-contest-tools.md). Package: SUP01.

### Programs

- **Platform:** the tools need POSIX (Linux or macOS), Python 3.10 or newer, and, for C++ sources, a GNU++20 compiler. Windows process supervision is outside this toolkit.
- **Kinds:** a program may be a `.py` file, a `.cpp` file, or an executable. Paths with spaces work when the shell quotes them.
- **Compilation:** each C++ file is compiled once, before the first case, in a temporary directory and never beside the source. Every compiler call has its own limit of 60 seconds. `--python`, `--cxx`, and `--cxxflags` choose the interpreter, the compiler, and its flags.
- **Invalid Combinations:** a wrong combination of mode and hook is rejected at setup. `--exact` with `--checker` exits 2.

### Batch Testing

- **Generator:** it takes the decimal seed as its first argument and writes the entire input to stdout. Both programs get these bytes unchanged.
- **Number of Cases:** `--count 0`, the default, runs without bound until a failure or Ctrl-C.
- **Reference:** a supplied reference must finish successfully before the candidate is judged. With `--checker` it is optional, and its output file is empty when it is omitted.
- **Comparison:** by default the outputs are split into byte tokens at whitespace. Integers are never converted to floating point. `--exact` compares every byte.
- **Checker:** it receives the paths `input candidate_output reference_output`. Exit 0 accepts, exit 1 is a wrong answer, and any other exit or a timeout is a checker error. Checkers for answers that are not unique, and tolerances for real numbers, are always supplied explicitly.
- **Saved Answer:** `--expected FILE`, in batch mode with `--replay` and without a reference program, reads the answer once at setup and takes it as a successful reference output. Token, byte, and checker comparison then run as usual. The bundle holds the answer as `reference.out` and its path in `config.expected`. A missing file exits 2.
- **`09-quick.py`:** it takes the same three programs with only the seed, count, timeout, and artifact options, and compares tokens. It hands the work to `01-stress.py`, so statuses, bundles, and cleanup are the same, and both files must stay together.

### Input Validator

- **When It Runs:** `--input-validator` runs once per case in every mode, replay included. It gets the path of the exact input bytes, after a successful generator and before any other program starts.
- **Result:** exit 0 continues. Exit 1 is `invalid_input`, and any other exit or a timeout is `input_validator_error`. Both are failures of the generator or of the tools, never a verdict on the candidate.
- **Interactive Mode:** the candidate is not started on an invalid hidden input, so it never sees one.
- **What Is Saved:** the usual bundle, with the validator's streams and status. Its command with the input path is recorded only when it ran.

### Interactive Mode

- **Roles:** the interactor gets the path of the hidden input as its first argument. The candidate sees only the bytes that the interactor writes to its stdout, and the candidate's stdout goes to the interactor's stdin. The hidden bytes go nowhere else.
- **Verdict:** exit 0 from both programs accepts. Exit 1 of the interactor rejects, and any other exit is an interactor error.
- **End of a Case:** acceptance needs both processes to end and both pipes to reach EOF. A descendant that holds a pipe therefore cannot cause a false pass.
- **Timeouts:** `--whole-timeout` (10 seconds) and `--idle-timeout` (2 seconds) also bound a relay that waits for a blocked peer, or a pipe that a child holds open after its parent has ended.
- **Relays:** they handle partial writes and full pipes with nonblocking pipes. The threads stop before the transcript files close, so a failed relay cannot go unnoticed.
- **Transcript:** the runner records both raw directions and a base64 transcript with timestamps. A recorded chunk is a piece of the transfer, not a message.
- **Replay:** it uses the same hidden input. The exchanged bytes are the same only if both programs are deterministic, and timestamps may differ.

### Scored Mode

- **Validator:** it receives the paths `input output`. Exit 0 is valid, exit 1 is invalid, and any other status is a tool error. An output is scored only after it is valid.
- **Scorer:** it receives the same paths and prints one finite decimal number.
- **Gap:** `--objective maximize` or `minimize` sets its sign. It is positive when the candidate is behind the reference. Without a reference, only the candidate's score is printed.
- **Precision:** the scores keep all their digits, and the gap keeps their order. If their exponents are far apart, the shown size may be rounded, but not the sign. A score or gap outside the range of Python's `Decimal` is `scorer_error`, never a gap of zero.
- **Worse Scores:** they are reported and do not fail the run. No option stops at a worse score.

### Time, Memory, and Output

- **Timeouts:** `--timeout` (2 seconds) holds for each process of a case. In interactive mode, the candidate and the interactor have the whole and the idle timeout instead. Every timeout must be finite and positive, so NaN and infinity are rejected. Only `--total-timeout` of `08-shrink.py` accepts infinity.
- **Output Limit:** `--output-limit` (in MiB, 256 by default) bounds each stdout and stderr stream of every program and hook, and in interactive mode also each relayed direction. Compiler runs keep 256 MiB. The process group is killed at the limit, and the first bytes up to the limit are kept.
- **Status at the Output Limit:** the candidate or interactor reports `candidate_output_limit` or `interactor_output_limit`. Any other role reports its usual error with the status `output limit`.
- **How Output Is Read:** `invoke` serves stdin, stdout, and stderr through one selector. It writes stdin in chunks of `PIPE_BUF`, and only when the pipe is writable. So it cannot deadlock with a child that fills its output.
- **After a Timeout:** the group is killed, and the pipes are read for at most one more second. The bytes written before the kill are kept, as `communicate()` kept them. After both outputs reach EOF, the wait is bounded by the time left.
- **Interactive Streams:** each stderr stream has a thread of its own, and all four streams are counted.
  - The chunk cut at the limit is written and logged like any other, so a direction rebuilt from the transcript equals its `.bin` file.
  - After the processes are killed and reaped, the stderr threads get up to one second to read to EOF before the relays stop. The last bytes of stderr therefore reach their file.
  - The limit is checked in the supervision loop and once more after it, because a relay that closes its pipes at the limit can end both processes first.
  - Acceptance waits only for the EOF of the two relays, never for a stderr pipe that a descendant holds.
- **Memory Limit:** `--memory-limit` (in MiB, off by default) sets `RLIMIT_AS` in the child between fork and exec, and its descendants inherit it. It holds for the candidate and the reference, never for the generator, the interactor, or a hook. The interactive processes start before any relay thread, so `preexec_fn` never runs in a parent with threads.
- **Over the Memory Limit:** a refused allocation ends the program with its own failure status, which counts as its crash. PyPy, sanitized builds, and runtimes that reserve address space need more than the judge's limit.
- **Invalid Memory Limits:** a value of `2^63` bytes or more, or one above the inherited hard limit (`ulimit -Hv`), exits 2 at setup. If the limit still cannot be set at launch, the result is a `launch error`, never a traceback. macOS may refuse the limit or not enforce it (untested).
- **Other Limits:** stack size, CPU time, and open files come from the shell that starts the runner. `ulimit -s unlimited` or `ulimit -s 262144` before a run sets the stack for every process, as a judge would.
- **Where Output Lies:** batch outputs are in memory, each stream up to the output limit and about twice that while the final copy is made. Interactive streams are on disk, up to the limit.

### Failures and Cleanup

- **Bundle:** the first failing seed gets a folder of its own under `/tmp/contest-stress-artifacts`, or where `--artifacts` says. It never replaces an older one.
- **What a Bundle Holds:** the input, outputs, stderr, source paths, commands with their hook arguments, comparison, settings, working directory, replay path, and statuses. After an interactive failure it also holds both raw directions and the transcript.
- **Paths in a Bundle:** the paths of binaries and of hook inputs in its commands were temporary. Use `--replay` with the source programs to build them again.
- **Replay:** `--replay` runs the saved input and ignores the generator. It works on every completed bundle.
- **Whose Fault:** the printed kind and `case.json` tell a failure of the candidate from one of the generator, the reference, or a tool.
- **Exit Codes:** 0 when every requested case passed, 1 for a saved failure (one of the tools or helper programs included), 2 for an error at setup or while saving, and 130 when interrupted.
- **Ctrl-C:** it cleans up and prints `interrupted at seed=N`, or `interrupted` alone in replay mode or before the first case. No partly judged case is saved. `--seed N --count 1` or the replay file repeats it, so nothing is lost.
- **Processes:** the shared process helper kills the process group, reaps its leader, and closes the pipes after success, failure, timeout, and interruption. `09-quick.py` and the hooks of `08-shrink.py` use it too.
- **Trust:** a program that deliberately starts a new session leaves the group and can escape the cleanup. The tools run trusted local programs and do not isolate hostile code.

### Shrinking

- **Hooks:** they are Python files or executables. Any exit or timeout not named here is a hook error.
  - `--propose` receives the current input path and the step, counted from 0. It prints proposed bytes, or exits 3 to skip.
  - `--valid` receives the input path, and exits 0 for valid or 1 for invalid.
  - `--probe` receives the input path, exits 0, and prints a nonblank signature of the failure.
- **Baseline:** the original input must be valid and have a nonblank signature.
- **Signature:** it is compared byte by byte, whitespace included. A probe must therefore print another signature for a success than for the original failure.
- **Accepted Proposals:** a proposal replaces the current input when it is valid, strictly shorter in bytes, and has the same signature. By induction, every accepted input keeps the original failure.
- **Not a Global Minimum:** the search is a local reduction for one problem. It does not delete text on its own and does not prove that no smaller input exists.
- **Bounds:** the search stops after `--max-steps` attempts (100). Each hook call has `--timeout` (2 seconds), so there are at most `2 + 3 * max_steps` calls. Hook output has the default output limit of `01-stress.py`.
- **Total Timeout:** `--total-timeout` (in seconds, without bound by default) fixes one deadline at the start.
  - Each hook call gets `min(--timeout, time left)`. A call refused for lack of time, or stopped with less than `--timeout` left, ends the run as expired, never as a hook error.
  - When the time ends during the search, the best accepted input is saved, and the run exits 0 with `total timeout reached`.
  - When it ends before the baseline is established, the run exits 2 and writes nothing.
- **Output:** the original stays unchanged. The smaller input goes into a new file, whose path `--output` chooses, and an existing file is never overwritten.
- **Errors after the Baseline:** a hook error or Ctrl-C still saves the best accepted input, and exits 2 or 130.

### Examples

- **Generators:** both print `1 <= n <= 20` and then `n` integers in `[-100,100]`. The Python one accepts signed integer seeds, and the C++ one decimal seeds in `[0,2^64-1]`. A seed gives the same case again in the same generator, but the two need not agree.
- **`03-gen.cpp`:** it stands alone, with a local `ulng = uint64_t` for the seed, because `lng` would halve the domain. The C++ candidates of the tests use a local `lng = int64_t`. The cast in `1 + int(rng() % 20)` keeps the value, since `rng() % 20 < 20`.
- **Checker:** it compares tokens exactly, without converting them to floating point.
- **Interactor:** the hidden input is one integer in `[-100,100]`. The program prints `guess`, answers up to eight queries `? y` with `<`, `=`, or `>`, which compares the hidden value with `y`, and then expects the bare integer. It rejects malformed messages, an early EOF, and a ninth query, and flushes each message. Binary search finds all 201 hidden values.
- **Hidden Format:** it differs from the output of `02-gen.py`, so random interactive tests need a generator that fits.
- **Validator and Scorer:** the first token of the input is a nonnegative `n`. A valid output is a permutation of `1..n`, and it is empty for `n = 0`. Length, range, and uniqueness are checked, which together are necessary and sufficient. The score is the number of increasing adjacent pairs.
- **Errors:** the examples tell malformed hidden data and failed reads apart from an invalid output of the candidate.

## Feature-to-Test Map

The tester is [`01-contest_tester.py`](<../../96-Local Testing/00-Tools/01-contest_tester.py>). Quick runs 8 smoke and regression tests, and full 30 deterministic ones. Stress runs these 30, 12 seeded cases of exact and token comparison, and 6 seeded shrinking histories with 12 proposals each, whose result is computed independently. All tests run from an unrelated directory whose path has spaces. Names below leave out the prefix `test_`. The rules for testers stand in [05-testing.md](../../00-Guidelines/05-testing.md).

| Feature | Test |
|---|---|
| `01-stress.py`: byte and token comparison, exact large integers, stderr, errors of candidate, reference, and generator | `batch_pass_exact_and_cpp`, `batch_tokens_bytes_large_integers_and_stderr`, `batch_error_classes`, `batch_and_quick_role_timeouts_and_launch_errors` |
| `01-stress.py`: unique bundles, replay without a generator, hook arguments, settings | `mismatch_replay_and_artifact_metadata`, `mismatch_replay_ignores_generator_and_unique_artifacts`, `configuration_rejects_invalid_limits_and_missing_programs` |
| `01-stress.py`: C++ compiled once before several cases, chosen compiler, interpreter, and flags, existing executables, failed builds | `cpp_compile_once_flags_executables_and_failures` |
| `01-stress.py`, `04-checker.py`: optional reference, paths and statuses of the checker, a failed reference first, the example | `checker_without_reference`, `checker_status_paths_and_reference_failure_order`, `checker_template_exact_integer_tokens_and_errors` |
| `02-gen.py`, `03-gen.cpp`: the same case again, bounds, ends of the uint64 range, invalid seeds | `generator_templates_seeded_domain_and_cpp` |
| `01-stress.py`, `05-interactor.py`: hidden input, rebuilt transcript, total and idle timeouts, rejection and error, 256 KiB of backpressure, number of queries, malformed input and EOF | `interactive_transcript_rejection_and_idle`, `interactive_protocol_error_classes_and_total_timeout`, `interactive_large_transfer_and_template_queries`, `interactive_template_rejection_and_hidden_errors` |
| `01-stress.py`, `06-validator.py`, `07-scorer.py`: both objectives, optional reference, invalid outputs, tool errors and timeouts, Decimal precision, nonfinite and invalid scores, limits of the permutation | `scored_valid_gap_and_errors`, `scored_objectives_precision_and_finite_output`, `scored_validator_and_scorer_statuses`, `scored_templates_boundaries_and_error_contract` |
| `08-shrink.py`: baseline, exact signature, decreasing size, skipped proposals, bounded attempts, no overwriting, progress kept after a hook error | `shrink_validity_and_signature`, `shrink_exact_signature_size_skip_and_attempt_bound`, `shrink_initial_failures_and_invalid_limits`, `shrink_hook_failures_preserve_last_accepted_case` |
| `09-quick.py`: its options and the shared engine | `quick_batch_entry`, and the tests above for builds, settings, timeouts, and processes |
| All tools: descendants ended after a timeout or interruption, the interrupted seed after a passing case, and the kept result of a shrink | `process_timeout_cleans_descendants_in_all_drivers`, `process_interrupt_cleanup_and_shrink_progress` |
| `01-stress.py`: input validator in every mode (valid, invalid, tool error), saved answers with token, byte, and checker comparison, `--exact` with `--checker` | `input_validator_and_expected_answer_replay`, `configuration_rejects_invalid_limits_and_missing_programs` |
| `01-stress.py`: output limit for stdout and stderr of the candidate, for the generator, the reference, and the checker, a pass at exactly the limit, both interactive directions with the transcript, and both interactive stderr streams | `output_and_memory_limits` |
| `01-stress.py`: memory limit for candidate and reference only, none by default, invalid limits, and one above the inherited hard limit | `output_and_memory_limits` |
| `01-stress.py`: a leader that closes its outputs, and a descendant that leaves the group with stdout, both time out within the bound | `process_timeout_cleans_descendants_in_all_drivers` |
| `08-shrink.py`: a total timeout that keeps the progress, a hook call cut to the time left before the baseline, invalid values | `shrink_total_timeout_keeps_progress` |
| Seeded cases with independent oracles | `stress_seeded_token_oracles`, `stress_seeded_shrink_histories` |

## Commands and Results

Run on 2026-11-27 (`/package SUP01`) on Linux x86-64, from the main folder, with GCC 16.2.1 and CPython 3.14.8 unless the table names another. The runs on CPython 3.14 used four processes side by side, those on CPython 3.10 three, and PyPy ran alone. A tester starts every tool with its own interpreter, because the tools default to the running one.

| Run | Result |
|---|---|
| CPython 3.14.8, quick | PASS, 8 tests in 10.2 s |
| CPython 3.14.8 with `-O`, full | PASS, 30 tests in 56.2 s |
| CPython 3.14.8 and GCC 14.4.1, full | PASS, 30 tests in 55.4 s |
| CPython 3.14.8, stress | PASS, 32 tests in 66.8 s |
| CPython 3.10.22, quick | PASS, 8 tests in 5.1 s |
| CPython 3.10.22 with `-O`, full | PASS, 30 tests in 33.7 s |
| CPython 3.10.22, stress | PASS, 32 tests in 39.3 s |
| PyPy 8.0.1 (Python 3.12.15), quick | PASS, 8 tests in 19.9 s |
| PyPy 8.0.1, full | PASS, 30 tests in 160.5 s |
| PyPy 8.0.1, stress | PASS, 32 tests in 201.8 s |

```bash
python3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode quick
python3 -O '96-Local Testing/00-Tools/01-contest_tester.py' --mode full
CXX=g++-14 python3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode full
python3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode stress --seed 11
P=$(uv python find 3.10)
$P '96-Local Testing/00-Tools/01-contest_tester.py' --mode quick
$P -O '96-Local Testing/00-Tools/01-contest_tester.py' --mode full
$P '96-Local Testing/00-Tools/01-contest_tester.py' --mode stress --seed 11
pypy3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode quick
pypy3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode full
pypy3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode stress --seed 11
```

More checks of the same day:

- **`03-gen.cpp`:** `g++ -std=gnu++20 -O2 -Wall -Wextra -Wconversion` gave 0 warnings. The `-O2` build and the `-O1 -g -D_GLIBCXX_ASSERTIONS -fsanitize=address,undefined` build gave the same stdout, stderr, and exit codes, byte for byte.
  - The arguments were the seeds `0,1,42,2^63-1,2^63,2^64-1`, 7 invalid ones (`-1`, `2^64`, `abc`, empty, `1 2`, `1x`, ` 1`), and none at all.
  - Over the seeds `0..2000`, both builds gave the md5 `74a27bf6…`, and the sanitizers printed nothing.
- **Starting PyPy:** `invoke` starts a PyPy generator as fast as the older version with `communicate()` (medians of 0.077 s and 0.075 s over 10 starts).
- **Timeouts in the Tests:** they are 0.5–1 s, and 1 and 3 s for the interactive whole and idle timeouts. PyPy needs 0.07 s to start and missed shorter ones when six suites ran at once.
- **Benchmarks:** none applies, since no algorithm or threshold is involved.

## Sources

The files of this toolkit are new since the [reorganization of 2026-09-27](../../00-Guidelines/History/2026-09-27-migration.md). No old code was transferred and no external code imported. The sources that were read, and what each was used for, are listed in [00-sources.md](00-sources.md).

## Limits and Handoffs

- The [additions planned on the folder's page](../00-index.md#planned) are made only when a task needs them, by the package whose problem needs them (user decision 2026-11-27). They are generators and checkers for graphs, trees, multigraphs, numeric boundaries, strings, and legal histories, checkers with an absolute, relative, or other error bound, shrink hooks that keep a structure (graphs, trees, algebraic domains, and legal rollback or persistence histories), other measures of size than bytes, and reducers for interactive and scored problems.
- Only Linux was tested. macOS stays among the stated platforms untested, since no macOS machine is available (user decision 2026-11-27).

## History

- 2026-09-27: SUP01 completed, whose rows the [completeness audit](../../00-Guidelines/History/2026-09-27-inventory-audit.md) had added; quick (8), full (27) and stress (29) passed on CPython 3.14.7 and GCC 16.2.1, with the sanitized C++ generator and a 201-case interactive binary-search check.
- 2026-09-27: integer and style maintenance (`ulng`/`lng` aliases, generator layout); full suite passed and generator output stayed byte-identical.
- 2026-09-27: post-migration defaults review, no source edit; the generator and C++ fixture tests passed.
- 2026-10-06: re-audit; generator brace and `-Wconversion` fix, `--exact`/`--checker` rejection, `--input-validator` and `--expected` added, two review findings fixed; quick, full (28) and stress (30) passed on CPython 3.14, CPython 3.10 and PyPy 3.12.
- 2026-11-10: SUP25 whole-library runs: `01-contest_tester.py` quick (8) and full (28) passed on g++ and g++-14.
- 2026-11-27: limits recheck: output and memory limits, the interrupted seed and the shrink total timeout added per user decisions; review: 8 findings fixed (memory-limit setup crash, lost interactive stderr tail, a contract item, transcript cut chunk, 4 test gaps); quick (8), full (30) and stress (32) passed on CPython 3.14, CPython 3.10 and PyPy 3.12, full on g++-14.
- 2026-12-24: `process_live()` of `01-contest_tester.py` no longer counts a process being reaped (state `X`) as running, a race found by SUP16 follow-up 1; full passed on `g++` and `g++-14`.
- 2026-12-26: SUP53: rewritten in the shape of `02-structure.md` (Other Documents), with the exact details that stood on the folder's page. An independent agent compared it with the old text and the code. Two readers read the Overview. The second stumbled on nothing in it.
