# Memory-Safe Test Execution — Evidence (SUP06)

Scope: memory-capped execution of every test entry point and its consistency check (SUP06; reason: [decision log](../../00-Guidelines/10-decisions.md), Memory Cap (2026-10-09)).

## Design

[`_00_memory_cap.py`](../_00_memory_cap.py) provides `ensure()`. When a tester, benchmark driver or `02-integration.py` starts, `ensure()` turns the uncapped process into a small supervisor:

1. **Pre-flight.** In `full` or `stress` mode it reruns the same entry point in quick mode under a 2048 MB cap and skips the long run if quick fails or is killed. The mode is read from `--mode` (an argparse abbreviation such as `--mo` and `--mode=` included), from `CP_TEST_MODE`, or from the runners' default `full` when the entry point or its runner reads `CP_TEST_MODE`. The pre-flight's output is captured, and only its tail is shown on failure.
2. **Main Run.** It reruns the command inside a transient systemd user scope with `MemoryMax` at the cap (4096 MB default), `MemorySwapMax=0`, `OOMPolicy=continue`, and `--expand-environment=no` so that `$` in arguments stays literal. The kernel kills only the process that exceeds the cap (exit -9). The runner survives and reports a FAIL, and nothing outside the scope is touched. Without `OOMPolicy=continue`, systemd would stop the whole scope with SIGTERM and the runner could not report.
3. **Reporter.** Each scope's first process is a small reporter (`run_lead()`) that runs the command. When the command exits, even when the cap killed it, the reporter prints `MEMORY peak=... cap=... oom_kills=...` from the scope's cgroup (`memory.peak`, `memory.events`), plus a FAIL line when the cap killed anything, and kills whatever the command left in the scope, a process that changed its session (`setsid`) included. It writes the peak for the supervisor's record (`CP_MEMORY_PEAK`) unless the entry point called `unrecorded()`, as `_00_cpp_test_runner.py` does when it took a result from its cache. The reporter runs as `python -I`, so a module in the working directory cannot shadow the standard library; it leaves the supervisor's process group, so a SIGKILL sent to that group (`01-run.py` stopping a suite) spares it, while its command rejoins the group for the terminal's SIGINT; and its command runs with `oom_score_adj` 1000, so the cap's OOM kill picks the command, never the reporter (a nested reporter restores the outermost reporter's value, `CP_MEMORY_OOM_ADJ`). In a scope that `capped()` makes without a reporter, such as the `/merge-pr` sandbox, `ensure()` reports at exit and skips core dumps itself (`CP_MEMORY_REPORTED` marks a reporter).
4. **Admission** (SUP33, after the out-of-memory kills of 2026-11-17 and 2026-11-18). Before the pre-flight, `supervise()` waits in [`_00_memory_gate.py`](../_00_memory_gate.py) until the machine's free memory covers the run's expected peak beside the gated runs of every session; the contracts and tests are in [00-harness-review.md](../../00-Guidelines/13-Plan/Docs/00-harness-review.md), Memory Admission Gate (SUP33/SUP34).

`ensure()` acts only when the running `__main__` file is a tester, benchmark, `02-integration.py` or `06-compare.py` (`ENTRY_NAMES`), so modules that merely import a runner (for example `03-consistency.py` importing the integration script) are unaffected. Inside a capped process `ensure()` only takes `CP_MEMORY_PEAK` from the environment, so the processes it starts do not see it. Without a systemd user manager the run continues with an explicit `WARNING ... WITHOUT a memory cap` (local testing targets this Linux machine; judges are unaffected).

Signals and supervisor death:

- **Forwarding** (SUP21, user decision 2026-11-04). `supervise()` forwards SIGTERM and SIGHUP to the scope through `forwarding()`, in the pre-flight and the main run, so a signal sent to a capped entry point's top-level pid does not kill the supervisor alone and orphan the capped run. `systemd-run --scope` (systemd 262) execs the reporter, which runs the command through `forwarding()` too, so the signal reaches the capped command. A signal inherited as ignored stays ignored (`nohup`), and the previous handlers are restored when the child exits. `supervise()` and the reporter ignore SIGINT, so a capped command finishes its own cleanup (SUP16, user decision 2026-10-25).
- **Supervisor Death** (user decision 2026-11-16; [decision log](../../00-Guidelines/10-decisions.md), 2026-11-16 Leftover Processes). A SIGKILL cannot be forwarded: a scratch driver run through the CLI with `subprocess.run(..., timeout=60)` once burned a core for 35 hours after its session ended, its scope reparented to the user manager. `supervise()` therefore gives the scope's first process, the reporter, SIGUSR2 as its parent-death signal (`prctl(PR_SET_PDEATHSIG)`, kept across `systemd-run`'s exec) and sets `CP_MEMORY_SUPERVISOR`. `lead()`, called by the reporter, turns that signal, or a supervisor already gone, into `end_scope()` (`parent_death()` also sends the signal at once when the parent died between the fork and `prctl`), which writes `cgroup.kill` of the `run-*.scope` (one process at a time through `cgroup.procs` on kernels before 5.14).
- **`/reap`** ([`reap.py`](../../.claude/skills/reap/reap.py), tester [`17-reap_tester.py`](../00-Tools/17-reap_tester.py), feature map in its docstring) ends what still escapes, by the `CLAUDE_PID` every session's processes carry (a session moved into Claude Code's background service, whose process is named after its version file, counts as alive), and deletes the temporaries killed runs leave in `/tmp` (on 2026-11-16, 597 `cp-contest-*` directories, 164 gcc intermediates and 50 clangd preambles held 3.5 GB, 2.4 GB of it stale). `--scratchpads [HOURS]`, which `/package` and `/finish` pass, deletes ended sessions' scratchpads idle for 24 hours (user decision 2026-11-16; rules in `reap.py`'s docstring). The detached harness audit scan carries `CP_REAP_KEEP=1`, and project paths match on directory boundaries, so a sibling checkout such as `CompProg Library2` is not taken for this project.
- **Core Dumps.** The reporter sets `RLIMIT_CORE=1` for everything it runs, entry points and CLI commands alike, so a killed mutant or death probe skips the piped `core_pattern` (SUP25, [00-parallel.md](00-parallel.md)).

