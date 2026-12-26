# Plan Tooling

## Overview

The work on this library is cut into packages, and one file holds the plan of all of them. The script `plan.py` reads and changes that file. It says which work comes next, records what is finished, and refuses changes that would break the plan. Read this document before you change the script or the form of the plan. For everyday use, the [page of the plan](../00-index.md) is enough.

**Terms:**

- **Manifest:** the file `packages.json`, which holds the whole plan.
- **Package:** a unit of planned work with an id.
- **Step:** planned work that runs a command of its own.
- **Entry:** the part of the manifest that describes one package or one step.
- **Row:** a header with its operations, as listed in the `00-index.md` of its folder.
- **Target:** a row that a package writes. A support target is another file that it owns, such as a tool.
- **Prerequisite:** an entry that must be finished before another one starts.
- **Follow-up:** open work noted on a package.
- **Evidence:** the documents that show how a package was tested.
- **Track:** one of four groups of entries: core, contest, support, and research.
- **Worktree:** a second folder with files of the same repository, on a branch of its own.
- **Queue:** the list of the next entries at the top of [01-prompts.md](../../../01-prompts.md).

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '00-Guidelines/13-Plan/plan.py' show <id>` | Shows one entry with all that a session needs to start it |
| `python3 '00-Guidelines/13-Plan/plan.py' next` | Prints the id of the next free entry |
| `python3 '00-Guidelines/13-Plan/plan.py' check` | Checks the manifest |
| `python3 '00-Guidelines/13-Plan/plan.py' doctor` | Compares the plan with the files of the library |

The [page of the plan](../00-index.md) lists every command.

## Contracts

### Scope

This document covers the manifest [packages.json](../packages.json) and [plan.py](../plan.py), which reads and edits it, as restructure R2 left them (SUP37; `10-decisions.md`, 2026-12-11 Library and Plan Restructure: One Kind of Package, One Work Order; 2026-12-14 Restructure R2).

- **Readers of the Manifest:** `worktree.py`, `gaps.py`, `/package`'s `brief.py`, `merge_pr.py`, `resume.py`, `03-consistency.py`, `05-extraction.py`, `07-checks.py`, `08-migration.py`, and `scope.py`.
- **Elsewhere:** roles, claims, and merging are in [00-contribution.md](00-contribution.md). There stand the exact contracts of the claim branch, the claims line, blocked entries, and the `gh` lookup.
- **Where It Runs:** `plan.py` needs only the standard library and runs from any directory.

### The Manifest

- **Fields of the File:** `packages.json` holds exactly `statuses`, `models`, `retired` (the ids of deleted entries, never reused), and `packages`, the entries in plan order.
- **Fields of an Entry:** each entry has exactly the fields id, label, folder, size, model, status, prerequisites, tiers, targets, support_targets, focus, evidence, and note, plus `command` for a step and `followups` while any is open (a non-empty list of distinct one-line texts). The folder is `01-Core` … `08-Python`, `support`, or `research`, and prerequisites are entry ids.
- **Statuses:** planned, in-progress, and verified. `verified` follows `01-principles.md`, Evidence.
- **Packages and Steps:** a package runs with `/package <id>`. A step is an entry with a `command` that runs instead (a speed sweep, an optimization check, judge sources, a sweep, a process batch). A step owns no targets, a package only rows of its own folder.
- **Steps of the User:** a step whose command is no slash command (C32, a judge submission) is the user's. It takes no Next slot, its brief names no launch preset, and the maintainer's `waiting` lists it once its prerequisites are verified.
- **Target Paths:** a target or support target is `<folder>/<NN-name>` (two or three digits: `96-Local Testing/07-checks.py`) or an importable helper's `<folder>/_NN_name.py` (`OWNED`), the shape from which `docs_for` and `tests_for` read the prefix. A package names any other file, such as `.claude/hooks/shell.py`, in its focus.
- **Ids:** an id is the folder's prefix and a number of at least two digits (`PREFIX`, `ID`; `02-structure.md`, Names). `add` assigns it as one more than the highest number of that folder among live and `retired` ids, so it is never reused. Deleting an entry appends its id to `retired` (MI30, PY11, and SUP31 were deleted before R2).
- **Old Ids:** `P001`–`P352`, used before 2026-12-14, are no ids: [the id table](../../History/2026-12-14-package-ids.md) decodes them.
- **Tracks:** `track()` derives the track from the folder: core (`01-Core`), support, research, else contest (`02`–`08`). Tracks are views of the one order, not separate lists (user decisions 2026-12-11, 2026-12-14).
- **Stable Order:** the list order is the plan order. `add` places a new entry, `move` reorders, and nothing else does: `set`, `follow-up`, `render`, and `worktree.py --sync` never reorder (user decision 2026-12-11).
- **Merged Order:** a merged manifest keeps the order of the side that moved entries. When both sides moved some, `master`'s order wins and the branch's moves are dropped without a clash, to be redone with `move` (`worktree.order`).
- **Verified Means Finished:** `check` refuses a verified entry with a target row that is not verified, unless the row is partial and an open follow-up names each missing operation (`unverified_rows`; `01-principles.md`, Evidence).
- **Prerequisites:** they are known ids without a cycle, and an open prerequisite stands before its open entry (`check`: `Prerequisite after its package`). Every include between headers of different packages is a direct prerequisite (`include_edges`; `doctor --fix` adds the missing ones).
- **Work Left:** an entry has work left while it is open, or verified with open follow-ups. `next`, `ready`, and `status` take such entries in plan order, so a verified package's follow-ups run where it sits, not ahead of open packages (`ready`; user decision 2026-12-14).

### `show`, `status`, and `next`

- **`show`:** `show <id>` or `show next` prints a compact brief:
  - the launch command, with a MISMATCH flag for the session;
  - as its second line the claims line, followed by whether this clone may start the package;
  - prerequisites, focus, a step's command, inventory rows, tests, legacy references, and evidence.
- **Follow-ups in `show`:** a verified package with open follow-ups shows them numbered, and `/package` then runs only those.
- **`status`:** `status` prints the counts per track and status, the claims line, and the next ready package that is not blocked. `status <track>` prints that track's whole queue.
- **`next`:** it prints only the next id.
- **Claims:** `show`, `status`, `next`, and `ready` follow the roles and claims of [CLAUDE.md](../../../CLAUDE.md), Git.

### `waiting`

It lists what waits on this clone's user, then on others, derived from git, `gh`, and the skills' ledgers.

- **For Everyone:** unpushed commits, open pull requests (by role: `/merge-pr`, `gh pr ready`, requested changes), `ask` and `unseen` rows of `/finish` ledgers in every checkout, and `/merge-pr` checkouts.
- **For the Maintainer:**
  - steps to run by hand;
  - verified Core full headers whose optimization sweep is pending;
  - each Core full type with neither a mini (a row, or a Core entry whose label names it, such as `01-Core — rationalmini`) nor a `No mini (user decision <date>)` line in its evidence (`without_mini`; `03-cpp.md`, Headers);
  - each Optimization Candidates row marked `judge-unverified`, a gain awaiting a submission (`unconfirmed`; `05-testing.md`, Benchmarks);
  - a due process batch.

### `set` and `follow-up`

- **`set`:** `set <id> STATUS [--evidence PATH ...] [--note TEXT]` updates an entry and re-renders the queue. Evidence is appended.
- **Refusal of `verified`:** it is refused while a target row is not verified. It is also refused while an evidence document holds an undecided limit (`02-structure.md`, Limits and Handoffs), unless the package is verified with open follow-ups, which cover it.
- **Steps:** a step is set `verified` once its command has run.
- **`follow-up`:** `follow-up <id> TEXT` files one line of work on a package without changing its status (user decision 2026-11-26). `move` places a verified package whose follow-ups should run earlier or later.
- **Closing:** `follow-up <id> --done N ...` closes those numbers. It refuses a verified package's last one while the package has an undecided limit, and any package's last one while a limit without a user decision cites `follow-up on <id>`.
- **Hand-offs:** a limit citing `follow-up on <id>` names one package.

### `add` and `move`

- **`add`:** `add FOLDER LABEL --size S [--model M] [--targets ...] [--support-targets ...] [--prerequisites ...] [--focus F] [--command C] [--after ID]` makes an entry with the next id of its folder's prefix. It adds the tiers from the inventory and the prerequisites derived from includes.
- **Place of a New Entry:** after `--after`, else after the last entry of its track, and in any case after its prerequisites.
- **Refused Targets:** `add` refuses a support target of another shape than Target Paths gives, one that is no existing file, and one that a package already holds. Its targets must be inventory rows, each once. `check` reports the same faults.
- **`move`:** `move <id> --before ID | --after ID` moves one entry. It is refused, with the manifest unchanged, when that puts an open entry before an open prerequisite (`late`). A pair out of order before the move does not count, so each of several can be repaired.

### `render`

- **Queue:** `render` rewrites the block between the `plan:begin` and `plan:end` markers of `01-prompts.md`: the `**Next:**` command with its launch preset, the legend, then per track the verified count, the number with work left, and the first `QUEUE` (8) of them. `check` fails while the block is out of date.
- **Topic Index:** `render`, and every command that re-renders the queue, also rewrites the block between the `topics:begin` and `topics:end` markers of the root `00-index.md` (SUP39). It holds every topic once, sorted, with the folders holding its rows linked to their section and counted (`topic_index`; `02-structure.md`, Topics). `check` reports a stale block, and `doctor --fix` re-renders it.
- **Tier and Topic:** `inventories()` reads each row's tier from its Tier cell (`Core` in `01-Core`) and, with `topics=True`, its topic, the `## ` section holding it.
- **Markers:** `render` replaces what the two markers enclose (`between`). A file with neither gets the block added.
- **Refusals:** a file whose markers do not each stand once, in order, is refused, as an entry of an unknown model is, by `render` and by every command that saves, before it saves (`renderable`). `check` and `doctor` report it, and `doctor --fix` then changes nothing.

