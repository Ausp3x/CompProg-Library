# 03-workspace.py

## Overview

A contest solution starts from a template. The folder `99-Workspace` holds two of them, `template.cpp` and `template_lite.cpp`. Each is one file that needs nothing else from the library. It contains the library's template, code that prints values for debugging, and an empty `solve` function. `template_lite.cpp` has a shorter version of the debug code.

`03-workspace.py` writes both files from the library. Never change them by hand. To find out what they offer, read the documents of [the template](../../01-Core/Docs/01-template.md) and of [the debug code](../../01-Core/Docs/02-debug.md).

**Terms:**

- **Driver:** the part of a template that reads the number of test cases and calls `solve` for each.
- **Stale:** a template is stale when it differs from what the tool would write now. Either the library's code for it has changed, or someone edited it.

### How to Use It

Run these in the main folder of the library.

| Command | What It Does |
|---|---|
| `python3 '97-Online Testing/03-workspace.py'` | Writes both templates again. |
| `python3 '97-Online Testing/03-workspace.py' --check` | Writes nothing. Shows the difference and fails if a template is missing or stale. |

## Contracts

### Scope

This document covers [`03-workspace.py`](../03-workspace.py) and the two files that it generates, `99-Workspace/template.cpp` and `template_lite.cpp`. Rules: [06-online.md](../../00-Guidelines/06-online.md). The headers they are built from belong to C01, which is verified ([its evidence](../../01-Core/Docs/02-debug.md)). Package: SUP05.

### Templates

- **Two Files:** they differ in their debug header alone. `template.cpp` holds `02-debug.hpp`, and `template_lite.cpp` holds `02-debug_lite.hpp` (user decision 2026-12-24).
- **Content:** each file opens with the motto line `// 知彼知己，百战不殆`, then holds the Core template, its debug header, and the driver, in that order. It needs no include path of the repository.
- **Lines Removed from the Headers:** `#pragma once`, the debug header's local include of the template, and every other line that starts with `//`.
- **Driver:** `void solve(int t)` and `main()` with `ios::sync_with_stdio(false); cin.tie(nullptr); int t = 1; cin >> t;` and `solve(i)` for `i = 1..t`. The body of `solve` holds the comment `// trace(to_string(t));` and `return;`.
- **Driver Domain:** the first token of the input is a nonnegative `int`, the number of cases. An empty input fails the stream sentry, leaves `t = 1`, and calls `solve(1)` once. This is intended and tested.
- **Compiler:** GNU C++20 on GCC 14 or newer, as for C01, which also sets the domains of the template and debug functions.
- **Accepted Warning:** the untouched `solve` does not use `t`, so `-Wextra` gives one `-Wunused-parameter` warning. The guideline fixes the signature, and the body is the user's work. No other warning is allowed in the builds below.
- **Closing Braces:** the driver's `}` stands on its own line after `return;`, after the body of `for`, and after `return 0;`. This is the user's own template ([decision log](../../00-Guidelines/10-decisions.md), Workspace Template), and it is exempt from the rule on closing braces in `03-cpp.md`. `03-consistency.py --braces 99-Workspace/template.cpp 99-Workspace/template_lite.cpp` reports exactly these three lines of each file. The Core headers stay under the rule through C01.

### Generation

- **When:** it runs only when invoked, and resolves paths relative to itself.
- **Writing:** each file is replaced atomically, and neither when a header cannot be expanded. A written file gets the mode `0666 & ~umask`.
- **Recognized Lines:** a local include or `#pragma once` may have a comment after it.
- **`--check`:** it compares without writing, and exits nonzero with a diff when a file is missing or stale. The hooks read its line `Current: <path>` for each file (`.claude/hooks/shell.py`, `outdated`).
- **Commits:** a commit of one file needs the other one current and staged too. A run that failed between the two writes therefore cannot land.
- **The Folder:** `99-Workspace` has only these two permanent files. Temporary contest files there are the user's, and no tool or session deletes them.

## Feature-to-Test Map

The tester is `test_workspace` of [`02-online_tester.py`](<../../96-Local Testing/00-Tools/02-online_tester.py>). `02-integration.py` compiles both files, and a one-time smoke script compiled and ran them (Commands and Results).