Wiring: `_00_contest_runner.py`, `01-Core/_00_foundation_runner.py` and `01-Core/_07_modint_test_runner.py` call `ensure()` on import, which covers the testers that use them. Standalone testers, benchmark drivers and `02-integration.py` call it directly. `01-run.py` needs no change, because every suite it launches caps itself.

## Contracts

- The cap needs a systemd user manager, cgroup v2 and the memory controller delegated to the user manager: `available()` starts a probe scope with a 64 MB `MemoryMax` and requires its own `memory.max` to hold it, since systemd starts a scope but drops a property whose controller is not delegated. Elsewhere a run proceeds uncapped with a `WARNING ... WITHOUT a memory cap`, prints no `MEMORY` line, and its reporter ends nothing beyond its command's process tree (on a time limit).
- Inside a scope nothing outlives the run: what the command leaves, a process that changed its session included, ends when the command exits or passes its time limit, and everything ends when the supervisor dies, alone or with its process group. Processes outside any capped scope are `/reap`'s, which decides by the `CLAUDE_PID` a session's processes carry: it ends those of an ended session and only reports a reparented process started outside Claude Code whose command names a project path (`reap.py`, its docstring).
- A SIGKILL is attributed to the cap only when the scope reports `oom_kills > 0`; otherwise the message says it may be an external kill. The `MEMORY` line comes from the reporter, so it appears when the cap kills the entry point itself. Only a scope left full after its command died, by memory no process holds (tmpfs files), can make the kernel kill the reporter too; then no `MEMORY` line appears and the message says it may be an external kill.
- The standalone testers `00-Tools/02-online`, `00-Tools/03-notebook` and `01-Core/02-debug_compile` take `--mode` and `--seed` with `CP_TEST_MODE` and `CP_TEST_SEED` as defaults like the other testers; since every mode runs the same checks, they set `CP_TEST_PREFLIGHT=0`, so a full or stress run keeps the main cap without being run twice (SUP34, user decisions 2026-11-23 and 2026-11-24; `test_mode_online_tester`, `test_mode_notebook_tester` and `test_mode_debug_compile_tester` in [`05-runner_tester.py`](../00-Tools/05-runner_tester.py)).

