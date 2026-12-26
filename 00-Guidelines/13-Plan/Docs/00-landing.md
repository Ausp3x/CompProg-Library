# land.py

## Overview

Several sessions of Claude often work in the same folder at once. When one of them finishes, its work must go to the main branch, `master`, without the unfinished work of the others. This script does that for the files that all sessions share, the plan of all packages and the lists made from it. It commits only complete changes and names what it left out. Claude runs it at the end of its work, as a step of the written procedure `/finish`. Read this document when a landing was refused, or before you change the script.

A worktree is a folder of its own for one piece of work. It lands with another script, which [00-contribution.md](00-contribution.md) describes.

**Terms:**

- **Landing:** moving finished work to `master`.
- **Package:** a unit of planned work with an id.
- **Entry:** the part of the plan that describes one package.
- **Follow-up:** open work noted on a package.
- **Filing:** a new package or a new follow-up.
- **Held:** left out of a landing and named in the report.
- **Finish log:** a list with one line for each finished piece of work.
- **Journal:** a file that notes which session changed which entry.
- **Key:** the name under which a landing runs, mostly the id of its package.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 .claude/skills/finish/land.py <key> --message-file <file> --since <commit>` | Lands the plan entries of a finished package. `<commit>` is the last one before its work |
| `python3 .claude/skills/finish/land.py <key> --dry-run` | Shows what would land and what would be held |
| `python3 .claude/skills/finish/land.py <name> --fields SUP35:focus --message <text> --since <commit>` | Lands your own work, and with it a change you made in the plan to another package. Here that is the text `focus` of the package `SUP35` |

## Contracts

### Scope

This document covers [`land.py`](../../../.claude/skills/finish/land.py), whose docstring defines complete, and the journal and locks it needs in `plan.py`, `worktree.py`, `guard.py`, and `shell.py` (SUP47).

- **Reason:** the commit hook stages a watched file only whole (`.claude/hooks/shell.py`, `commit`), so a session landing in the main checkout while other sessions held uncommitted edits to the shared plan files could not commit its plan entries.
- **Decision:** a landing session lands whatever is complete and tells the other live sessions, as an exception to the rule freeze for this rule only (`10-decisions.md`, 2026-12-19 Landing beside Live Sessions; user decision 2026-12-19).
- **Rule:** `/finish` step 7.

### Order of a Landing

- **First Steps:** in the main checkout the landing session first makes the landing run on its uncommitted files (`05-testing.md`, Landing Run), then commits them, each staged whole and never a shared plan file.
- **Complete Package:** while a file of the package differs from `HEAD`, because another session also edits it, the package is not complete (user decision 2026-12-19): `land.py` refuses and names it.
- **Package's Files:** the package's files are its entry's evidence, targets and support targets and the files its review record `.claude/finish/<id>.review.json` covers, the shared plan files aside; `--exclude <path>` drops a file of another session that the record took in.
- **Plan Entries:** the session then appends its finish-log line, runs `land.py <key> --message-file <file> --since <HEAD before its first commit>` with the message `<key>: plan entries`, and sends each message of the output's `notices` with SendMessage.
- **Key:** the key is the package id, or for a `/finish` without a package its branch name, whose finish-log lines are then all it lands of its own; a key that is neither a package nor the key of a new finish-log line is refused without `--fields`.

### Without a Package

- **Order:** a skill that edits plan entries without landing a package (`/reflect`, `/tidy`, the sweeps, `/optimization-check`, `/judge-sources`; user decisions 2026-12-19, 2026-12-26) commits its other files, then runs `land.py` with its name as the key and `--fields`, and sends the notices.
- **Named Fields:** `--fields SUP35:focus C16:note,targets` lands each named field of another package's entry whole, as the working copy has it, even while that package is open; the entry's other changes stay held or land by the rules under What Is Complete. `--fields` without a value lands only what those rules let land, such as filings.
- **Shared Entries:** the skill vouches for a field it names: the journal records entries, not fields, so `land.py` cannot tell whether another session edited the same field. When another live session changed the entry, the reason in `landed` says so, which `--dry-run` shows before anything lands. `followups` is one field, so naming it also lands another session's closed or reworded lines.
- **Unchanged Fields:** a named field without a change is refused, which catches a misspelt id or field. A named field is never held: when `plan.py` or the commit hook fails with it, `land.py` stops.
- **Message:** `--message` gives the commit message in place of `--message-file`, so that a skill reports one command.

### Stopped Landing

- **Kept Copies:** `worktree.py --finish` keeps the uncommitted plan copies of other sessions in `worktree-finish-pending/` of the git directory while it lands ([00-contribution.md](00-contribution.md), Landing beside Live Sessions), and until its printed commands have run when it was stopped. Meanwhile the copies in the main checkout may lack those edits.
- **`land.py` Refuses:** `land.py` refuses, `--dry-run` included, with the commands that finish that landing, also when `master` has since taken commits that leave the shared plan files alone, such as a session's own files; after others the user restores the copies by hand.
- **`plan.py` Refuses:** every `plan.py` command that saves (`set`, `follow-up`, `add`, `move`, `doctor --fix`) refuses, naming the folder, before it reads the plan. `plan.py render`, one of the printed commands, and the reading commands still run. A linked worktree has its own plan copies and no such folder, so nothing changes there.
- **Landing Lock:** both hold the landing lock shared from before they read the plan until they end, so no `--finish` changes it in between: a save would otherwise write the plan it read earlier over the landing, and the next `land.py` would commit that. `--finish` holds it exclusively for the fast-forward alone, about a second, after waiting for git's `index.lock` and until its report begins. A process that meets the lock in another mode waits up to 5 s, then refuses with nothing changed.
- **Save Lock:** one `plan.py` command saves at a time in a checkout, a linked worktree included: each takes a second lock (`plan-save.lock` beside the journal) before it reads the plan, waiting up to 30 s for the others, so that none undoes another's change. Where no lock can be taken (Windows, a file system without `flock`), saves go on as before and only the folder stops them, while `land.py` and `--finish` refuse.
- **Broken Scripts:** while the working copy of `worktree.py` or `plan.py` does not load, `land.py` refuses, since both hold the lock.
- **Edit Guard:** `.claude/hooks/guard.py` refuses an Edit or Write of a shared plan file that the landing, or a `cp` among its printed commands, will overwrite (user decision 2026-12-26). A file to merge or restore by hand can be edited. A Bash command's or an editor's change takes no lock and is not stopped.

### Whole Files

- **Renamed into Place:** `plan.py` writes `packages.json` and the two rendered files as a new file renamed into place (`replace()`, which `worktree.py --finish` uses too). A write in place would show `land.py` half a plan, and would kill a git command hashing the file at that moment, which leaves `index.lock` behind and blocks every later commit.
- **Edits Meanwhile:** a save compares the file with the text it read just before the rename. When another session's Edit changed it in between, the save refuses with the plan unchanged and asks for a rerun. `render` instead renders again from the new text. An edit made during that comparison and the rename, about a millisecond, is still lost. A write-protected file or a symlink among those a command writes stops it before anything is saved.
- **Writes in Place:** an editor or Bash command that writes one of these files in place can still disturb a git command that runs at that moment. While such a write leaves the plan invalid JSON, `land.py` refuses.

- **Shared Plan Files:** `00-Guidelines/13-Plan/packages.json` and `finish-log.tsv`, and the blocks `plan.py render` writes: the plan block of `01-prompts.md`, from the plan, and the topic block of the root `00-index.md`, from the inventories. The other text of those two files is `HEAD`'s unless `--with-text <file>` names it, when the working copy's text lands with the newly rendered block; a working copy whose other text differs is reported held, since another session may have written it.

### What Is Complete

- **Own Entry:** the landing package's entry, or its removal with its `retired` id, and its new finish-log lines where the working copy has them, a repeated one counted. A line of it on `master` that the working copy lacks or has changed stops the landing until it is put back (user decision 2026-12-19, on the user's return):
  - A line lost to a restored old copy of the file, with the new line appended after it, cannot be told from a changed one, even by its date, since a package can land twice in a day.
  - Its own changes are never held: when one cannot land, `land.py` stops.
- **Filings:** every filing: a new package, or an added follow-up line that no removed line of its package resembles (`difflib` ratio below 0.6, `REWORD`; user decision 2026-12-19). The user decided on 2026-12-19 that filings land even when a live session made them, since they change nothing else.
- **Ended Packages:** another package's whole entry (a closed or reworded follow-up, a removal with its `retired` id, any field) once it has ended.
  - Ended means four things.
  - No other live session in this checkout has the id as a word of its name (the landing session's own name counts for nothing).
  - No other live Claude Code process changed its entry, by the journal below.
  - No `.claude/finish/<id>.txt` ledger, `<id>.start.json` or `<id>.review.json` record, `<id>-proto` folder or `.claude/pause/<id>` handoff exists (old `gaps.py` facts and diffs do not count).
  - And either the landing session's process changed its entry, by a journal line not marked unsure, or its newest finish-log line on `master` came from a commit that left `packages.json` out and carries no `Landed-by: land.py` trailer.
- **Failing Entries:** a filing or ended entry with which the committed `plan.py` fails to render, or whose `check` prints an error that `HEAD`'s does not, is held, and the rest lands; errors already at `HEAD` are the baseline (`head_errors`), and a render failing at `HEAD` stops the run. When the commit hook refuses (its validator checks more than `plan.py check`, such as support targets that exist only in a working copy), every filing and ended entry is held for one more try, and a second refusal stops the run.
- **Held Changes:** everything else is held and reported: a live or unfinished package's other changes (a reordered or repeated follow-up included), a removal whose id is not retired, another package's finish-log line and a removed or changed one, text outside the rendered blocks, a move of packages and any other top-level change (`statuses`, `models`), the last ones for a landing by hand.

### Plan Journal

- **Journal:** `.claude/hooks/.state/plan-journal.jsonl` (git-ignored, and outside `.claude/finish`, whose files `/reap` reads for session ids) holds one line per recorded change of `packages.json`:
  - The session id, the Claude Code process (`[pid, start time]` of the nearest ancestor with a `~/.claude/sessions` record, which stays the same when `/clear` gives the session a new id), the package ids whose entries differ and the time.
  - `land.py` matches a line by its process, and a line without one by its session id.
  - Appends and reads take a file lock.
  - Past 1 MB an append drops the lines of processes that have ended, and of lines without a process older than a week.
- **Writers:** `plan.py`, two hooks, and `worktree.py --finish` write it, as the next points say. Unrecorded Changes lists what escapes it.
- **`plan.py`:** `plan.py` writes on every save, with the session id from `CLAUDE_CODE_SESSION_ID` (`journal()`).
- **`guard.py`:** `.claude/hooks/guard.py` writes before every Edit or Write of the file, with the hook's session id: the entries that differ between the file and what the call would leave; when either is not valid JSON, the entry the edited text starts in, every id inside it and every id the new text names; for a Write, every id of both texts.
- **`shell.py`:** `.claude/hooks/shell.py` writes after every Bash command that changed the file (`sed`, a Python one-off, `git restore`):
  - From a digest of each entry taken before the command, every id either side names when one is not valid JSON, less the ids other processes journaled while the command ran (user decision 2026-12-19).
  - Its line is marked `unsure`, since another session's edit made while the command ran can still fall into it (an Edit journaled by `guard.py` before it applies, an edit that leaves the file invalid JSON).
  - An unsure line holds a package against other sessions but never counts as the landing session's own change, so an entry this session changed only by a Bash command other than `plan.py` lands only by the finish-log condition of ended, with its own package's landing or by hand.
- **`worktree.py --finish`:** `worktree.py --finish` writes a line marked `landed` with the entries its landing changed in the main checkout and a digest of each. It is no session's own change, so `land.py` passes over it, and `shell.py` leaves an entry that still has that digest out of the line of a Bash command that ran meanwhile, such as a save that waited for the landing (user decision 2026-12-26).
- **Unrecorded Changes:** unrecorded: a change made in a shell outside Claude Code or by a `!` command the user types; a command run through the Monitor tool (`shell.py` takes no snapshot for it); what a Bash command run in the background changes after its start (its hook compares only until then); an edit through any tool other than Edit, Write and Bash; a change while a hook fails (a hook never blocks a tool call); every change made before the journal existed (2026-12-19), which waits for its package's own landing.
- **Recorded without a Change:** recorded without a change: an Edit or Write the user then declines, since `guard.py` journals it before the permission prompt.

### How It Commits

- **Refusals:** it refuses
  - outside the main checkout (a worktree lands with `worktree.py --finish`);
  - when `compprog.role` is not `maintainer` (a contributor commits on the claim branch);
  - off `master` or on a detached `HEAD`;
  - for a `--since` that is no commit;
  - for a key that is neither a package nor the key of a new finish-log line (unless `--fields` is given);
  - while a shared plan file has staged changes, which its index reset would drop;
  - while a session record of a running pid cannot be read (a format change of Claude Code's records would otherwise hide sessions);
  - while a file of the package is uncommitted (Order).
- **Dry Run:** `--dry-run` reports the last two instead of refusing.
- **Missing Passes:** it refuses while the landing run lacks a recorded pass for a file committed since `--since`, the shared plan files and `--exclude` aside (`unproved()`; user decision 2026-12-24), so only `--dry-run` runs without `--since`.
- **Landing Run in the Report:** the report's `landing_run` holds what that check printed, or why nothing was asked, as when only plan files were committed since `--since`.
- **Build:** it builds the commit in a temporary worktree at `master`, in a fresh folder `.claude/finish/land-<pid>-*` (git-ignored, so concurrent runs never share it), from `HEAD`'s files plus the complete entries, and renders and checks there with the committed `plan.py`, so an uncommitted `plan.py` edit neither lands nor shapes the rendering. The folder is removed on every exit, a SIGTERM or SIGHUP included; one a SIGKILL leaves is removed by the next run once its pid has ended.
- **Move of `master`:** the commit passes the real pre-commit hook in that worktree and carries the trailer `Landed-by: land.py`.
  - It waits up to 30 s for another git command's `index.lock` to clear, then `git update-ref` moves `master` only if it still points at the commit the build started from.
  - Otherwise the build repeats on the new `master`, at most three times.
  - A lock still held after the wait moves nothing.
  - From the fast-forward until the report is printed, SIGTERM, SIGINT and SIGHUP wait, so a timeout or a closed terminal cannot leave `master` moved without the index reset and the report.
- **Index and Working Copies:** only the index entries of the landed paths are reset in the main checkout, and only those still at the committed blob the build started from: an entry another session staged meanwhile is kept and reported (`index_kept`). No working copy is written, so every session's uncommitted edits stay as they were, and the landed entries simply stop showing as changes. When the reset still fails after 30 s, the output names the error and the command that finishes it (`recover`), and `land.py` exits 1 with `master` moved and the notices listed.

- **Notices:** one message per other live session whose working directory lies in this checkout outside its linked worktrees (alive means its pid runs with the start time its `~/.claude/sessions/<pid>.json` record names), never to the landing session itself, addressed by its name, else its session id, and always carrying its session id, which tells apart two sessions of one name: the commits since `--since`, the files they changed, the landed entries and the held ones with their reasons, and that its own landing commits its files without the shared plan files and then runs `/finish` step 7 and `land.py`.

### Attribution by Package

Entries are attributed by package id and, through the journal, by session:

- **Edits by Others:** an edit a live session makes to another package's entry, beyond a filing or a field named with `--fields`, is held until that package has ended and the editing session's process has stopped, and then lands with whichever landing comes next.
- **Own Entry:** the landing package's entry lands whole, with any edit another session made to it.
- **Entries the Session Changed:** an entry the landing session itself changed (`plan.py follow-up <id> --done <n>` on another package, say) lands with it when that package shows no other sign of work in progress.
- **Older Landings:** the finish-log condition of ended matches only landings made before `land.py` existed, since `land.py`'s own commits carry its trailer; a package landed through `land.py` lands its later changes through its own next landing or another session's change to it.
- **Session Names:** a session whose name holds no package id marks its package unfinished through its `/finish` files or `/pause` handoff.
- **Reworded Filings:** a filing worded like a line its package lost is taken for a rewording and waits, which errs on the side of holding; a rewording that changes most of a line lands as a filing, and the old line stays until its package lands the removal (user decision 2026-12-19).

## Feature-to-Test Map

`96-Local Testing/00-Tools/23-land_tester.py` (its docstring holds the full map) builds throwaway git repositories with a stub `plan.py` whose committed and working copies render differently and whose `check` fails on a marked package or follow-up, a stub pre-commit hook that refuses staged files differing from their working copies (and, on request, refuses every commit, moves `master` from inside the hook, stages a file in the main checkout or sleeps), a reference-transaction hook that takes `index.lock` once `master` moves, and session records naming a running sleeping Python process.

| Feature | Test | Oracle |
|---|---|---|
| Own, ended, live and landed-with-plan packages, one landed again with the plan after a landing without it; each unfinished marker (a session name holding the id as a word, a `/finish` start record, a ledger, a prototype folder, a `/pause` handoff), and none from a longer id's session, ledger or handoff or from old facts and diffs; a `land.py` commit's trailer; a rewording and a closing beside a filing; a reordered and a repeated follow-up; a new package after its predecessor; the `.review.json` record; the own finish-log line changed in its place and a new one added, another's and a changed one reported; `--since` in the notices | `test_land` | The expected committed `packages.json`, `finish-log.tsv` and rendered files written out from the fixture; the landed and held lists with their reasons |
| Removals with and without their `retired` id, a live package's retired removal, the own removal with its id; a top-level change; the own removal without its id and a lost own finish-log line refused | `test_removal` | The committed plan and the held list; `master` unchanged |
| Filings and ended entries `plan.py` fails to render or check with are held, the others land; a new own package it fails with stops | `test_check_holds` | The committed order and held list; `master` and the working copy unchanged |
| `plan.py` errors already at `HEAD` | `test_head_errors` | `head_errors`; a new error still held |
| A commit hook refusal: filings held for one more try; on the own entry, a stop | `test_hook_holds` | The committed plan and held list; `master` unchanged |
| Text outside the rendered blocks held, and landed with `--with-text` | `test_with_text`, `test_dry_run` | The committed `01-prompts.md` and the held list |
| Finish-log merge: own lines in their places, within a changed block too, a repeated line counted; every lost or changed base line kept and held, the own one stopping the landing; other keys' new and removed lines held, theirs kept | `test_log_lines` | The merged text and the added and held lists |
| A `/finish` without a package lands its finish-log line under its branch name | `test_branch_key` | The committed `finish-log.tsv`; a key with neither refused, and one whose landed line was lost refused with that reason |
| `--fields`: a named field lands from an open package's entry while its other fields stay held and filings land; a named follow-up list, a field added and one removed; `--message`; another live session's change of the entry in the reason; a `plan.py` or hook failure on a named field stops, one on a filing holds it; a field without a change, and a skill's key without `--fields`, refused | `test_fields`, `test_random` | The committed plan written out from the fixture; the landed and held lists; `master` unchanged |
| A stopped `--finish`'s folder and a running landing's lock refuse, `--dry-run` included; the commands also printed after commits that leave the plan files alone, on both sides of the move, and not after others; a `worktree.py` that does not load, no `flock`, Windows (no `fcntl` or SIGHUP) and an invalid plan refuse; the lock is shared with another `land.py` and held against `--finish` while `land.py` runs | `test_pending` | The printed commands; `master` and working copies unchanged; an exclusive lock attempt fails |
| Landings and commits of own files beside a loop of plan writes all succeed | `test_beside_saves` | Exit codes; the committed note of each round; no `index.lock` left |
| A save replaces its files whole; it refuses, and `render` renders again, when another session edits the file meanwhile; it refuses a write-protected file and a symlink; a Latin-1 locale changes no other text | `test_syn_save_beside_edit` (`08-plan_tester.py`) | An open handle on the old file still reads all of it; the other session's edit in the file |
| Six saves started together, also while all wait for a landing and in a linked worktree, each keep their change; one blocked past the wait refuses; saves go on where `flock` fails | `test_syn_saves_at_once` (`08-plan_tester.py`) | Every filed line in the plan, in order |
| A save goes on while `--finish` waits for `index.lock`, and the lock is free again when it removes the worktree; without `flock` it refuses; the landed entries are journaled; the printed commands, run after another commit, finish the landing | `test_finish_lock_held`, `test_finish_lock_released`, `test_finish_late_and_failures` (`10-merge_tester.py`) | The save's exit status while `--finish` still runs; the journal line; notes and files after the commands |
| The edit guard refuses a plan file that a landing set back, and allows one to merge or restore by hand | `test_journal_writers` | The hook's answer; no journal line |
| `plan.py` saves refuse while the folder exists or a landing keeps the lock, before the plan is read; one that waited for a landing keeps its change; the lock held from the read to the write; `render`, `show` and a linked worktree unaffected | `test_syn_pending_landing` (`08-plan_tester.py`) | The unreadable plan left as it was; the folder named; both changes in the plan; an exclusive lock attempt fails during the save |
| A SIGTERM, and a SIGHUP, after `master` moved | `test_stop_after_move` | Exit 143, and 129, after the full report with `recover`, which restores the index |
| The journal: a live other process's edit holds an ended package even under a session id `/clear` replaced, and so does a line without a process by a live other session's id, and so does that process's unsure line; the landing session's (by session id, and by process under an old id with its record in the checkout), a dead session's and malformed lines do not, the landing session's own change lands an entry, and its unsure line does not; `plan.py` save (inside and outside Claude Code), the guard hook's Edit (valid JSON, `replace_all`, invalid JSON after it, a region spanning two entries, ids the new text names) and Write (valid, and invalid with every id of both texts), and a Bash command through the shell hook (valid, invalid to invalid and restored JSON, no change, marked unsure) record their entries; ids another process journals during a command are left out, one journaled before it is not; pruning drops the lines of ended processes and the week-old lines without one | `test_journal`, `test_journal_writers` | The held and landed lists and committed entries; the journal lines against the changes made |
| Working copies untouched, index synced, temporary worktree removed | every landing test | SHA-256 of every working-copy file before and after; `git diff --cached`; `git worktree list` and the folders under `.claude/finish` |
| Notices to each other live session only (not a stale record, a dead pid, a record in another directory or in a linked worktree, or the landing session), by name, else session id, with the session id | `test_land` | The recipients, their session ids and the commit, held entries and `land.py` named in each message |
| `--dry-run`, with unreadable records and uncommitted own files (evidence, targets, support targets, review record without the shared files, `--exclude`) reported; nothing to land, a `retired` list kept | `test_dry_run`, `test_nothing` | `master` unchanged; `commit` null; the reported lists |
| Refusals: staged shared file, unset and contributor role, not on `master`, detached `HEAD`, linked worktree, unknown key, a `--since` that is no commit, unreadable session record, uncommitted own file | `test_refusals` | The error and `master` unchanged |
| The landing run: a changed tool or contest header without a recorded pass refused, landed after it; `--exclude`; no `--since`; the report's `landing_run` | `test_landing_run`, `test_landing_run_not_asked` | The error naming the missing stage and `master` unchanged; then the landed commit |
| A hook refusal; a render failing on the own entry and at `HEAD` | `test_failures` | `master`, index, working copy and worktrees as before |
| `master` moved during the build: once, and during every attempt | `test_master_moved` | The landing commit's parent is the moved `master`, with the expected content; the stop after three attempts |
| `index.lock` held before the fast-forward, and taken right after it | `test_reset_blocked` (`--lock-wait 1`) | Nothing moved; then exit 1, `master` moved, the `recover` command restores the index |
| An index entry another session stages meanwhile | `test_index_kept` | `index_kept` and that session's staged blob |
| SIGTERM and SIGKILL during the commit | `test_signals` | No folder or worktree left after SIGTERM; after SIGKILL one, which the next run removes |
| Two landings at once | `test_concurrent` | Exactly one commit, the expected plan, nothing left behind |
| A move held, base order kept | `test_move_held` | The committed order |
| Classification | `test_random` | Each follow-up line's generated origin (kept, closed, reworded, filed), each package's role and a random held set, not the similarity measure; the landed and held lists |
| The real repository | `test_real_dry_run` (full and stress; SKIP outside the maintainer's main checkout) | Exit 0, `commit` null, no worktree left |

## Commands and Results

The suites ran on 2026-12-26.

| Run | Result |
|---|---|
| `23-land_tester.py --mode full`, in two parts side by side | PASS, 26 tests, one skipped (`test_real_dry_run`, which only runs in the main checkout) |
| `23-land_tester.py --mode stress --seed 7`, in three parts | PASS, 26 tests with 2000 random rounds, one skipped, peak 92 MB |
| The full modes of the testers whose tools changed or read them, each test once, split into shards that ran side by side: `08-plan_tester.py`, `10-merge_tester.py`, `12-hooks_tester.py` | PASS, 111, 101, and 56 tests |
| `10-merge_tester.py --mode quick` with seeds 1 to 40 | PASS |
| `land.py reflect --dry-run --fields SUP35:focus` on a scratch clone holding the real plan, with a `/finish` ledger of SUP35, an edit of its focus and its note, and a follow-up filed on C16 | it lands the focus and the filing and holds the note |
| `03-consistency.py` | no error |

```bash
python3 '96-Local Testing/00-Tools/23-land_tester.py' --mode full
python3 '96-Local Testing/00-Tools/23-land_tester.py' --mode stress --seed 7
python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full
python3 '96-Local Testing/00-Tools/12-hooks_tester.py' --mode full
python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode quick
python3 '96-Local Testing/03-consistency.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-19: SUP47 created and implemented (`land.py`, `23-land_tester.py`, the plan journal at the user's request, `/finish` step 7; user decisions 2026-12-19); seven independent reviews found 68 defects, all fixed; on the user's return the same day a lost or changed own finish-log line was made to stop the landing (user decision 2026-12-19), and an eighth review's 4 findings were fixed; full and stress runs passed.
- 2026-12-20: the handoff of landings beside live sessions in `worktree.py --finish` done by SUP19 follow-up 3 (`00-contribution.md`, Merging Pull Requests (SUP19)).
- 2026-12-26: three follow-ups: `--fields` and `--message` for skills without a package, whose commit steps now call `land.py`; `land.py` and `plan.py` saves refuse beside a stopped or running `worktree.py --finish`; the failure of `test_sync_packages_conflict` traced to the plan journal, which the fixture's `.gitignore` did not list, so that git tracked it and it conflicted (reproduced at a2196b8; fixed in c16e3df, which takes the lines from the real `.gitignore`). An independent review found 8 defects, among them that a `plan.py` save which had read the plan before a `worktree.py --finish` landed could write the old text over it (both now hold the landing lock); a full audit then found 7, among them that two saves at once lost one (a second lock); a review of those fixes found 7 smaller ones. `/finish` ran a full audit again (7 findings): among them, a plan written in place could kill a git command and leave `index.lock`, and a save could overwrite an Edit made while it ran. A review of the fixes found 9, one of them that a plan was garbled under a Latin-1 locale, and a review of those fixes found 8, one of them that two `00-sources.py file` commands at once lost an entry, which was there before. All were fixed. Full and stress runs passed.
- 2026-12-26: SUP48: `land.py` refuses while the landing run lacks a pass for a file that lands, needs `--since` for it, and reports it as `landing_run` (`05-testing.md`, Landing Run; user decisions 2026-12-24 and 2026-12-26).
- 2026-12-26: written in the shape of Other Documents (SUP53).