### `check` and `doctor`

- **`check`:** it covers these, and `96-Local Testing/03-consistency.py` runs the same `check(root)`:
  - manifest fields, ids, and the shape of targets and support targets;
  - prerequisites: known, no cycle, an open one before its open package;
  - inventory ownership and tiers;
  - include edges: every `#include` between headers of different packages is a direct prerequisite (the graph comes from [05-dependencies.py](<../../../98-Team Notebook/05-dependencies.py>));
  - no quoted include inside an `#if` block;
  - an open follow-up on each verified package whose evidence holds an undecided limit (Refusal of `verified`);
  - the rendered blocks are current.
- **Refused Values:** `check` refuses a field of another type, a label or command that is no non-empty line, a size outside S, M, L, and XL, a text twice in a list, an evidence path that is not repo-relative or names no file or folder in the checkout, and a support target that does not exist or that two packages hold.
- **Errors in the Shape:** those in the shape itself (`shape`: fields, ids, target paths) end `check`, `doctor`, and the validator there, since nothing else can read such a manifest. The validator then prints `stopped`, which `.claude/hooks/consistency.py` reports as an unfinished run, so the commit hook excuses none of its errors. `doctor` exits 2, so the `/merge-pr` gate excuses none of its lines.
- **`doctor`:** it cross-checks the plan, the inventory rows (a `partial` row in a verified package only while it has an open follow-up), files on disk, testers, and evidence, grouped by package, and says at the end how to resolve the items. `--fix` adds the missing prerequisites derived from includes and re-renders the queue.