| Feature | Test |
|---|---|
| Current headers, motto, removed comments, pragma, and includes | `03-workspace.py --check` on the real files; `test_workspace` checks the motto, the exact remaining `//` lines, no `#pragma once` or local include, an include with a comment after it, and one `solve(int t)` and `main()` |
| Each file with its own debug header | `test_workspace`: every code line of its header, and none of the other; if one of the two is changed or missing, it is named alone |
| Generation only when invoked, missing and stale files, a check that writes nothing, no change after a failure, file mode | `test_workspace` in a temporary folder with spaces in its path, run from `/tmp`; an include that cannot be expanded leaves the file byte for byte the same; the mode is `0666 & ~umask`; the smoke script leaves the hash of the real file unchanged |
| Driver with several cases | A probe reads one `lng` per case and prints `Case t: x+1`: 0, 1, and 3 cases, the values `-7`, `0`, and `9223372036854775806` (which reaches `INT64_MAX`), exact stdout |
| Empty input | A probe that prints `solve t` gives exactly `solve 1` |
| Fast I/O and the template's helpers | The tests of C01; the probe runs through `cin` and `cout` |
| With `LOCAL` | The probe under `-DLOCAL`: one `>>`/`<<` pair of `trace` and one line of `debug` per case on stderr, and the same stdout |
| Without `LOCAL` | The same probe: empty stderr |
| Integration | `02-integration.py` compiles both files with `-fsyntax-only`, with and without `LOCAL`, and fails clearly when one is missing (`05-runner_tester.py::test_main_builds`) |

## Commands and Results

Run on 2026-12-25 on both files, with GCC 16.2.1 and GCC 14.4.1, unless the table gives another date.

| Run | Result |
|---|---|
| `03-workspace.py --check` | PASS |
| `02-online_tester.py`, `05-runner_tester.py`, and `12-hooks_tester.py`, full | PASS |
| `02-integration.py` | PASS |
| Smoke script on each file and compiler | PASS, 48 builds and 168 runs |
| `03-workspace.py` from `/tmp`, on CPython 3.14 and Linux x86-64 (2026-10-06) | identical bytes, mode 0644 |
| Smoke script on `template.cpp` from `/tmp`, on CPython 3.14, GCC 16.2.1 (`20260810`), and Linux x86-64 (2026-10-06) | PASS, 12 builds and 42 runs. The separate check of empty input passed too. |

```bash
python3 '/path/to/library/97-Online Testing/03-workspace.py'
python3 '/path/to/library/97-Online Testing/03-workspace.py' --check
python3 /tmp/p003-workspace-smoke.py
```

The smoke script was a one-time file in `/tmp`. The lasting tests are `--check`, `test_workspace`, and the integration run. The script did this:

- **Copies:** it copied the file to a temporary folder with spaces in its path, once untouched and once with the probe.
- **Builds:** it used `-std=gnu++20 -Wall -Wextra -Werror`, with and without `-DLOCAL`, under three sets of flags (12 builds). Only the untouched copy got `-Wno-error=unused-parameter`. The sets were:
  - `-O2 -DNDEBUG`;
  - `-O0 -g -D_GLIBCXX_ASSERTIONS`;
  - `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all`.
- **Runs:** the untouched copies got the inputs empty, `0`, `1 -7`, and `3 -7 0 9223372036854775806`, and had to print nothing on stdout and stderr. The probes got the three nonempty inputs and had to print the exact output. The inputs are fixed, so there is no seed.
- **Limits of a Run:** 180 s for each compile and 10 s for each run.
- **Afterwards:** the SHA256 of the file was unchanged.
- **Benchmarks:** none applies, since no algorithm, ISA path, or claim about speed is involved.

## Sources

| Source | Use |
|---|---|
| `03-workspace.py`, the Core template and debug headers with the evidence of C01 | What is generated, and from what |
| [06-online.md](../../00-Guidelines/06-online.md) | The rules for the two files |
| `OLD/Workspace/template.cpp` | Its driver with several cases, `solve(int)`, is the one used today. C01 accounts for its template and debug features. |
| [Core migration record](../../00-Guidelines/History/2026-09-27-core-migration.md) | How the headers got their place |

No external code and no new algorithm was adopted.

## Limits and Handoffs

None.

## History

- 2026-09-27: SUP05 completed with the single-case driver; `--check`, the online-tool fixture and a 12-build, 20-run smoke matrix passed on CPython 3.14.7 and GCC 16.2.1.
- 2026-09-27: Core namespace migration regenerated the snapshot; integration now fails clearly on a missing snapshot, resolving the SUP02 reporting handoff.
- 2026-09-27: post-migration maintenance review, no source edit; `--check`, the fixture, the smoke matrix and consistency passed.
- 2026-10-06: re-audit for the multi-case driver; stale fixture and four review findings fixed; `--check`, the fixture, a 12-build, 42-run smoke matrix, integration and consistency passed.
- 2026-11-22: C03/C16 `/finish`: `--check` current.
- 2026-12-24: `template_lite.cpp` added (user decision 2026-12-24), generated, checked and guarded by the hooks as `template.cpp` is. Independent review on 2026-12-25, four findings fixed: a commit could land one fresh and one stale file, one missing file and the four compiles were untested, and this document named `template.cpp` alone.
- 2026-12-26: SUP53: rewritten in the shape of `02-structure.md` (Other Documents). An independent agent compared it with the old text and the code. The comment that stays in `solve` is now named. Two readers read the Overview. The second stumbled on nothing in it.
