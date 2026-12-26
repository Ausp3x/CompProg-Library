# Work Plan

This folder holds the plan of all work on this library. The work is cut into packages, and each package has an id such as `C03`. To see what comes next, open [01-prompts.md](../../01-prompts.md), which starts with the next work of each track. To take part, read [CONTRIBUTING.md](../../CONTRIBUTING.md) first. This page explains the files here and the commands that read and change the plan.

**Words on This Page:**

- **Entry:** one item of the plan, either a package or a step.
- **Package:** a unit of planned work. Claude Code, the AI assistant that works on this library, runs it with `/package <id>`.
- **Step:** work that runs a command of its own instead of `/package`. Examples are a speed comparison, a check of possible optimizations, or a search for missing functions. Others are solutions prepared for an online judge, and the regular review of the rules, called a process batch.
- **Prerequisite:** an entry that must be finished before another one starts.
- **Follow-up:** open work noted on a package. A finished package can have some too.
- **Evidence:** the documents that show how a package was tested.
- **Track:** one of four groups of entries: core (`01-Core`), contest (`02` to `08`), support, and research.
- **Claim:** an open pull request, a request on GitHub to add someone's work. It shows that a contributor has taken the package.
- **Worktree:** a second folder with files of the same repository, on a branch of its own. Several sessions can then work side by side.

An id is a few letters for the kind of work and a number. `C03` belongs to `01-Core` and `DS27` to `02-Data Structures`, while `SUP37` is support and `RE01` research. The [guide on names](../02-structure.md) lists all letters under Package Ids. Older notes may name ids of another form, such as `P001`. [This table](../History/2026-12-14-package-ids.md) translates them.

## What Is Here

| File | What It Holds |
|---|---|
| [packages.json](packages.json) | The plan itself: every entry in order, with its size, AI model, status, prerequisites, and open follow-ups. |
| [plan.py](plan.py) | The script that reads and changes the plan |
| [worktree.py](worktree.py) | The script for worktrees: it reports on one, brings it up to date, adds its work to `master`, and removes it |
| [finish-log.tsv](finish-log.tsv) | One line for each piece of finished work, with the columns that `/finish`, the command that closes a package, defines in its step 7. Git keeps the lines of both sides when two versions meet (`.gitattributes`) |
| [context_usage.py](context_usage.py) | A script that measures how much text past sessions of Claude Code have read and written |
| [Docs](Docs/00-plan.md) | The documents of these tools, listed under [Details](#details) |

## Commands

Every command starts with `python3 '00-Guidelines/13-Plan/plan.py'`, as you type it in the main folder of the library.

| Command | What It Does |
|---|---|
| `show <id>` or `show next` | Shows an entry: the command that starts it, who has claimed it, its prerequisites and task, and its files |
| `status [track]` | Counts the entries of each track by status and names the next one. With a track, it lists all open work of that track |
| `next` | Prints only the id of the next entry |
| `ready [--max K]` | Lists every entry that can start now, and up to K of them (3 if you leave it out) from different folders for sessions side by side |
| `waiting` | Lists what waits for you and for others, such as commits to push, pull requests, and open questions |
| `set <id> STATUS [--evidence PATH ...] [--note TEXT]` | Changes the status, evidence, or note of an entry. A status is `planned`, `in-progress`, or `verified` |
| `follow-up <id> TEXT` | Notes open work on a package. Its status stays |
| `follow-up <id> --done N ...` | Closes the follow-ups with these numbers |
| `add FOLDER LABEL --size S` | Adds an entry with this title and a size of S, M, L, or XL. Options give its AI model (`--model`), the headers it writes (`--targets`), other files it owns (`--support-targets`), its prerequisites (`--prerequisites`), its task (`--focus`), and its place (`--after`). `--command` makes it a step |
| `move <id> --before ID` or `--after ID` | Moves an entry to another place in the plan |
| `render` | Writes the next command and the first open entries of each track into `01-prompts.md` and the table of topics into the root `00-index.md` |
| `check` | Checks the plan for errors. The check of the whole library, `03-consistency.py`, runs it too |
| `doctor [--fix]` | Compares the plan with the files of the library grouped by package, and says at the end how to resolve the differences. `--fix` adds missing prerequisites and runs `render` |
| `impact TERM ...` | Finds every file, and all unfinished work, that a change of these words touches |

The script for worktrees is `python3 '00-Guidelines/13-Plan/worktree.py' <folder>`. Without an option it only reports. Every other command runs from the main checkout, the folder that is no worktree.

| Command | What It Does |
|---|---|
| without an option | Reports whether the worktree has unsaved work and whether its work is in `master` |
| `--sync` | Puts the branch on top of the newest `master`. It settles conflicts in `packages.json` (entry by entry, with the follow-ups of both sides), in `95-Resources/99-sources.json` (file by file), and in the lists that `render` writes. `--integration` also runs the build that uses many headers at once |
| `--finish` | Does the same, moves `master` forward to the branch, and removes the worktree. After the first step it stops if the branch had to move, or if its landing run, the slowest tests, is missing. It keeps unfinished changes of other sessions to the plan files. For every other session that is open in the main checkout, it prints a `notify` line with a message to pass on |
| `--remove` | Removes a worktree whose work is done |

`--sync` and `--finish` refuse the worktree of a contributor whose work is not in `master` yet.

## Rules

- **The order stays.** Only `add` and `move` change the order of the plan. Every other command leaves it alone.
- **A finished package keeps its place.** When it gets a follow-up, that work comes up where the package stands, not before the open packages.
- **`verified` must be true.** The [principles](../01-principles.md) say under Evidence what a package needs for it. A step is `verified` once its command has run.
- **Taken packages are skipped.** The commands show what others have claimed and do not offer it. The rules for claims stand in [CLAUDE.md](../../CLAUDE.md) under Git.

## Details

- **`plan.py`:** [00-plan.md](Docs/00-plan.md) holds the form of the plan, its order and tracks, and the exact rules of every command.
- **Roles and Merging:** [00-contribution.md](Docs/00-contribution.md) covers roles and claims, setup and portability, `worktree.py`, and merging pull requests.
- **Landing:** [00-landing.md](Docs/00-landing.md) covers landing beside live sessions (`.claude/skills/finish/land.py`).
- **Claude Code:** [00-harness-audit.md](Docs/00-harness-audit.md) covers the audit of Claude Code, the model guard, reroutes, the experiment guard, status line warnings, the weekly scan, and context integrity.
- **Settings and Hooks:** [00-harness-review.md](Docs/00-harness-review.md) covers settings, hooks, the memory admission gate, exclusive runs, and shared worktree state.
- **Mechanical Checks:** [00-mechanical-checks.md](Docs/00-mechanical-checks.md) covers the reason tags of Not Done and the clean-tree check of commits to `master`.
- **Approved Briefs:** [00-readability.md](Docs/00-readability.md) is the brief of SUP51 and [00-documents.md](Docs/00-documents.md) that of SUP53. Each is deleted when its package lands.
- **`context_usage.py`:** it reads the token and context usage of past sessions from the local transcripts. `--windows` replays them under other auto-compact windows. `--split` groups the calls by model and effort, and the landings of `finish-log.tsv` by model, effort, and experiment.

## Decisions

| Rule | Date |
|---|---|
| The tracks follow from the folder | 2026-12-11, 2026-12-14 |
| Only `add` and `move` change the order | 2026-12-11 |
| A follow-up leaves the status of its package | 2026-11-26 |
| Follow-ups come up where their package stands | 2026-12-14 |