### `ready`

- **List:** `ready [--max K]` lists every entry with work left whose prerequisites are verified, then a disjoint set of K from different folders for parallel worktree sessions.
- **Live Entries:** an entry is live when a linked worktree's branch or directory name names it, or when the main checkout has uncommitted changes to its targets, support targets, tests, docs, or evidence. Live entries are skipped and reserve their folders.
- **Skipped Entries:** blocked and claimed entries are marked and skipped. A step the user runs by hand is listed as such and never joins the parallel set.
- **Main Checkout:** `live`, so `ready`, reads the main checkout's uncommitted changes whichever checkout asks, and says so when git cannot list them.

### `impact`

- **Search:** `impact TERM ...` is the whole-tree search of the impact table (`01-principles.md`, Scope Discipline, Impact). It runs ripgrep over the files git does not ignore, tracked or untracked, for any of the regular expressions (ripgrep syntax). It files each match under one area, the first whose pattern matches its path (`AREAS`).
- **Work in Flight:** then come matching `/finish` ledgers and `/pause` handoffs of every checkout, the files each other checkout changed since it left `master`, and open pull requests of which an added or removed line, read without its sign, matches.
- **Refusals:** without ripgrep, or with an expression ripgrep rejects, it refuses.
- **What Was Not Searched:** it is named in the row of the work in flight:
  - a worktree whose folder or `.git` file is gone;
  - a checkout whose changes git cannot list, or that has no fork point from `master`;
  - each file ripgrep could not read;
  - commits on `master` this checkout lacks;
  - a pull request whose diff `gh` did not give, and those past the newest 30.

