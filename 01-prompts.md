# Session Checklist

What to run next and how to run it (other agents follow `AGENTS.md`). The block below is rendered by `plan.py` from `00-Guidelines/13-Plan/packages.json`: the one next command, then each track's queue in the plan's order, which stays as it is unless `plan.py move` changes it (`00-Guidelines/13-Plan/00-index.md`).

<!-- plan:begin -->

**Next:** `/package C16` in `claude --agent contest-session --effort high`: 01-Core — modintmini.

`[ ]` planned, `[-]` in progress, `[x]` verified, `[!]` verified with open follow-ups. Each line: **id** (model, size): label, the command of a step, open follow-ups and the open prerequisites it waits for. `plan.py show <id>` gives the brief.

### Core

11 of 42 verified, 41 with work left; the first 8 in order (`plan.py status core` lists all):

- [!] **C16** (opus, L): 01-Core — modintmini; 3 follow-up(s).
- [!] **C03** (fable, L): 01-Core — modint; 3 follow-up(s).
- [ ] **C17** (opus, L): 01-Core — modintmini parity.
- [ ] **C20** (fable, L): 01-Core — short aliases to minis; waits for C17.
- [!] **C01** (opus, M): 01-Core — template, debug; 2 follow-up(s); waits for SUP41, SUP42.
- [ ] **C22** (fable, M): InfInt and fast I/O optimization check: `/optimization-check C04 01-Core/09-infint.hpp 01-Core/23-fastio.hpp`.
- [!] **C04** (fable, XL): 01-Core — infint; 7 follow-up(s).
- [ ] **C42** (opus, L): 01-Core — fastiomini; waits for C22.

### Contest

30 of 420 verified, 417 with work left; the first 8 in order (`plan.py status contest` lists all):

- [-] **GE01** (opus, L): 03-Geometry — point, line segment, polygon, convexhull; 2 follow-up(s).
- [!] **GR02** (opus, L): 04-Graphs — shortest path, mst; 2 follow-up(s).
- [!] **GR03** (opus, L): 04-Graphs — lca, scc, bridges articulation, euleriantrail; 2 follow-up(s).
- [!] **GR26** (opus, M): 04-Graphs — functionalgraph; 2 follow-up(s).
- [!] **MA01** (opus, M): 05-Mathematics — mod arithmetic, search algorithms, equation solvers; 2 follow-up(s).
- [!] **MA02** (opus, M): 05-Mathematics — sieve algorithms, combinatorics, segmentedsieve; 2 follow-up(s).
- [!] **MI01** (opus, M): 06-Miscellaneous — random, customhash; 1 follow-up(s).
- [!] **MI02** (opus, M): 06-Miscellaneous — compression, bit operations, permutation, permutation orders, permutation problems; 3 follow-up(s).

### Support

29 of 45 verified, 34 with work left; the first 8 in order (`plan.py status support` lists all):

- [!] **SUP17** (opus, M): Contribution workflow — contributor roles and claims; 1 follow-up(s).
- [!] **SUP18** (opus, L): Repository portability — setup check, README, CONTRIBUTING, license; 1 follow-up(s).
- [!] **SUP19** (opus, M): Contribution workflow — /merge-pr for the maintainer; 2 follow-up(s).
- [!] **SUP22** (opus, L): Symbol extractor (grab), extraction harness and mini-first checks; 1 follow-up(s).
- [!] **SUP24** (opus, M): Concept search in grab (--find over inventory rows); 2 follow-up(s).
- [!] **SUP25** (opus, L): Test speed: build cache, shared runner, quick bound; 1 follow-up(s).
- [!] **SUP26** (opus, L): Duplicate re-review under the 2026-11-08 One API rule; 1 follow-up(s).
- [!] **SUP27** (opus, L): Operation-name renames under the 2026-11-08 vocabulary; 1 follow-up(s).

### Research

0 of 5 verified, 5 with work left:

- [ ] **RE01** (opus, M): Omission sweep of kinetic heap, 3D geometry and the dynamic convex hull: `/omission-sweep "02-Data Structures/045-kineticheap.hpp" "03-Geometry/026-geometry3d.hpp" "03-Geometry/053-dynamicconvexhull.hpp"`.
- [ ] **RE02** (opus, S): Apply the RE01 omission sweep: `/omission-sweep apply`; waits for RE01.
- [ ] **RE03** (opus, L): Omission sweep of 05-Mathematics: `/omission-sweep 05`; waits for RE02.
- [ ] **RE04** (opus, S): Apply the RE03 omission sweep: `/omission-sweep apply`; waits for RE03.
- [ ] **RE05** (opus, L): Full index re-read of the catalogs SUP23's 02-07 Fetched rows cite; waits for RE04.

<!-- plan:end -->

## Workflow

Start one fresh session per task with the preset of its work:

- Core full types (`01-Core` non-mini headers, packages tagged `fable`): `claude --agent core-session --effort high` (the brief prints the command)
- Everything else: `claude --agent contest-session --effort high`
- `/reflect`, `/tidy`, `/duplicate-sweep`, `/omission-sweep` and `/judge-sources` pin Opus and `/speed-sweep` and `/optimization-check` Fable in their front matter: start each in a fresh session of the matching preset (contest-session, or core-session for the Fable ones), since a skill whose model differs from the session's makes that turn re-read the whole context uncached (user decision 2026-11-19).
- Parallel packages: `python3 '00-Guidelines/13-Plan/plan.py' ready --max 3` picks ready packages from different folders; launch each with `--worktree <name>` added. New worktrees branch from the local `HEAD` (`worktree.baseRef: "head"` in `.claude/settings.json`), so unpushed commits on `master` carry over. Sessions test and mutate in parallel: the memory gate queues their runs, and only timing takes the machine alone (`05-testing.md`, Memory Safety; user decision 2026-11-26).
- Shared changes and other sessions (user decisions 2026-11-12, 2026-11-26): a shared tool or rule change is made now even when another session has uncommitted edits in the same file, and that session adopts it; a session about to land waits for a landing on `master` in progress, then rebases onto it.
- A verified package with open follow-ups (`[!]` above) stays verified and is ready work: `/package <id>` runs only its follow-ups (`plan.py follow-up`, `00-Guidelines/13-Plan/00-index.md`).
- A step (an entry with a command, such as `/speed-sweep C11`) runs that command instead of `/package`, in a fresh session of the preset its brief names; mark it done with `plan.py set <id> verified`.
- Process batch: `/reflect`, a review of `00-Guidelines/23-Sweep Ledgers/process.md`, then `/tidy` (`01-principles.md`, Scope Discipline, Rule freeze); `plan.py waiting` says when one is due.
- Contributors (`CLAUDE.md`, Git) claim a package before `/package` with the commands its brief prints.

| Skill | Use it | Afterwards |
|---|---|---|
| `/setup-check [ubuntu or arch]` | On a new machine or clone, or after a toolchain change: required and optional tools with their floors and install commands | Install what it lists, then rerun |
| `/package <id>` (or `next`) | Implement or continue a package, its `duplicates.md` items included; `plan.py status` shows progress and the next one | When it landed the work itself (nothing open), push as after `/finish`; otherwise `/clear`, then `/finish` |
| `/duplicate-sweep [02 04 …]` | After many new headers: list same-context forms and second implementations in `duplicates.md` | Answer its `ask` items, then `/package` each package it names |
| `/omission-sweep [02 04 … or paths]` | When a folder's packages are mostly done (Mathematics early): list completeness gaps in `omissions.md`. It starts about three agents per chunk and per folder swept whole, so raise "Dynamic workflow size" in `/config` first | `/omission-sweep apply`, then `/package` the packages it created or gave follow-ups |
| `/speed-sweep <id> [verify]` (or a header path) | In a core-session, for a Core full type: compare it against the fastest Library Checker submissions and write its "Optimality Gap" section; `scout` before the package's first optimization round, `verify` once after it has landed (`05-testing.md`, Benchmarks, Rounds) | `/package` the targets it names, then commit |
| `/harness-audit` | When the status line shows `audit N new` (a scan starts by itself at the first startup after seven days) or after a client update: what changed in Claude Code's records, prompts, experiments, flags and settings, explained and marked reviewed | Re-audit the package it names (SUP28 to SUP30) when it says so |
| `/pause [hours]` | Before stepping away from an open session: a handoff plus keep-alive pings (default 2 hours) | Come back and type; a new session loads the handoff |
| `/reap [--dry-run] [--own] [--scratchpads [HOURS]]` | When the machine is slow or `/tmp` (RAM) is full: ends what ended sessions left running, deletes stale test temporaries and, with `--scratchpads`, ended sessions' scratchpads idle for HOURS (default 24); reports the rest. `/package` and `/finish` run it last with `--own --scratchpads` | Kill what it reports only after checking it |
| `/reflect [--since YYYY-MM-DD]` | First step of each process batch, in a fresh contest-session: your corrections since its last run and the open ideas of `process.md`, each checked against its owning file, with an edit proposed (naming the text it replaces) for the ones that did not reach it | Approve or skip each row, then commit |
| `/tidy [scope]` | In the process batch, after `/reflect`, or after a guideline change: remove stale, restated and superseded text from the units changed since its last run | Answer its questions, then commit |
| `/finish [id]` | When `/package` left something open, in a fresh context (`/clear` first) in the worktree or the main checkout: closes the work in one pass with one round of questions and lands it when nothing stays open (a contributor's stops on the claim branch) | Push `master`, or as a contributor the claim branch |
| `/judge-sources <headers>` | Under SUP03, for verified Core full headers: Library Checker sources checked locally, for you to submit | Submit the files it lists, then commit |
| `/optimization-check <id> <headers>` | In a core-session, for a verified Core full type: candidates the leaders do not show, measured and recorded, filed as a speed stage | `/package <id>` runs the speed stage |
| `/merge-pr <N>` | Maintainer, in the main checkout: gate a contributor's pull request (file check, sandboxed gates, review) and land it on your yes | Run the push and `gh pr close` commands it prints |

Commits: `/package` lands its own work when nothing stays open, and `/finish` lands the rest; other skills print their commit command.
