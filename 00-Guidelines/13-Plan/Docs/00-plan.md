# Plan Tooling — Evidence (SUP37)

Scope: the manifest [packages.json](../packages.json) and the CLI [plan.py](../plan.py) that reads and edits it, as restructure R2 left them (`10-decisions.md`, 2026-12-11 Library and Plan Restructure: One Kind of Package, One Work Order; 2026-12-14 Restructure R2), with the readers of the manifest in `worktree.py`, `gaps.py`, `items.py`, `merge_pr.py`, `resume.py`, `03-consistency.py`, `05-extraction.py`, `07-checks.py`, `08-migration.py` and `scope.py`. Roles, claims and merging are in [00-contribution.md](00-contribution.md); the commands are listed in the [plan index](../00-index.md).

## Contracts

- **One Kind of Entry.** `packages.json` holds `statuses`, `models`, `retired` and `packages`, the entries in plan order. Each entry has exactly the fields id, label, folder, size, model, status, prerequisites, tiers, targets, support_targets, focus, evidence and note, plus `command` for a step and `followups` while any is open (a non-empty list of distinct one-line texts). A step owns no targets, a package only rows of its own folder; a step whose command is no slash command (C32, a judge submission) is the user's: it takes no Next slot, its brief names no launch preset and the maintainer's `waiting` lists it once its prerequisites are verified. `check` refuses anything else.
- **Ids.** An id is the folder's prefix and a number of at least two digits (`PREFIX`, `ID`; `02-structure.md`, Names), assigned by `add` as one more than the highest number of that folder among live and `retired` ids, so never reused; deleting an entry appends its id to `retired` (MI30, PY11 and SUP31 were deleted before R2). Old `P001`–`P352` ids are no ids: [the id table](../../History/2026-12-14-package-ids.md) decodes them.
- **Tracks.** `track()` derives the track from the folder: core (`01-Core`), support, research, else contest. Tracks are views of the one order, not separate lists.
- **Stable Order.** The list order is the plan order. `add` inserts after `--after`, else after the last entry of the new entry's track, and in any case after its prerequisites; `move --before/--after` moves one entry and is refused, with the manifest unchanged, when an open entry would then precede an open prerequisite. `set`, `follow-up`, `render` and `worktree.py --sync` never reorder; a merged manifest keeps the order of the side that moved entries, and when both sides moved some, `master`'s order wins and the branch's moves are dropped without a clash, to be redone with `move` (`worktree.order`).
- **Verified Means Finished.** `check` refuses a verified entry with a target row that is not verified, unless the row is partial and an open follow-up names each missing operation (`unverified_rows`; `01-principles.md`, Evidence).
- **Prerequisites.** Known ids, no cycle, and an open prerequisite before its open entry (`check`: `Prerequisite after its package`); every include between headers of different packages is a direct prerequisite (`include_edges`; `doctor --fix` adds the missing ones).
- **Work Left in Plan Order** (user decision 2026-12-14). An entry has work left while it is open or verified with open follow-ups; `next`, `ready` and `status` take such entries in plan order, so a verified package's follow-ups run where it sits (`ready`).
- **Rendered Queue.** `render` rewrites the block between the `plan:begin` and `plan:end` markers of `01-prompts.md`: the `**Next:**` command with its launch preset, the legend, then per track the verified count, the number with work left and the first `QUEUE` (8) of them; `status <track>` lists a whole track. `check` fails while the block is out of date.
- **Topic Index** (SUP39). `inventories()` reads each row's tier from its Tier cell (`Core` in `01-Core`) and, with `topics=True`, its topic, the `## ` section holding it. `render`, and every command that re-renders the queue, also rewrites the block between the `topics:begin` and `topics:end` markers of the root `00-index.md`: every topic once, sorted, with the folders holding its rows linked to their section and counted (`topic_index`; `02-structure.md`, Topics); `check` reports a stale block and `doctor --fix` re-renders it.
- **Hand-offs.** A limit citing `follow-up on <id>` names one package.
- **Plan Journal.** Every save of `packages.json` by `plan.py` appends the ids of the entries it changed to the plan journal that `land.py` reads (`journal()`; [00-landing.md](00-landing.md), Contracts, Plan Journal).
- **Targets of a Session.** `gaps.py`'s `target()` takes the first whole-token id of the typed argument, else of the branch and worktree names; claim branches are `<id>-<user>` and `<id>-FU<yymmdd>-<user>`, the id and the follow-up part in any case (`CLAIM`, `claim_of`).
- **`waiting`.** Besides pushes, pull requests and ledgers, the maintainer sees each Core full type with neither a mini (a row, or a Core entry whose label names it, such as `01-Core — rationalmini`) nor a `No mini (user decision <date>)` line in its evidence (`without_mini`; `03-cpp.md`, Headers) and each Optimization Candidates row marked `judge-unverified` (`unconfirmed`; `05-testing.md`, Benchmarks).
- **`impact`.** `impact TERM ...` runs ripgrep over the files git does not ignore and files each match under one area of `01-principles.md` (Scope Discipline, Impact), the first area whose pattern matches its path (`AREAS`), then lists the work in flight: matching `/finish` ledgers and `/pause` handoffs, linked worktrees' changed files and open pull requests whose diff adds or removes a match. Without ripgrep it refuses; output from `gh` that is not JSON makes the pull requests a SKIP.