### Saving, Checkouts, and Pull Requests

- **Plan Journal:** every save of `packages.json` by `plan.py` appends the ids of the entries it changed to the plan journal that `land.py` reads (`journal()`; [00-landing.md](00-landing.md), Contracts, Plan Journal).
- **Refused Saves:** a command that saves refuses while a landing by `worktree.py --finish` keeps plan copies in its folder ([00-landing.md](00-landing.md), Stopped Landing), or when another session edits the plan while the command runs (Whole Files in the same document).
- **Checkouts:** `checkouts()` lists the clone's checkouts, the main one first. `waiting` reads the ledgers and `/merge-pr` records of all of them and names the checkout of each ledger that is not its own. Another checkout is only read: no git call there takes a lock or refreshes its index.
- **Pull Requests:** `claims`, `waiting`, and `impact` read them through `pull_requests()`, by number. Output from `gh` that is not JSON, or in which a requested field is missing or of another type (`PR_FIELDS`), makes the pull requests a SKIP with its reason, never a crash.
- **Targets of a Session:** `gaps.py`'s `target()` takes the first whole-token id of the typed argument, else of the branch and worktree names. Claim branches are `<id>-<user>` and `<id>-FU<yymmdd>-<user>`, the id and the follow-up part in any case (`CLAIM`, `claim_of`).

## Feature-to-Test Map

The testers stand in `96-Local Testing/00-Tools` and run with `--mode quick`, `full`, or `stress`.

