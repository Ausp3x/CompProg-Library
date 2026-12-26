---
paths:
  - "09-Contest Testing/**"
---

# In-Contest Problem Testing

These rules hold for `09-Contest Testing`. Its tools test a solution during a contest and copy library code into it. The tests of the library itself are in `96-Local Testing`.

## The Toolkit

- **Scope:** `09-Contest Testing` is a short editable toolkit, not the library's test framework in `96`.
- **Means:** it orchestrates with the Python 3.10 standard library, compiles GNU++20, uses ordinary temporary files, and needs no privilege changes.
- **Templates:** generators, checkers, interactors, and scorers are small separate templates.
- **One at a Time:** cases never run in parallel.

## Every Run

- **Length of a Run:** by default a run continues until a failure or an interruption. A case count, start seed, timeout, compiler, and interpreter are optional settings.
- **Timeouts:** they apply to the generator, candidate, reference, and checker.
- **Whose Failure:** a candidate's wrong answer, crash, or timeout is reported apart from a failed generator, reference, or checker, which is inconclusive.
- **Independence:** nothing depends on the caller's working directory or on shebangs, and stderr stays separate from the answer output.
- **Output:** progress output is compact, and results are explicit.

## Batch Mode

- **Pipeline:** `generator(seed)` produces one complete input. The candidate (the solution under test) and an optional trusted brute force, the reference, read that exact input, and their outputs are compared.
- **Programs:** they may be Python, C++ compiled once per invocation, or existing executables.
- **Comparison:** the default is token-exact and ignores only whitespace. A byte-exact mode exists. Large integer tokens are never silently compared as floating point.
- **Checker:** a custom checker receives the input, actual, and reference paths. It serves nonunique answers or explicit floating-point tolerances.

## Saved Failures

- **Bundle:** a failure is saved as a uniquely named bundle that never overwrites an earlier one. It holds the input, both outputs, stderr, seed, commands and flags, comparison mode, exit or timeout status, and the relevant configuration.
- **Replay:** it uses the saved input, not only a regenerated seed.

## Interactive Mode

- **Pairing:** interactive mode pairs the solution with an interactor. It enforces total and idle (deadlock) timeouts, and closes pipes and child processes correctly.
- **Transcript:** it saves the transcript of both directions with the hidden case, seed, and commands.
- **Hidden Case:** the hidden case never reaches the solution.
- **Exit Codes:** an interactor error is distinct from a rejected answer, with defined exit codes.
- **Replay:** it documents its dependence on a deterministic interactor.

## Scored Mode

- **Scores:** scored mode validates outputs and computes finite numeric scores under a declared maximize or minimize objective.
- **Invalid or Worse:** an invalid answer is a correctness failure. Different valid scores are quality differences, not wrong answers.
- **Reference Score:** it is optional, and any stop-on-regression policy is documented.

## Shrinking

- **Optional:** shrinking is an optional separate helper, off by default.
- **Hook:** a problem-specific hook proposes smaller inputs. Only valid ones that reproduce the original failure class and signature are kept. Arbitrary text deletion is not a valid general shrinker.
- **Bounds:** attempts and time are bounded, and the original and reduced cases are recorded. The size metric is strictly decreasing and well-founded.
- **Interactive and Scored:** their shrinking needs problem-specific reproduction, never the batch equality reused blindly.

## Extraction and Search

`10-grab.py` copies library code (user decisions 2026-11-05) and searches the library with `--find` (user decision 2026-11-06).

- **What It Needs:** extraction is the one tool here beyond the standard library. It needs libclang (`TOOLS` in `/setup-check`), which is optional. Without it, grab prints SKIP and inlines whole headers.
- **Copied Lines:** grab copies library lines verbatim and never rewrites them. It leaves out the template and debug headers, which the contest template holds, and the group labels (`03-cpp.md`, Comments, Labels; user decision 2026-12-23).
- **Index:** it parses each header in a scalar and an ISA configuration. It caches the index in the git-ignored `09-Contest Testing/.grab-cache` of the main checkout, never in `99-Workspace`. Every linked worktree shares it, since its records are keyed by content (user decision 2026-11-26).
- **Contracts:** what a name keeps and where `--into` puts its block are the Contracts of `96-Local Testing/Docs/00-extraction.md`. The checks are `05-testing.md`, Extraction.
- **Helpers and Hooks:** grab keeps the helpers under `protected:` (`03-cpp.md`, API Contracts) and the `debugView` hooks (`03-cpp.md`, Printing).
- **Line Counts:** the counts of grab (`printing()`, `counted()`), the Lite trigger and each form's 88 lines included, leave out:
  - blank lines (user decision 2026-12-23);
  - the hooks, a stream `<<` (an `ostream` in its head), and a member under `protected:` that only they name (user decision 2026-12-20).
- **Search:** `--find` ranks the inventory rows from the folders' `00-index.md` and the evidence documents' aliases alone. It uses the standard library, OpenCC's Chinese tables (`_11_search_t2s.tsv`, THIRD-PARTY.md), and no index (`_11_search.py`). It lists a row's Lite form before it (`03-cpp.md`, Lite Forms). Its contracts, weights, and evaluation corpus are in `96-Local Testing/Docs/00-search.md`.