## Feature-to-Test Map

| Contract | Tests |
|---|---|
| ids, prefixes, tracks | `08-plan_tester.py` `test_track_and_ids` |
| claim branches | `08-plan_tester.py` `test_claim_of`, `test_claim_of_random`, `test_claim_of_ascii_id`, `test_claim_branch`, `test_claim_branch_random` |
| `next` and `ready` in plan order, follow-ups where their package sits | `08-plan_tester.py` `test_ready_skip`, `test_ready_random`, `test_syn_ready_text_*` |
| rendered queue, `status <track>` | `08-plan_tester.py` `test_render_text`, `test_syn_status_track`, `test_syn_show_next_and_status_text` |
| show of a step and a package (prerequisites with WARNING, Step, Tests, Docs, Evidence, Note) | `08-plan_tester.py` `test_syn_show_brief`, `test_syn_show_*` |
| `add` (next id, tiers, include-derived prerequisites, placement, eight refusals) | `08-plan_tester.py` `test_syn_add` |
| topic index (render, stale check, doctor fix, text around the markers), tier and topic of a row | `08-plan_tester.py` `test_syn_topic_index` |
| `move` (both directions, refusal before an open prerequisite, bad arguments) | `08-plan_tester.py` `test_syn_move`; `04-dependencies_tester.py` `test_plan_move_cli` |
| `set` keeps the order | `04-dependencies_tester.py` `test_plan_set_keeps_order` |
| `check`: fields, cycles, late prerequisites, include edges, conditional includes; `doctor --fix` | `04-dependencies_tester.py` `test_plan_check_*`, `test_plan_include_edges_*`, `test_plan_doctor_fix_restores_prerequisites` |
| `waiting`: minis and judge-unverified gains | `08-plan_tester.py` `test_syn_minis_and_unconfirmed`, `test_syn_sweeps`, `test_syn_waiting` |
| `impact` (15 areas, ignored files, flight, worktrees, pull requests, gh SKIP, no rg) and its regressions (root `01-prompts.md`, no flight folders, gh output that is not JSON) | `08-plan_tester.py` `test_syn_impact`, `test_syn_impact_root_prompts`, `test_syn_impact_no_flight_dirs`, `test_syn_impact_gh_junk` |
| `gaps.py` `target()` (whole tokens, claim branches, worktree names) and the compaction Target line | `12-hooks_tester.py` `test_gaps_target`, `test_pause_key`, `test_precompact` |
| `gaps.py` `sweep_rows`: a package's own `duplicates.md` section whole, of a shared section the rows locating an item in its targets or naming it, elsewhere the lines naming it, nothing from the settled sections | `08-plan_tester.py` `test_gaps_sweep_rows` |
| `/omission-sweep` `scope.py`: an OUTDIR in the repository outside `.claude/` refused with nothing deleted; a rerun replaces only its chunks, `families.md` and `manifest.json` | `08-plan_tester.py` `test_scope_outdir` |
| `worktree.py --sync` (manifest merge, order of the side that moved, render only, a failing render aborts) | `10-merge_tester.py` `test_sync_*` |
| `merge_pr.py` claim parsing and suites from targets | `10-merge_tester.py` `test_files_claim`, `test_files_not_claim`, `test_suites` |
| `05-extraction.py` `final()` over entries | `13-grab_tester.py` `test_harness_final` |
| the real manifest | `08-plan_tester.py` `Real` class; `04-dependencies_tester.py` `test_plan_check_real_copy_passes` |