| Feature | Test |
|---|---|
| ids, prefixes, tracks | `08-plan_tester.py` `test_track_and_ids` |
| claim branches | `08-plan_tester.py` `test_claim_of`, `test_claim_of_random`, `test_claim_of_ascii_id`, `test_claim_branch`, `test_claim_branch_random` |
| `next` and `ready` in plan order, follow-ups where their package sits | `08-plan_tester.py` `test_ready_skip`, `test_ready_random`, `test_syn_ready_text_*` (a step run by hand: `test_syn_ready_text_hand`) |
| rendered queue, `status <track>` | `08-plan_tester.py` `test_render_text`, `test_syn_status_track`, `test_syn_show_next_and_status_text` |
| show of a step and a package (prerequisites with WARNING, Step, Tests, Docs, Evidence, Note) | `08-plan_tester.py` `test_syn_show_brief`, `test_syn_show_*` |
| `add` (next id, tiers, include-derived prerequisites, placement, refusals) | `08-plan_tester.py` `test_syn_add` |
| target paths in `add` and `check` | `08-plan_tester.py` `test_syn_add`, `test_syn_bad_targets`; `04-dependencies_tester.py` `test_plan_check_refusals` |
| `gh pr list` output that is not JSON or of another shape, in `claims`, `waiting` and `impact` | `08-plan_tester.py` `test_claims_fixture`, `test_syn_waiting`, `test_syn_impact_gh_junk` |
| topic index (render, stale check, doctor fix, text around the markers), tier and topic of a row | `08-plan_tester.py` `test_syn_topic_index` |
| `live`: worktree and branch names, support targets, the main checkout's changes from any checkout | `08-plan_tester.py` `test_syn_live_worktrees`, `test_syn_support_targets`, `test_syn_live_from_worktree` |
| rendered blocks whose markers are not one ordered pair, nothing saved | `08-plan_tester.py` `test_syn_markers` |
| `show`'s commit-hook warning | `08-plan_tester.py` `test_syn_show_hook_warning` |
| `move` (both directions, refusal before an open prerequisite, repair of one late pair of two, bad arguments) | `08-plan_tester.py` `test_syn_move`; `04-dependencies_tester.py` `test_plan_move_cli` |
| `set` keeps the order; `verified` refused over limits and unfinished rows; evidence paths | `04-dependencies_tester.py` `test_plan_set_keeps_order`; `08-plan_tester.py` `test_syn_set_verified_gate`, `test_syn_set_verified_rows` |
| `check`: fields, cycles, late prerequisites, include edges, conditional includes; `doctor --fix` | `04-dependencies_tester.py` `test_plan_check_*`, `test_plan_include_edges_*`, `test_plan_doctor_fix_restores_prerequisites` |
| `check`: field types, sizes, repeated texts, support targets; the validator on such a manifest | `04-dependencies_tester.py` `test_plan_check_refusals`; `20-consistency_tester.py` `test_bad_manifest`; `12-hooks_tester.py` `test_commit_clean_tree`; `10-merge_tester.py` `test_gates_doctor_stopped` |
| `doctor`: rows, files, packages, testers, evidence links, notes, legacy excerpts | `08-plan_tester.py` `test_syn_doctor_cross_checks`, `test_syn_doctor_legacy`, `test_syn_follow_up_check_and_doctor` |
| `waiting`: minis and judge-unverified gains, pull requests, the process batch, every checkout's ledgers | `08-plan_tester.py` `test_syn_minis_and_unconfirmed`, `test_syn_sweeps`, `test_syn_waiting`, `test_syn_process_batch`, `test_syn_waiting_worktrees` |
| `impact` (15 areas, ignored files, flight, worktrees, pull requests, gh SKIP, no rg) and its regressions (root `01-prompts.md`, no flight folders, what was not searched, bad expressions) | `08-plan_tester.py` `test_syn_impact`, `test_syn_impact_root_prompts`, `test_syn_impact_no_flight_dirs`, `test_syn_impact_misses`, `test_syn_impact_unread` |
| `gaps.py` `target()` (whole tokens, claim branches, worktree names) and the compaction Target line | `12-hooks_tester.py` `test_gaps_target`, `test_pause_key`, `test_precompact` |
| `gaps.py` `sweep_rows`: a package's own `duplicates.md` section whole, of a shared section the rows locating an item in its targets or naming it, elsewhere the lines naming it, nothing from the settled sections | `08-plan_tester.py` `test_gaps_sweep_rows` |
| `/omission-sweep` `scope.py`: an OUTDIR in the repository outside `.claude/` refused with nothing deleted; a rerun replaces only its chunks, `families.md` and `manifest.json` | `08-plan_tester.py` `test_scope_outdir` |
| `worktree.py --sync` (manifest merge, order of the side that moved, render only, a failing render aborts) | `10-merge_tester.py` `test_sync_*` |
| `merge_pr.py` claim parsing and suites from targets | `10-merge_tester.py` `test_files_claim`, `test_files_not_claim`, `test_suites` |
| `05-extraction.py` `final()` over entries | `13-grab_tester.py` `test_harness_final` |
| the real manifest | `08-plan_tester.py` `Real` class; `04-dependencies_tester.py` `test_plan_check_real_copy_passes` |

## Commands and Results

The testers ran in full mode with their default seed 42 on 2026-12-26, side by side, each capping its own memory. A row with another date ran on that day, with seed 1.