## Rules

SUP06's rules are owned by [05-testing.md](../../00-Guidelines/05-testing.md) (Memory Safety), [03-cpp.md](../../00-Guidelines/03-cpp.md) (Toolchain and Judges: bounded precondition failures under `NDEBUG`) and [01-principles.md](../../00-Guidelines/01-principles.md) (Profiles).

## Feature-to-Test Map

Tests are in [`05-runner_tester.py`](../00-Tools/05-runner_tester.py) unless named otherwise; its docstring maps the rest of its suite.

| Feature | Test |
|---|---|
| The cap killing the entry point itself: killed alone, the reporter's `MEMORY` line with `oom_kills`, both FAIL lines, exit 137 | `test_oom_of_entry_point_reported` |
| What a command leaves in its scope, a `setsid` grandchild included, ends on a normal exit (entry point and CLI) and past the CLI's time limit | `test_scope_ends_leftovers` |
| CLI arguments reach the command unchanged (`$` literal), its status and `MEMORY` line returned; a planted `signal.py` in the working directory not imported | `test_cli_keeps_arguments` |
| `available()` refuses a scope without its `memory.max`; the uncapped fallback warns once, runs the pre-flight, prints no `MEMORY` line and does not loop | `test_scope_probe_and_fallback` |
| The OOM kill picking the command, never the reporter | `test_oom_spares_reporter` |
| A SIGKILL to the supervisor's process group ending the scope, a new-session process included | `test_group_kill_ends_scope` |
| The terminal's SIGINT during the pre-flight: INTERRUPTED, status 130 | `test_preflight_interrupted` |
| `sigkill_note()`: cap, SIGKILL without `oom_kills`, other failures | `test_sigkill_note` |
| Pre-flight in full mode under the runner, a failing pre-flight skipping the long run, its TIMING lines | `test_real_scope`, `test_forward_preflight`, `test_preflight_echoes_timing` |
| The mode read from `--mode` and abbreviations, `CP_TEST_MODE` and the `full` default; the shared runner seen | `test_mode_of`, `test_memory_cap_sees_the_shared_runner` |
| The standalone testers' modes without a pre-flight | `test_mode_online_tester`, `test_mode_notebook_tester`, `test_mode_debug_compile_tester` |
| SIGTERM and SIGHUP forwarding, `nohup`, restored handlers | `test_forward_sigterm`, `test_forward_sighup`, `test_forward_cli`, `test_forward_nohup_keeps_sighup_ignored`, `test_forwarding_restores_handlers` |
| A supervisor's SIGKILL ending its whole scope; one that died before `prctl` | `test_supervisor_death_ends_scope`, `test_parent_death_after_the_fork` |
| `RLIMIT_CORE=1` for entry points and CLI commands; `ensure()` reporting in a scope without a reporter (`/merge-pr`) | `test_capped_process_skips_core_dumps` |
| Peak records, `unrecorded()` after a cached result | `test_supervise_records`, `test_result_cache` |
| CLI options and time limit | `test_gate_cli_need`, `test_gate_cli_time` |
| Every entry point calls `ensure()` | `test_gate_entry_names`; `03-consistency.py` (`Uncapped test entry point`), negative check by hand below |
| `/reap` | [`17-reap_tester.py`](../00-Tools/17-reap_tester.py) |

## Commands and Results

