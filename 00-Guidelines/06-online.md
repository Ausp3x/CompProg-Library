---
paths:
  - "97-Online Testing/**"
  - "99-Workspace/**"
---

# Online Testing, Expansion, Workspace

These rules hold for `97-Online Testing`, the solutions to problems of online judges. They also hold for `99-Workspace`, the two files from which a contest solution starts. Expansion turns a solution that includes library files into one file for the judge.

## Judge Sources

- **Folders:** `97-Online Testing` owns the solutions written for a judge under `src/<judge>/`, and their generated outputs under `expanded/<judge>/`. Judge and topic directories may be numbered for sorting.
- **Source Record:** each source records its judge, its problem URL or ID, and the features and variants it exercises.
- **Judges:** add CSES, Yosupo, AtCoder, Codeforces, AOJ, SPOJ, Kattis, or other suitable judges as needed.
- **Status:** each source has one status: **planned**, **locally compiled/run**, **sample checked**, or **accepted online**.
- **Acceptance Record:** a record of an acceptance needs the problem link, submission evidence, language and compiler, date, and the source revision or hash tested.

## Submission

- **Who Submits:** Claude never submits (`01-principles.md`, Scope Discipline). `.claude/hooks/shell.py` refuses its runs of `04-submit.py`. The maintainer submits Yosupo sources with `04-submit.py` (user decision 2026-11-15).
- **Login:** the maintainer runs `login` once. The password is never stored, and a refresh token stays outside the repository.
- **Selection:** after that, `04-submit.py` takes a list number, problem, file name, path, glob, or `new`/`stale`/`all`.
- **What a Run Does:**
  1. It expands first.
  2. It submits today's bundle as the logged-in user.
  3. It waits for each verdict.
  4. It writes each AC into the source's `// Status:` line as `accepted online (#ID, LANG, DATE UTC, MS ms; the expanded bundle of commit HASH[+dirty], SHA-256 H16)`.
- **Current or Stale:** a source is `current` while its bundle, Status lines aside, equals the recorded submission. Otherwise it is `stale`.
- **By Hand:** submissions made by hand are recorded in the same form.

## Expansion

- **Discovery:** the expander runs from any working directory. It discovers unexpanded C++ sources recursively, under `src` only. It maps `name.cpp` to `name.expanded.cpp` and preserves relative directories.
- **Default Bundler:** it bundles through `09-Contest Testing/10-grab.py` by default (user decision 2026-11-05), since a whole-header bundle can exceed Codeforces' 64 KB source limit.
  - Each library include becomes the template (and debug) header whole, then the declarations the source names from those includes' closures. A closure is the header with everything it includes.
  - `#line` directives name each origin.
  - An aggregate include stands for its headers.
  - Any other quoted include outside the library is an error.
- **Whole Headers:** `--bundler oj-bundle` reproduces the whole-header output. Report how to install it when it is missing.
- **Inputs:** expanded outputs are never inputs, and original sources are never modified.
- **Failure:** a successful expansion replaces its output atomically. A failed one keeps the prior valid output and exits nonzero.
- **Cleanup:** it is on by default. `--noclean` keeps obsolete generated outputs, and `--clean` selects the default explicitly.
  - It deletes, through a manifest, only owned generated outputs whose source no longer exists. It never deletes other files or sources.
  - It deletes nothing when discovery or bundling fails.
- **Version Control:** generated files, metadata, and build artifacts stay out of it. Judge sources are canonical, and generated files are reproducible derivatives.
- **Python Programs:** if a Python bundler is introduced, Python programs follow the same separation of sources and outputs. It preserves import semantics, and its expansion is tested. The C++ bundler never claims to handle Python. Standalone Python submissions may stay under `src`.

## Workspace

- **Two Files:** `99-Workspace` has two permanent files, standalone snapshots of `01-Core/01-template.hpp` with a debug header. `template.cpp` holds `02-debug.hpp`, and `template_lite.cpp` holds `02-debug_lite.hpp` (user decision 2026-12-24).
- **Contents:** each file is generated and opens with the motto line. It has no local includes, no `#pragma once`, and no doc-comment lines. A multi-case driver follows: `solve(int t)`, and `main()` with `ios::sync_with_stdio(false); cin.tie(nullptr); int t = 1; cin >> t;` and `solve(i)` for `i = 1..t`.
- **Generator:** `97-Online Testing/03-workspace.py` generates both. Regeneration is an explicit command, never a side effect of tests, builds, or expansion.
- **User Files:** temporary contest files are user work and never cleanup targets.
- **Nothing Else:** no other permanent helper or config file belongs in the workspace.