| Run | Result |
|---|---|
| `04-dependencies_tester.py`, `08-plan_tester.py`, `10-merge_tester.py`, `12-hooks_tester.py` | PASS, 33, 113, 105, and 57 tests |
| `14-search_tester.py`, `18-compare_tester.py`, `20-consistency_tester.py` | PASS, 52, 30, and 48 tests |
| `06-site_tester.py` | PASS, 69 tests |
| `23-land_tester.py`, `24-migration_tester.py` | PASS, 28 tests, one skipped (`test_real_dry_run`, which needs the maintainer's main checkout), and 10 tests |
| `08-plan_tester.py --mode stress --seed 1` (2026-12-15) | PASS, 96 tests, 907 s, peak 1,091 MB (the real-manifest tests run `gaps.py` and the validator over all 510 entries) |
| `10-merge_tester.py --mode stress --seed 1` (2026-12-15) | PASS, 84 tests, 86 s |
| `05-runner_tester.py`, `09-setup_tester.py`, `13-grab_tester.py`, `15-harness_tester.py`, `17-reap_tester.py`, `21-checks_tester.py` (2026-12-23) | PASS, 129, 106, 99, 123, 13, and 16 tests |
| `19-sources_tester.py` (2026-12-14) | PASS, 8 tests |
| `plan.py check`, `plan.py doctor` | ok, no inconsistencies |
| `03-consistency.py` | no errors |

```bash
python3 '96-Local Testing/00-Tools/<NN-name>_tester.py' --mode full
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode stress --seed 1
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode stress --seed 1
python3 '00-Guidelines/13-Plan/plan.py' check
python3 '00-Guidelines/13-Plan/plan.py' doctor
python3 '96-Local Testing/03-consistency.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-14: restructure R2 (SUP37): `batches.json` merged into `packages.json` (520 batches became entries, 23 entries added for steps and the modint recheck), tracks, `add`, `move`, `impact` and the two `waiting` lists added, `rank` and phases removed, every tracked P-number rewritten once; the plan, merge, hooks, dependency and grab testers rewritten; four `impact` and claim defects the rewritten plan tester found fixed; `worktree.py --sync` no longer calls the removed `rank`; the review's findings fixed (four follow-ups on their owners, unfinished rows refused by `check`, `retired` ids, 294 heading links remapped, re-audit owners, shared duplicates sections filtered, claim parsing, a `follow-up on <id>` citation narrowed to the one package holding it) and `next` set to plan order (user decision 2026-12-14); every tool tester passed but the site tester's two Python-Markdown cases.
- 2026-12-15: a Core entry whose label names a mini counts as that mini in `waiting` (`without_mini`), so a decided mini whose row its package adds later is not asked again (user decision 2026-12-15, a mini for every Core full type); `08-plan_tester.py` full passed (95 tests).
- 2026-12-15: SUP39 (topics with a Tier column): `inventories()` reads the Tier cell and topics, `render` writes the topic index of the root `00-index.md`, `check` and `doctor --fix` keep it current; `08-plan_tester.py` (96 tests) quick and full passed.
- 2026-12-18: SUP46: contracts for `gaps.py` `sweep_rows` and the `/omission-sweep` `scope.py` OUTDIR, and a step whose command is no slash command left to the user; `08-plan_tester.py` full passed (98 tests).
- 2026-12-19: SUP47: `plan.py` journals its saves (`journal()`); `08-plan_tester.py` full passed (99 tests).
- 2026-12-23: SUP37 follow-ups 1 and 2: `claims`, `waiting` and `impact` share `pull_requests()`, which SKIPs `gh` output of another shape; `add` and `check` refuse a target path that is not `<folder>/<NN-name>`; the review's findings fixed (`move` tests the order itself (`late`) before saving, since `check` stops earlier at a bad entry; the path shape as strict as its contract; `docs_for` of an `_00_name.py` helper); then the full audit's: `impact` refuses a bad expression, reads diff lines without their sign and names whatever it could not search; `ready` keeps a step run by hand out of the parallel set and reads the main checkout's changes from any checkout; `waiting` reads every checkout's ledgers; `move` repairs one late pair beside another; `shape` tests every field's type before anything else reads the manifest, and the validator and `doctor` stop there without excusing a line (`stopped`, exit 2); nothing is saved that `render` would refuse (`renderable`); `add` and `set` refuse what `check` refuses; the tests of `doctor`'s cross-checks added. The testers above passed in full, the site tester's two Python-Markdown cases aside.
- 2026-12-26: SUP47: every saving command refuses while a landing by `worktree.py --finish` keeps plan copies in its folder or runs, and holds the landing lock from the read to the write (`guard_save()`); one command saves at a time; files are replaced whole, and a save refuses when the plan was edited meanwhile; `08-plan_tester.py` full passed (111 tests).
- 2026-12-26: SUP53: this document takes the shape of a tool document, with the details of the commands that stood on the page of the plan.