## Commands and Results

All rows ran on 2026-12-14, full mode, seed 1, each tester capping itself, except the `08-plan_tester.py` full run, which ran on 2026-12-19.

| Command | Result |
|---|---|
| `python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full` (SUP47) | PASS, 99 tests |
| `... 08-plan_tester.py --mode stress --seed 1` | PASS, 96 tests, 907 s, peak 1,091 MB (the real-manifest tests run `gaps.py` and the validator over all 510 entries) |
| `... 10-merge_tester.py --mode full --seed 1`; `--mode stress --seed 1` | PASS, 84 tests, 112 s; PASS, 84 tests, 86 s |
| `... 04-dependencies_tester.py --mode full --seed 1` | PASS, 33 tests, 37 s |
| `... 12-hooks_tester.py --mode full --seed 1` | PASS, 47 tests, 73 s |
| `... 13-grab_tester.py --mode full --seed 1` | PASS, 75 tests, 79 s |
| `... 15-harness_tester.py --mode full --seed 1` | PASS, 96 tests, 19 s |
| `... 20-consistency_tester.py --mode full --seed 1` | PASS, 20 tests, 64 s |
| `... 05-runner_tester.py --mode full --seed 1` | PASS, 111 tests, 119 s |
| `... 21-checks_tester.py`, `... 19-sources_tester.py`, `... 14-search_tester.py`, each `--mode full --seed 1` | PASS, 11, 8 and 50 tests |
| `... 06-site_tester.py --mode full --seed 1` | FAIL, 62 tests in the quick pre-flight, two cases of `test_heading_pipeline_python_markdown` (Limits and Handoffs) |
| `python3 '00-Guidelines/13-Plan/plan.py' check`; `doctor` | ok; no inconsistencies |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

## Limits and Handoffs

- `06-site_tester.py` fails two cases of `test_heading_pipeline_python_markdown` on Python-Markdown 3.11.4; the site code is untouched here (follow-up on SUP08).

## History

- 2026-12-14: restructure R2 (SUP37): `batches.json` merged into `packages.json` (520 batches became entries, 23 entries added for steps and the modint recheck), tracks, `add`, `move`, `impact` and the two `waiting` lists added, `rank` and phases removed, every tracked P-number rewritten once; the plan, merge, hooks, dependency and grab testers rewritten; four `impact` and claim defects the rewritten plan tester found fixed; `worktree.py --sync` no longer calls the removed `rank`; the review's findings fixed (four follow-ups on their owners, unfinished rows refused by `check`, `retired` ids, 294 heading links remapped, re-audit owners, shared duplicates sections filtered, claim parsing, a `follow-up on <id>` citation narrowed to the one package holding it) and `next` set to plan order (user decision 2026-12-14); every tool tester passed but the site tester's two Python-Markdown cases.
- 2026-12-15: a Core entry whose label names a mini counts as that mini in `waiting` (`without_mini`), so a decided mini whose row its package adds later is not asked again (user decision 2026-12-15, a mini for every Core full type); `08-plan_tester.py` full passed (95 tests).
- 2026-12-15: SUP39 (topics with a Tier column): `inventories()` reads the Tier cell and topics, `render` writes the topic index of the root `00-index.md`, `check` and `doctor --fix` keep it current; `08-plan_tester.py` (96 tests) quick and full passed.
- 2026-12-18: SUP46: contracts for `gaps.py` `sweep_rows` and the `/omission-sweep` `scope.py` OUTDIR, and a step whose command is no slash command left to the user; `08-plan_tester.py` full passed (98 tests).
- 2026-12-19: SUP47: `plan.py` journals its saves (`journal()`); `08-plan_tester.py` full passed (99 tests).