```bash
python3 '96-Local Testing/00-Tools/05-runner_tester.py' --mode full --seed 1   # 2026-12-22: PASS, 129 tests, run as three parallel parts
python3 '96-Local Testing/00-Tools/05-runner_tester.py' --mode quick           # 2026-12-22: PASS, 20 tests
python3 '96-Local Testing/00-Tools/17-reap_tester.py' --mode full              # 2026-12-22: PASS, 13 tests
python3 '96-Local Testing/00-Tools/01-contest_tester.py' --mode full --seed 1  # 2026-12-19: PASS, 30 tests (the escaped fixture included)
python3 '96-Local Testing/00-Tools/11-mutation_tester.py' --mode full --seed 1 # 2026-12-22: PASS, 79 tests, run as two parallel parts (its end-to-end signal, runaway and timeout probes through capped scopes)
python3 '96-Local Testing/00-Tools/02-online_tester.py' --mode full            # 2026-12-19: PASS (binaries run through capped(), output unchanged)
python3 '96-Local Testing/01-Core/01-template_tester.py' --mode quick         # 2026-12-19: PASS through _00_foundation_runner.py, MEMORY peak 37 MB
python3 '96-Local Testing/01-Core/07-modint_tester.py' --mode quick           # 2026-12-19: PASS through _07_modint_test_runner.py, 48 runs from the result cache, no peak recorded
python3 '96-Local Testing/02-Data Structures/003-segmenttree_tester.py' --mode full --seed 1   # 2026-12-19: PASS through _00_contest_runner.py with its pre-flight, peak 1,286 MB (a rerun from the result cache records none)
python3 '96-Local Testing/03-consistency.py'                                    # 2026-12-19: no errors; with a temporary 00-Tools/99-uncapped_probe_tester.py lacking ensure(): `Uncapped test entry point`
```

Seeded defects (2026-12-19): with each change undone in turn, `test_scope_ends_leftovers` fails without the reporter's cleanup (the committed module too); `test_scope_probe_and_fallback` with the old probe (`returncode == 0`, `true` on the fake PATH) and, by killing its own outer scope, with cleanup outside the reporter's own scope; `test_supervise_records` with `report()` overwriting an `unrecorded()` mark; `test_oom_spares_reporter` without the command's `oom_score_adj`; `test_group_kill_ends_scope` with the reporter left in the supervisor's group; `test_preflight_interrupted` with the old `== -SIGINT` check; `test_capped_process_skips_core_dumps` without `ensure()`'s own report in a reporter-less scope, and on the committed module; `test_cli_keeps_arguments` without `-I`; `test_oom_of_entry_point_reported` on the committed module.

## Limits and Handoffs

None.

## History

