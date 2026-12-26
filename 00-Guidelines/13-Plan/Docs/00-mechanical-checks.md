# report.py and the Check of Commits to master

## Overview

Claude, the AI model that works on this library, broke two rules of the project. Programs check these rules now. The first program reads the final report of a Claude session. Each point under "Not Done" must give one of four accepted reasons. The second program runs when someone commits to the main branch, `master`, and leaves other changes uncommitted. It checks that the committed files are correct without those changes. Read this document when one of them stopped you, or before you change them. All other checks of a commit are listed in [CLAUDE.md](../../../CLAUDE.md).

**Terms:**

- **Hook:** a program that runs by itself at a fixed moment, such as before a commit.
- **Stop hook:** a hook that runs when Claude ends its answer. It can refuse the answer.
- **Follow-up:** open work that is noted on a package, a unit of planned work.
- **Staged:** chosen for the next commit.
- **Working tree:** the files as they are on the disk, committed or not.
- **Validator:** the program that checks the rules of the whole library, `03-consistency.py`.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 .claude/skills/finish/gaps.py --not-done <key>` | Prints the list "Not Done" with accepted reasons, or refuses while a point is unsettled. It reads the points from the file `.claude/finish/<key>.txt`, which the session keeps. `<key>` is the id of the package |
| `python3 '96-Local Testing/03-consistency.py'` | Runs the validator on the files as they are |

## Contracts

### Scope

This document covers [`report.py`](../../../.claude/hooks/report.py) and the clean-tree check of `shell.py commit` in [`shell.py`](../../../.claude/hooks/shell.py) (SUP49; user decision 2026-12-22, `10-decisions.md`, 2026-12-22 Reflect, Mechanical Checks).

- **Broken Tags:** SUP44's `/tidy` report of 2026-12-20 listed five Not Done items without a valid reason (fixed in aa18475).
- **Missing Files:** commit 44c387d put DS11's `CONVERTED` entry and package DS67 on `master` without their files, which blocked DS23's landing until c13f183 and a9a0f87.

### Not Done Reason Tags

- **Rule:** each item of a reply's Not Done list starts with `asked:` (a date), `waits:` (a command in backticks), `follow-up on <id>:` (8 characters or more of an open follow-up of that package, in quotes or backticks, or the whole follow-up repeated) or `blocked:` (a hook, a rule or tool file, `OLD`, `97-Legacy`, a push or a submission). Case, bold or code markup and a parenthesis before the colon do not count, except that the parenthesis of `blocked (the push guard):` may name the blocker. `untagged()` holds the rule; the meaning of each reason stays in `01-principles.md` (Scope Discipline).
- **Hook:** a Stop hook without a matcher reads `last_assistant_message` and answers `decision: block` with the faulty items, the four forms and the request to repeat only the two closing lists. It refuses every reply that still holds such an item, also when `stop_hook_active` is true; Claude Code ends the turn itself after 8 refusals in a row without a tool call between them (its hooks reference, Stop input, read 2026-12-22). A reply without a Not Done list, or whose list is `none`, passes. Subagents are not held: their reports enter the session's own list.
- **List:** the text after the last `Not Done` label outside a fenced block, as `items()` documents. Text before the first bullet introduces the list; `Not done: ...` in plain prose, `is **not done**: ...` inside a sentence, `**Not Done**, ...` outside a heading and a label in a quoted line (`> ...`, a report quoted from elsewhere) start no list. A table counts as one item, so it is refused until it becomes bullets.
- **Landing Check:** `gaps.py --not-done` prints ledger rows with the same tags and applies the same rule, so a printed list passes the hook unchanged. A `declined` row therefore needs a date and a `blocked` row the hook or rule; a `waiting` row still needs its reset time besides. The proof stands in the gap, source or state field, no longer in `file:line`, which the report does not print; a gap that holds a Not Done label of its own is refused; package ids count in any case.
- **Where It Runs:** the settings command falls back to the main checkout's copy once the session's worktree is removed, which is when `/finish` writes its report. Follow-ups are looked up in the plan of the checkout whose copy runs.
- **Later Changes of Claude Code:** input without `last_assistant_message`, an unreadable plan, a missing `report.py` and any error in the hook reach the user as a `systemMessage` naming what went unchecked, and the turn ends normally.

### Clean-Tree Check of Commits to `master`

- **When:** the commit is made on `master`, stages something, is not already refused by the path, template or stale-copy rules, and leaves unstaged or untracked files behind. Whether the staged files are watched does not matter, since the validator also reads others (home paths, evidence files). Commits on branches, on a detached `HEAD` (`land.py`) and in `/merge-pr` worktrees are unaffected.
- **What:** the index git commits (a partial commit's or `commit -a`'s own) becomes a tree, written from a copy so that a held `index.lock` does not matter, and checked out as a temporary worktree in `.claude/finish/land-<pid>-*`, and the committed `03-consistency.py`, which includes `plan.py check`, runs there beside the usual run in the working tree.
  - The folder and its worktree record are removed on every exit, SIGTERM and Ctrl-C included, also when `git worktree add` was cut off, which leaves a locked record that `git worktree remove --force --force` refuses as invalid (it is unlocked, its folder deleted and the record pruned, in `land.py` too).
  - The hook then ends at once, and the run in place, which only reads, ends by itself.
  - The next `land.py` run removes what a SIGKILL leaves.
  - The real index and working copies are not touched.
  - When another git command changed the index meanwhile, the commit is refused, since git commits the index as it is after the hook.
- **Errors That Do Not Refuse:** they are listed on stderr:
  - those that go away once the uncommitted plan entries `land.py` would land next for this session are added and rendered:
    - Every filing (a new package or follow-up), and the entries this session changed (by `plan.py`'s journal) or is named after.
    - `/finish` step 7 commits a package's own files first and its plan entry right after, through `land.py`, whose own commit passes the validator on a clean checkout.
    - An entry another session holds does not count, since `master` would stay without it, and a commit made outside Claude Code has filings alone.
    - `next_plan()` uses `land.py`'s own `classify()`, and when it cannot tell, nothing is excused.
  - those a clean checkout of `HEAD` also has.
- **Unfinished Runs:** a validator that crashes or passes 180 s on the staged tree refuses the commit and says so. One that does so in the two comparison runs excuses nothing.
- **Cost:** on a busy machine a passing commit took 28.7 s against 17.7 s without the clean run, and a refused one 43 s (2026-12-22); a failure adds up to two more runs. A partial or `-a` commit holds `index.lock` that long, so a `land.py` run beside it may stop after its 30 s wait, with nothing moved, and is rerun.

### Decisions

The user confirmed these on 2026-12-22, each with the alternative not taken.

- **Quoted Follow-Up:** a `follow-up on <id>:` item quotes 8 characters or more of the open follow-up; not: naming a package with any open follow-up.
- **Number of Refusals:** the Stop hook refuses every untagged list up to Claude Code's cap of 8; not: once, then a warning.
- **Errors on `master`:** errors `master` already has are listed without refusing the commit; not: no direct commit until `master` is mended.
- **Both Checks:** the clean check runs beside the check in the working tree; not: instead of it, which would lose its check of the git-ignored archive files.
- **Open Ledgers:** the date of a `declined` and the hook or rule of a `blocked` ledger row are required in ledgers already open too; not: in new ones only.
- **Uncommitted Plan Entries:** errors that this session's uncommitted plan entries resolve do not refuse a commit; not: `/finish` step 7 commits the plan entry together with the files.

## Feature-to-Test Map

The testers lie in `96-Local Testing/00-Tools/`.

| Feature | Test | Oracle |
|---|---|---|
| Label forms, bullets, nesting, inline text, fences, inline triple-backtick code, list ends, `none`, prose and quoted reports that are no list | `12-hooks_tester.py` `test_report_items` | Items written by hand |
| Each tag with and without its proof, markup, case, closed and unknown packages | `test_report_tags` | Hand-written verdicts |
| Block and silent outputs, missing field, garbage, unreadable plan, the settings command in a checkout, after its worktree is gone and without any copy of the hook | `test_report_hook` | The documented Stop hook format |
| Ledger rows printed with tags, each proof missing, printed lists passing the hook's rule | `08-plan_tester.py` `test_gaps_not_done`, `test_gaps_ledger_cli` | Hand-written lists |
| One Stop hook registered | `15-harness_tester.py` `test_real_settings` | `.claude/settings.json` |
| Untracked, unstaged and separately staged files left behind, partial and `-a` commits, an error already at `HEAD`, a run at `HEAD` that crashes, a first commit, branches, a detached `HEAD`, an empty commit, nothing left over | `12-hooks_tester.py` `test_commit_clean_tree`, `test_commit_first`, `test_commit` | A stub validator failing on a row whose file its checkout lacks |
| Errors that this session's entry (journaled or by name), a filing and another session's entry resolve, a plan that does not render or parse, a crash, a timeout, a held `index.lock`, an index changed during the check, an error inside the check, SIGTERM during `git worktree add`, the checkout and the validator, `land.py`'s removal of what SIGKILL leaves, a locked record included | `12-hooks_tester.py` `test_commit_clean_faults` | The stub validator; the folders and worktree records left |
| Random staging and commits | `12-hooks_tester.py` `test_commit_random` | A model of `HEAD`, index and working tree |

## Commands and Results

The suites ran on 2026-12-22 in full mode, seed 42, some split into shards that together hold every test, while other sessions loaded the machine.

| Run | Result |
|---|---|
| `12-hooks_tester.py` | PASS, 53 tests |
| `08-plan_tester.py` | PASS, 99 tests. In the shard run (load average up to 65) `test_real_rooms` and `test_real_ready_text_random` failed on timeouts (`gaps.py` past 300 s, `gh api` unanswered); both passed when rerun at a load near 20 |
| `15-harness_tester.py` | PASS, 114 tests |
| `23-land_tester.py` (`land.py` changed) | PASS, 23 tests, `test_real_dry_run` skipped outside the main checkout |
| `09-setup_tester.py` | PASS, 101 tests |
| `10-merge_tester.py` | PASS, 96 tests |
| `17-reap_tester.py` | PASS, 12 tests |
| `harness.py --selftest` | PASS |
| `03-consistency.py` | no error |
| The Stop hook in a live session (`claude -p --model haiku`, before the second review's fixes) | a reply with an untagged item was refused, and the corrected reply passed |
| 44c387d replayed on a clone, with its later-added `022-convexhulltrick_lite.hpp` untracked | the check of the staged files alone refused it, naming that file. The check in place failed too, on four other lines, since the author's working copy of that day is not recoverable in full |
| `next_plan()` on the real plan and session records | this session's entry and a new follow-up line of C03 were taken in, uncommitted edits of SUP22's and C03's entries left out, and SUP22's taken in once the journal named this session |

```bash
python3 '96-Local Testing/00-Tools/12-hooks_tester.py' --mode full
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full
python3 '96-Local Testing/00-Tools/15-harness_tester.py' --mode full
python3 '96-Local Testing/00-Tools/23-land_tester.py' --mode full
python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full
python3 '96-Local Testing/00-Tools/17-reap_tester.py' --mode full
python3 .claude/hooks/harness.py --selftest
python3 '96-Local Testing/03-consistency.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-22: SUP49 implemented from the `/reflect` of that day. The first independent review confirmed 17 findings and the second, on the fixes, 9 (among them that any session's uncommitted plan entry excused an error, and that a killed `git worktree add` left a locked record); all are fixed. `land.py`'s cleanup changed with them.
- 2026-12-26: written in the shape of Other Documents (SUP53).
