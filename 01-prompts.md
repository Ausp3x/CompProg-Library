# Session Checklist

What to run next and how to run it (other agents follow `AGENTS.md`). The block below is rendered by `plan.py` from `00-Guidelines/13-Plan/packages.json`: the one next command, then each track's queue in the plan's order, which stays as it is unless `plan.py move` changes it (`00-Guidelines/13-Plan/00-index.md`).

<!-- plan:begin -->

**Next:** `/package SUP40` in `claude --agent contest-session --effort high`: Restructure R5: grab output and Lite selection.

`[ ]` planned, `[-]` in progress, `[x]` verified, `[!]` verified with open follow-ups. Each line: **id** (model, size): label, the command of a step, open follow-ups and the open prerequisites it waits for. `plan.py show <id>` gives the brief.

### Core

13 of 42 verified, 38 with work left; the first 8 in order (`plan.py status core` lists all):

- [!] **C03** (fable, L): 01-Core — modint; 4 follow-up(s).
- [ ] **C17** (opus, L): 01-Core — modintmini parity.
- [ ] **C20** (fable, L): 01-Core — short aliases to minis; 1 follow-up(s); waits for C17.
- [!] **C01** (opus, M): 01-Core — template, debug; 11 follow-up(s).
- [!] **C04** (fable, XL): 01-Core — infint; 12 follow-up(s).
- [ ] **C42** (opus, L): 01-Core — fastiomini.
- [ ] **C18** (opus, XL): 01-Core — infintmini parity; 2 follow-up(s); waits for C20.
- [ ] **C23** (fable, M): Barrett and Montgomery speed sweep: `/speed-sweep C02`.

### Contest

33 of 425 verified, 422 with work left; the first 8 in order (`plan.py status contest` lists all):

- [!] **DS01** (opus, M): 02-Data Structures — dsu, fenwick, segmenttree, sparsetable; 1 follow-up(s).
- [!] **DS02** (opus, M): 02-Data Structures — prefix sum, sqrt decomposition, ordered set, monotone stack; 1 follow-up(s).
- [!] **GE01** (opus, L): 03-Geometry — point, line segment, polygon, convexhull; 2 follow-up(s).
- [!] **GR01** (opus, M): 04-Graphs — graph, traversal, toposort, dsu; 1 follow-up(s); waits for DS49.
- [!] **GR03** (opus, L): 04-Graphs — lca, scc, bridges articulation, euleriantrail; 1 follow-up(s).
- [!] **GR26** (opus, M): 04-Graphs — functionalgraph; 3 follow-up(s).
- [!] **MA01** (opus, M): 05-Mathematics — mod arithmetic, search algorithms, equation solvers; 3 follow-up(s).
- [!] **MA02** (opus, M): 05-Mathematics — sieve algorithms, combinatorics, segmentedsieve; 4 follow-up(s).

### Support

36 of 51 verified, 20 with work left; the first 8 in order (`plan.py status support` lists all):

- [!] **SUP40** (opus, M): Restructure R5: grab output and Lite selection; 1 follow-up(s).
- [ ] **SUP43** (opus, M): Python debug and __repr__; waits for PY49.
- [!] **SUP20** (opus, M): Mutation testing of the testers; 2 follow-up(s).
- [!] **SUP21** (opus, L): Mutation testing in every package; 3 follow-up(s).
- [-] **SUP03** (opus, S): Online solution coverage and expansion audit; waits for C31.
- [ ] **SUP02** (opus, S): Whole-library test-runner, aggregate and build integration audit.
- [ ] **SUP04** (opus, M): Curated notebook, contest notes and printable-build audit; 2 follow-up(s).
- [ ] **SUP09** (opus, L): Site articles and practice lists: 01-Core; 1 follow-up(s).

### Research

5 of 5 verified, 0 with work left:

- none

<!-- plan:end -->

## Workflow

Start one fresh session per task with the preset of its work:

- Core full types (`CLAUDE.md`, Models and Delegation; packages tagged `fable`): `claude --agent core-session --effort high` (the brief prints the command)
- Everything else: `claude --agent contest-session --effort high`
- `/reflect`, `/tidy`, `/duplicate-sweep`, `/omission-sweep` and `/judge-sources` pin Opus and `/speed-sweep` and `/optimization-check` Fable in their front matter: start each in a fresh session of the matching preset (contest-session, or core-session for the Fable ones), since a skill whose model differs from the session's makes that turn re-read the whole context uncached (user decision 2026-11-19).
- Parallel packages: `python3 '00-Guidelines/13-Plan/plan.py' ready --max 3` picks ready packages from different folders; launch each with `--worktree <name>` added. New worktrees branch from the local `HEAD` (`worktree.baseRef: "head"` in `.claude/settings.json`), so unpushed commits on `master` carry over. Sessions test and mutate in parallel: the memory gate queues their runs, and only timing takes the machine alone (`05-testing.md`, Memory Safety; user decision 2026-11-26).
- Shared changes and other sessions (user decisions 2026-11-12, 2026-11-26): a shared tool or rule change is made now even when another session has uncommitted edits in the same file, and that session adopts it, and a fix of a shared tool that harms other live sessions lands at once, ahead of the package that found it, after its own tests (user decision 2026-12-24); a session about to land waits for a landing on `master` in progress, then rebases onto it. A session that files a follow-up on a package another live session works on, or changes a rule or tool that session uses, tells it at once with SendMessage (user decision 2026-12-22). A message that asks sessions to hold, pause or land in an order says until when and asks for a one-line reply, `holding` or what still runs (user decision 2026-12-24); timed runs alone need no message, since the user's hold stops them in every session (`05-testing.md`, Memory Safety).
- A verified package with open follow-ups (`[!]` above) stays verified and is ready work: `/package <id>` runs only its follow-ups (`/package`, Workflow; `plan.py follow-up`, `00-Guidelines/13-Plan/00-index.md`).
- A step (an entry with a command, such as `/speed-sweep C11`) runs that command instead of `/package`, in a fresh session of the preset its brief names; mark it done with `plan.py set <id> verified`.
- Process batch: `/reflect`, a review of `00-Guidelines/23-Sweep Ledgers/process.md`, then `/tidy` (`01-principles.md`, Scope Discipline, Rule freeze); `plan.py waiting` says when one is due.
- Contributors (`CLAUDE.md`, Git) claim a package before `/package` with the commands its brief prints.

| Skill | Use it | Afterwards |
|---|---|---|
| `/setup-check [ubuntu or arch]` | On a new machine or clone, or after a toolchain change: required and optional tools with their floors and install commands | Install what it lists, then rerun |
| `/package <id>` (or `next`) | Implement or continue a package, its `duplicates.md` items and migration work included; `plan.py status` shows progress and the next one | When it landed the work itself (nothing open), push as after `/finish`; otherwise `/clear`, then `/finish` |
| `/duplicate-sweep [02 04 …]` | After many new headers: list same-context forms and second implementations in `duplicates.md` | Answer its `ask` items, then `/package` each package it names |
| `/omission-sweep [02 04 … or paths]` | When a folder's packages are mostly done (Mathematics early): list completeness gaps in `omissions.md`; raise "Dynamic workflow size" in `/config` first (`/omission-sweep` step 1) | `/omission-sweep apply`, then `/package` the packages it created or gave follow-ups |
| `/speed-sweep <id> [verify]` (or a header path) | In a core-session, for a Core full type: compare it against the fastest Library Checker submissions and write its "Optimality Gap" section; `scout` before the package's first optimization round, `verify` once after it has landed (`05-testing.md`, Benchmarks, Rounds) | `/package` the targets it names, then commit |
| `/harness-audit` | When the status line shows `audit N new` (a scan starts by itself at the first startup after seven days) or after a client update: what changed in Claude Code's records, prompts, experiments, flags and settings, explained and marked reviewed | Re-audit the package it names (SUP28 to SUP30) when it says so |
| `/experiment [id]` | When the status line shows `exp <id> unreviewed` or `stopped` (a Fable session stops until you accept the experiment): what Claude Code's server-side experiment changes here, from the guard's report and public sources | Type the acceptance command it prints, or wait |
| `/pause [hours]` | Before stepping away from an open session: a handoff plus keep-alive pings (default 2 hours) | Come back and type; a new session loads the handoff |
| `/reap [--dry-run] [--own] [--scratchpads [HOURS]]` | When the machine is slow or `/tmp` (RAM) is full: ends what ended sessions left running, deletes stale test temporaries and, with `--scratchpads`, ended sessions' scratchpads idle for HOURS (default 24); reports the rest. `/package` and `/finish` run it last with `--own --scratchpads` | Kill what it reports only after checking it |
| `/reflect [--since YYYY-MM-DD]` | First step of each process batch, in a fresh contest-session: your corrections since its last run and the open ideas of `process.md`, each checked against its owning file, with an edit proposed (naming the text it replaces) for the ones that did not reach it | Approve or skip each row, then commit |
| `/tidy [scope]` | In the process batch, after `/reflect`, or after a guideline change: remove stale, restated and superseded text from the units changed since its last run | Answer its questions, then commit |
| `/finish [id]` | When `/package` left something open, in a fresh context (`/clear` first) in the worktree or the main checkout: closes the work in one pass with one round of questions and lands it when nothing stays open (a contributor's stops on the claim branch) | Push `master`, or as a contributor the claim branch |
| `/judge-sources <headers>` | Under SUP03, for verified Core full headers: Library Checker sources checked locally, for you to submit | Submit the files it lists, then commit |
| `/optimization-check <id> <headers>` | In a core-session, for a verified Core full type: candidates the leaders do not show, measured and recorded, the kept ones filed as one follow-up | `/package <id>` runs that follow-up |
| `/merge-pr <N>` | Maintainer, in the main checkout: gate a contributor's pull request (file check, sandboxed gates, review) and land it on your yes | Run the push and `gh pr close` commands it prints |

Commits: `/package` lands its own work when nothing stays open, and `/finish` lands the rest; other skills print their commit command.