- 2026-10-09: SUP06 introduced after the MA03/MA04 incident (also guarding `01-Core/16-poly_tester.py` and `16-poly_benchmark.py`, then another package's uncommitted work); review fixed four findings; quick run of all suites, integration and consistency passed.
- 2026-10-24: MI18/MI34 `/finish` (user decision 2026-10-24): the six folder runners (`02`–`07`) accept `--configuration ASan-UBSan` in quick mode, so the pre-flight of a full or stress ASan retry no longer fails; checked with `055-fractional_programming_tester.py --mode full --configuration ASan-UBSan`.
- 2026-10-24/25: SUP16 (user decision 2026-10-25: kept, [00-parallel.md](00-parallel.md)): `supervise()` and the CLI reporter ignore SIGINT; an interrupted pre-flight prints `INTERRUPTED` instead of a FAIL; a second `ensure()` in one process prints its `MEMORY` line once.
- 2026-11-04: SUP21 `/finish` (user decision 2026-11-04): SIGTERM and SIGHUP forwarding in `supervise()` and the CLI reporter; six tests, seven seeded defects caught.
- 2026-11-05: SUP22 retired the Compact-twin check with the Compact rule.
- 2026-11-09: SUP25: the six folder runners merged into `_00_contest_runner.py`, one directory above its testers, so `honours_mode_env` also reads the runner beside the tester's folder; every suite runs up to three builds at once within its cap; `RLIMIT_CORE=1` in capped runs.
- 2026-11-16 (user decisions 2026-11-16): parent-death signal and `end_scope()` after a 35-hour leftover driver; `/reap` with `--scratchpads`; `05-runner_tester.py` full passed (63 tests), `17-reap_tester.py` quick and full passed (10 tests, 6 then 25 seeded defects caught).
- 2026-11-22: C03/C16 `/finish` ran `05-runner_tester.py`: 64 tests pass.
- 2026-11-23: SUP33: the memory admission gate in `supervise()` (`--need`, `ensure(need=...)`); `05-runner_tester.py` full passed (82 tests, after both reviews' gate fixes) on both compilers; `06-compare.py` became an entry point (user decision 2026-11-23).
- 2026-11-24: SUP34 (user decision 2026-11-23): the three standalone testers honour `CP_TEST_MODE` (Contracts); one reverted tester at a time fails its new test.
- 2026-12-04: C03 `/finish C03` (user decisions 2026-12-02; `00-Guidelines/13-Plan/Docs/00-harness-review.md`, Small Runs and Heavy Compiles): a heavy compile runs in a scope of its own that the gate admits by its declared need (`--quiet --need`), and a run under 1,024 MB may pass older waiters that do not fit, up to 2,048 MB of such runs; a run that took results from the result cache records no peak (`capped_run` records only with the main scope's peak); the mini tester `01-Core/06-modintmini_tester.py`, whose caps had been raised to 6,144 and 4,096 MB on 2026-11-29 for its compiles, is back on the default caps with each compile declared at its measured peak (1,300, 1,650 and 2,100 MB, outside the cap: pre-flight peak 680 MB, main 988 MB without ccache); `05-runner_tester.py` full passed (106 tests).
- 2026-12-19: SUP06 follow-up 1 (Limits recheck; @reviewer at xhigh, 9 findings fixed, 1 filed on SUP33): each scope's first process is now a reporter that reports even when the cap kills the entry point, ends what the command left in its scope (a `setsid` grandchild included) and sets `RLIMIT_CORE` for CLI commands too; `available()` checks the probe scope's `memory.max`; `unrecorded()` replaces clearing `PEAK_FILE`; five tests added and a feature-to-test map; the Limits moved to Contracts. Second @reviewer pass on the diff (9 findings fixed): `ensure()` reports itself in a scope without a reporter (`/merge-pr`), the command's `oom_score_adj` 1000 spares the reporter, the reporter leaves the supervisor's process group, `python -I`; three more tests and two extended. `05-runner_tester.py` full (119) and quick, `17-reap`, `01-contest`, `11-mutation` and `02-online` testers passed.
- 2026-12-22: SUP41: `/reap` took a session in the background service for an ended one and ended its running checks, seen when other sessions' reap runs killed SUP41's; `Proc.claude` recognizes such a session (`test_background`, `test_scratchpads`), landed ahead of the package in 905b8ab. The two gate tests that failed under load use a stand-in for the process scan and a longer deadline.
- 2026-12-22: SUP33 follow-ups 1 to 5: `supervise()` passes a run's need on in `CP_MEMORY_NEED`, `ensure(own=...)` reserves less than the cap for a run whose builds reserve for themselves, a coverage run reserves half its doubled cap and records under a key of its own, and the gate keeps a margin for missing swap and ungated scopes; the gate's deadline tests run on a clock that only the gate's own sleeps move (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Memory Admission Gate and History).
- 2026-12-23: SUP16 follow-up 1: `parent_death()`, now also used by `01-run.py` for its jobs, signals a child whose parent died before `prctl` and first drops a handler inherited from it, which would swallow the signal (`test_parent_death_after_the_fork`); runs in [00-parallel.md](00-parallel.md).
