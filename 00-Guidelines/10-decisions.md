# Decision Log

This is the record of the decisions behind the library, and of the reasons for each. Open it when a rule can be read in two ways, or when you want to know why something is as it is. It says what was true on each date, so it does not show the present state. Look elsewhere for these:

- **Rules:** they live in the guides [00-index.md](00-index.md) lists.
- **Current State:** it lives in [packages.json](13-Plan/packages.json), the folder inventories, and their `Docs/`.
- **Other Dated Records:** they are the files of the folder `History`, such as [the one on the migration](History/2026-09-27-migration.md).

Two rules hold for the entries:

- **What Counts:** a later explicit instruction of the user takes precedence over an entry.
- **Old Entries:** superseded and obsolete entries keep one dated line each.

## Foundations (2026-09-27)

- **Profiles:** Three profiles resolve the tension between a reusable high-performance numeric foundation and code that stays practical in contests: costly ISA specialization sits in full Core, where reuse justifies it, and dependent algorithms rely on its portable fallback; the mini profile serves print and copy limits without forcing every user onto a restricted interface ([01-principles.md](01-principles.md), Profiles).
- **Scoped Completeness:** No folder promises every theoretical idea: inventories are living research roadmaps, and "complete" is scoped to the stated family and domain.
- **Evidence:** The verification rules make confidence inspectable by a later maintainer: a test names the contract it covers and an independent reason its expected result is trustworthy, and a green test is evidence about that coverage, not a correctness argument.
- **Archive:** `OLD` keeps hard-to-reconstruct edge behavior while the active layout keeps one canonical implementation per algorithm. Archiving is neither deletion nor endorsement, so new code is still checked against current contracts and independent references.
- **Qualified Standard Names:** The template's `using namespace std` is a convenience; qualifying every name outside the closed list in [03-cpp.md](03-cpp.md) keeps files consistent and makes less common standard facilities explicit.
- **Separate Tools:** Online testing, the notebook and the workspace keep canonical source editing, reproducible submission generation and temporary contest use apart: generated outputs are disposable derivatives with explicit owners, user workspace files are not, and clean-on-success expansion never leaves a half-updated submission set.
- **Sources:** Research scope is explicit because inventories keep evolving: a ledger records what was consulted and which claim it supports, and a candidate list guides future work without implying that it was reviewed.
- **Excluded Notebooks:** "Ateneo/ProgVar notebooks" came up in the first research discussion, but the final reference decision excluded the local `ProgVar.pdf` and `frankenstein.pdf` ([09-sources.md](09-sources.md)).
- **No Versioning:** No versioning or semver requirement was agreed.

Superseded:

- 2026-09-27: the C++ baseline named Linux x86-64; since 2026-10-06 the judges, including Windows Codeforces, set it (below).
- 2026-09-27: Barrett/Montgomery outside Core kept a compact alternative where it grew code materially; from 2026-10-09 such a contest header kept `Compact` twins, which Core type parameters replaced on 2026-11-05 (below).
- 2026-09-27: the original 19-entry Core order with separate `modint64`, `dynmodint` and `dynmodint64` headers; replaced the same day (modular-family revision below).
- 2026-09-27: inventories recorded filenames, coverage, domains, tiers, references and omissions per family; since 2026-10-06 rows name operations and contracts live in companion documents.
- 2026-09-27: the workspace template was single-case with a commented multi-case alternative; since 2026-10-06 the user's multi-case template is canonical (below).

## Refinements and Superseded Proposals

- Extreme optimization, first proposed for every C++ algorithm, was narrowed to full Core; `02`–`07` have no handwritten ISA requirement.
- A proposed ban on namespaces and private code became: no `private` sections, visible state and helpers, small shared namespaces where useful; since 2026-12-11 helpers stand under `protected:` (2026-12-11 Library and Plan Restructure).
- Expander cleanup, first proposed opt-in, was settled as clean by default with `--noclean` to retain.
- Python modules take `_01_name.py` because module names must be importable identifiers; executable scripts keep `01-name.py`. For `08-Python` modules this was superseded on 2026-12-15 (Python Naming and Layout); tool helper modules keep it.
- The original demand to prove every edge case became the practical evidence standard: correctness arguments, mapped coverage, independent oracles and visible limits.
- An early snippets-only scope was dropped for the organized library with its inventories, tests, online tools, notebook and workspace.
- The mini profile (fewest lines, reduced operations, independently copyable) and `Compact` twins were superseded on 2026-11-05 by complete scalar minis and Core type parameters (below).

## Obsolete Records (2026-09-27)

- Handoff and working preferences: the user authorized autonomous construction of the guides, layout, inventories and tooling, asked for careful verification over speed and simpler agents for simple work, and not to reopen settled choices without concrete conflicting evidence; routing now lives in `CLAUDE.md` and `AGENTS.md`.
- Resource collection: the user added `95-Resources`; it got a short index and a download manifest instead of a guide ([95-Resources/00-index.md](../95-Resources/00-index.md), which records reuse terms).
- Implementation prompts and unchanged extraction: work was split by size and dependency into batches and packages (now [13-Plan](13-Plan/00-index.md)), and the two legacy monoliths were transferred without algorithm changes, improvement being later work, into 26 headers and 14 `97-Legacy` excerpts ([monolith transfer](History/2026-09-27-monolith-transfer.md)).
- Final inventory research and assignment checklist: a deep audit grew the inventories from 274 to 430 targets in 226 packages ([inventory audit](History/2026-09-27-inventory-audit.md)).
- Modular-family layout revision: the user approved cohesive header ownership and four independently copyable modular minis, so the full modular types merged into `05-modint.hpp`, the minis went to `06-modintmini.hpp` and later Core prefixes shifted down two ([Core migration](History/2026-09-27-core-migration.md); current order in [02-structure.md](02-structure.md)).

## 2026-10-06 Claude Code Retool

Recorded after a full stock-take of the library (five parallel audits of the inventories plus a tooling survey); the user confirmed each decision.

- **Entry Points:** `CLAUDE.md` is canonical and `AGENTS.md` adapts it for other agents. Path-scoped guides, skills and subagents load only what a task needs, replacing the long reusable prompts; a post-edit hook runs the validator (once per batch of edits since 2026-11-12, below).
- **Plan Manifest:** [13-Plan](13-Plan/00-index.md) replaced nine Markdown batch tables and two JSON schedules, so `01-prompts.md` is rendered from one source and prerequisites are derived, not stored.
- **Re-audit:** SUP01, C01/C15, SUP05, C02, C03/C16, DS01/DS02, GE01, GE02, GE23, GR01/GR02, GR03/GR26, MA01/MA02, MI01/MI02, MI03/MI14, MI15/MI16/MI17, ST01/ST02/ST19, ST03, verified under the Codex workflow, were reset to `audit` for review under the current rules; retired 2026-10-14 (below).
- **Model Split:** Core full types run on Fable and everything else on Opus, recorded per package in `packages.json`.
- **Scope and Order:** The full inventory including the research tail is kept; the schedule runs by contest value with research families last.
- **Stable Prefixes:** A prefix is assigned once, so a new row never renumbers existing files ([02-structure.md](02-structure.md), Names).
- **Inventory Format:** Rows name every public operation so completeness is checkable row by row; contracts and sources moved to companion documents (layout 2026-10-08).
- **Completeness Research:** Each folder had a full live sweep of the [09-sources.md](09-sources.md) catalogs ([inventory audit](History/2026-09-27-inventory-audit.md), function-level rewrite).
- **Closing Braces:** The attached-brace rule was adopted and verified headers were normalized during re-audit ([03-cpp.md](03-cpp.md), Style).
- **Judges and Floor:** The judges set the floor: Codeforces runs GCC 14 on Windows, which rules out `long` (32-bit under LLP64) and POSIX-only calls; AtCoder and Library Checker run GCC 15.2 on Linux ([03-cpp.md](03-cpp.md), Toolchain and Judges).
- **Workspace Template:** The user's hand-edited `99-Workspace/template.cpp` (no doc comments, multi-case `solve(int t)`) is canonical; the generator reproduces it.
- **Enforcement and Presets:** Guard hooks protect `OLD/`, `97-Legacy/` and the generated template and stop whole reads of PDFs, JSON ledgers and large files. Presets fix model and effort per package: `core-session` (Fable; max until 2026-10-24, then xhigh; from 2026-11-11 Fable 5.2 at high, xhigh for Core XL until 2026-11-18) and `contest-session` (Opus; xhigh from 2026-10-12 to 2026-10-24, then high). The `clangd-lsp` plugin with a root `.clangd` gives C++ diagnostics; superpowers, code-review, code-simplifier, commit-commands, hookify, context7 and ralph-loop were judged unnecessary.
- **Comment Cap:** 2026-10-07. In-code contract blocks were judged to ruin readability, so contracts moved to the evidence documents ([03-cpp.md](03-cpp.md), Comments).
- **Docs Layout and Floor Compiler:** 2026-10-08. Companion documents moved into per-folder `Docs/`, replacing `80-notes.md`, `81-sources.md` and per-package `pNNN-*.md` documents, with Title Case folders, lowercase files, JSON maps in `Ledgers/` and dated records in `History/` ([02-structure.md](02-structure.md)). Every package also runs its suites with `g++-14` as the floor check.
- **Type Headers Keep Operations with the Type:** 2026-10-09.
  - In the C11 Poly review, free functions named `exp`, `log`, `sqrt`, `pow`, `gcd` and `interpolate` collided with `std::` and the Mathematics scalar duplicates once aggregates were combined, and needed forward declarations ([03-cpp.md](03-cpp.md), API Contracts).
  - Hidden friends alone were rejected because a friend without a `Poly<T>` parameter is unreachable through ADL and one whose signature ignores `T` is redefined per instantiation.
  - Extending the rule beyond `01-Core` and the struct rows of `02-Data Structures` was rejected because it would reopen verified geometry and graph headers whose free functions carry little collision risk.
  - Batch C04 (InfInt) then took C11 (Poly) as a prerequisite to reuse its verified NTT, FFT and Garner kernels.
- **Memory Cap:** 2026-10-09. An optimized `-DNDEBUG` `factorize` given `n = 0` looped on `push_back` until the kernel killed the user's editor (MA03/MA04), so every test entry point runs in a capped scope and preconditions stay bounded without asserts ([05-testing.md](05-testing.md), Memory Safety; [03-cpp.md](03-cpp.md), Toolchain and Judges).
- **Member Order:** 2026-10-10. `16-poly.hpp` keeps its 32 static builders inside their algorithm families rather than one construction group, so `nttDoubling` stays beside `convolutionLarge` and `interpolate` beside `evalMulti`; the `03-cpp.md` order stands for small types.
- **One API per Operation:** 2026-10-11. `EdmondsKarp` in `019-max_flow.hpp` turned out to be a legacy adapter running Dinic, and a sweep found about thirty more wrappers kept only so archived code would compile. The rule ([03-cpp.md](03-cpp.md), One API per Operation) removes such forms and supersedes the earlier preference for preserving legacy spellings.
- **Writing:** 2026-10-11. The one-rule-one-owner writing rule was adopted ([01-principles.md](01-principles.md), Scope Discipline).
- **Cached Montgomery Contexts:** 2026-10-12. Rebuilding a `Montgomery64` on every `pow` cost about 40% of a 512-exponent power, so each modular context now caches the one for its modulus. Timed on distinct bases, Montgomery loses to native `%` from about `2^63`, so the types use it only below `2^62` ([01-Core/Docs/07-modint.md](../01-Core/Docs/07-modint.md)).
- **Omission Sweep:** 2026-10-14. Each package researches only its own rows and records what it leaves out; nothing returned those omissions or never-researched families to the plan. `/omission-sweep` does, library-wide (replacing the single-family `/research`), as a read-only workflow (workflows never implement) whose candidates need two agreeing verifiers (else the user decides); `apply` follows `01-principles.md` and reopens verified packages that gain operations. Opus (xhigh until 2026-10-24, then high): catalog research and rule triage, not Core kernel design.
- **Re-audit Retired:** 2026-10-14. All 17 Foundations packages passed their re-audit and no package was left in `audit`, so the `audit` status, the `/package` re-audit section and the `/reaudit-review` workflow (64 headers reviewed on 2026-10-06, 168 of 172 findings confirmed and fixed) were removed; a package that needs rework is set `in-progress` with a note. `23-Reaudit Findings` was renamed `23-Sweep Ledgers` (2026-10-15) and holds only the sweep ledgers.
- **Floor Simplified:** 2026-10-15. The floor is the local GCC 14 (`g++-14`, 14.4.1); exact 14.2 and Windows builds are no longer tracked or reported as gaps. The Codeforces portability rule (no `long`, no POSIX-only calls) stays.
- **Seeded Folds; Chain Dynamic DP Retired:** 2026-10-18. Chain dynamic DP is `SegmentTree` over a `000-monoids.hpp` matrix monoid, so `06-Miscellaneous` row 41 (P080) was retired as a second implementation. `SegmentTree` and `LazySegmentTree` gained `fold`/`foldRight`, which carry a value through a range under an action without forming the product (`O(K^2)` instead of `O(K^3)` per node for `K`-state vectors); of the catalogs swept only ecnerwala has the operation, as a node iterator ([03-cpp.md](03-cpp.md), API Contracts).
- **`/finish`:** 2026-10-19. Package runs ended with "remaining gaps" and each follow-up round found more (GE05/GE27/GE44 took three rounds and filed GE46, GE47, GE48, GE49, GE50):
  - Gaps were whatever a round noticed, scope calls surfaced one at a time, and fixes went unaudited.
  - `/finish` replaces the report-only `/worktree-done`: it collects recorded and freshly audited gaps into a ledger, fixes defects without asking, asks everything else (research-level additions recommended for implementation now), re-audits every round and lands only when nothing is open.
  - The harness refuses git commands aimed at the main checkout from a worktree session, so it leaves the worktree before `worktree.py --finish`.
  - A merged, clean worktree is removed even when its package is unverified, because master holds the work and the plan note the rest (user decisions) ([01-prompts.md](../01-prompts.md), Workflow).
  - Its round loop was replaced on 2026-10-24 (below).
- **Integration Build per Package:** 2026-10-19. A package that changes a header runs `02-integration.py`, adding `--sanitizers` when an `01-Core` header changed (user decision): the plain run's standalone, aggregate and two-translation-unit builds of all 171 headers catch breakage in dependents (304 s, 658 MB peak, 2026-10-19), while `--sanitizers` only adds ASan/UBSan runs of the Core testers (737 s and 1,834 MB in total) ([05-testing.md](05-testing.md), Coverage).
- **Compaction Window:** 2026-10-19. Measured with [context_usage.py](13-Plan/context_usage.py) over the 63 local `/package` transcripts (entries a resumed transcript copies counted once):
  - 16 grew to 500k–965k tokens on the 1M window, and all 63 compacted twice in total.
  - Every call re-reads the context, so GE05/GE27/GE44's main session processed 367M input tokens and its 23 subagents 205M more.
  - Its replay drops the context to 60k at the window and ignores the sessions' own drops and the files re-read afterwards, so it is compared with itself at the default 967k window: for the eight largest sessions a 400k window takes 45–65% less input at 1–5 compactions each, and 250k takes 64–78% less but compacts up to 9 times, each compaction dropping detail.
  - Sessions compact at 400k (user decision), keep their state in the plan note and evidence documents, and a `compact` hook re-injects the `/finish` ledger, the git state and the brief. clangd no longer reports sign conversions, which clang's `-Wconversion` includes and GCC's does not (3,862 diagnostics attached to those sessions) ([CLAUDE.md](../CLAUDE.md), Compact Instructions).

## 2026-10-24 Session Tuning

- **Effort:** 2026-10-24. In the transcripts of the first 51 verified packages, Opus `/package` sessions cost about 51% cache reads, 25% output and 23% cache writes at list prices, so effort mainly moves output and the number of steps while context size moves the rest.
  - Anthropic's guidance for these models:
    - Opus 5.5 at `medium` matches or beats Opus 5 at `high` on agentic coding and thinks more per turn at `xhigh` and `max`, which are kept for measured gains, with `high` the floor for intelligence-sensitive work.
    - Fable 5.1 runs `high` by default and `xhigh` for the most capability-sensitive work, and un-steered at high effort it elaborates beyond the task.
  - Sessions therefore run Opus at `high` and Fable at `xhigh`.
  - `@reviewer` stays at `xhigh` (a subagent's own effort overrides the session's: `@researcher` recorded `high` inside `xhigh` sessions) and runs on Fable for Core full packages, so it is never weaker than the implementer.
  - Switching models inside a session was rejected: caches are per model, and Sonnet 5.5 reads cache at the Opus 5.5 price.
  - Review findings per package decide whether to revert (user decision) ([CLAUDE.md](../CLAUDE.md), Models and Delegation).
- **`/finish` in One Pass:** 2026-10-24. MI18/MI34's `/finish` took 404 model calls and 91M input tokens, more than the `/package` run it closed (61M), over eight rounds of questions, because every round re-audited. A run now makes one full `@reviewer` audit, asks every decision and whether to land in one round, and verifies its fixes with the suites and a review of its own diff; a later finding is fixed or asked once, never re-audited (user decision). `finish-log.tsv` records each landing's review findings with the session's model and effort, the measure for the effort setting ([finish](../.claude/skills/finish/SKILL.md)).
- **`/pause` and Keep-Alive:** 2026-10-24.
  - The user interrupts open sessions for trips of one to two hours.
  - On a subscription the prompt cache lives an hour.
  - After it, the next call stores the whole context again (up to 400k tokens) at twice the input price, while a keep-alive ping reads it at a twentieth, so each bridged hour costs about a fortieth of a cold restart (user decision to keep the cache warm).
  - Pings are one-shot jobs at pinned times 50 minutes apart, because recurring jobs may fire up to 10% of their period late.
  - They need an idle session and an awake computer, and beyond the plan's usage limit the cache lasts five minutes, so `/pause` also writes a handoff that a new session or `/clear` loads.
  - The status line shows the cache's state and expiry, the context against the compaction window, plan usage and the session's list-price cost ([pause](../.claude/skills/pause/SKILL.md)).
- **One Batch per Session, Delegation, Compaction Kept at 400k:** 2026-10-24.
  - The two costliest sessions ran several batches in one context (GE05/GE27/GE44: three batches, 367M input tokens, a 965k peak; DS04/DS05/DS06/DS47: four, 223M), and 51 open packages have several batches, so such a package runs one batch per session under its batch id, which a package id's brief names (chosen by row status, a package id would move on to the next batch as soon as `/package` marked the current rows verified).
  - Writing testers and running benchmarks go to subagents, which start from a small context instead of re-reading the main one on every call; failure analysis stays in the main session.
  - Replayed at 300k, the sessions since the 400k window would have read 15–23% less input at one more compaction each, an upper bound because the replay ignores files re-read after a compaction, so the window stays at 400k until these changes have run about five packages.
  - The brief prints the package's launch command from the `*-session` presets and flags a session that differs, so the skills that print it need no extra hook ([package](../.claude/skills/package/SKILL.md)).
- **Schedule Ranking:** 2026-10-24. Ready packages ran in file order, so DS23 (persistent segment tree), on which 15 open packages wait, sat behind packages nothing needs. `plan.py rank` orders each phase's planned packages by support pass, then most basic tier, then most transitive open dependents, each after its prerequisites (user decision); a new package from `/omission-sweep apply` is placed the same way. The checklist shows a verified package as its label only, since its evidence and note are in `plan.py show` and the inventories.
- **Dependency Graph and Documentation Site:** 2026-10-24.
  - In contests the headers are typed by hand, so the user needs each header's full dependency set.
  - It is derivable from the 580 `#include` edges, which also showed 44 edges missing from batch prerequisites (SUP07).
  - A cp-algorithms-like site (SUP08, generated pages and charts early) is followed by hand-written articles and practice lists per folder at the end of the plan (SUP09, SUP10, SUP11, SUP12, SUP13, SUP14, SUP15), problems only from maintained judges with a fetched page showing the algorithm applies (user decisions).
  - The site's folder is decided when SUP08 starts, since `02-structure.md` allows no new top-level folder.
  - For SUP07 the user chose an on-demand tool in `98-Team Notebook` and substitutes only where tested: Compact twins skip their reduction includes, a mini replaces a full type only once a header is tested with it.
  - At `/finish` the user kept SUP07's plan rules: every cross-batch include is a direct prerequisite (explicit and checkable without a reachability search), schedule order binds only while both packages are open (phases cannot reorder the three Foundations-era inversions), the test-only ST06 -> ST03 edge is dropped (it formed a cycle), and `save --select` adds dependencies by default ([evidence](<../98-Team Notebook/Docs/00-dependencies.md>)).
  - For SUP08 the user put the site generator in `98-Team Notebook` (no new top-level folder), chose MkDocs Material over a standard-library HTML generator, and placed the SUP09, SUP10, SUP11, SUP12, SUP13, SUP14, SUP15 articles in `98-Team Notebook/Articles`, keeping the algorithm folders' `Docs` shape.
  - At `/finish` Material's announced end of life (2027-05-05) led the user to support both engines from one `mkdocs.yml`, preferring Zensical (same team, still alpha, built the site identically and faster) with MkDocs as the fallback.
  - The user also chose to self-host fonts and scripts for offline use, to map anchors per copied document so that an article cannot capture an evidence heading's id, to show each header's complexity comments, and to allow a folder article ([evidence](<../98-Team Notebook/Docs/00-site.md>)).
- **No Polling; Parallel Test Runs:** 2026-10-24. In the 25 latest sessions the model waited for testers and builds with 343 `sleep` calls (up to 57 in one session), each re-reading the whole context: about 170M input tokens, 9% of those sessions' input. Long commands now run in the foreground with a timeout or in the background with a completion notice ([CLAUDE.md](../CLAUDE.md), Commands). The test runner and integration build run one job at a time on 16 cores, so SUP16 parallelizes them early in the plan, while SUP02 keeps the end-of-plan audit (user decisions).
- **`/speed-sweep` and `@speedscout`:** 2026-10-25. The C04 re-check found InfInt at #5–#7 on the Library Checker hex problems (44, 63 and 200 ms against leaders' 9, 17 and 28), with causes found only by reading the leaders' sources and per-case tables. So Core full types get an optimality sweep against the fastest judge submissions, Library Checker first (user decision):
  - A skill, a Fable agent for the analysis (`@researcher` stays completeness-only) and `96-Local Testing/00-Tools/07-judge.py` for the API, test regeneration and judge-flag timing.
  - Fetched sources stay data.
  - A leader's local time needs the user's yes and runs only through `--untrusted` under bwrap, with a read-only filesystem and no network (user decision, chosen over never running them and over hand-vetted copies; the yes per sweep superseded 2026-11-26 by a standing yes, Final Process Change below).
  - Findings become `/package` work.
  - Tool evidence: [00-judge.md](../96-Local%20Testing/Docs/00-judge.md).

## 2026-10-29 Contribution

The repository opens to contributors on Linux; the user decided each point, and SUP17–SUP19 implements them.

- **Platforms:** Linux x86-64 is the reference. Windows works through Ubuntu 26.04 on WSL2. Native macOS is dropped, since GCC builds no sanitizer runtimes for Apple Silicon and the tooling needs systemd, `bwrap` and `-static`; macOS works through an arm64 Ubuntu VM once the runners pass x86-only flags only on x86-64, verified by an arm64 cross build under qemu-user.
- **Licence:** CC0-1.0 for original work, as ACL and KACTL, so contest copies need no notice. `95-Resources` stays tracked and is excluded, as is third-party-derived code, which keeps its own licence.
- **Claims and Roles:** A draft pull request on a `Pxxx-<batch>-<user>` branch claims a package. `git config compprog.role` separates the maintainer, whose `/finish` lands on local `master`, from contributors, whose `/finish` stops on their branch.
  - Core full packages stay maintainer-only: their thresholds and the judge factor are measured on the maintainer's machine, and they run on Fable.
  - At SUP17 the user chose that any open pull request on a claim branch claims, so a package marked ready for review stays claimed until `/merge-pr` lands or closes it, and set this clone's role to `maintainer`.
  - After the review the user chose that a contributor claims in the checkout the session works in and that their `/finish` commits without rebasing, so a pushed claim branch is never rewritten and the maintainer rebases on landing.
  - The claim lookup reads the canonical repository (`git config compprog.repo`, default `Ausp3x/CompProg-Library`), so a fork's clone cannot report a claimed package as free.
  - At `/finish` the user extended claims to `/prune` and `/restyle` (verified packages included), kept a contributor's pull request a draft until the package's last batch so that merging an early batch cannot release the claim, and counted only `verified` finish-log lines as a done support batch, matching batches with targets.
- **Merging:** `/merge-pr` gates each pull request locally, with library-external changes shown for the user's yes before anything runs, and sandboxed gates. No CI for now: the local gates run on the reference hardware. Superseded 2026-11-16: a CI workflow reruns the path rules, template check and validator on every push (2026-11-16 Other Agents, Commit hook limits).
- **Parallel Sets:** `plan.py ready` left in-progress packages out of the disjoint set, so a package with one of four batches done was never offered; it now offers the next open batch, and a package live in this clone (worktree or uncommitted files) reserves its folders.

## 2026-10-31 Model and Prompt Review

Measured on the project's transcripts at list prices and checked against Anthropic's model guidance and the Claude Code documentation.

- **Core Model:** Fable 5.1 at `xhigh` cost $0.285 per main-session model call, against $0.111 for Opus 5.5 at `xhigh` and $0.074 at `high`.
  - Anthropic starts most agentic coding on Opus 5.5 and moves to Fable 5.1 when Opus at `xhigh` or `max` falls short on demanding reasoning.
  - On its coding benchmarks Opus 5.5 matched Fable 5.1 for a fifth to a third of the cost, while one independent benchmark favours Fable on unmemorised problems.
  - C04 stage 3 stays on Fable at `xhigh` (user decision).
  - Moving later Core full packages to Opus at `xhigh` with Fable consults stays open, measured by `finish-log.tsv`.
- **Advisor Rejected:** Claude Code's `/advisor` re-reads the whole transcript uncached at the advisor's price on every call (about $1.80 at the median 182k-token Core context), and Anthropic measured a Fable advisor on Opus at `high` at 1.7 points, at the edge of noise, for 2.1 times the cost. The consult is a Fable subagent with a brief, as `@reviewer` and `@speedscout` are.
- **Effort per Step:** Nothing switches effort inside a turn: hooks only read it, a skill's `effort` lasts its whole turn and the model cannot run `/effort`. `/effort` keeps the cache on Opus 5.5 and Fable 5.1 (Claude Code 2.1.260 and later), `ultrathink` raises one turn to `xhigh` from 2.1.311, and a subagent takes its own effort per call.
- **Session Prompts:** 109 of 117 sessions ran under `core-session` or `contest-session`, whose one-line bodies replaced Claude Code's system prompt (first request 18,176 tokens against 20,199 without the agent); with the body emptied the profile starts at 20,224 and still sets its model. Anthropic's Fable 5.1 prompts against whole-file rewrites, drafting a long deliverable twice at `xhigh` and unrequested extras moved into CLAUDE.md for every model ([CLAUDE.md](../CLAUDE.md), Models and Delegation).
- **Cache Lifetime:** Misses were 38% of Fable main-session cache writes, 14 of 23 after more than an hour idle (Feature flags). Fable subagents lost $48 of $106 in cache writes to the five-minute lifetime while tests ran, but a one-hour subagent lifetime writes at 1.6 times the price and comes out slightly worse, so it stays at five minutes.
- **Feature Flags:** `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` in the user settings turned off feature-flag fetching and auto-updates, so idle compaction, which compacts a conversation shortly before its one-hour cache expires, never ran:
  - 59 main-session misses after more than an hour idle rewrote 18.4M tokens.
  - No setting keeps the flags with telemetry off (`DISABLE_TELEMETRY` and `DO_NOT_TRACK` stop them too), so the user settings set only `DISABLE_ERROR_REPORTING` (user decision).
  - Claude Code 2.1.314 runs idle compaction for subscribers with telemetry off, so they now also set `DISABLE_TELEMETRY`, which leaves auto-updates on and gives up only flag-gated extras such as the advisor and Remote Control (user decision).
  - Idle compaction makes a miss cheaper, not absent: the 19 recorded compactions rebuilt 25–32k tokens at about $1.0–1.4 on Fable and $0.4–0.5 on Opus, plus re-reading lost files, so its 200k default threshold stays (user decision; at 100k it about breaks even).
  - A `/pause` ping only reads the cache, about $0.09 per hour at 340k on Fable, and keeps the full context, so `/pause` is the first choice for any planned break while the computer stays awake.
- **Third-Party Tools:** Of the surveyed skills and plugins, independent measurements put terse-output and tool-output compressors (Caveman, RTK) at a 1–3% bill change or a cost rise, within what the output-economy rule already gives, and orchestration frameworks duplicate `/package`; none is installed. Anthropic's `session-report` plugin measures cache efficiency per session. Mutation testing is the one gap the testers cannot measure themselves (whether an oracle catches an injected fault), so it is planned as SUP20 after C04 (user decision).

## 2026-11-01 Core Fast I/O

- **Fast I/O in Core:** The Library Checker big-integer drivers needed a private `00-bigio.hpp` (mmap'd stdin, AVX2 token scan, short-token kernels) to match the leaders, because the Contest profile kept `06-Miscellaneous/03-fastio.hpp` scalar and portable. The user moved the header to `01-Core/19-fastio.hpp` as a Core full type (19 in the Core order), absorbing planned row 17 (`MmapInput`, `SyscallOutput`) without a forwarding header, so one library reader and writer serve every driver and `00-bigio.hpp` is retired. The Linux calls stay behind `#ifdef __linux__` with an identical fread path ([03-cpp.md](03-cpp.md), Toolchain and Judges); per-case evidence in [23-fastio.md](../01-Core/Docs/23-fastio.md).
- **Split Tester under Integration:** The fast I/O tester compiles as six translation units; as one unit it needs 3.7 GB, beyond `02-integration.py`'s sanitizer budget for a Core tester (1664 MB, 180 s). The user chose a smoke subset for the one-unit build over changing the integration pass, since the tester's own full and stress runs build every part under ASan/UBSan ([23-fastio.md](../01-Core/Docs/23-fastio.md), Feature-to-Test Map).
- **POSIX Calls in Core Full Headers:** The exception in [03-cpp.md](03-cpp.md) (Toolchain and Judges) stays general: any Core full header may make the listed Linux calls on the conditions that already govern ISA kernels, a compile-time guard and a portable path with identical results, rather than naming the two headers that use them today (user decision). The list names every call they make, `munmap` and `fileno` included.

## 2026-11-03 Mutation Testing in /package

Replaced on 2026-12-11 by the coverage run (2026-12-11 Library and Plan Restructure, Coverage Replaces Mutation Testing).

- **Every Package Runs a Mutation Campaign:** SUP20's mewt campaign on `001-dsu.hpp` found three test gaps (10 mutants) a verified tester had missed, at about 5.4 s per mutant. The user extended it from that one header to every header a package adds or changes, Core full included, in `/package` between Tests and the independent review, where `@reviewer` re-checks each equivalent-mutant claim; `/finish` and `/merge-pr` only check that the record is current, since a campaign there would find gaps after the review. Planned as SUP21, which also measures the cost on large headers.
- **Campaign Scope:** SUP21's measurements put one mutant at about one tester run, mostly compilation:
  - 014-polynomial_algorithms (3,268 mutants) takes 29 s in quick mode, 64 s in full mode on the optimized build and 210 s on all builds.
  - 07-infint (26,200 mutants, 5,651 of high or medium severity) takes 136 s in quick mode.
  - The user chose three reductions over a severity-reduced set alone: every mutant escalates through quick mode, full optimized and full on all builds (only a mutant every stage misses survives, so nothing is lost); a header with a record is mutated only on the lines changed since the recorded blob; and a Core full header's whole-file campaign samples high and medium severity.
- **Later Passes:** A fix `/finish` makes after the review would otherwise leave its header's record stale with no campaign allowed, so the user made `/finish` the exception: it reruns the campaign on the lines its fixes changed and reviews the survivors with its fix diff. `/prune` and `/restyle` rerun it on their changed lines only where the header already holds a record; a header without one gets its first campaign from its next `/package`, so those mechanical passes never start a whole-file campaign, and `check --existing` lets such a header pass.
- **Campaign Bounds:** 2026-11-04, SUP21 `/finish`.
  - A whole-file campaign of 07-infint (high and medium, 5,651 mutants) was put at about 492 shard-hours and one of 014-polynomial_algorithms at up to 88 (410 and 72 after the review's corrections).
  - The user chose a seeded uniform sample of at most 500 mutants for every whole-file campaign (about 36 and 11 shard-hours; a fault class above about 0.6% of the mutants is hit with 95% probability), while diff-scoped campaigns stay complete.
  - Baselines are measured alone but mutants run on up to six shards, so a timeout counts only when it recurs with the mutant retested alone.
  - A kill at the per-mutant memory cap stays caught by rule.
  - One campaign runs per machine, because two would each budget the same free memory.
  - A `/package` call-site migration in another package's header keeps existing records only, as `/prune` does, so one migrated line never demands a whole-file campaign.
  - `/merge-pr` tells those runs apart by evidence ownership and by the subjects of the commits that changed each header (only `/prune` or `/restyle` commits), not by the package's status in master, which misjudged a re-audit and an unverified package's prune. mewt became a required `/setup-check` tool, since no package that changes a header can be verified without it.

## 2026-11-05 Mini-First, Completeness First, Extraction

The user decided each point after an audit of the include graph; SUP22, SUP23, C17, C18, C19, C20, MA53, MA54, GE51, GR76/MI35/ST41 implement them.

- **Priority by Profile:** Optimal-only rows left contestants without the simple algorithms they reach for, and those algorithms often existed only as tester oracles (the Bell triangle behind `bellTable`). Core full keeps optimality before completeness and a Core mini mirrors its full type; the Contest profile puts completeness first and admits a slower algorithm for a stated reason. Any other slower algorithm needs a recorded exception, as Schönhage–Strassen in InfInt now has ([01-principles.md](01-principles.md), Priority).
- **Minis First:** The user treats the full types' optimizations as beyond what contest code needs, yet no contest header included a mini:
  - 47 defaults named the full `mint`, and `minimumEnclosingCircle` copied all 3,416 lines of InfInt.
  - A mini is now the scalar counterpart of its full type (every operation and the whole domain, the same complexity, other minis allowed as dependencies), superseding the fewest-lines profile, the independently copyable modular minis of the Core migration and the 2026-10-31 decision that the InfIntMini omissions stand.
  - Dispatched backend variants count as internals the mini need not copy.
  - The short aliases `mint`, `iint` and `FPS` move to the minis.
  - A full type with no mini, no ISA code and no reduction backend (`Rational`) counts as a mini.
- **Core Type Parameters:** 79 of 133 public operations in the nine factorization-family headers reach Montgomery or Barrett, so `Compact` twins of every dependent would have added about 48 functions with duplicated bodies; one body with the Core type or reducer as a template parameter, defaulting to the mini or dependency-free code, keeps both speeds and retires the twins ([03-cpp.md](03-cpp.md), Toolchain and Judges).
- **Python:** `08-Python` stays a curated subset; a ported operation follows its C++ algorithm and the slower alternatives its C++ row keeps.
- **Extraction:** A header brings its whole include closure (`bellTable`: 5,403 lines in 12 headers). A libclang prototype keeping only the declarations a name reaches cut `bellTable` to 816 lines, which compiled warning-free on GCC 16 and 14 and matched the Bell triangle; libclang is accepted as the extractor's dependency (SUP22). Extraction supersedes the notebook substitutes of 2026-10-24 (`TESTED_MINIS` and the Compact-skippable includes). The expander bundles through it too, since a whole-header bundle already exceeds Codeforces' 64 KB source limit (`01-matrixproduct.expanded.cpp`, 68,329 bytes); oj-bundle stays selectable.
- **Rollout:** Rules first, then the extractor and its harness (SUP22), the completeness re-review (SUP23), mini parity (C17, C18, C19), the alias move on Fable (C20) and the mini-first retrofits of 20 verified headers (MA53, MA54, GE51, GR76/MI35/ST41), with `05-modint.hpp` leaving Core Basic. GR04/GR05/GR70, claimed before the change, is checked at `/merge-pr`.

## 2026-11-05 Shell Checks, Decision Provenance, Waiting List

The user asked for each after comparing a published Claude Code memory setup with the repository.

- **Shell Commands:** The archive guard and the validator watched only the edit tools, while most edits in an auto-mode session go through the shell; that session's edits never met the post-edit validator. `.claude/hooks/shell.py` compares git status, blob ids and HEAD before and after every command, so no spelling of a command escapes, and its random test caught an edit committed by the same command, which a status-only comparison misses.
- **Decision Provenance:** Recorded decisions bind and only the user changes them, yet any session can write a line saying the user decided. `/merge-pr` lists every decision line a pull request adds for the user to confirm, and a ledger line names its decider when it is not the user.
- **Waiting List:** `plan.py waiting` derives what waits on the user from git, gh and the skills' ledgers, so it cannot go stale as a hand-kept list would; the maintainer had read a contributor's draft as finished.
- **Rules out of Auto-memory:** Two rules learned from incidents lived only in one machine's Claude memory, unseen by a contributor's sessions: A/B cycle and instruction evidence for speed changes (C04, 2026-11-01 and 2026-11-02) and at most six heavy compiles (72 parallel InfInt builds exhausted the 31 GB host on 2026-11-01). Both moved to `05-testing.md`; a correction that changes how the project works now goes to its owning file (`CLAUDE.md`).

## 2026-11-06 Extraction Follow-Ups

The user decided each point during SUP22's `/finish`, after trying grab on contest code.

- **Library-Type Defaults:** `grab dijkstra` left out `Graph`: a deduced `template<class G>` names no type, so nothing reached it, and the same held in about 74 graph and geometry templates. Defaulting the parameter to the library struct (`G = Graph`, `P = point`) makes the name carry its type, lets the extraction probes instantiate the function, and leaves calls deducing as before; grab also infers a missing default from the members used, in case a new header omits one ([03-cpp.md](03-cpp.md), Toolchain and Judges).
- **`--into` Keeps Whole Roots:** Pruning a file's roots to the members it used made `--into` differ from `grab <names>` and broke as soon as the solution called one more member; whole is the default, `--min` keeps the pruned form, and bundles stay pruned for the judges' source limits ([`00-extraction.md`](<../96-Local Testing/Docs/00-extraction.md>), Contracts).
- **No `#define` in Library Headers:** Extraction copies declarations, never macros, so a header macro would vanish from an extraction silently ([03-cpp.md](03-cpp.md), Toolchain and Judges).
- **Extraction Checks per Package:** 2026-11-07. `grab bipartiteCheck` emitted `ShortestPathResult` from a header traversal does not include, and the harness that would have caught it ran only when grab changed; three reviews of the fix then found lookup forms no fixture held. A package that adds or changes a header now runs the harness on it, so a form grab mishandles fails with the package that brings it ([05-testing.md](05-testing.md), Extraction).
- **Concept Search:** Finding a header by what it does (`--find` over inventory operations and contracts) is a package of its own, SUP24, rather than part of SUP22's extractor.

## 2026-11-08 Test Speed

The user found the tests slow. Measurements showed that compiling, not running, takes most of the time: 81% of quick mode across the contest suites, with each build compiled again by the full run's pre-flight and by every rerun. Planned as SUP25, right after SUP23; none of its changes weakens a test.

- **Build Cache:** Every tester build compiles with `-c` through ccache, as the integration build has done since 2026-10-25, so an unchanged build compiles once. If the cache needs more than ccache's 5 GB default, the limit is raised to the measured need. On this machine the 5 GB stood full beside parallel worktrees and mutation campaigns, and the user set 30 GiB (user decision 2026-11-12), a machine setting outside the repository.
- **Pre-flight Kept, Quick Not Repeated:** The memory pre-flight stays. Since it is a complete quick run, the skills take its line as the quick run instead of running quick separately before full.
- **Quick Bound:** Each build's quick run takes at most 10 s alone, as "smoke subset, seconds" intended. Cheaper oracles with the same checks come first, then smaller quick inputs; full and stress stay unchanged.
- **Parallel Builds in Every Suite:** 2026-11-09, Replacing Core Only. A suite's builds compile and run up to three at once within its cap, since with compiles cached a single package's full run is the sum of its build runs. Stress stays one build at a time because its peaks are unmeasured.
- **Checked Build `-O1` outside Quick:** 2026-11-09, Replacing `-O0` Everywhere. With compiles cached, ten slow contest suites ran their checked builds in 155 s at `-O1` against 531 s at `-O0` (cold compiles 164 s against 76 s). Quick mode keeps `-O0`, so every pre-flight still runs each suite unoptimized; the user chose this over `-O1` in every mode.
- **Existing Tests Included:** SUP25 also fixes the existing testers and runners of other packages, verified ones included. Each change is recorded in the owning header's evidence, and a tester whose owning package is live is changed only after that package lands.

## 2026-11-08 One API by Context, Operation Names, Source Keys

The SUP23 omission sweep (SUP23) adopted wrappers and compositions that One API per operation would have removed. The user widened the rule instead of dropping them, and asked that names and source keys stay consistent across packages run separately.

- **One Form per Context:** An operation has one form per context:
  - A type's members, a row's family, or a named family inside a row.
  - Another form in the same context and a second implementation are still removed.
  - A wrapper offering an operation in another context, and a composition any source names as a task (one-problem tricks included), are operations.
  - Each calls what it wraps.
  - Copying its code needs a case-by-case reason, such as cutting a dependency, recorded in the folder notes.
  - A standalone one-problem algorithm that a catalog names is an Esoteric operation ([01-principles.md](01-principles.md), Completeness; [03-cpp.md](03-cpp.md), One API per Operation).
- **Retroactive, Guarded:** SUP26 re-reviews three groups: the pending `duplicates.md` items, the removals of the 25 `/prune` runs, and every omission recorded before 2026-11-08. An item returns only if the new rule keeps it, a current catalog, judge problem or text names it, and it comes back as a call to its owner under a library-style name. `OLD` and legacy code alone never bring an item back, so legacy names do not return through the wider rule.
- **Operation Names:** The vocabulary of established names and variant suffixes is written now ([02-structure.md](02-structure.md), Operation Names). Existing names that break it change only in SUP27's scoped renames.
- **Name Collisions:** `03-consistency.py` fails when a type name appears in two rows, or when another row reuses a name from `01-template.hpp`. A free function in two rows is listed in `name_collisions`, since its overloads must take different argument types. These clashes were fixed now:
  - Mathematics 62 `Interval` became `RealInterval`, because Miscellaneous 09 owns `Interval`.
  - Mathematics 35 `lll` and its variants became `lllReduce`, `lllReduceExact` and `lllReduceWithRemoval`, because the template defines `lll` as `__int128`.
  - Graphs 84 dropped its copy of Data Structures 39 `StaticTopTree`.
  - Mathematics 25 dropped its copy of Miscellaneous 08 `mex`.
  - Mathematics 23 owns the matrix-tree counts, and Graphs 53 dropped `countSpanningTrees`, `countArborescences`, `countSpanningForests` and `countEulerianCircuits`.
- **Held until SUP26 (`/finish SUP23`):** The `duplicates.md` package sections were written under the old rule, so `/prune` and `/package` apply none of their `remove` or `ask` items until SUP26 has re-classified them. Labelled and unlabelled constructions are separate contexts. The brace and type-header checks stay keyed on a verified row and package: the 29 reopened packages re-run them when they are verified again, and their verified rows are unchanged until then.
- **Keys and Members (`/finish SUP23`):** A row without an evidence link carries source keys or `legacy:` paths.
  - A `partial` row reopened from verified keeps its provenance in its evidence document, so the 49 rows the sweep reopened need none, and `03-consistency.py` fails on a keyless row (user decision 2026-12-19, SUP23 Limits recheck, replacing the `unsourced_rows` report of 2026-11-08; no row was keyless then).
  - A struct member may reuse a name from `01-template.hpp` (`AddChminChmax::chmin`): it collides at no namespace scope.
  - Data Structures rows 05 and 06 list their braced-list builds as `ctor (initializer_list)`, as rows 02 and 03 do, with no code change.
- **One Source Key List:** Status cells take their keys from one library list ([09-sources.md](09-sources.md), Source Keys), which the validator enforces. Each folder's own spellings (YC, CPALG, OIW, MASPYPY and the others) were rewritten mechanically.

## 2026-11-09 `/merge-pr` Gates

The SUP23 sweep reopened 19 packages and left 32 verified rows that `plan.py doctor` reports, so every `/merge-pr` landing refused.

- **Doctor Compared with master:** The `plan doctor` gate fails only on a problem master's own doctor does not report under the same package heading. `plan.py` and its rule stay as they were, because exempting reopened packages would also hide a row marked verified too early. Doctor stays red on master until those packages finish.
- **mewt in the Sandbox:** The sandbox binds the directory of the mewt that `PATH` links to, read-only, so a `/merge-pr` fix can rerun a campaign through `merge_pr.py run`.
- **Docs-Only Re-gate:** replaced on 2026-12-22, Merge Gates beside Landings. A commit that changes only evidence documents keeps the suites and integration that passed over the same master and reruns the gates that read those documents. `M land` still needs gates on the current head: accepting any head with unchanged code would land a broken record or inventory row unchecked.

## 2026-11-10 SUP26 Re-review

- **One-Problem Compositions:** A one-problem item that only composes a row's own operations stays in that row (`02-structure.md`, Tiers and Core Order): moving it to an Esoteric header would make that header include the row only to call it, splitting one family over two tiers. A standalone one-problem algorithm still goes to Esoteric (user decision 2026-11-10).
- **Members and Flags:** A member beside a free function is another context (the 2026-11-08 reading), so the sweep keeps such pairs as wrappers; flags that choose between operations get one ruling, not one per header (user decisions 2026-11-10, `23-Sweep Ledgers/duplicates.md`, Rulings).

## 2026-11-10 SUP27 Operation Renames

- **Variant Word Last:** A leading or inner `offline`, `online`, `dense`, `sparse` or `weighted` moves to the end wherever the rest of the name is itself an operation, in every row and in code (`lcaOffline`, `fpsExpOnline`, `bfsDense`, `minimumEnclosingCircleWeighted`); a phrase that is the catalog name stays whole (`sparseSuffixArray`, `exactCover`, `onlineOfflineDp`, `offlineSweep`, `weightedIntervalSchedule`, `weightedMatroidIntersection`, `weightedAncestor`, `weightedEditDistance`, `weightedGirth`, `weightedReservoirSample`). `Weighted` joins the suffix vocabulary ([02-structure.md](02-structure.md), Operation Names).
- **Trial Stays:** `Trial` is trial division's short name, so `phiTrial`, `isPrimeTrial`, `factorizeTrial` and the Python mirrors keep it.
- **kthAncestor:** `LCA::getKthAncestor` merged into `kthAncestor`: renaming it would give an ambiguous overload, and its only extra, the identity for negative `k`, is a violated precondition. This overrides the GR03/GR26 keep in `23-Sweep Ledgers/duplicates.md`.
- **Python Mirrors (`/finish SUP27`):** All 61 `08-Python` rows were audited against the C++ inventories.
  - A Python operation, type or member with a C++ counterpart takes its exact name and contract, acronym casing and DSU members (`findSet`, `uniteSets`, `isSameSet`) included, since one name then works in both languages and in `grab --find`.
  - Where C++ has two algorithms, Python takes the Contest default's name (`tarjanScc`, `primSparse`).
  - Forms that C++ holds in one operation fold into it: `_35` becomes `eulerianTrail`, and `_21`'s GF(2) functions become a `BitMatrix` with Core's members.
  - `_56` keeps `countRange` and drops `rangeFreq`, correcting `duplicates.md` ([04-python.md](04-python.md), Style).
  - The `/finish` review's gaps were applied by the same rule (Claude, under the user's decision): the remaining C++ spellings (`PrimeCombinatorics`, `BinomialPrimePower`, `Mo`, `prefixBorders`, `Trie::search`, `BipartiteMatching`, `DigitDP::count`), the free `maximumWeightClosure`, `crt` taking noncoprime moduli, and no Python-only second form (`_25` free `numberOfSubstrings`, `_56` `BitVector`, `_18` `ParityDSU::isSameSet`), and free functions where C++ has them (`_15` `BoundedFlow`, `_04` `ballotExact`), classes where C++ has them (`PrefixSum`, `DifferenceArray`).
  - Since a mirrored type now sits in a C++ row and a module, [02-structure.md](02-structure.md) (Operation Names) holds each Python type to one module and `03-consistency.py` checks it.
  - A qualifier naming the C++ algorithm or the common abbreviation (`flow (Dinic)`, `(LIS)`, `combiNR (binomial)`) keeps the old Python names findable, since modules have no evidence documents for alias lines ([04-python.md](04-python.md), Style).
- **Search Floor (`/finish SUP27`):** Rows that SUP23 and SUP26 added outranked four `simple` corpus queries. Alias lines restored the floor without a retune, as [00-search.md](../96-Local%20Testing/Docs/00-search.md) (When to retune) prescribes.
- **Clashes:** The planned Shewchuk predicate `incircle` became `sideOfOrientedCircle` (CGAL's name); Strings row 27 `primitiveRoot` became `wordRoot`; Strings `isSquareFree` stays (another argument type, the same meaning) and Python `_14` mirrors Mathematics `isSquarefree`.

## 2026-11-11 Harness Guard (SUP28)

- **Model Guard:** Reports of server-side Claude Code experiments, and a cached slot that mapped `claude-opus-5-5` to `claude-opus-4-8`, made the served model something to check rather than assume.
  - A reply from a model other than the chosen one is rejected, because work done by an unchosen model would land as if reviewed under the brief's model rule.
  - The guard can refuse only tool calls, since a text reply is already shown, so it stops the turn at the first call it sees and warns at Stop and at the next prompt.
  - Request-setting deviations only warn: effort and token settings vary legitimately per turn, skill and subagent, and a false refusal would block work.
  - The allowed set is the files that already name models (`packages.json`, agent and skill front matter) plus `.claude/harness.json`, so a model change edits the same files as before.
  - `harness.json` entries are exact ids so that Bedrock and Vertex ids can be allowed.
  - The rule is in [CLAUDE.md](../CLAUDE.md), Models and Delegation; evidence and limits in [00-harness-audit.md](13-Plan/Docs/00-harness-audit.md).
- **Experiment Record:** The experiment id goes into each package's evidence and the `finish-log.tsv` landings, so rework can be compared across experiments. Old log rows stay byte-identical because the file merges with `merge=union`; their backfilled ids live in the evidence.

## 2026-11-11 Fable 5.2

- **Core Model:** Claude Fable 5.2 (released 2026-11-09; Claude Code 2.1.321 or later) replaces Fable 5.1 for Core full work at `high`, with `xhigh` kept for the four Core XL packages (C04, C07, C13, C11); `@reviewer` on Core full packages and `@speedscout` follow, and the Opus packages are unchanged (user decision).
  - Anthropic starts Fable 5.2 at `high` and keeps `xhigh` for the hardest long-running coding where a gain is measured.
  - On FrontierCode 2.0, Fable 5.2 scored 45.3% at `high` and 49.1% at `xhigh`, against 32.4% for Fable 5.1 at `xhigh`.
  - On a SWE-bench Pro subset it scored 94.6% at `low`, against 92.4% for Fable 5.1 at its default.
  - It costs $8 and $40 per million input and output tokens, against $10 and $50.
  - The 2026-10-31 question of Core on Opus with Fable consults stays open, measured by `finish-log.tsv`.
- **Speed-Sweep Effort:** `/speed-sweep` and `@speedscout` run at `high` for every Core full package, the XL ones included: the sweep ranks, times and reads leaders' code, which Anthropic places at `high`, and every finding is a `/package` stage that runs at the package's effort and is measured again by `verify`. A gap a targeted stage did not close and the recorded causes no longer explain reruns `@speedscout` at `xhigh` for that problem, since rerunning only the failures at a higher effort cost less than raising every run in Anthropic's measurements (user decision).
- **Model Picker:** On a subscription, the `/model` picker's Fable row is an option the server sends at startup, cached in `~/.claude.json` (`additionalModelOptionsCache`). On 2026-11-10 that row still selected `claude-fable-5-1[1m]`, while the `fable` alias resolved to `claude-fable-5-2` (a `claude -p --model fable` call on 2026-11-11). The guard refuses Fable 5.1, so a session started from that row stops at its first tool call; `/model fable` or the `core-session` preset selects Fable 5.2. By 2026-11-22 the row selected `claude-fable-5-2[1m]` too.

## 2026-11-12 Run Speed

- **Outward Calls Warn:** In this clone's transcripts every flag before an outward call was a WebFetch answer quoting Claude's own request or WebFetch's template sentence, and each ask stopped a `@researcher` until the user answered. An outward call after a flag therefore passes this check, with a warning to the user and an entry in the session record, `outward N` in the status line and an `outward` audit sighting, so a real injection stays visible after the fact (user decision; [00-harness-audit.md](13-Plan/Docs/00-harness-audit.md), Context Integrity).
- **Self-Quotes:** A WebFetch answer that only quotes back what Claude or WebFetch wrote carries nothing new, so its quote is neither flagged nor escaped, while any other content keeps the flag (user decision; [00-harness-audit.md](13-Plan/Docs/00-harness-audit.md), Context Integrity).
- **Campaign Cache:** A mutant's objects are reused only inside its own campaign, yet they went into the shared ccache beside the suites' objects, which stood full. Each campaign now has its own cache, on disk under `~/.cache/cp-mutation` and named by its workdir, since a workdir often lies on tmpfs, where a Core campaign's objects would hold memory; it keeps the hits between the campaign's stages, retests and shards and on a resume, and costs a later campaign in a new workdir its warm start (user decision; [00-mutation.md](../96-Local%20Testing/Docs/00-mutation.md)).
- **Validator Speed:** `03-consistency.py` runs after every batch of edits: it now derives each Markdown file's path once instead of once per line, and lints scripts through a cache keyed by each script's SHA-256 rather than its file time, which a checkout or a copy keeping times could leave stale (user decision; [00-contribution.md](13-Plan/Docs/00-contribution.md), Lint).
- **Validator per Batch:** Each edit to a Markdown, header, module or plan file ran the whole validator (5.4–6.0 s on 2026-11-12), so a batch of such edits ran it once per edit, although Claude reads the results only after the batch and every run before the last reports a state the next edit changes.
  - 293 such edits of the six days before came in 156 batches.
  - A `PostToolBatch` hook now runs it once per batch, in subagents too (checked live on Claude Code 2.1.322), and says so in the context when its input carries no list of the batch's calls, so a client that renames the field cannot stop the validator unnoticed; `shell.py` still runs it after each shell command that changes such a file (user decision; [consistency.py](../.claude/hooks/consistency.py)).
- **Campaign Stages Unchanged:** A precompiled template would save at most 15% of a tester compile, and an `-O1` quick stage at most about 22% of a campaign while a kill there would come from a build the suite does not run.
  - The last stage held 27–78% of the recorded campaigns' time, each survivor's test being the full suite on two builds, and in one campaign its shards' last recorded tests ended between 1,164 and 2,328 s into it, so whether the fixed split of mutants leaves shards idle is diagnosed from the next campaign before any stage changes (user decision; [00-mutation.md](../96-Local%20Testing/Docs/00-mutation.md), Campaign Cost; Limits and Handoffs).
- **Cache Warning:** The shared cache stood full at ccache's default limit unnoticed, while a full cache evicts the objects parallel sessions and reruns would hit, so `/setup-check` warns once it holds 90% of its limit and names `ccache -M`, without an install line (user decision; [setup_check.py](../.claude/skills/setup-check/setup_check.py)).
- **One Session Tests at a Time:** Under the load of 11–14 that concurrent test runs left on 2026-11-12, CPU times grew about 2.5×; one mutation campaign per machine was already the rule, so the testing and mutation steps are now one session at a time too (user decision). Superseded 2026-11-26: sessions test in parallel and only timing runs alone (Final Process Change, below).
- **Sample Kept:** The 500-mutant sample stays: a campaign's cost is mostly its mutants' tests, and 250 mutants would halve it but let a fault class of up to about 1.2% of the mutants escape, against 0.6% (rule of three) (user decision). Superseded 2026-11-20 by the 250-mutant severity shares (below).

## 2026-11-12 Mutants past a Violated Precondition (MA01/MA02)

- **NDEBUG-Only Mutants:** A mutant that differs from the header only when `NDEBUG` removes an assertion the caller violates, and still ends within the operation's bound, is equivalent: `03-cpp.md` asks only for a bounded run there, and no test may give an `NDEBUG` build such an input (`05-testing.md`, Memory Safety), so the difference is unobservable within the contract. One that leaves the bound there (`COS 616`, `COS 711`, `COS 756`, `COS 1209` of `002-search_algorithms.hpp`) stays a recorded survivor.

## 2026-11-13 Fable Prompting

- **Core Stays on Fable 5.2:** Anthropic's launch page puts Fable 5.2 at `high` level with Opus 5.5 at `max` on FrontierCode 2.0 (45.3% against 45.5%) for about half the cost per task, and ahead on FrontierSWE v2 (69.9% against 62.3%); independent tests of routine coding find the two even. In this clone's transcripts Opus 5.5 thought 415 tokens per main-session call on average at `high` and 855 at `xhigh`, against 2,096 for Fable 5.1 at `xhigh`. So Core full packages, the re-pass of the verified ones included, stay on Fable 5.2 at the package's effort (user decision).
- **No Opus Nerf Here:** Of 17,312 Opus 5.5 main-session calls, all but three 4-token calls ran at `high` or `xhigh`, none at Claude Code's `medium` default for Opus 5.5. Thinking per call at `high` stayed flat by week (means 387–468 tokens, weeks 43–46) and showed no trend across Claude Code 2.1.294–2.1.323 (means 246–528 by version).
- **Fable Working Rules:** Anthropic's Fable 5.2 guidance names, among the behaviors a prompt changes, that it extends the existing structure and reports nearby problems unless told it owns the code, ends long tasks early, follows carried caution rules closely enough to hold routine steps, delegates readily where prompts invite it, and writes dense reports.
  - CLAUDE.md (Models and Delegation) now gives Fable main sessions package ownership within the contract in the skills that edit code (scoped so that `/speed-sweep` and read-only prompts keep their edit scope, which a scope rule elsewhere would not cancel), a finishing rule that keeps the skills' own stops, the steps that need no approval, a subagent limit and a report style (user decision).
  - The agent files and skills hold none of the lines the guidance says to remove (instructions to think less, a token budget shown to the model, "treat that answer as done").
  - Anthropic measured the ownership line at about 1.7–1.8× the output tokens, with occasional behavior changes and unrequested tests or documents, which `@reviewer` and the diff review catch.

## 2026-11-13 Native Build for Contracted Floating Point (MA01/MA02)

- **`-march=native`:** AtCoder compiles with `-march=native`, so GCC contracts `std::lerp` into FMA and some splits round once: Brent's golden start moves by a few ulps, and ternary search's first split lands on `l` at negative binade edges. No build of the suite saw that, and a mutant that differs only there survived. A contest suite whose results depend on contraction now adds an optimized native build (`native=True`), and the mutation campaign runs it among its full-mode builds.

## 2026-11-14 Runtime-Only Mutants (MA01/MA02)

- **Runtime Only:** A mutant can leave every result and state identical, raise the work past the operation's stated bound, and still stay under the mutation timeout (three times the stage baseline). No test can kill it, since `05-testing.md` forbids fixed timing gates across machines. Two sieve mutants show it:
  - one keeps composite base primes in Eratosthenes, giving `n log n` marking work, 1.22 to 1.44 times the loop work and 1.29 to 1.53 times the cycles at `10^6` to `10^8`;
  - one turns the linear sieve's `break` into `continue`, giving `n log log n` work, 2.30 to 2.57 times the inner iterations and 1.94 to 2.92 times the cycles at `10^6` to `10^8`.

  The bound is part of the contract, so such a mutant is not equivalent. The user accepted recording it as runtime only, with its work argument and measured ratio (user decision 2026-11-14).

## 2026-11-15 Judge Submissions (SUP03)

- **Who Submits:** Claude never submits to an online judge. The maintainer submits by hand or with `97-Online Testing/04-submit.py`, which `.claude/hooks/shell.py` refuses in Claude's shell. The rule lives in `01-principles.md` (Scope Discipline) and `06-online.md`.
- **Why a Script:** Copying bundles into the judge's form by hand is slow and the acceptance records were written afterwards. Library Checker's REST API accepts `POST /submit` with a Firebase ID token (anonymous without one), so the script logs in once with email and password (never stored), keeps only the refresh token outside the repository, refuses anonymous submissions, and writes each AC into the source's Status line itself. The libraries whose "verified" badges are often cited run online-judge-verify-helper, which regenerates the tests locally in CI and never submits; `07-judge.py reproduce` is that check here.
- **Owner:** SUP03, which owns `97-Online Testing` and its acceptance records, rather than a new package.
- **Grader Problems:** `07-judge.py` refuses only a problem without `sol/correct.cpp`, since Library Checker accepts stdin solutions beside function submissions (`96-Local Testing/Docs/00-judge.md`).

## 2026-11-16 Leftover Processes

- **Incident:** A GE02 scratch driver kept one core busy for 35 hours after its session ended, and killed test runs had left 2.4 GB of stale temporaries in `/tmp`, which is RAM on the maintainer's machine. The user asked for a cleanup at the end of `/package` and `/finish` that catches everything.
- **Prevention First:** A memory-capped scope now ends with its supervisor however the supervisor dies (`05-testing.md`, Memory Safety), which closes the leak at its source.
- **Cleanup:** `/reap` identifies a leftover by `CLAUDE_PID`, which Claude Code puts into every process a session starts, so ownership survives reparenting:
  - It ends this project's processes whose session ended, and with `--own` the finishing session's own background shells and reparented processes.
  - A session of Claude Code's background service, whose process is named after its version file and not `claude`, counts as live (user decision 2026-12-22: `/reap` had twice ended the running checks of one).
  - It never ends another live session's processes, only reports them, nor anything started outside Claude Code or detached by design (`CP_REAP_KEEP=1`: the harness audit scan, the notification click helper).
  - It deletes test temporaries no live process can own.
  - `/package` (step 12) and `/finish` (step 8) run it last.
  - Note of 2026-12-26: the notification click helper no longer carries `CP_REAP_KEEP`, so `/reap --own` ends it, and `/package` now has a step 13 after `/reap`.
- **Scratchpads:** user decisions 2026-11-16, same day.
  - `/package` and `/finish` also delete the scratchpads of this project's ended sessions (`--scratchpads`).
  - A session counts as ended only when no live signal names it (the `~/.claude/sessions` registry, a `claude` process's open files, its processes' environment), no process uses its directory and no `/pause` handoff or `/finish` ledger names it.
  - It must also be idle for 24 hours, transcript included, so a crashed session about to be resumed keeps its files.
  - `claude --resume` works without its scratchpad.
  - Loose files beside the scratch roots, which no session owns, stay.
  - So scratch belongs in the session scratchpad, never loose in `/tmp` (`CLAUDE.md`, Output economy), and the loose files of earlier sessions (310 items, 40 MB) were deleted once by hand.
- **Only Reported:** user decisions 2026-11-16. A process without `CLAUDE_PID` (one started with a scrubbed environment, or by hand) and another project's leftovers, since neither proves this project's ended session owns it.
- **Project Boundary:** A path counts as this project's only when it equals or lies under the checkout or a scratch root, so a sibling checkout whose name starts with this one's is another project.

## 2026-11-16 Other Agents

- **Entry Point:** `AGENTS.md` stays a short adapter of `CLAUDE.md`, so rule changes reach other agents without a copy: it names a replacement for each Claude Code feature the workflow relies on (skill placeholders, subagents, questions, compaction and `/pause` handoffs, worktrees, the scratchpad) and the steps that do not apply outside it.
- **Commit Hook:** user decision 2026-11-16. The path rules, the template check and the validator were enforced only by Claude Code's hooks, so another agent or a person could commit what Claude cannot. The git pre-commit hook (`shell.py commit`) enforces them for everyone at commit time. `core.hooksPath` names the main checkout's absolute `.claude/githooks`, since a relative path would run a `/merge-pr` worktree's own, untrusted copy; there the hook applies only the path rules, and the sandboxed gates run the rest. Pushing and submitting stay unenforced outside Claude Code, since a pre-push hook would also stop the user.
- **Model Guard Self-Test:** user decision 2026-11-16. `harness.py --selftest` keeps failing without a Claude Code session id, so a Claude session that loses it never passes as checked; `AGENTS.md` tells other agents to skip it.
- **Models for Other Tools:** user decision 2026-11-16. Where `CLAUDE.md` names Fable, another tool uses its strongest model and Fable's session rules; where it names Opus, its strongest general model; effort levels map to its reasoning setting.
- **`.agents/skills`:** user decision 2026-11-16. Not linked to `.claude/skills`: tools that read it may run a skill on their own although every skill here runs only when the user types it, and they would not run its `!` lines.
- **Commit Hook Limits:** user decisions 2026-11-16, same day. The hook also refuses a staged Markdown, header or plan file that differs from its working copy, since the validator reads the working tree:
  - An agent that fixes a refused file without staging it again would otherwise commit the broken version.
  - The CI workflow reruns the path rules over each push and the template check and validator on the pushed tree, catching `--no-verify` and clones without the hook after the fact.
  - Branch protection that requires it is the user's setting on GitHub.
  - The package brief ends with a warning while a clone has the hook off.
  - A terminal-only confirmation for `git push` and `04-submit.py` was declined.
- **Absent Archive Artifacts:** user decision 2026-11-16. The validator crashed in any fresh clone that is not a linked worktree, since it required git-ignored archive binaries only the maintainer's checkout holds, so neither CI nor a contributor's clone could pass it. Only the maintainer's main checkout (`compprog.role` maintainer) still requires them, which keeps the check that those local binaries survive; a missing one there is an error, not a crash (`05-testing.md`, Layout and Modes).

## 2026-11-17 Core Full Sweep (C03/C16)

Decisions of 2026-11-17 to 2026-11-19, most from C03/C16's optimization sweep; each bullet carries its date.

- **No Undecided Optimization in Core Full:** user decision 2026-11-17. C03/C16's optimization check listed four candidates as `not tried` without a reason, and its speed stage added two as unmeasured:
  - The check's prompt asked only for the candidates it chose to prototype, and the stage took its brief (the kept candidates) as its whole scope, so nothing made either session finish the list.
  - A Core full header now keeps one table of candidates per operation in its evidence, each adopted or rejected on a measurement or on an argument no measurement can overturn, and a loss a stage leaves is a candidate as well (`01-principles.md`, Profiles; `05-testing.md`, Benchmarks).
  - `/finish` lists undecided wording and a missing table in its Facts and measures such a candidate without asking.
  - `@reviewer` reports one as a finding.
- **Scratchpad Copies:** user decision 2026-11-17. A reviewer copied the working tree into its scratchpad to apply mutants; the tree's git-ignored judge cache is 19 GB and the scratchpad was RAM-backed, so the session was killed out of memory. Every agent copies only the files a check needs, as many as it needs, which costs a review nothing (`CLAUDE.md`, Output economy).
- **Inline Assembly and Confirmed Trade-Offs:** user decisions 2026-11-17, C03. `DynModInt64`'s reciprocal step lost 3 to 4% because GCC spills a 128-bit product to the stack; one x86-64 `mulq` statement removes the spill, so inline assembly is allowed in Core full under the limits in `03-cpp.md` (Toolchain and Judges). A select in place of a branch wins on unpredictable data and loses a few percent on predictable data, so neither form removes every loss: such a loss stays only as a recorded trade-off (`05-testing.md`, Benchmarks); the first two, which the user confirmed, are unary minus and the dynamic `--` (`01-Core/Docs/05-modint.md`).
- **Mixed Rows, Compilers, CPUs and Sweep Rules:** user decisions 2026-11-17, C03/C16. The modint sweep showed where the benchmark rules left judgment open; `05-testing.md` (Benchmarks) now holds each rule.
  - Mixed rows: judge tests are often adversarial, so the bounded worst case counts before the average, and a loss the library can dispatch around is not a trade-off at all. Asking on every mixed row stalls a sweep, so the user is asked only on a toss-up or a headline row and sees every recorded trade-off at `/finish`.
  - Compilers: every comparison had run on GCC 16, which no target judge runs, and one apparent win existed only through GCC 16's vectorizer and lost 17 to 51% under GCC 14. The judges' newest GCC decides; the floor and the local compiler gate the finished header for the cost of one more comparison per package, where timing every candidate on three compilers would triple each batch.
  - CPUs: thresholds are tuned on one Intel laptop and the judges run other CPUs. A fastest form on every CPU cannot be measured here, so a win in instructions, mispredicts or chain steps counts as portable and a cycle-only win needs the Zen models of `llvm-mca`, which model neither branches nor caches.
  - Sweep rules:
    - Each closes a gap this sweep met.
    - Rows for a worst-case modulus, mixed signs, one call per modulus and dependent chains were added mid-run (matrix first).
    - The 64-bit `batchInv` gap showed only as 12.5 expected against 18 to 24 measured cycles per element (budget).
    - A redundant zero-extension, a jump the compiler turned into a select, a `pow` no longer inlined and the jump in Montgomery's reduction came only from reading compiled code (generated code).
    - The fastest judge submissions were optional (judge leaders).
    - Nothing said when a sweep is over (stop).
    - A later change to Barrett or Montgomery silently outdates the rows of every header above them (order, stale evidence).
    - Cache-level sizes matter from Poly on: modint never leaves the first cache level.
  - Core full headers verified before the rule stay verified for correctness; `plan.py waiting` lists each as optimization sweep pending until its evidence holds the candidates table, which the validator then enforces. Downgrading every earlier package at once would hide which correctness claims still hold. `01-template.hpp` and `02-debug.hpp` never get a sweep: they are boilerplate, not algorithms, and the user holds them to correctness and ordinary efficiency only.
  - Process: a mutant's test stops at the first failing build, since 16 builds cost 201 CPU-seconds and the tests 1.5 seconds; `/finish` reuses `/package`'s full review when the files are unchanged since it ran; and the whole-file campaign's skipped low-severity mutants, which left arithmetic and comparison operators unmutated, are run once on the whole file, unsampled, when the sweep ends.
- **Final Set, Argument Rejections, Native Gate, Minis after a Sweep:** user decisions 2026-11-18, C03/C16.
  - Re-measuring on GCC 15 the rejections C03/C16 had recorded on GCC 16 showed four of them winning rows, and a rejection made on a predicted cost (addition chains) was wrong in part.
  - A verdict therefore names its compiler, an unmeasured rejection is limited to three arguments and listed at `/finish`, and each adopted piece is timed once more removed alone from the final set: candidates are timed one at a time against a base, so two wins can overlap.
  - AtCoder compiles with `-march=native`, which no comparison build used, so the finished header's gate has one.
  - Contest code defaults to the minis, and each scalar win costs a mini lines, so the user picks which it takes (superseded 2026-11-26: a mini takes every scalar win, Final Process Change below).
  - The C++ path beside inline assembly runs only in constant evaluation on x86-64, so it is tested there.
  - A lookup table of several kilobytes wins a hot loop and can lose a sporadic call, hence its evicting row (`05-testing.md`, Coverage and Benchmarks).
- **Core XL Effort:** user decision 2026-11-18. The four Core XL packages (C04, C07, C13, C11) launch at `high` like every other Core full package, and `xhigh` only reruns a stage that failed at `high`:
  - A review that fails twice, or a speed gap a stage did not close.
  - This is the escalation `/speed-sweep` already uses, for the reason recorded there (rerunning the failures at a higher effort costs less than raising every run), and what a Core full header now owes is measured, not reasoned: every candidate is decided by an A/B run (`05-testing.md`, Benchmarks), which effort does not replace.
  - `plan.py` prints one launch command per preset, whatever the package size.
- **Sources That Cannot Be Opened:** user decision 2026-11-18. During C03/C16 two papers failed to download; one was cited from memory until the review found it, and the other reached the session only because the user fetched it unasked. Reading a source is part of correctness, so a session now asks for the file instead of working around it, and `95-Resources/00-Inbox/` is the one place it looks (`01-principles.md`, Evidence).
- **Clean Headers after a Sweep:** user decision 2026-11-18. C03/C16's measurement prototype reached 2,000 lines of `#if` switches, and nothing but habit kept such a file out of the library. The validator now rejects a conditional on anything but a compiler or platform macro and the `long` spellings that are 32-bit on Codeforces, and a sweep ends with a cleanup pass proven by equal checksums and instruction counts (`03-cpp.md`, Headers; `05-testing.md`, Benchmarks). A line-cost column for each adopted candidate was declined: in Core full, speed outranks brevity (`01-principles.md`, Priority).
- **Skylake among the Modeled CPUs:** user decision 2026-11-19. Hardware division won C03/C16's local counters on large 64-bit moduli and the Zen models were neutral, but the Skylake model, the class of the CPU reported for Codeforces, put it at 80 cycles a step against the reciprocal's 31. A cycle-only win is now modeled there too, and a modeled loss counts in the comparison of worst cases (`05-testing.md`, Benchmarks).
- **A Sample of the Low-Severity Mutants:** user decision 2026-11-19. The rule of 2026-11-17 ran every low-severity mutant of a Core full header after its sweep; on `05-modint.hpp` that is 3,936 mutants, more than a day on the reference machine. A seeded sample of 250 keeps the arithmetic and comparison operators under test at a cost one sitting can bear. Superseded 2026-11-20 by one sample rule for every header (below).

## 2026-11-19 Harness Review

- **Review:** user request 2026-11-19. The harness was compared with pstack (ahmedbenaw/pstack, d478a0d), firstmate (kunchenguid/firstmate, 427056c), about 20 other public kits and that day's Claude Code docs. The user decided every item found; those adopted form SUP32–SUP34, whose focus texts give each item's reason.
- **Transcripts Kept a Year:** user decision 2026-11-19, applied that day. `cleanupPeriodDays: 365` in the user settings: at the default of 30 days the October sessions this log measures were already deleted. It is a per-user setting outside the repository.
- **A Push Guard inside Claude Code:** user decision 2026-11-19. The 2026-11-16 decision (Other Agents) left pushing and submitting unenforced outside Claude Code, since a pre-push hook would also stop the user. SUP32's pre-push hook and `04-submit.py` guard refuse only in Claude Code's shells, keyed on its environment, so they leave the user's own pushes alone and close two forms `shell.py` lets through (`sh -c "git push"`, `g=git; $g push`).
- **Declined:** user decisions 2026-11-19.
  - An OS sandbox, since `shell.py` and the commit hook already enforce the path rules and a sandbox needs exclusions for judge downloads, mewt, ccache and the memory-cap scopes.
  - A Stop gate on "done" claims, since verified status already needs evidence and a review.
  - oh-my-claudecode's selective compaction, which puts third-party code in the compaction path.
  - `includeGitInstructions` off, which would drop the git status snapshot.
  - `maxTurns` on the agents, since a cut review is worse than a long one.
  - A cross-model reviewer until `finish-log.tsv` measures review yield.
  - The advisor and the third-party tools rejected on 2026-10-31 stay rejected.
  - The one-hour cache lifetime, rejected for all subagents at once, is priced again for @reviewer alone (SUP34).

## 2026-11-20 Mutation Sample (C03/C16 `/finish`)

- **One Sample Rule:** A mutant costs one compile of the tester before any test runs:
  - On `05-modint.hpp` 7 to 42 s for each of 16 builds, 333 CPU-seconds for all of them, against under a second of run time.
  - The Core full rule of the time (500 high and medium mutants, then 250 low) made that header's campaign the longest step of its package, and the user found it kept packages from finishing.
  - The user asked for 250 mutants with priority by severity, as a general rule.
  - Strict priority would never draw a low mutant from a large header, and the low class holds the arithmetic and comparison operators, so the rule became shares: 125 high, 75 medium, 50 low, an unfilled share passing on.
  - Cost of the smaller sample: 250 mutants find a test gap that 1% of the mutants would reveal with 92% probability and one of 0.5% with 71% (750: 99.9% and 98%).
  - Diff-scoped campaigns stay complete (`05-testing.md`, Mutation Testing).
  - Superseded 2026-11-26 by the sample of 50 (below).

## 2026-11-21 Empty Assembly Barrier and Wrapped Lists (C03/C16 `/finish`)

- **An Empty-Template Barrier Is Not Inline Assembly in the Rule's Sense:** user decision 2026-11-21. `05-modint.hpp`'s reader keeps a pointer in a register with `__asm__("" : "+r"(q))` so that GCC emits a jump instead of a select. The review read the inline-assembly rule of 2026-11-17 as asking for an architecture guard and a second C++ path there. The statement holds no instruction, compiles on every GCC target and gives the same results with or without it, so a guard would guard nothing and a second path would be the same code. `03-cpp.md` (Toolchain and Judges) now says so.
- **Wrapped Lists:** user decision 2026-11-21. The style rules said nothing about a list of values that runs over one line, so tables and initializers wrapped in several ways (the validator skips initializer braces). The user fixed two forms:
  - Later lines under the first item when it follows the opening brace, or every line of items one level in when the brace ends its line, with the closing brace on the last item's line in both.
  - Asked for the scope, they chose braced lists only in C++, the same forms for bracketed Python collections, existing files as they are next edited, and a validator check as a later task (plan note of SUP02).
  - Rule: `03-cpp.md` (Style, Wrapped Lists), linked from `04-python.md`.

## 2026-11-22 Documentation Tidy

The user decided each point during the `/tidy` of 2026-11-22.

- **Writing for a Human Reader and Title Case Headings:** user decision 2026-11-22. Every document is written in plain full sentences, each fact once: run narrative, restated rules, resolved findings and superseded figures go, while every contract, dated decision, reason, number and source stays. Headings take Chicago-style Title Case, and prose citations of a section use its heading's text. The user had both applied to every document at once ("everything now"). Rule: `02-structure.md` (Names).
- **One Shape for Mutation Sections:** user decision 2026-11-22. Under the latest-run rule, a `## Mutation Testing` section keeps the current record with its stage times and one table of the open survivors at current line numbers; earlier campaigns shrink to one clause, and closed, caught or removed survivors go. A survivor from an older record stays while its argument is still needed, because a newer diff-scoped campaign did not retest its lines. Rule: `05-testing.md` (Mutation Testing).
- **Rules Moved to Their Owners:** user decision 2026-11-22. Rules stated in several places now live once, linked from the rest (`01-principles.md`, Scope Discipline): Core's `required:` groups and the backend variants in full-type Operations cells in `02-structure.md` (Inventory Contract); a full run's pre-flight line as its quick run in `05-testing.md` (Layout and Modes); the title, URL, SHA-256 and pages read of a fetched source in `01-principles.md` (Evidence); and the rigor of omission reasons, until then only in one machine's auto-memory, in `/finish` (Decision rule).
- **Stale Results Noted, Not Rerun:** user decision 2026-11-22. A `/tidy` runs no tests. Where an evidence document's History records a newer run than its Commands and Results table, without counts, the table gains a dated row saying what ran and passed with the counts not recorded, and an older counted row stays, labelled with its date, only while no newer counted row exists. Assertion-probe passes recorded before the runner fix of 2026-11-12 (68e30c1: only glibc's ``Assertion ` `` message counts) stay with a Limits line saying so. Each package's next run rechecks them.
- **Verified Rows in In-Progress Packages:** user decision 2026-11-22. The rows `plan.py doctor` flags as verified inside packages still in progress stay verified; doctor reports them until those packages finish, as decided for the reopened packages on 2026-11-09 (`/merge-pr` Gates).
- **Python Evidence Documents:** user decision 2026-11-22. `04-python.md` said a module has no evidence document, which left a verified module nowhere to record the commands the Evidence rule requires. Each module with a verified or partial row now gets a short `Docs/_NN_name.md` with its test map, results, limits and History, linking the C++ counterpart's contracts rather than repeating them (`04-python.md`).
- **Core Gaps Go to Existing Packages:** user decision 2026-11-22. The verified Core full headers without an Optimization Candidates table or a mutation record (Poly, Bitset, InfInt, FastIO, Rational) get both from their packages' re-pass (optimization check), and the minis InfIntMini and PolyMini get their records from their parity packages C18 and C19; no new package. Rational joins Poly's coefficient domains with Poly-suite tests in C20, before Poly's re-pass and C19.
- **Source-Check Follow-Ups:** user decision 2026-11-22.
  - The copies the user supplied on 2026-11-22 reopened three Data Structures omissions.
  - Priority-queue undo (Codeforces blog 111117, proved online) joins row 63 as `PriorityUndo` under `missing:`, because it is more capable than the kept forms (`01-principles.md`, Priority).
  - DS11/DS27/DS28/DS50 benchmarks the two-level and Fibonacci-heap radix heaps of Ahuja et al. against row 31 and finds and decides the online XOR-basis deletion that blog 149993 links.
  - The proof of the directed-MST expansion, which Camerini, Fratta and Maffioli (1979) defer to "The k best spanning arborescences of a network" (Networks 10(2), 1980), is requested rather than reproved.
  - Geometry row 57 drops the O(n) it promised for `minimumEnclosingCircleWeighted`, because Megiddo (1983, §4.4) gives O(n) only for the weighted rectilinear case.
  - GE47 sources an O(n) algorithm or states the bound it reaches.
  - Brent's 1973 book, the source of the `brentRoot` step bound, is requested.
- **Table-Shape Check:** user decision 2026-11-22. Four inventory tables carried a misplaced separator row that no check flagged; SUP02 adds a validator check for table shape.

## 2026-11-22 Private Resource Backup

- **Papers and Web Pages Stay Out of the Public Repository:** user decision 2026-11-22. The repository is public and most of `95-Resources/13-Papers` and `14-Web Pages` may not be redistributed, so both folders are now git-ignored whole, including the two openly licensed files once committed. The Agner Fog PDFs stay committed for now.
- **Private Backup:** user decision 2026-11-22.
  - Every resource is backed up in the private repository CompProg Library Sources, a second git history over `95-Resources` kept in `.git/sources` and run by `95-Resources/00-sources.py`, so no file moves and no cited path changes.
  - A git submodule was rejected because it would move the files and show public clones a link they cannot open.
  - The maintainer alone writes to it, through `/finish`, which backs up a run's new sources before it removes the worktree that holds them.
  - A contributor's new resource arrives as a manifest entry, and `/merge-pr` downloads it from its URL and checks its SHA-256 before saving it ([95-Resources/00-index.md](../95-Resources/00-index.md), Storage).
  - The 51 MB Cohen PDF is under GitHub's 100 MB file limit and needs no Git LFS.

## 2026-11-23 Disclosure

- **Nothing Dropped or Decided Silently:** user decision 2026-11-23. The user kept having to ask "is there anything else" after packages, finding operations left out, checks skipped and choices made without them. Three wordings invited it:
  - `CLAUDE.md` told Fable sessions not to "list what remains", `/package` step 3 let a session leave researcher candidates out with only a note, and the reports had no required list of what was not done.
  - The rule in `01-principles.md` (Scope Discipline) makes such choices the user's and ends every final report with them.
  - The trigger, Poole-Dayan, Roy and Kabbara, "LLM Targeted Underperformance Disproportionately Impacts Vulnerable Users" (AAAI 2026, arXiv 2406.17737), measured lower accuracy and more refusals for personas with less education, not shorter answers, on 2024 models.
  - It was not the reason for the change.

## 2026-11-23 Push Guard Override (SUP32)

- **The User's Own Pushes inside a Session Take an Override:** user decision 2026-11-23.
  - The 2026-11-19 Harness Review meant the pre-push hook and the `04-submit.py` guard to leave the user's pushes alone by keying on Claude Code's environment.
  - A `!` command the user types turned out to share the Bash tool's environment exactly (all 89 variables, compared by hash), so no variable tells them apart.
  - Of an override variable, refusing `!` pushes outright, and dropping the guard, the user chose the override: both guards refuse when `CLAUDE_CODE_CHILD_SESSION=1` unless `CP_USER=1`, and the user prefixes their own push or submission typed with `!` (`CLAUDE.md`, Git).
  - The key is `CLAUDE_CODE_CHILD_SESSION`, not `CLAUDECODE`, because IDE integrated terminals set `CLAUDECODE` too.
  - `shell.py pre`, for Bash and Monitor commands, refuses any text naming the override, that variable, `--no-verify` or a `core.hooksPath` value.
  - An encoded command can still get past it (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Push and Submit Guard).
- **Wide Text Refusal, Printed Pushes Carry the Override:** user decisions 2026-11-23, `/finish SUP32`. The refusal stays on any mention of those words in a Bash or Monitor command, a grep or a documentation edit included, rather than only where they act:
  - It is the strongest against plain bypasses, and Claude handles such text with the Edit, Read and Grep tools, which the hook does not check.
  - The push commands printed for the user (`plan.py`'s claim line, `merge_pr.py`'s landing message, `/finish` step 7) now read `CP_USER=1 git push …`, which works typed with `!` and in any POSIX shell.
  - The private sources repository's push (`95-Resources/00-sources.py`) needs no prefix, since its git directory sets no `core.hooksPath`.

## 2026-11-23 Notifications and Git's Own Files (SUP32)

- **A Click on a Notification Focuses the Session's Editor Window, on Every Platform:** user decision 2026-11-23.
  - The user asked for it in VS Code on Linux, macOS, Windows and WSL, and found the shortened idle threshold of 30 s right.
  - Public notifiers solve it by opening the folder, which focuses the window that already holds it, so the hook does the same: `notify-send`'s default action on Linux, `terminal-notifier -execute open -a <app>` on macOS, a toast's protocol link on Windows and WSL.
  - The editor is read from its own `product.json`, so Insiders, VSCodium and Cursor open their own windows, and a key the file lacks turns the click off instead of opening VS Code (decided without the user).
  - The activation token the first version passed was removed after KWin raised the window without it at its default and High focus-stealing prevention levels, since VS Code's source never reads it (decided without the user).
  - Contracts and limits: `00-Guidelines/13-Plan/Docs/00-harness-review.md`.
- **No Warm-Cache Warning from the PreModelSwitch Hook:** user decision 2026-11-23. Claude Code's own "Switch model?" dialog warns that a switch drops the warm cache, and a hook's message shows only after the user has confirmed, so the brief's second warning only repeated it late. The hook now only refuses targets outside the allowed set.
- **Git's Own Files Are Not Edited by Claude:** 2026-11-23, closing a recorded limit at the user's request.
  - `.git/config` names the hooks folder that guards pushes and commits, so `guard.py` refuses Edit, Write and NotebookEdit under any `.git` in any case, and `shell.py pre` refuses commands naming `.git/config`, `.git/hooks`, a worktree's config or a git config include.
  - Like the rest of that text refusal, it also refuses commands that only mention those paths (decided without the user, for the reasons of the wide refusal above).
  - Claude then writes such text with the Edit and Write tools and commits with `git commit -F <file>`.

## 2026-11-23 Harness Scripts (SUP33)

- **Re-attachment Warning on Skill Bodies:** user decision 2026-11-23; its outputs part superseded 2026-11-24, SUP34, when every `!` script was fitted to the room. Only `gaps.py` fits its printed output to the 5,000 tokens Claude Code re-attaches per skill after a compaction; the other skills' `!` outputs are not capped. Of capping them all and warning on the body alone, the user chose the body, as a recorded limit: `03-consistency.py`'s `skill_reattach` checks a skill's text against the room and the outputs stay as they are (`00-Guidelines/13-Plan/Docs/00-harness-review.md`, Limits and Handoffs).
- **`06-compare.py` Runs Capped and Gated:** user decision 2026-11-23. Its `ensure(mb=...)` returned without a cap because the cap module recognized entry points by their tester or benchmark suffix only; the name joined `ENTRY_NAMES`, so the speed comparison waits in the memory admission gate like every test run.
- **Live Checks inside `/finish SUP33`:** user decision 2026-11-23. The 30 s idle notification and SessionEnd after `/finish` removed a worktree are run with the user during that run, not in `/package`.

## 2026-11-24 Harness Measurements (SUP34)

- **Compaction Window Kept at 400k:** user decision 2026-11-24.
  - The re-check the 2026-10-24 Session Tuning decision set ran on 90 sessions.
  - Priced at list ratios, the replay came within 2% of their recorded cost.
  - At 300k it costs 13% less with 1.6 times the compactions, and at 250k 18% less with 2.2 times.
  - After a compaction, sessions repeated about one more earlier call per 100 (about 13k tokens re-read), and corrections did not become more frequent.
  - The user first chose 300k, then kept 400k, since a decision a summary drops silently cannot be measured.
  - No further re-check is scheduled ([evidence](13-Plan/Docs/00-harness-audit.md), Results).
- **Launcher and Canary Removed:** user decisions 2026-11-24. In a month neither had a catch: the launcher had no measurable effect, and since client 2.1.330 the slots hold no ids to strip. The canary never ran, since it is off by default. The other harness parts each had catches or a protective role and stay.
- **Room Priced per Kind of Text:** user decision 2026-11-24. Skill text measured at 2.5 or more characters per token, while printed facts can be as low as 2.0, so the re-attachment room prices each at its own rate. `/finish`'s report, not its printed facts, lists every recorded limit, since printing them all would push the ledger and `/finish`'s later steps out of the re-attached 5,000 tokens.
- **SUP33's Choices Kept:** user decisions 2026-11-24. The user reviewed and kept all 14 choices SUP33 had made without them: the KWin route, the width of the text refusal, `post` after failed commands, the facts order, `LINES`, the 1,500-character floor, the plain-text facts file, `BOOKKEEPING`, the validator's two thresholds, `POLL`, the stage reservation, the arrival order, the 2,048 MB headroom and `STALE`.
- **Backfill Never Delays the Head:** user decision 2026-11-24. A younger run passes the memory queue's oldest waiter only when it fits now and its recorded seconds end before that waiter is expected to fit (EASY backfill); the brief's rule of fitting beside the head's need could never fire.
- **Bundled Skills Decided in `skillOverrides`:** user decision 2026-11-24. `code-review`, `simplify`, `loop`, `keybindings-help` and `fewer-permission-prompts` are listed `"on"`, and the weekly scan flags any other bundled skill the model is offered that no layer names.
- **Click-to-Focus Live Checks in `/finish SUP34`:** user decision 2026-11-24. The terminal-focus extension on this machine, VS Code in the WinApps virtual machine and a portable VS Code are checked with the user there, as SUP32's and SUP33's were.
- **SUP34's Choices Reviewed:** user decisions 2026-11-24, `/finish SUP34`. The user reviewed the choices SUP34 and its `/finish` had made without them.
  - Kept: the oldest nested waiter starting on a deadlock, the 10 s lock wait, the monotonic clock and `WALL`, the KWin match by process id alone, the walk's stop at the terminal's edge, the probe's WARN, the equal room share, `SHORT` = 8, `fit()`'s cut rules, the facts check in a tester, `/reflect`'s sizes, `pause.py` unfitted, no fallback for a missing `product.json` key, the `--start` record and the validator calling `reattach()`.
  - Changed: `02-integration.py` and `06-compare.py run` reserve and record peaks per option set, since one cap for every option set over-reserves; the testers whose modes run the same checks skip the pre-flight, which ran them twice; and the terminal-focus extension also serves Windows, through the toast's link and a relay to the window holding the terminal, since the user closes every limit that can be closed.
- **Peak Records Keep the Last Three Runs:** user decision 2026-11-24, after `/finish SUP34`. A record had only risen under hand runs and been replaced by `01-run.py`, so it never fell after a suite got lighter, or fell after one light, filtered or warm-cache run. The maxima of the last three runs lower it after three lighter runs while no single run can, and every passing suite of `01-run.py` adds a run ([05-testing.md](05-testing.md), Memory Safety).
- **Run-In Labels in Title Case:** user decision 2026-11-24, `/finish SUP34`. The bold labels that open list items read as small headings, and SUP32–SUP34's evidence and this log mixed sentence case and Title Case. The heading rule of `02-structure.md` (Names) now covers them, and every label in this log and in the harness evidence was converted, so the log stays uniform.
- **`/reflect`:** user decision 2026-11-19. Run before each `/tidy`, it lists the user's corrections since its last run and checks whether each reached its owning file. It edits only the rows the user approves, so a correction that was only remembered in one session reaches the file that owns it ([reflect](../.claude/skills/reflect/SKILL.md)).

## 2026-11-25 batchSqrt as a Free Function

`/finish C03` (C03) asked whether the square roots of many values under many primes belong to the modular-integer header, and in which form. The user chose to add them (2026-11-25 12:15) as one free function on plain words, `vector<uint> batchSqrt(const vector<uint> &a, const vector<uint> &p)` with `UINT_MAX` for no root (2026-11-25 23:20): the queries carry a prime each, so no residue type, static member or companion holds them.

`03-cpp.md` (API Contracts) names it as the one exception to "type headers have no public free functions"; the contract is in `01-Core/Docs/05-modint.md` (recorded here on 2026-11-29, when the diff review of that run found the exception only in the evidence document). The run had defined it at global scope with an exception in the validator, a choice it made alone.

On 2026-11-29 the user chose the definition inside `modint_detail` with `using modint_detail::batchSqrt;` after the namespace, so the validator needs no exception, and had `10-grab.py` (SUP22) changed in the same run to take a namespace-scope using-declaration as a name a file may use.

## 2026-11-26 Mutation Sample of 50

- **Fifty Mutants a Campaign:** user decision 2026-11-26, during C03/C16 `/finish`. Campaigns still took too long:
  - A mutant costs a compile of the tester, a survivor the full suite on every build and a written argument.
  - The user cut the sample to 50 for every campaign of every package and proposed 40 high and 10 medium. mewt's high class is almost only the replacement of a statement by an error, which any test that executes the statement catches, and no open survivor in the library's records is one.
  - The medium class deletes statements and fixes branches.
  - The low class holds every operator swap, and with it most survivors (835 comparison, 238 argument and 125 arithmetic swaps among those recorded, nearly all equivalent) and the only check of boundaries.
  - The user chose the shares 10 high, 25 medium and 15 low.
  - A diff-scoped campaign, which had tested every mutant of its lines (up to 210 in the records), takes the same sample: the recommendation put to the user, who asked for the commit without choosing otherwise.
  - Cost: 50 mutants hit a test gap that 5.8% of the candidates would reveal with 95% probability (250: 1.2%), so a campaign is a spot check.
  - Records made under the earlier rules stay valid ([05-testing.md](05-testing.md), Mutation Testing).
- **No Move Removal Mutants:** user decision 2026-11-26. Removing a `std::move` leaves every result as it was: the code fails to compile, which says nothing about the tests, or it copies where it moved, and no test may time that (Runtime Only, above). The records hold 42 such survivors, each argued by hand. `04-mutation.py` leaves the type out of the candidates unless `--mutations` names it, so every sampled mutant is one a test can catch.

## 2026-11-26 Final Process Change

The user asked for one last comprehensive change so that the rules stop changing under running work. Every entry below is a user decision of 2026-11-26, except the last three, of 2026-11-27.

- **Rule Freeze:** Guidelines, skills, agents, hooks and `CLAUDE.md` change only in a process batch, about every ten packages (`/reflect` with the ideas collected in [process.md](<23-Sweep Ledgers/process.md>), then `/tidy` on the units changed since its last run).
  - New rules apply forward, and verified work reopens only for a wrong answer or undefined behavior, as a follow-up.
  - Rules that changed between packages had reopened finished work and left sessions on different rules ([01-principles.md](01-principles.md), Scope Discipline).
  - A change the user decides still goes in at once.
  - A proposed rule names the text it replaces, or why none can go, so that a process batch subtracts before it adds (user decision 2026-11-27, after this change grew the rule files by about 1,300 words).
- **Conservative Default, Questions Once:** A session fixes every gap it can close within its package and model without asking, implements a weak omission rather than leaving it out, and decides optimizations by the benchmark rules. It asks only what changes the delivered work (dropping an operation, narrowing a domain, changing a contract), once, after the independent work; when it cannot wait, it takes the option that keeps the most and the fastest correct result and is easiest to undo. Questions in the middle of a run had stopped sessions that rules already settled.
- **Rules instead of Questions:** A clean package lands without asking; mixed rows within 5% are decided by the geometric mean, and a losing headline row is a recorded trade-off; a candidate that wins on the counters but on no `llvm-mca` model is adopted and recorded as a trade-off; a Core mini takes every scalar win of its full type, reporting gain and lines (replacing the user's choice of 2026-11-18); `/speed-sweep` runs the leaders' sources under bwrap on a standing yes (replacing the yes per sweep of 2026-10-25); a model mismatch stops the skill ([05-testing.md](05-testing.md), Benchmarks; [09-sources.md](09-sources.md), Fastest Submissions).
- **Follow-ups:** Work filed on a package after it is verified (another package's finding, an operation `/omission-sweep apply` adds, a limits recheck) is a `followups` entry in `packages.json`, managed with `plan.py follow-up`. The package stays verified, so its dependents stay unblocked; `ready`, `next` and `show` list it first as ready work, `/package` runs only its follow-ups, `/finish` closes them, and the checklist marks it `[!]`. Reopening such a package had blocked its dependents and mixed new work into an old status ([13-Plan](13-Plan/00-index.md)).
- **Limits and Handoffs:** The section lists only work the package could do within its scope and did not, each item with the user's dated decision; what the algorithm or contract implies goes to Contracts. `plan.py set verified` refuses an undecided item and `plan.py check` requires a follow-up on a verified package that keeps one, since the section had become a place for fixable work nobody decided ([02-structure.md](02-structure.md), Names). Work a rule hands to another package names the follow-up filed there instead of a decision, and open follow-ups on a verified package cover its undecided items until they are decided.
- **One Review:** `/package` ends with one full `@reviewer` audit, which checks each operation (a test per documented domain edge, an independent oracle, a precondition probe, a recorded run), the package's sources and decisions, and that nothing fixable sits under Contracts. `/finish` reviews only the diff since that audit, and audits in full only without one or after it found a wrong answer or undefined behavior. A Core sweep's Stop pass uses the same audit.
- **Checks Once:** While working, a package runs its testers in full mode on the local compiler; the floor compiler, a stress round, extraction, integration and mutation run once on the finished code, and a later fix reruns only what its files affect. A Core sweep times each candidate once on the deciding compiler and verifies once at its end, and a comparison is stale only when the deciding compiler, the rig or a header blob changes ([05-testing.md](05-testing.md), Package Checks and Benchmarks).
- **Lighter Mutation for Contest Headers:** A survivor in `02`–`07` is closed by a test or recorded with a one-line reason, and `@reviewer` spot-checks up to three; Core keeps the five-check arguments and the full re-check. Records made before stay valid ([05-testing.md](05-testing.md), Mutation Testing).
- **Parallel Testing, Exclusive Timing:** The rule of one session at a time in testing and mutation goes: the memory gate already queues every run. Timing alone needs the machine to itself, so `06-compare.py`, `07-judge.py reproduce`, benchmark drivers and `_00_memory_cap.py --alone` hold an exclusive reservation. The one-campaign-per-machine lock of `04-mutation.py` stays: a campaign fills every core, and a timed-out mutant counts as caught, so two campaigns would turn survivors into catches ([05-testing.md](05-testing.md), Memory Safety).
- **Shared Worktree State:** Linked worktrees use the main checkout's `.run-stats.json`, `.grab-cache` and `.judge-cache`, and at session start link `95-Resources/00-Inbox`, `13-Papers` and `14-Web Pages` to the main checkout's, so a fresh worktree neither reserves whole caps nor rebuilds caches, and the user supplies sources to one inbox. `worktree.py --sync` merges follow-ups as sets and `99-sources.json` entry by entry ([95-Resources](../95-Resources/00-index.md), Storage).
- **Package Order and Landing:** `/package` runs model check, context, research, implementation, tests while working, benchmarks, final checks with mutation, evidence, bookkeeping, review, record, reap and report, and lands directly when `gaps.py` shows nothing open; otherwise the user runs `/clear`, then `/finish`, which needs a fresh context ([package](../.claude/skills/package/SKILL.md), [finish](../.claude/skills/finish/SKILL.md)).
- **Sources Filed at Once:** MI15 cited two papers in `00-Inbox/` and left them there, outside the private backup, whose history excludes the inbox, and MI16 filed its two pages but left their inbox copies:
  - Filing was optional ("a file worth keeping") and nothing checked it.
  - Every source file the work reads is now filed when first cited, with `00-sources.py file`, which moves it, adds its manifest entry, deletes its request line and backs it up at once.
  - `03-consistency.py` rejects a document citing a file in the inbox, so a commit by any agent or person and CI refuse it, and `/package` and `/finish` land nothing while their facts' Sources section (`00-sources.py check`) lists anything.
  - A file the user supplies for a contributor's entry is taken from the inbox by `fetch` ([00-index.md](../95-Resources/00-index.md), Filing).
- **Two Closing Lists:** A final report ends with **Decided Alone** and then **Not Done**, each `none` when empty, in place of one combined list. Its headings and bold labels, these two included, take the Chicago Title Case that documents use, since they are titles too ([01-principles.md](01-principles.md), Scope Discipline).
- **Citing Documents without Lines:** A manifest entry's `cited_in` lists the documents that cite its file, without line numbers, and `03-consistency.py` and `00-sources.py check` reject a listed document that is missing or no longer names the file. Its `doc:line` form had drifted: after MI16's two references were corrected, 11 of 126 still named a line that no longer mentioned the file. All 116 entries were converted on 2026-11-27, and every listed document named its file ([00-index.md](../95-Resources/00-index.md), Filing).

## 2026-11-27 Sweep Catalogs and Hand-Off Follow-Ups

The user lifted the rule freeze once for two changes, made in one session, and restored the standard process after it (user decision 2026-11-27).

- **Complete Catalog List:** The user asked for every source worth sweeping, Project Euler included, from judges, GitHub libraries and anywhere else missing.
  - Five read-only agents weighed about 130 sources and sampled about 2,400 operation names against the inventories.
  - A source is now a catalog when it names operations itself and its sample held a contest operation that neither the library nor another catalog had (the session's rule, beside the agents' stricter yield thresholds).
  - 63 catalogs and 70 source keys joined `09-sources.md`, with one new area, Judges and curricula, while courses and texts joined the areas of their topics.
  - The user first deferred the candidates the samples found to the next completeness sweep, then had them applied at once (user decisions 2026-11-27): one agent per folder triaged them and a second checked each decision, which added 328 operations to 141 rows and 46 to 15 new rows (DS63, DS64, GE69, GE70, GE71, GE72, MA63, MA64, MA65, MA66, MI39, MI40, MI41, ST47, ST48), left out 21, and reopened 16 verified rows as `partial` with follow-ups on their verified packages.
  - Out-of-contest-scope items joined as Esoteric operations, and structures whose only gain is space joined under a recorded Priority exception ([omissions.md](<23-Sweep Ledgers/omissions.md>), Recorded Decisions).
  - Verdicts and the applied totals are in [00-catalog-survey.md](<23-Sweep Ledgers/Docs/00-catalog-survey.md>).
- **Hand-Offs Count while Open:** A Limits item handed to another package (`follow-up on Pxxx`) passed every check as text, even after Pxxx's follow-ups closed. It now counts as decided only while Pxxx has an open follow-up: `plan.py check`, `set` and `gaps.py` mark one without as `[no open follow-up on Pxxx]`, and `plan.py follow-up Pxxx --done` lists every item citing Pxxx and keeps its last follow-up open while one names no `user decision <date>` ([02-structure.md](02-structure.md), Names). This was the last open idea in `process.md`.

## 2026-11-28 Placed Sources Sampled

- **Placed Sources Sampled:** The user placed 24 of the sources the catalog survey could not open (judge tag lists, course pages, the MIT Algorithm Wiki index, the *Encyclopedia of Algorithms* and the paywalled books) and had them sampled and applied at once rather than at the next sweep (user decision 2026-11-28).
  - Two finders, one triage agent per folder and a second checking each decision added 524 operations to 169 rows and 145 to 27 new rows (DS65, DS66, GE73, GE74, GE75, GE76, GE77, GE78, GE79, GE80, GE81, GE82, GE83, GE84, MA67, MA68, MA69, MI42, MI43, MI44, MI45, MI46, MI47, MI48, MI49, ST49, ST50), planned ten Graphs rows with the three-digit prefixes below, left out 33 and reopened seven verified rows as `partial` with follow-ups.
  - The 1993 *Network Flows* book replaced the 1988 MIT report the user first placed, which held less (user decision 2026-11-28), and the third edition of Laaksonen's *Guide* replaced the second.
  - CLRS, the *Encyclopedia*, the Algorithm Wiki, QOJ, SPOJ, yukicoder, CMU 15-750, Crandall–Pomerance and Schrijver became catalogs, and every placed file was filed ([00-catalog-survey.md](<23-Sweep Ledgers/Docs/00-catalog-survey.md>), What Was Applied? (2026-11-28)).

## 2026-11-28 Three-Digit Prefixes

The user lifted the rule freeze once more for these two changes, taken from the paused DS01/DS02 and GE02 sessions so that both finish on the new rules (user decision 2026-11-28).

- **Three-Digit Prefixes:** `04-Graphs` had used every two-digit prefix (rows 01–97, aggregates 98 and 99), so no new row could be planned there, the fully dynamic SCC row the user chose for GR03/GR26 and ten rows of the placed-source sample included.
  - The old remedy, grouping a topic into a numbered subfolder, would have broken the flat folder every tool and include path assumes.
  - Every row of `02`–`08` and every file named after one (header, module, evidence document, tester, benchmark) now takes a three-digit prefix (`001-dsu.hpp`, `_005_name.py`), and so do the filed sources in `95-Resources/13-Papers` and `14-Web Pages`.
  - Core, folders and folder-level files keep two digits (`05-modint.hpp`, `04-Graphs`, `00-index.md`).
  - The aggregates of every folder, Core included, became `998-basic.hpp` and `999-all.hpp` (`_998_basic.py` and `_999_all.py`), so that they sort after every row and 098 and 099 are ordinary row numbers (user decision 2026-11-28).
  - The deferred Graphs rows took 098–107 (GR84, GR85, GR86, GR87, GR88, GR89, GR90, GR91, GR92, GR93).
  - Algorithm folders nest only `Docs/` and `97-Legacy/`.
  - One scripted rename moved 735 files and 166 sources and rewrote every reference outside `OLD/` and the legacy excerpts.
  - A header whose bytes changed only by the rewrite kept its mutation record, moved to its new blob (29 records), and the rest rerun at their packages' next mutation stage.
  - `03-consistency.py` rejects a row prefix of the wrong width ([02-structure.md](02-structure.md), Names).
  - The monoids row, which had kept `00` as the one folder-level header with an inventory row, became `000-monoids.hpp` with its evidence document and testers, so every row of `02`–`08` has three digits and that exception is gone.
  - `00-index.md`, `Docs/00-notes.md`, `Docs/00-sources.md` and the folder benchmarks keep `00`, one name for one file kind in every folder (user decision 2026-11-28).
- **Boundedness Checks under NDEBUG:** DS02 found mutant `COS 1113` of `005-prefix_sum.hpp` unbounded under `NDEBUG` and catchable only by a call past a violated precondition in the optimized build, which the rules forbade. Such a call is now allowed when it allocates nothing, is bounded by construction, is the only way to test that the operation stays bounded under `NDEBUG` and is recorded in the evidence ([05-testing.md](05-testing.md), Memory Safety).

## 2026-11-30 Speed on One Compiler

The user lifted the rule freeze for these changes during `/finish C03` (C03), whose gate of six builds kept naming candidates on compilers no submission of theirs is tuned for (user decisions 2026-11-30). They apply to every Core full header from now on; verified packages do not reopen.

- **g++-15 Alone:** Speed is measured on the deciding compiler only, in its scalar, ISA and `-march=native` builds; the floor compiler and the local `g++` leave the gate. Checked the same day:
  - Library Checker compiles with GCC 15.2 and `-march=native` (`95-Resources/14-Web Pages/051-library_checker-langs.toml`), AtCoder with GCC 15.2.0 and `-march=native` (`052-atcoder-language_list.html`), QOJ with GCC 15.2.0 and `-O2` alone (`053-qoj-judging_environment.html`).
  - Codeforces still offers GCC 14.2, and no judge was found on GCC 16.
  - All 169 verdicts of `05-modint.hpp` had been made on g++-15, so none changed.
  - What is given up is the sight of a loss that only GCC 14 shows: in the last gate of six builds about 50 row families, most 1.1 to 1.2 times slower and the worst 1.46, beside a geometric mean of 0.37 there.
  - The `CXX=g++-14` run of Package Checks tests correctness and stays ([05-testing.md](05-testing.md), Benchmarks; [03-cpp.md](03-cpp.md), Toolchain and Judges).
- **Losing in One Judged Build:** `06-compare.py` listed a row as `losing` only when it lost in the scalar, ISA and layout builds together and put the rest under `layout`, so a loss of the ISA build alone was read as code placement; the gate of 2026-11-30 showed such rows to be real (the AVX2 paths of `+=` and negation on 64-bit words). A row is now `losing` when it is over the line in one judged build, every build but layout, and `layout` only names the rows the scalar and layout builds disagree on ([00-compare.md](<../96-Local Testing/Docs/00-compare.md>)).
- **Two Passes and a Recheck:** The gate took three passes over 15,714 rows in six builds, 7.8 hours.
  - It now takes two passes over every row and a third over the rows more than 2% slower in a build.
  - About 3% of single measurements are disturbed on this machine, so a row stays wrong on a side in about 0.09% of cases against 0.003% with three passes.
  - A disturbed measurement of the new header shows as a loss, which the third pass times again, and a disturbed one of the old header can hide a loss in the few rows that lose at all.
- **Gate Loop:** A gate that names a new candidate is still followed by a round and another gate, until one names none (the user kept this). A gate after a round may time in full only the rows whose instruction count changed, and the header that ends the loop gets one full gate.
- **Placement without a Candidate:** A losing row that both headers compile to the same instructions cannot be fixed in the source and is recorded as placement; a row whose instructions differ still needs a candidate.
- **The Standard in One Place:** `CLAUDE.md` (Fable main sessions) states the standard a Core full header lands with, linking the rules that already held its parts.

## 2026-11-30 Headline Rows Decide

Decided by the user during `/finish C03` (C03) after the gate's candidates were measured; they apply to every Core full header from now on, and verified packages do not reopen.

- **Headline Rows before Worst Cases:** The comparison of worst cases adopted a vectorizable `+=` on 64-bit words that made running sums 1.21 to 1.45 times slower in exchange for 0.43 on adding one constant to an array, a row few programs run.
  - A mixed candidate is now decided by dispatch first, then by the geometric mean over the headline rows of the types it changes, then over the remaining rows, then by simplicity, and the user is asked only when a headline family is left more than 10% slower ([05-testing.md](05-testing.md), Benchmarks, Mixed Rows).
  - The headline list is written once in each evidence document.
- **Modelled CPUs Count as Builds:** A CPU model of `llvm-mca` counts as one more build in those means. This replaces two rules that contradicted each other: the rejection of a candidate as a cycle-only win of this CPU (2026-11-18) and its adoption on the counters alone (2026-11-26).
- **-O2 Alone:** Speed is measured at `-O2`, the level every target judge compiles at; no build at another level is added.
- **No CPU Names:** A header never dispatches on the CPU a `-march` build names. The user first allowed the hardware divide instruction where a build names a CPU with a fast divider, then reversed it on Claude's recommendation: only this machine can be measured and the static models are weakest for division, the gain is on 64-bit types in builds that name a CPU, and a CPU list goes stale. The decision of 2026-11-19 stands (`01-Core/Docs/05-modint.md`, Trade-Offs).
- **AVX-512 Dropped:** No header has an AVX-512 kernel or reads an AVX-512 macro: no judge the user submits to is known to run it. The gate's native build therefore compiles with `-mno-avx512f`, so that this machine's AVX-512 does not decide a row no judge would run ([03-cpp.md](03-cpp.md), Toolchain and Judges).
- **No Cache-Tuned Tables:** Table sizes are not tuned to the cache sizes of one CPU.
- **No Literal Tables:** The rule recorded as `no large hard-coded table` (2026-11-25) reads: no table is written as a literal in the source; each is computed by a constant expression or at run time.

## 2026-12-01 Complexity Line Alone

Decided by the user during `/finish C03` (C03); a rule change with no code change.

- **Complexity Line Alone:** A complexity comment carried its note after `;` on the same line (about 1,285 of the 1,819 complexity lines in `01`–`07`), so the bounds of a function with a long note sat at the head of a line of up to 212 characters, and the site's Complexity section printed the note's first half with them. The complexity line now stands alone and the notes follow on at most two lines ([03-cpp.md](03-cpp.md), Comments).
- **Comment Cap:** Three consecutive comment lines are allowed where the first is a complexity line, and the note line directly below a complexity line is not counted in the 8% share: the split adds no word, and without both changes `01-Core/05-modint.hpp` would break the cap of 2026-11-14 on 27 comments and at 10.3%.
- **Other Headers:** `01-Core/05-modint.hpp` changes in `/finish C03`. Every other header changes in one pass, SUP35 with SUP36 (next entry), which also refreshes the mutation record of each verified header, since a record names the header's blob; the validator turns strict when both have landed. The alternative, each header when its package is next opened, would have left the library mixed indefinitely.

## 2026-12-01 Comment Kinds and Complexity Notation

Decided by the user during `/finish C03` (C03), while the gate ran, after asking whether the comments of `01-Core/05-modint.hpp` beyond its complexity lines were all needed; the rules are in [03-cpp.md](03-cpp.md) (Comments, Complexity Comments).

- **Four Kinds:** The old test, a comment only where a trick or invariant is not evident, admitted reasons, measurements, staging rules and history, and the header had grown comments of up to 212 characters that repeated its evidence document. A comment is now a complexity line, a note line, an invariant or encoding, or a guard; reasons, measurements, history, references and contracts are banned from comments, and in doubt a comment is deleted.
- **120 Characters:** Every comment is one line of at most 120 characters, complexity lines exempt.
- **Strict Complexity Notation:** A component holds bounds, each `O(...)` or `NA`, with explicit `*`, attached `^` and functions in parentheses; the user's examples are `O(n * m^2)`, `O(x / log(x))` and `O(a * log(b) + c * log(log(max(n))))`. A reference such as `T: as tryInv` is gone: the bound is written in full and tagged `[as name]`, so that it can be rechecked against its source. The user first asked for no spaces around the operators and settled on spaces around `+ - * /` with `^` attached.
- **Cut Facts Move:** A fact a comment held that the evidence document lacks moves there in the same change.
- **Enforcement:** The validator checks what is mechanical (length, consecutive lines, share, dates, package ids and file names in comments, the notation, the tag's target) on the headers in `CONVERTED`; `@reviewer` checks the kinds and that a tagged bound agrees with its source.
- **Rollout:** `01-Core/05-modint.hpp` is the first header converted, in `/finish C03`, as a comment-only change proven by identical comment-stripped text. SUP35 (Opus) converts the contest headers, the minis and the Python modules, and SUP36 (Fable) the other Core full headers; the one that lands last deletes `CONVERTED` and makes the validator strict.
- **Share Cap Kept:** The share cap of counted comment lines stays at 8%: the user first left the number open and kept it the same day, with the first converted header at 5.6%.
- **Decided by Claude, Not Objected To:** The validator resolves `[as name]` to a declaration with a complexity line in the same header or one it includes; an expression may name a public member or constant as the code writes it and `abs(e)`; the notation binds the complexity comments of library headers and Python modules only; several bounds of one component list the worst case first; a workspace term becomes a second bound (`M: O(n), O(n^2) for the workspace`) in place of the parenthesis the old rule showed.

## 2026-12-02 Gate Loop by Changed Code

- **Decision:** The user decided on 2026-12-02 that a gate after a round times only the rows whose compiled code changed, shown by `06-compare.py changed`, and that the one full gate runs on the header a package is marked `verified` with (`05-testing.md`, Benchmarks, Gate Loop).
- **Reason:** In `/finish C03` a full gate of 3.5 hours named one candidate on rows of seven types; the fix changed three lines, and the rule then asked for a pass over all 16,362 rows of four builds to find the rows to time again, followed by a second full gate. Identical instructions cannot name a candidate (`05-testing.md`, Optimization Candidates: placement), so comparing the compiled code finds the same rows in minutes and no verdict is lost. The full gate stays, once, before `verified`.
- **New Rows at Once:** The candidate sat on rows added to the rig after the previous gate, which had been compared between prototypes only. A row added to the rig is therefore timed against the base when it is added. The user asked what else cost time and told Claude to do what it recommended; this sentence is that recommendation.
- **Tool:** The user had the command built in the same run instead of filing it in `process.md`. `c++filt` joined the tool list of `/setup-check` for its output.
- **Final Checks Last:** The user decided on 2026-12-02 that a Core full package's final checks run once, after the review, the gate loop and `/speed-sweep`'s verification (`05-testing.md`, Benchmarks, Schedule). In `/finish C03` they had run three times, about four hours in all, on headers that a review or the gate then changed; the final header gets every check either way.
- **No Layout Build in a Gate:** The user decided on 2026-12-02 that `06-compare.py --gate` drops the layout build and decision runs keep it. It is no judged build, placement has been told by equal instruction counts since 2026-11-30, and it took a quarter of a gate.
- **Built at Once:** The user had three further savings built right after `/finish C03` instead of filed in `process.md`: the test runner skips the run of a binary identical to one that passed with the same arguments, `06-compare.py` groups a gate's losing rows into families and compares them with the previous gate, and the reviewer pass no longer queues behind the check chain.
- **Identical Mutants:** The user decided on 2026-12-02 that a mutant whose test binaries are identical to the unmutated header's is equivalent without a test run and without the five-check argument: the same binary cannot behave differently, and a mutant that changes one instruction is still tested. `04-mutation.py` and `05-testing.md` (Mutation Testing) take it with the tools built after `/finish C03`.
- **Further Savings:** On 2026-12-02 the user added eight more to the tools the next `/finish C03` builds first, none of which weakens a check or changes what a gate measures.
  - The result cache is keyed by the digest of the compiled code that `06-compare.py changed` computes, so that an edit which only moves lines reruns nothing and a mutant runs only the fixtures whose code it changes.
  - Ledger rows hold one line of state and point to the lab file.
  - The memory gate admits a small job beside a running chain when measured free memory allows.
  - The testers and the cross builds admit as many builds and test runs as measured memory allows: on 2026-12-02 compiling was 93% of the full `05-modint` tester (3,695 s against 263 s of running), builds ran about 1.3 at a time on 16 cores and the stress stage ran its 1,402 s of binaries one at a time.
  - One permanent command runs a package's final checks and prints each stage's wall, compile and run seconds.
  - A mutant builds first the fixtures that execute its line, and a surviving one skips those that never do, after a syntax-only pass for compile-time assertions.
  - A gate writes each row as it goes, continues after a stop and times again the rows a suspend interrupted.
  - `--gate --since <ref>` times exactly the rows whose reachable code, data included, differs.
  - A sleep inhibitor during long runs was declined: the laptop sleeps during commutes to save its battery.
- **Corrected on 2026-12-05:** Two of these did not hold up when built, and the user replaced them at C03/C16's `/finish`. The skip is dropped:
  - Neither coverage nor a line table sees a line evaluated at compile time, whose mutant changes binaries that never execute it, so every build of a survivor is made and only their order follows the line tables.
  - Identical binaries are evidence, not an equivalence argument: they prove equality for the instantiations the tests build, and the review's `M < 65537` against `M <= 65537` is identical under tests at `M = 7` and `998244353`; the five checks close such a survivor as before.

## 2026-12-04 Comment Shapes

Decided by the user at the start of the `/finish C03` run of 2026-12-04 (C03), after reading `01-Core/05-modint.hpp` under the rules of 2026-12-01 and finding its comments still ugly; the rule is in [03-cpp.md](03-cpp.md) (Comments, Complexity Comments).

- **Why the Four Kinds Failed:** The header kept 444 commented lines. Trailing comments were not counted by the cap and had grown to 217; the kind "guard" admitted any remark addressed to the compiler; the invariants were telegraphic sentences of no common form; and 23 internal helpers carried a complexity line whose every bound was `O(1)`.
- **Shapes:** In a Core full header a comment is a complexity line on a public operation, a contract line `D: ...; R: ...; E: ...; N: ...` (domain, result, effect, no-answer value), a data line `name = ...`, the trailing tag `// guard` or the namespace closer, and nothing else. A function body holds only the tag. The user chose one-letter labels in this order and `N` over `X` for the no-answer clause, semicolons between clauses, and the same shapes for internal functions and data as for public ones.
- **Public:** An operation is public when the header's inventory row names it; only those carry a complexity line.
- **Notation Everywhere:** Formulas in contract and data lines take the notation of complexity lines, with `b^(-1)` and ` * `. Complexity components are separated by `; ` as well.
- **Reference in Place of a Copy:** `T: as tryInv` returns, replacing the bound written in full with `[as name]` of 2026-12-01: the copy on `sqrt` had reached 258 characters, and the validator now checks that the named declaration's component holds bounds, so a reference cannot go stale.
- **120 Characters for Complexity Lines:** The exemption of 2026-12-01 ends for converted headers: the worst case comes first, then the cases that fit, and the others go to the Contracts. Only `trySqrt` exceeded it.
- **Dead Rules:** For a converted header the four kinds, the limits on consecutive lines and the 8% share are gone; the shapes bound the comments by construction.
- **Everything Removed Moves:** The 433 comments removed from the header went to the Contracts of `01-Core/Docs/05-modint.md`, each guard's reason under its function (gathered under `### Internals` since, which the validator checks; `03-cpp.md`, Comments, as of restructure R1).
- **Result:** `01-Core/05-modint.hpp` went from 444 commented lines to 188 (16 complexity, 87 contract and 39 data lines, 45 tags, the namespace closer) with its comment-stripped text unchanged.
- **Rollout:** Core full headers only: SUP36 converts the others. Contest headers, minis and Python modules keep the rule of 2026-12-01, and whether they take the shapes is the user's decision at SUP35 (taken on 2026-12-05: Comment Shapes Everywhere below).
- **Tester:** At the user's request the validator's comment checks have a tester, `96-Local Testing/00-Tools/20-consistency_tester.py`, which plants each fault in a fixture header.
- **Decided by Claude, Not Objected To:** Each `; ` clause of a data line is an equation of its own; a comment stands directly above its declaration with no blank line between; a lambda that builds a table is a function body; a reference names a declaration whose component holds bounds, never another reference.

## 2026-12-05 Comment Shapes Everywhere

Decided by the user during the `/finish C03` run (C03), after asking for the valid shapes: the comment shapes of 2026-12-04 hold for the whole library, not only for Core full headers; the rule is in [03-cpp.md](03-cpp.md) (Comments) and [04-python.md](04-python.md).

- **Scope:** Every header of `01`-`07`, the minis included, and every module of `08-Python` take the five shapes. Testers, benchmark rigs, tools and judge solutions (`09`, `96`, `97`) are no library files and keep their comments.
- **Template and Debug:** `01-Core/01-template.hpp` holds no comment but its motto line, which the generated workspace template opens with. `01-Core/02-debug.hpp` takes the shapes without complexity lines; the user weighed no comments at all there and kept the shapes, since its guard tag, its contract line and the namespace closer each do work.
- **Python:** `#` in place of `//`, the same rules, no namespace closer and no docstring, the module's included; the differences from the C++ counterpart move to the module's Contracts.
- **Forward:** A package writes every header and module it creates or changes in the shapes, the whole file, and adds it to `CONVERTED`, so that SUP35 and SUP36 convert only what was verified earlier and nothing is converted twice.
- **What Follows:** The dead rules of 2026-12-04 (the four kinds, the limits on consecutive lines, the 8% share and its exemption) end for each file as it is converted and are deleted with `CONVERTED` by the later of SUP35 and SUP36. In a contest header a complexity line stands only on the operations its inventory row names, no longer on every struct and free function.

## 2026-12-06 Ideas of C03/C16 Adopted

Three ideas `/finish C03` had filed in `23-Sweep Ledgers/process.md`, decided by the user on 2026-12-06 ahead of the process batch.

- **The AVX2 Pragma after the Standard Includes:** user decision 2026-12-06. `03-cpp.md` told the user to put `#pragma GCC target("avx2,bmi2,fma")` before the includes. On GCC 14.4.1 that fails to compile any program that uses `std::string` after `<bits/stdc++.h>` (`inlining failed in call to 'always_inline'`), while GCC 15.3 and 16.2 compile it. The rule now names the forms that work on all three. A build test for it stays an idea in `process.md`.
- **No Object of 32 Bytes by Value under AVX2:** user decision 2026-12-06. Codeforces is Windows x86-64, where GCC aligns the stack to 16 bytes: cross-built and run under `wine`, 13 of 18 AVX2 builds of the `05-modint` fixtures faulted on an aligned 256-bit store to a stack slot of a closure passed by value. `03-cpp.md` (Codeforces Portability) now forbids it for a function that may stay out of line; an `always_inline` kernel makes no such copy. A standing `wine` run stays an idea in `process.md`.
- **Which Rows Count in Mixed Rows:** user decision 2026-12-06. `05-testing.md` named row families without saying which rows enter a mean, so unchanged families and noise pulled every mean towards 1. The reading C03/C16 had applied since 2026-11-30 is now the rule: a changed row, a family without one left out, one family an operation.

## 2026-12-06 Line Length

- **A Cap of 135 Characters without Indentation:** user decision 2026-12-06, asked for during `/finish C03`. `03-cpp.md` had no line-length limit, and `01-Core/05-modint.hpp` held 96 lines over 135 characters, the longest of 293, which no diff view or notebook column shows whole. Of 120 (the comment cap, 2,056 lines over it in the 192 headers of `01`-`07`), 135 (1,196) and 150 (653) the user chose 135 and accepted a second number beside the comment cap.
- **Breaks at White Space Only:** A break never changes the token sequence, but for a string literal split into adjacent literals, which the compiler joins again, so the compiled code is the same; a header's evidence is that comparison. The forms follow the brace and list rules `03-cpp.md` (Style) already had; a wrapped list of values is laid out as a whole, every line filled to the cap, after the user found a list left with a short line in the middle ugly.
- **With the Conversion:** `05-modint.hpp` was wrapped in C03 before it landed. Every other header takes the cap when it is converted to the comment shapes: by the package that next changes it, or by SUP35 and SUP36, whose rule (`03-cpp.md`, Comments, Conversion) now names it. No file is on `CONVERTED` without the cap, so one list serves both. Python modules keep the style of `04-python.md`.
- **Aligned Continuations:** user decision 2026-12-12, asked for during `/finish C03`.
  - The user found a continuation one level deeper poor to read (`uint neg = symbolMask<2>(m) ...` followed by `    ^ symbolMask<13>(m) ...`) and asked for a rule without ambiguity.
  - Of three forms (aligned under the first operand with the operator leading; the same with the operator trailing, which the user had preferred; the rule of 2026-12-06) the user took the first, on the argument that a leading operator marks the continuation and is not lost at the end of a line of up to 135 characters, and that `?` and `:` chains follow the same rule.
  - `03-cpp.md` (Style) defines the column for each kind of break, counts a continuation from its statement's indentation so that the cap keeps its meaning, and keeps one level deeper for a statement that has no such column or does not fit from it; wrapped lists are unchanged.
  - Applied to `01-Core/05-modint.hpp`, the only converted header, in the same run (21 lines), with the unchanged token sequence as evidence.
  - The validator counts continuations the same way (`20-consistency_tester.py`).

## 2026-12-07 Optimization Rounds

- **A Cap on the Review and Optimize Cycle:** user decision 2026-12-07, during `/finish C03`. C03 had reached its fifteenth review:
  - Every round adopted candidates, the adopted code was new code to review, and the reviewer, asked for every candidate it saw, named more, so the rule that a pass must name none before the sweep ends had no guaranteed end.
  - The gains fell from 20% to 60% on headline rows in the first rounds to moduli such as 10 in the last, while review 15 found no wrong answer.
  - A package now gets at most 8 rounds with a Core full header and 3 otherwise (the user's numbers; 5 and 2 were proposed), ends early with the first round that moves no headline row family by more than 3%, and closes with one review that asks for no candidates (`05-testing.md`, Benchmarks, Rounds).
- **What Stays Open Is Filed, Not Dropped:** A candidate open when the rounds end gets the verdict `follow-up` and a line on its package, which stays `verified`; `/finish` measures none. The full gate on the final header is a record: its losing rows are trade-offs, and a correctness fix after it reruns only the rows it touches.
- **The Leaders First:** `/speed-sweep <Pxxx> scout` runs before a Core full package's first round, so that discovery starts from the fastest submissions' code instead of from what each review happens to see. C03/C16 keeps the order it had (`verify` after landing, its findings follow-ups with 3 rounds of their own).

## 2026-12-11 Library and Plan Restructure

The user found the library hard to use in contests (`grab dijkstra` printed 175 lines, and a struct's public operations sat among its helpers) and the plan hard to follow (two kinds of IDs, an order kept in two places, 262 Esoteric rows), and decided each point below in one discussion. The helper rule is in the guides now, so that `/finish C03` applies it; restructure packages apply the rest after C03 lands, and until then the guides' current rules stand.

- **Helpers under `protected:`:** replacing the rule of no `private`, Refinements and Superseded Proposals above. About 45 helpers of modint's `Value` and eight of `LazySegmentTree` sat among the public operations. `protected:` rather than `private:`:
  - 41 structs in 14 headers derive from library structs (`MontContext` calls its base's helper `fill`) and the modint tests call `inverses`, `fareyWords` and `rootFixed`.
  - Both keep working, a tester through a derived struct.
  - Helpers come last, since member bodies see the whole struct; fields stay public.
  - Access labels change no generated code, as the `requires` tests read only types and constants, which stay public.
  - A Core full header shows it by identical machine code instead of timing.
  - Python helpers start with `_`.
  - Rules: `03-cpp.md` (API Contracts, Style, Comments), `04-python.md`, `05-testing.md` (Benchmarks).
- **Lite Forms:** A Lite form is a short self-contained copy of one contest operation, for pasting and for the notebook:
  - The suffix `Lite`, a file `<prefix>-<stem>_lite.hpp` beside its header sharing its row, tester and evidence, at most 100 lines as `grab` prints it (88 since 2026-12-12, for the cap and the trigger alike: Printable Library Types and Debug, Debug Lite; Blindspot Check, Lite Trigger) (the user's number; the reference notebook `95-Resources/13-Papers/076-algorithm_competition_template-cirnonine9_2026.pdf` (CirnoNine9, github.com/CirnoNine9/algorithm-competition-template, its A4 release; filed by restructure R1) has a median entry of 40 lines, and 57 of its 64 entries fit in 100 lines of its looser style).
  - The main operation keeps the fastest algorithm and further operations fill the rest.
  - A slower algorithm kept for less memory gets its own form. "Mini" keeps its Core meaning, the user keeping the two words apart.
  - An operation gets a form when `grab` prints more than 100 lines for it after the grab fixes and its row is Basic or the notebook selects it (Claude's recommendation, which the user asked for).
  - Claude's defaults, accepted: using asymptotically less memory becomes a fifth reason in `01-principles.md` (Priority) everywhere; the identical-code proof is required of Core full headers only; a Lite form takes its number type as a template parameter without a default; each folder states one input convention for its Lite forms.
- **One Kind of Package:** The P-numbers go: each batch becomes a package under its batch ID, tracked references are rewritten once, and one table in the plan's history decodes old commit messages.
- **One Work Order:** `99-Workspace/00-Order.md` is retired once its ordering decisions, waits, steps and the prompts P1 and P2 are in the plan and in tracked skills. `01-prompts.md` opens with the one next command and a short queue of open work per track (core, contest, support, research). The order is stable: `rank` only places new packages and `plan.py move` reorders; steps other than `/package` are entries of the order.
- **Completeness over Contest Catalogs:** replacing in part the catalog lists of 2026-11-27 and 2026-11-28. Completeness is measured against judge problem sets, contest libraries and notebooks, and contest wikis; software libraries, textbooks, papers and encyclopedias inform algorithms, optimality and correctness but add no task. A candidate with only such sources goes to a backlog that stays searchable and is promoted when a contest source appears; each of the 119 planned rows that cite only such sources is first searched for a contest source; coverage is reported per catalog. This returns to the Scoped Completeness of 2026-09-27.
- **Topics:** Inventory sections become topics, each row with a Tier column, so that the rows of one task sit together whatever their tier (the segment-tree rows of `02-Data Structures` are spread over all three tier sections).
- **Then a Freeze:** After the restructure, the rules freeze for about ten packages except for a wrong answer or undefined behavior.
- **Coverage Replaces Mutation Testing:** `05-testing.md`, Coverage; Mutation Testing; replacing 2026-11-03 Mutation Testing in /package and its later refinements.
  - 53 evidence documents record campaigns: 22 test additions, 670 survivors argued in writing, several user decisions on single survivors, and no wrong answer or undefined behavior found.
  - A Core campaign takes up to a day (C03), a contest one minutes to tens of minutes plus the writing.
  - Their finds were lines no test reached, which one instrumented build and one run per configuration show with `gcov`; oracle strength stays with the independent-oracle rule.
  - The user dropped the campaigns for every profile.
  - `04-mutation.py` stays optional.
- **Impact Tables:** `01-principles.md`, Scope Discipline. Each review in this discussion surfaced new gaps because it was made from memory; a whole-tree search of each changed term, grouped by area, found seven more at once. A change to a rule, name, layout or tool, and every claim that nothing is missing, now ends with that table. It replaces no text:
  - It makes "Nothing is dropped or decided silently" checkable.
  - The same day the user added a count (the recheck covered 118 rows while 134 mixed-source rows waited unannounced): a decision about library content states how many items it covers now and which package takes the rest.
- **ICPC, Olympiads and More Contest Sources:** At the user's request, asked to be complete, the contest catalogs grow from 77 to 216 source keys, each verified by a fetch or, where marked, a search:
  - ICPC, CCPC, the Open Cup, training camps and the Universal Cup.
  - The IOI, EGOI, China's NOI series and national and regional olympiads with their archives (OI-TED, archive.uoi.ua, archive.algo.is).
  - Further judges and aggregators across China, Russia, Taiwan, Vietnam, Korea, Eastern Europe and the Americas, Meta Hacker Cup, Yandex Cup, Google's archive and Topcoder's.
  - Codeforces Gym, EDU, acm.sgu.ru and its article catalog under CF.
  - Contest books (tables of contents unless a copy is placed), the Chinese national team papers and the *Olympiads in Informatics* journal.
  - Contest write-ups on cnblogs, CSDN, Zhihu, Qiita and Hatena; practice sites.
  - More contest libraries and team notebooks (`09-sources.md`, Source Keys). jiang.ly, which the user named, is another domain of QOJ, and the user set how its mirrors are tried and its statements read, with Claude's four fixes (`09-sources.md`, Judge Access): symbols checked on the PDF, exact text from raw HTML or PDF, throttled and cached requests, and only cited statements filed.
  - Sites that refuse tools (a Cloudflare or proof-of-work check, a login, statements drawn in the browser) stay listed.
  - The research records what it could not open.
- **Source Lists Compared:** `09-sources.md`, Source Keys.
  - Each time the user asked "anything else?", another round of sources turned up, because the impact rule measures the repository, and a list of outside sources has no closed set. "Complete" now means compared against four published lists (clist.by's resources, the Codeforces catalog's Libraries, awesome-competitive-programming, the USACO Guide's olympiads page), each entry without a key added or listed as left out with a reason.
  - No earlier text covered this, so none is replaced.
  - Two Judge Access fixes followed: a problem no QOJ mirror serves is reported as not on the mirrors, since they may trail qoj.ac, and other judges' pages are decoded in their declared charset before validation (acmp.ru serves windows-1251).
  - Its first run (2026-12-11) added 34 keys and links on seven, and listed every other entry of clist.by's 139 resources and the awesome list as left out with its reason (`23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Did the Source Lists Add?).
  - The Codeforces catalog, refused at codeforces.com, was read through codeforces.me.
  - The user set the Codeforces access rules then (`09-sources.md`, Judge Access: the documented API, codeforces.me as its fallback, statements and blog bodies not assumed).
- **Not Done Reasons and a Request Checklist:** `01-principles.md`, Scope Discipline; `/finish`, Ledger and steps 7 and 9. The user had to keep prompting before a request was covered, and `/finish` reports listed as Not Done work that should have been done or asked:
  - The closing list accepted any reason, nothing fixed how far a request reaches, and nothing checked the report.
  - Not Done now holds only four reasons (declined or postponed when asked, a job still running, a follow-up filed on another package or model, a deliberate blocker), replacing "with its reason" there and "still lists what remains" in `CLAUDE.md`.
  - Every request starts with its checklist, which replaces no text.
  - `/finish` enforces it at once rather than in R1, at the user's request, so that C03 finishes under it: ledger states `declined`, `waiting`, `filed` and `blocked`, and `gaps.py --not-done`, which prints the report's list and refuses while a row is open or asked.
  - Asked what else the reasons miss, the user added three: a usage limit that resets (the web-search budget) counts as waiting; a hand-over (`/package` to `/finish`, `/pause`) is listed under Handed Over with the command that continues it; a subagent's not-done items are the main session's to do, ask or give a reason, never relayed as they are.
- **Before the Freeze:** Asked what else to settle before the rules freeze, the user adopted the four open ideas of `23-Sweep Ledgers/process.md`, built in R1:
  - An integration check of the AVX2 pragma form of `03-cpp.md` (Headers) on each compiler.
  - The AVX2 fixtures of Core full headers cross-built with mingw and run under wine where both exist (13 of 18 faulted on 2026-11-29).
  - The result cache for the infint, poly, fastio and contest runners once their binaries read only their arguments and input.
  - A gate's third pass in `06-compare.py` rerunning the whole binary with one logged value a pass, since rows depending on earlier state read 0.61–0.69 in one gate and 2.9–3.4 in the next on unchanged code.
- **Access Rules before the Freeze:** Three access rules joined `09-sources.md` (Judge Access): the QOJ habits for every site, a web-search budget, and headless Chromium for pages only a browser renders.
- **`/reflect` before C03:** `/reflect`, never run on this clone, runs before C03 lands rather than as R1's first step: a correction recorded later would not reach C03, since new rules apply forward.
- **Mutation Sections Condensed:** The 53 `## Mutation Testing` sections of evidence documents (174,000 characters) are condensed in R1, after C03 lands, each to one History line (date, mutants killed of total, tests added, the commit holding the full record); the tests the campaigns added stay.
- **First `/reflect`:** It read 934 of the user's messages in 69 sessions since 2026-11-11:
  - 213 corrections had reached their owning files, 11 were today's restructure decisions awaiting R1 to R5, and 14 were missing or partial.
  - The user applied all 14:
    - Questions that stand on their own and every user question answered (`CLAUDE.md`).
    - Hand-run steps as complete commands naming their machine (`CLAUDE.md`).
    - Work while the user is away (`01-principles.md`, Scope Discipline).
    - Source requests checked before asking and placed files checked before filing (`01-principles.md`, Evidence).
    - Support changes that name how they survive Claude Code changes (`01-principles.md`, Impact).
    - A time limit on scratch binaries, identical machine code sparing the test rerun, guards reachable only with assertions off as a coverage reason, no table sized to one CPU's caches (`05-testing.md`); citations by current heading text (`02-structure.md`).
    - Shared changes despite another session's edits, and waiting for a landing in progress (`01-prompts.md`).
    - Installs without telemetry or extras and the WinApps VM off for timing (auto-memory).
  - The shuffled-link mode of `06-compare.py`, chosen 2026-11-19 and never built, is built in R1.
- **Contributors Keep More:** Asked how the day's changes affect contributors, the user (the maintainer, more conservative than a contributor may be) decided, for R1:
  - In a contributor's session the contributor may only choose options that keep as much or more, anything that keeps less is left open for the maintainer, and their answers are recorded as `contributor decision <date> (<login>)`, never `user decision`.
  - `/merge-pr` lists what a pull request narrows against `master` (operations removed or renamed, status changes, omissions added, Contracts or Limits changed, tests deleted or weakened) for the maintainer's yes, each other line a finding.
  - The contributor's `/finish` report goes into the pull request body, which `/merge-pr` lists as untrusted text.
  - The gates add the coverage run and the testers of headers that include a changed header.
  - The contributor flow gets one end-to-end dry run against a local bare repository before the first real contributor.
- **Contributors Today:** Today the contributor is the user of their own session, so a decline reads as a valid Not Done reason, the `/finish` ledger and report stay on their machine, and only lines that say `user decision` are flagged.
- **Process Audit:** The user pays for `/merge-pr` and asked that every process be necessary and free of bloat, merging fast on few tokens. Decided:
  - The audit starts at once rather than in R1, covering every skill, agent, hook, check stage and loaded guide by measured cost and catches.
  - An item is cut only when another step does the same thing, or when it caught nothing in the recorded runs and another step guards the same failure, each cut with the user's yes.
  - `/merge-pr`'s independent review stays but runs by risk: high effort for contest packages, xhigh only for Core full or after a failed gate, reading the diff, the gate results and the narrowing list and rerunning nothing the gates ran.
  - On 2026-12-12 the user approved all seventeen proposals (A1 to A8, B1 to B8, C), to be applied in R1 after C03 lands so that C03 finishes under the tools it started with.
  - Skills: `/restyle` and `/plan-status` are deleted, `/prune` merges into `/package` step 4, the never-filled experiment field leaves both skills and the finish log, and `/tidy` step 1 drops the path, row and status checks the validator and `plan.py check` repeat.
  - Checks: the harness Stop and SubagentStop hooks are dropped (1,325 runs printed nothing, and the prompt and tool-call checks guard the same case).
  - Validator runs that repeat a hook, `07-checks` or the merge gate are dropped, among them `/merge-pr`'s plan-check gate.
  - `/merge-pr`'s second review reads only the fix diff and the first review's findings.
  - Output: the validator scans only the Markdown git tracks or would track and prints errors and counts by default, hook reports print only changed lines, the memory-cap hint stops matching `$(...)` and paths, and `01-run.py --filter` skips integration.
  - The edit hooks and pre-commit also run the validator on tool scripts and `99-sources.json`.
  - Guides: `02-structure.md` loads only for the library folders' indexes, and about 6,350 characters that repeat a rule are condensed to links, including memory's `/merge-pr` close rule, which moves to that skill.
- **Memory Rules Formalized:** 2026-12-12. Asked what Claude's auto-memory still held unformalized, the user moved two rules into `CLAUDE.md`, because they hold on every machine, not just theirs:
  - Scratch work worth keeping is copied to a durable git-ignored path before a stop (every scratchpad is reaped after 24 idle hours), and no command is detached (the 2026-11-18 crash).
  - The QOJ statement path of 2026-12-11 failed (`/statement/en` answered 404 on two mirrors), so the user's corrected procedure replaced it in `09-sources.md` (Judge Access): start at the problem page and follow the statement, PDF and language links it lists, never a guessed URL.
  - Its three URLs are recorded as a manual recheck, not an automated test, since tests make no network requests.
- **Lite Forms in Python:** The Lite selection applies to `08-Python` too, measured when R5 fixes `grab`.
- **Recheck of Reference-Only Rows:** Seven agents checked the 118 planned rows whose sources are all references (1,386 operations) against the contest catalogs:
  - 275 operations have a contest source, 78 an unconfirmed lead, 1,033 none.
  - Every agent used up the session's 200 web searches, so 346 verdicts rest on library file lists and judge title lists alone (`.claude/pause/r3/`, local).
  - The user decided how R3 acts on them: a contest source counts only for exactly what the contest asks (the 3D hull keeps a 3D operation, never the d-dimensional one, which goes to the backlog); a row keeps its operations with a contest source and moves the rest to the backlog; weakly checked verdicts get a second search before anything moves.
  - P288 (death probes naming their assertion) is dropped: without mutation testing its gain is small, since it concerns only input that already breaks a contract.

## 2026-12-12 Printable Library Types and Debug

The user asked for every library type to print under `debug`, with a short debug for typing at an onsite. Rules for R1 to place in `01-principles.md`, `03-cpp.md`, `02-structure.md`, `05-testing.md`, `04-python.md`, `07-notebook.md` and the debug notes; new packages rework debug (on Opus, like Debug Lite: user decision 2026-12-12), write Debug Lite and a Python debug; the per-folder conversions add each type's printing and its test, with Python `__repr__`.

- **Where:** Each header makes its types printable.
  - Debug knows printing protocols only and never names a library type.
  - `<<` is the contest output form.
  - A type whose `<<` prints more than one token also has the hook `debugView(x, out)`, a template only debug instantiates, describing the type with `out(value)`, `out("name", value)` or `out.node(depth, label, value)`.
  - Hooks report nodes by index and never follow pointers.
  - Printing is stated once for every type, not listed per inventory row.
  - Hooks and line counts (user decisions 2026-12-12, after the Blindspot Check): `grab` keeps the hooks, since an online contest is debugged locally on the file `grab` wrote and the judge never instantiates them; the notebook prints them marked optional behind a builder switch, on by default; no line count includes them, the 88 lines that give an operation a Lite form included.
  - Debug Lite calls the hooks, printing `out.node` as a flat list, when that fits its 88 lines.
  - Otherwise it prints library types through `<<`, without asking.
  - Matrix and BitMatrix `<<` become plain rows (follow-ups).
  - A Modint also shows a small fraction such as `499122177 (1/2)` (follow-up on C03).
- **Format:** Brackets `{}` for standard containers, `[]` for library containers and records, `()` for tuples, maps `{key: value}`.
  - A signed 32-bit integer of magnitude at least `INF32`, or a signed 64-bit one at least `INF64`, prints `INF` or `-INF`, and so does a floating-point infinity (user decisions 2026-12-12, replacing values equal to ±`INF` only: a sentinel that drifted, such as `INF + w`, still reads as `INF`; an overflowed value prints so too, which `Debug::all` shows exact, as `Debug::bin` and `Debug::hex` show bits).
  - Unsigned integers (hashes, masks) and 8-, 16- and 128-bit ones always print their value.
  - An InfInt or InfIntMini infinity prints `INF` or `-INF` through `<<` (user decision 2026-12-12; lowercase only where the caller asks for lowercase digits, and `read` already accepts any letter case); strings and chars escape control characters.
  - Layout as numpy: nested levels one element per line, continuation indented one space per open bracket, a blank line between blocks of depth 3 or more, a string counting as a level, every number padded to the widest in the value, floats aligned on the decimal point (all in exponent form when one needs it), commas kept.
  - Arrays (`std::array`, C arrays) are sequences and print `{}`, not `()`: fixed length does not make a tuple, and a dp table is a collection.
  - Only sequences (ranges, strings, library containers) start new lines.
  - Tuples, records' fields and scalars stay inline, so a vector of pairs prints on one line and a vector of arrays one aligned row per line.
  - Numbers are padded only when the value spans several lines (unlike numpy).
  - A library type's plain view replaces only a sequence's outer `{}` with `[]` (Poly `[1, 2, 3]`; a point stays `(1, 2)`, a Modint a bare number).
  - Records `[name: value, ...]` without a type name, on one line when it has no line break and fits 120 characters, else one field per line indented two spaces.
  - Graphs print adjacency by vertex `[0: {1, 2}]`, weighted edges `(to, w)`, automata transitions per state.
- **Limits:** numpy's: a value over 1,000 elements shows the first and last 3 of each range with `... N more ...`; a number or string over 1,000 characters its first and last 30; one `debug` line prints at most 1,000 times, then reports how many it suppressed; `Debug::all(x)` prints in full, numbers exact instead of `INF`. `debug(x)` prints contents; `Debug::tree(x[, levels[, zoom]])` draws the node tree with `tree`-style lines (`├─`), 8 levels by default, zoom `l, r` or a vertex; `Debug::dot(g, file)` writes Graphviz for graphs and automata.
- **Extras:** `Debug::slice` becomes half-open; unordered containers print sorted by key; `Debug::bin(mask, width)`, `Debug::hex(x)`, `Debug::indexed(v)`; `debugv(expr)` prints and returns its value; colour off when stderr is not a terminal; each call flushes `std::cout` first. Debug output goes to a file through the shell (`2> dbg`).
- **Debug Lite:** Prints the same text as debug for every value it handles, without trees, Graphviz and helper functions, at most 88 lines (188 since 2026-12-22: Debug Lite at 188 Lines); if it cannot fit, its package asks which features drop. The Lite cap is 88 lines for every Lite form, and an operation gets a Lite form when `grab` prints more than 88 lines for it (user decisions, replacing 100 in both).
- **Python:** Classes get `__repr__` with the same contents and names; a small debug helper follows the same rules without trees and Graphviz, its `INF` threshold `INF64`'s value, which it exports as `INF` (user decision 2026-12-12; Python integers have no width, and `08-Python` has no template), enabled by a `LOCAL` environment variable the local runner sets (the user left the choice to Claude: `__repr__` alone lacks the limits, `INF` and alignment).
- These replace the debug items the 2026-10-06 sweep left out (`01-Core/Docs/00-notes.md`, Template and Debug): one row per line, `INF` spelling, tree drawing, hex printing, a value-returning debug (`debugv`) and colour auto-off.

## 2026-12-12 Blindspot Check

Asked which rules, gaps, contradictions and open decisions were still missing, the user had three read-only checkers audit the rules against each other, against the tools that enforce them, and the past mutation finds against the coverage run (`.claude/pause/audit/D-*.txt` on the maintainer's machine). Decisions:

- **Interim Rulings for C03:** Sent to the running `/finish C03`: @reviewer on Fable at the package's effort; coverage commands written into the evidence; the `protected:` move treated as a speed change until R1's identical-code check; a changed-rows gate after a correctness fix keeps the Comparison record current (2026-12-07). R1 corrects `/finish` and `gaps.py`.
- **Compile Targets:** Contest catalogs decide which operations exist, not where the code compiles; the targets stay Codeforces, AtCoder and Library Checker (`03-cpp.md`, Toolchain and Judges).
- **Background Agents:** An agent whose work outlasts a few minutes appends its results to a durable file as it goes; a session runs at most 5 agents at once (`CLAUDE.md`, Models and Delegation; lowered to 3 on 2026-12-20, 2026-12-20 Tidy Answers, Three Agents at Once). Both pauses for the usage limit on 2026-12-11 and 2026-12-12 lost nothing only because the briefs asked for it, and the second came with 9 agents running.
- **Mutation Sample:** from R1 on.
  - C03 finishes without it.
  - Past changed-lines campaigns made a median of 24 mutants and left a median of 1 survivor (17 of 36 none, about 2 minutes of machine time).
  - Of 293 test gaps the campaigns found, the coverage run would have found 3 to 20%, missing 145 boundary values the tests ran past and 90 cost-only changes.
  - Each package therefore also runs at most 50 mutants on its changed lines as a stage of its final checks.
  - Each survivor gets a test or a one-line equivalence note, and the evidence keeps only the counts.
  - This replaces "no campaign is required" of 2026-12-11 for packages after R1; whole-file campaigns and survivor tables stay gone.
  - Core full headers skip the sample (user decision 2026-12-12, on the timing of the skills): their testers run exhaustive small domains and boundary fixtures under up to eight reviews, coverage and sanitizers; the one Core campaign (Barrett, 132 mutants) left only equivalent survivors and modint's eleven planted defects were all caught, while one modint test build takes about 3 minutes to compile alone (`96-Local Testing/Docs/00-parallel.md`) and a mutant rebuilds several, so a sample of 50 could take hours.
  - Core minis keep it.
- **Floor Compiler in Quick Mode for Core Full:** A Core full header's final checks run its testers on `g++-14` in `quick` mode, not `full` (`05-testing.md`, Package Checks): on modint that stage took 87 minutes per run, while quick mode still compiles every build on the floor compiler and runs every fixture once; only a floor-specific code-generation fault that needs full mode's larger inputs goes unchecked. Contest packages keep `full`, which costs them a minute or two. `07-checks.py` follows in R1.
- **Rounds:** Optimization rounds belong to Core full packages only; "3 otherwise" in `05-testing.md` (Rounds) means a Core full header's follow-ups and minis (wording fixed in R1).
- **Contributor Pull Requests before R1:** they wait for R1, which removes the mutation-record gate; no interim override.
- **Merge Gates:** they add the operation extraction check (`05-extraction.py ops`, about 4 minutes) and one stress round of the changed headers' own testers (R1, with the coverage run and dependents' testers), and rerun the mutation sample of the changed headers (about 2 minutes on a contest header) rather than trusting the recorded counts.
- **Python Coverage:** Python modules (`08-Python`) get a coverage run with the standard library's `trace` module under CPython, every unreached line given a test or a reason as in the C++ run; they get no mutation sample, whose tool mutates C++ only (R1: `05-testing.md`, Coverage; `07-checks.py`).
- **Clang as a Checker:** `03-cpp.md`, Toolchain and Judges; `05-testing.md`, Coverage.
  - C03 built the modint tester with clang's source-based coverage, because gcov's block counts could not tie many branches of the template-heavy header to its source.
  - Clang then rejected a generic lambda naming `C::mulWide` for types without it, which GCC accepts but the standard makes ill-formed (no diagnostic required).
  - The fix changed 6 of 40 `g++-15` builds and so cost a speed-gate rerun.
  - Asked how such checks are settled, the user confirmed what C03 did: clang may serve as an extra check, the `g++` coverage run stays the record, and a clang rejection is fixed only when the code is invalid C++, since a future GCC may reject the same code.
- **Coverage Tools by Role:** `05-testing.md`, Coverage; user decision 2026-12-13 on C03's proposal, replacing the optional clang run of Clang as a Checker. In C03's coverage run, gcov's branch arcs mostly could not be tied to source lines of the template-heavy modint header, while clang's source-based coverage maps each branch to its source position.
  - Each tool now has one role:
    - Gcov on `g++` for lines, the record on the target compiler.
    - `clang++ -O1` with `llvm-cov` for branches, now required.
    - gcov's arcs are ignored, except for a tester clang cannot build for a clang-only reason, whose evidence names it.
  - The cost is a second instrumented build of each tester, and clang and `llvm-cov` become required tools (R1 lists them in `/setup-check`).
- **Files Changing under a Run:** `05-testing.md`, Package Checks. C03 has kept its header read-only between edits since an accidental editor save on 2026-11-27, but that lock is no guard:
  - `sed -i`, git and an editor's overwrite prompt replace the file anyway, and it proves nothing about what a run built.
  - Speed comparisons already record header blobs.
  - Tester runs and `07-checks.py` noticed no change during a run of hours.
  - The user chose a hash check in `07-checks.py` (start and end, failing on a change) over the lock as a rule, the lock made by the tool (a killed run would leave files locked), or waiting for the process batch.
- **Fallback Order for Judge Pages:** `09-sources.md`, Judge Access. Of the research's page failures, mirrors rescued many but unevenly, and 21 verdicts stayed unread or rested on a search snippet. Every page the work needs now goes through one order before it counts as unreadable:
  - A retry and `curl` after a temporary failure, the headless browser for pages that need scripts, a plain 403 retried with a desktop browser's headers at the usual pace, unreadable after two failed attempts (no `robots.txt` condition, user decision), then the listed copies of the judge (a data list); challenge pages and logins are never passed.
  - The 21 verdicts are rerun through it in the recheck after the research.
  - Later the same day the user supplied a list of archives and mirrors, generated by an AI, to review and use only where it holds up: PTEZOJ (POJ), BGCoder (TopCoder), the ICPC contest archive and the Wayback Machine (reached through its alias `wayback.archive.org`, since the local router answers no address for `web.archive.org`) joined the list after their pages were read, with an attempt cap, no bypassed certificates and no number substituted across judges; a text-extraction proxy (it would fetch refused pages for us), CAPTCHA-gated archives, Common Crawl and the evidence taxonomy were left out.
- **Capable Forms Stay:** revising the exact-match rule of 2026-12-11, Recheck of Reference-Only Rows.
  - The second research pass found 416 planned operations whose contest sources ask only a special case, spread over 191 headers.
  - An operation that returns what the asked one does plus a witness or reconstruction (the items of a knapsack, the path, the matching) stays planned, as Priority's "more capable" keeps it (`01-principles.md`).
  - A pure generalization (any dimension, any field degree, a dynamic or weighted form of an asked static or unweighted one) still goes to the backlog, and the asked special case is added where the library lacks it.
  - R3 sorts the 416 into the two groups.
  - Only 24 of them sit in the 43 headers where nothing else is asked, so the choice changes the number of operations far more than the number of rows.
- **Sources of the Scope Research:** R3 files the statement behind each operation it keeps or adds (`95-Resources/00-index.md`, Filing); the statements behind other verdicts are cited by judge, problem id and URL, and their cache stays git-ignored on the maintainer's machine (R1 writes the exception into the Filing rule). Pages already failing on 2026-12-12 (the ICPC Live Archive gone, POJ answering 502) are listed for the user, who looks for a way to keep them.
- **Reports:** Every skill's report ends with the closing lists; a line cap (`/pause`, `/reap`, `/setup-check`) counts only the text above them. The request checklist needs no table of its own: done items show in the report, asked ones as the answers, and anything not done goes under Not Done with one of the four reasons (`01-principles.md`, Scope Discipline; the skills follow in R1).
- **Leftovers:** When a package lands, `/finish` step 7 deletes `.claude/finish/<key>-proto/` and every `/pause` handoff whose name starts with the key (R1).
- **Away:** The user says when they leave and return; the session records both in its ledger, marks the decisions made between, and lands nothing until the user has seen them (`01-principles.md`, Away; `/finish` follows in R1). The durable copy of scratch work is exempt from the Away cleanup.
- **Impact Tables:** stay for rule, name, layout and tool changes and for "is anything missing" answers; `@reviewer`'s package reviews are not such reviews (R1 adds the table to `/reflect`, `/tidy` and renaming packages).
- **Unopened Sources:** Only a source whose content would decide an operation's inclusion, contract or correctness is asked for; pages a catalog sweep is refused go into its ledger with their URLs.
- **Data outside the Freeze:** The source-key table and the QOJ mirror list are data any session updates with a dated note.
- **Fable Work Is Maintainer-Only:** (`CLAUDE.md`, Git), matching `plan.py`, which blocks every package on Fable, the modint mini batch and two support packages included.
- **Orphaned Candidates:** The candidates waiting for the one-problem omission sweep of the SUP26 note (NetworkX `is_aperiodic`, maspypy `other/`, composition with x+1, Schröder numbers, transversals) go to R3's backlog with their leads; no separate sweep.
- **Lite Trigger:** An operation gets a Lite form when `grab` prints more than 88 lines for it, the same number as the cap (replacing 100 in the 2026-12-11 entry).
- **Rows:** `<<` and `>>` stay operations in the inventory rows (contest input and output); `debugView` is a debug protocol defined inside the type and is not listed (R1 adds it to the non-operations of `03-cpp.md`, `02-structure.md` and `01-principles.md`).
- **Debug Model:** The template, debug and Debug Lite follow the Contest profile's rules on Opus, since none is timed (`CLAUDE.md`, Models and Delegation; R1 adds Debug Lite to the exemption in `01-principles.md`, Profiles).
- **`@researcher`:** stays without a shell: it lists the pages it needs exactly (curl, a PDF read, a browser), and the main session fetches them (`09-sources.md`, Judge Access).
- **The Rest:** R1 applies the other verified findings of the checkers as corrections (about 50: stale citations and counts, the reviewer model in `/finish` and `/prune`, support targets in `07-checks.py`, the handoff cut marker in `resume.py`, missing tools in `setup_check.py`, a shell-guard refusal of detached commands and others), following the decisions above, and checks the parts the checkers left unread (the folder notes, the package sections of `duplicates.md`, a side-by-side pass of `02-structure.md`, `03-cpp.md` and `05-testing.md`, the rest of `harness.py` and `shell.py`, planned packages' notes, the plan and testing Docs) while it edits them.

## 2026-12-13 Coverage Reasons

The coverage run of `01-Core/05-modint.hpp` left 99 of 728 branches one-sided, 57 of them for reasons outside the four the rule named: 39 run only in constant evaluation, which static assertions test, and 18 are outcomes no input of the domain reaches at run time (a correction for a target whose `long double` is a `double`, a locale without a character facet, a token more than `INT_MAX` bytes into a buffer, a guard that holds at every call).

Asked during `/finish C03` whether to accept the listing, extend the rule or write the tests that can exist, the user accepted the listing and had the rule extended at once, not noted for a later process batch. `05-testing.md` (Coverage) gains two reasons: code that runs only in constant evaluation and that a static assertion tests, and an outcome no input of the domain reaches at run time, listed with the argument or the input it would need. The alternative of a test with a 2 GB token was not taken.

## 2026-12-13 Violated Preconditions in the First Review

`03-cpp.md` (Toolchain and Judges) requires a call past a violated precondition to stay bounded once `NDEBUG` removes the assertion, and no step tested it: the reviewer's checklist asked only for a probe of each precondition in the checked build.

In C03 the gap surfaced after the final checks, when reviews 19 to 21 broke each precondition of `01-Core/05-modint.hpp` in builds without assertions and found two hangs (`batchSqrt` under the modulus 1 from 24 queries on, `trySqrt` of a word from 2 on under the modulus 1), each fix costing a rerun of the coverage runs, the final checks and a gate.

The user had the rule added at once: `.claude/agents/reviewer.md` (step 2) now makes every review break each stated precondition in a build without assertions, so that a package's first review finds these. It replaces no text: the checked build's probe (step 3) tests the assertion, this tests the code behind it.

## 2026-12-14 Indirect Includers in the Speed Sweep's Verify

`/speed-sweep` chose its problems by the judge sources that name the header (`rg -l '<header file name>'`), so `/speed-sweep C03 verify` reran the eleven linear-algebra sources and none of the 46 polynomial ones, which include `05-modint.hpp` through `16-poly.hpp` and were last submitted before the header's rewrite.

The user decided on 2026-12-14, the rules not yet being frozen for R1, that Verify also reruns each source that reaches the header only through another header, ours against the cached source of its last accepted submission, without leaders, and notes a problem more than 10% slower in two reruns; Scout keeps the direct includers, since the other header's own sweep ranks those problems against their leaders. The rule is in `.claude/skills/speed-sweep/SKILL.md` (Verify, steps 2, 3 and 5). It was first proposed in `23-Sweep Ledgers/process.md` and left that file when adopted.

## 2026-12-14 Restructure R1

Restructure R1 applied the rules decided on 2026-12-11 and 2026-12-12 (Library and Plan Restructure; Printable Library Types and Debug; Blindspot Check), the approved process audit (parts A to E) and the part-D findings, to the owning files and tools:

- the guides `01-principles.md`, `02-structure.md`, `03-cpp.md` (Lite Forms, Printing, Access), `04-python.md`, `05-testing.md` (Package Checks, Coverage, the mutation sample, Benchmarks), `07-notebook.md`, `08-contest-tools.md`, `09-sources.md`;
- `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `01-prompts.md`;
- the agents;
- the skills (`/prune` merged into `/package`, `/restyle` and `/plan-status` removed, `/judge-sources` and `/optimization-check` added from the prompts P1 and P2);
- the hooks (Stop and SubagentStop cut, commands that detach refused, reports limited to new lines);
- the tools (`07-checks.py` coverage, mutation-sample and hash stages, `06-compare.py same` and whole-binary third pass, the Windows and AVX2 pragma checks of `02-integration.py`, the validator's header, profile, Lite and Python 3.10 checks, the plan's refusals and away states).

The idea of `06-compare.py same` left `23-Sweep Ledgers/process.md`, adopted. R2 to R5 are the packages SUP37 to SUP40; the debug rework, Debug Lite and Python debug are SUP41 to SUP43.

- **Shared Lite Types:** user decision 2026-12-14; `03-cpp.md`, Lite Forms. The Lite forms of one folder that use the same small type (geometry's point) each open with it, byte for byte the same, so each stays self-contained; a paste of two keeps one copy, and the validator reports copies that differ.
- **Topic and ID Rules Wait:** user decision 2026-12-14. The rules for topics and for the one kind of package ID are written by R4 and R2, which build them, not by R1.
- **The Reference Notebook:** user decision 2026-12-14. `99-Workspace/板子.pdf` is filed as `95-Resources/13-Papers/076-algorithm_competition_template-cirnonine9_2026.pdf`, with the URL of its repository.
- **Decided without the User:** each the option that keeps more or changes less:
  - A web-search cap of 35 per agent (`09-sources.md`).
  - Debug Lite keeps the macro names `debug` and `trace`.
  - The minis keep their bounded rounds (3, early stop on their own rows).
  - P288 deleted rather than given a status, its work void with the mutation campaigns.
  - The new packages placed in the Foundations Re-audit phase.
  - The R2 focus holding the lists of Core full types without a mini and of gains awaiting a judge.
  - The finish log keeping its `experiment` column for old rows.
  - A rule-file change needs an entry here naming the file (`gaps.py`).
  - `/merge-pr`'s checks gate runs at `--jobs 1`.
  - A trailing `&` passes when the same command `wait`s.
  - The profile checks also cover the minis and `#pragma GCC optimize`.
  - A Core full fixture built on POSIX calls (`19-fastio_tester.cpp`) is replaced in the Windows check by its header built and run alone, with a note, instead of failing the run (follow-up on C04).

## 2026-12-14 Python Template

The user asked for a Python counterpart of the C++ template, with the best fast I/O, in place of the PyRival `FastIO` header pasted into each of their `99-Workspace/CSES` solutions; `08-Python` had no template (Printable Library Types and Debug, Python).

Decided by the user on 2026-12-14, the rules not yet frozen after R1: a library row `08-Python/_000_template.py` (`INF` and the `solve`/`main` test-case driver; prefix `_000` by the user's choice, an exception to the next free number of `02-structure.md`, Names, rather than shifting every module to free `_001` and `_002` as Core's template and debug have), from which `97-Online Testing/03-workspace.py` also generates `99-Workspace/template.py`, checked and protected like `template.cpp`.

The I/O row `_001_io.py` moves from PY01/PY40 to the new package PY49, so each reader is measured once on PyPy and the template takes the fastest; Python debug stays the small helper of SUP43, which now waits for PY49 and adds it as operations of the template's own row, since the template is pasted whole into each solution and the helper must be in it, since Python prints its built-in containers itself and the helper only adds output silent on the judge, variable names and `INF`; PY49 runs right after R2 to R5.

`04-python.md` and `02-structure.md` gain their lines about the template in PY49.

## 2026-12-14 Restructure R2

Restructure R2 (package SUP37) built One Kind of Package and One Work Order of the 2026-12-11 restructure in the plan tooling. `batches.json` is gone: each of its 520 batches is an entry of `packages.json` under its batch id with its own status, replacing the 350 P-numbered packages, and 23 entries are new: 22 steps (`/speed-sweep`, `/optimization-check`, `/judge-sources`, the omission sweeps and the process batch), each with a `command`, and C25, the modint recheck of the reducers. Tracks (core, contest, support, research) replace phases.

The order is stable: `plan.py add` places a new entry and `plan.py move` reorders, and `rank` is gone. `plan.py impact` prints the whole-tree search of the impact table, and `plan.py waiting` also lists the Core full types without a mini and the gains awaiting a judge. Every tracked P-number was rewritten once by a script, and `History/2026-12-14-package-ids.md` decodes old commit messages. `99-Workspace/00-Order.md` is deleted: its order became the core track, and its waits and steps became entries.

- **Old References:** user decision 2026-12-14. A reference to a package of several batches that its context does not settle names all of them, joined with a slash (`GE03/GE24/GE25`); ranges are listed out.
- **Follow-ups in Plan Order:** user decision 2026-12-14. `next`, `ready` and `status` take entries in plan order: a verified package with open follow-ups runs where it sits, no longer before every open package, which would have put 57 such packages ahead of the core order and kept suggesting C03 for its postponed follow-up; `move` places such a package.
- **Tracks:** user decision 2026-12-14. Contest holds every `02`–`08` package, the Specialist families last; research holds only the sweeps.
- **Decided without the User:** each the option that keeps more or changes less:
  - The manifest keeps the name `packages.json`.
  - A step takes an id like a package.
  - The notes and follow-ups of the 83 multi-batch packages that had any were split, sentence by sentence, to the batch each sentence concerns.
  - A verified batch whose limits its package's open work had covered got a Limits-recheck follow-up.
  - A hand-off citing a slash group was narrowed to the package that holds the follow-up.
  - The compaction hook's Target line drops its now redundant package id.
  - The open work in the notes of nine verified batches (ST04, ST06, MA06, ST07, ST23, GE24, ST21, GE44, DS31) became follow-ups.
  - The omission sweeps (RE01) wait for R3 (SUP38).
  - Deleted ids are kept in a `retired` list (MI30, PY11, SUP31) so that `add` never reuses them.
  - A login of `fu` and digits cannot claim, since its branch reads as a malformed follow-up tag.
- **Files Changed:** `01-principles.md` (Scope Discipline, Impact: `plan.py impact`), `02-structure.md` (Names: plan ids), `03-cpp.md` (Headers: the No mini record), `05-testing.md` (Benchmarks: `judge-unverified`), `00-index.md`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `01-prompts.md`, both session agents (`contest-session.md`, `core-session.md`), the skills `/package` (with `duplicates.md` and `items.py`), `/finish` (`gaps.py`), `/merge-pr` (`merge_pr.py`), `/speed-sweep`, `/optimization-check`, `/judge-sources`, `/omission-sweep` (`scope.py`), `/duplicate-sweep`, `/harness-audit` (`harness_audit.py`) and `/reflect` (`reflect.py`), the hooks `harness.py` and `resume.py`, and the tools `plan.py`, `worktree.py`, `03-consistency.py`, `05-extraction.py`, `06-compare.py` and `07-checks.py`.

## 2026-12-15 Restructure R3

Restructure R3 (package SUP38) applied Completeness over Contest Catalogs (2026-12-11) to the inventories with the second research pass ([00-scope-research.md](<23-Sweep Ledgers/Docs/00-scope-research.md>)). Each source key is marked contest or reference (`09-sources.md`, Source Keys, Kind), and the validator rejects a planned row that names no contest key. The matching rules the research followed, which lived only in git-ignored briefs, are now `09-sources.md`, Scope Matching. Operations no contest catalog asks for exactly are kept in the backlog ledger `23-Sweep Ledgers/backlog.md`, which `grab --find` lists with status `backlog`. The catalog index moved to `96-Local Testing/.catalog-index/`, which `00-Tools/22-catalogs.py` rebuilds and checks.

- **Apply as Researched:** user decision 2026-12-15. 2,114 operations moved to the backlog: 1,755 with no source, 6 with an unconfirmed lead and 353 pure generalizations; a name comparison of the other `08-Python` modules with their C++ rows moved 5 more, and `PackedArray`'s `size` followed its type; `rationalInterpolate`, which Core `16-poly.hpp` provides, left row 43 without entering the backlog. 93 asked cases joined their rows. 38 planned rows left the inventories, and their 37 packages were deleted with their ids retired.
- **I/O Match Only Stays:** user decision 2026-12-15. The 464 operations a source asks without their distinctive property stay planned, listed per header in [00-scope-research.md](<23-Sweep Ledgers/Docs/00-scope-research.md#which-operations-match-only-by-input-and-output-2026-12-15>). The package that implements one keeps it only for a Priority reason.
- **Matching Rules Written:** user decision 2026-12-15. The research brief's six rulings, its fix calls and the two sort calls are binding for later sweeps: a witness form that also widens the domain stays, and the whole table or every answer where one is asked is a generalization.
- **Unsorted Special Cases Stay:** user decision 2026-12-15. The 9 operations neither kind fits stay planned for their packages to settle.
- **A Mini for Every Core Full Type:** user decision 2026-12-15, given in the session that ran R2. Barrett, Montgomery, rational, bitset and fast I/O each get a mini (`03-cpp.md`, Headers).
  - It becomes a rule: every Core full type has a mini placed right after it, and `No mini (user decision)` stays only as an exception the user grants.
    - The template, debug and Debug Lite are not full types.
  - Core is renumbered once, by its own Opus rename package right after R5 (SUP40) and before C16: 01 template, 02 debug, 03 barrett, 04 barrettmini, 05 montgomery, 06 montgomerymini, 07 modint, 08 modintmini, 09 infint, 10 infintmini, 11 rational, 12 rationalmini, 13 matrix, 14 matrixmini, 15 bitmatrix, 16 bitmatrixmini, 17 sparsematrix, 18 sparsematrixmini, 19 poly, 20 polymini, 21 bitset, 22 bitsetmini, 23 fastio, 24 fastiomini.
  - Each new mini's package follows its full type's speed sweep and optimization check in the Core track.
  - The rows, plan entries and rule text follow after R3 lands.
- **Rule Files Changed:** carrying out Completeness over Contest Catalogs (user decision 2026-12-11) and the decisions above: `01-principles.md` (Completeness names the backlog and Scope Matching); `03-cpp.md` (a composition counts when a contest source names it); `09-sources.md` (Kind column, Scope Matching, the index path); `@researcher` (`researcher.md`: the backlog first, contest sources for compositions); `/omission-sweep` (`omission-sweep/SKILL.md` and `scan.js`: contest catalogs only, reference-only finds to the backlog); `setup_check.py` (qpdf and PyYAML, which `22-catalogs.py` needs); and, decided without the user as the reading that keeps prefixes stable, `02-structure.md` (Names: a new row numbers above the backlog's prefixes too, which the validator checks).
- **Decided without the User:** each the option that keeps more:
  - `OdeStatus` stays as the result type of the kept ODE solvers.
  - `factorInteger` and `factorIntegerLll` stay, after POJ 3584 was read through its PTEZOJ copy.
  - A verified package's follow-ups dropped the moved operations.
  - The 12 rows whose missing operations all moved are verified.
  - Their in-progress packages close them on their next run.
  - In-progress packages carry a note naming their moved missing operations, and the notes of 192 unfinished packages name the 1,065 moved operations they mention.
  - Package focus texts and the dated sections of the folder notes written before R3 may still name moved operations; the inventory row decides.

## 2026-12-15 Restructure R4

Restructure R4 (package SUP39) applied Topics (2026-12-11, user decision) to the eight inventories ([00-topics.md](<23-Sweep Ledgers/Docs/00-topics.md>)). Each `00-index.md` of `01`–`08` now groups its rows into `## <Topic>` sections whose tables carry a Tier column, rows Basic, then Advanced, then Esoteric within a topic.

`02-structure.md` (Topics; Tiers and Core Order; Inventory Contract) holds the rules, and the readers follow: `plan.py` (tier from the cell, topics, the topic index), `03-consistency.py` (shape check and its `--inventory` mode), `_11_search.py`, `06-site.py` (folder pages, nav and home by topic), `/omission-sweep` (`scan.js` and `scope.py` name each row's topic; an adopted row joins its topic) and `/duplicate-sweep` (a topic's rows in one chunk).

The landing tools (`worktree.py`, `merge_pr.py` of `/merge-pr` and `/finish` step 7) treat the topic block of the root `00-index.md` as generated, like the plan block of `01-prompts.md`, and re-render it on a conflict.

- **Core Keeps Its Basic Column:** Claude's default. Core has no tiers: its second column still says whether `998-basic.hpp` includes the header, and its topics follow Core order.
- **Topic Index in the Root Index:** Claude's default. The cross-folder index is a block of the root `00-index.md` that `plan.py render` writes and `plan.py check` holds current, rather than a separate file; the site's home page shows the same table.
- **Topic Names:** Claude's choice, 105 topics for 537 rows. A task in several folders keeps one name (`Bits`, `Linear Algebra`, `Tries`, `Matroids`, `Dynamic Trees`, `Satisfiability`), and an `08-Python` module takes the topic holding most of the C++ rows it mirrors, its main task on a tie (53 topics for 63 modules). Rows whose task no other row of the folder shares may share one `Other …` topic (four folders use one).
- **Names in Two Rows:** user decisions 2026-12-15. `artGalleryGuards` stays in `03-Geometry` row 018 beside the triangulation it uses; row 077, where it was the only operation, left the inventory (its backlog row keeps prefix 077) and its package GE68 was retired. `longestCommonSubstringHash` keeps its two overloads (two `StringHash` in `07-Strings` row 003, k strings in row 028), which take other argument types.

## 2026-12-15 Restructure R5

Restructure R5 (package SUP40) applied the grab fixes the user approved on 2026-12-10 (Library and Plan Restructure: `grab dijkstra` printed 175 lines) and measured the Lite selection ([00-extraction.md](<../96-Local Testing/Docs/00-extraction.md>), [00-search.md](<../96-Local Testing/Docs/00-search.md>)).

`grab dijkstra` now prints 73 lines: the blocks of one namespace are no overload set, so no empty `namespace x_detail { }` is printed; a template's input types (`Graph`) are pruned to the members something uses, replacing "kept whole" of 2026-11-06, so a caller that builds the graph names `Graph::addEdge` too or lets `--into` keep what the file calls.

An unqualified call from a namespace-scope function keeps no same-named struct member, as C++ lookup reaches none (`ShortestPathResult::relax` went); an access label stays only above a kept member; `debugView` hooks stay and no line count includes them or what only they need; a declaration two Lite forms share (a point type, its operators) is printed once.

`--find` shows a row's first free function, else its first name, where none shares a query word, replacing the header path of 2026-11-07, and lists a row's Lite form before it. `05-extraction.py ops` checks the 88-line cap of each Lite form and compiles it (Debug Lite, which grab never indexes, and `08-Python` forms on their file lines), and `05-extraction.py lite` reports the names of Basic and notebook-selected rows that print more than 88 lines (`03-cpp.md`, Lite Forms).

- **Guideline Text:** user decision 2026-12-10, the approval above. `03-cpp.md` (Lite Forms), `05-testing.md` (Extraction) and `08-contest-tools.md` (Extraction paragraph) state these grab and Lite-cap rules.
- **The Lite Selection:** 2026-12-15. 466 names of 35 of the 66 implemented Basic rows print more than 88 lines (02 to 07 and the `01-Core` rows whose Basic cell says yes); the notebook selects only the template and debug headers, and `08-Python` has no implemented module yet. Their Lite forms are follow-ups 1 to 6 on SUP35, which converts those headers first, since conversion changes their counts; `005-combinatorics.hpp` counts the full modint until its default becomes the mini.
- **Decided without the User:** each the option that keeps more or changes less: the cap reads a Lite form whole (all its public names together); the measurement counts `01-Core` rows whose Basic cell says yes; Core Lite forms are filed on SUP35 (Opus, Contest profile) rather than SUP36 (Fable); Debug Lite is left out of grab's index like debug (its macros are pasted whole); the fallback name is a row's first free function (`kadane` shows `maximumSubarray`, not the struct `SubarraySum`).

## 2026-12-15 Python Naming and Layout

Package SUP46 applied two user decisions of 2026-12-15, asked in SUP40's session, so that a Python module reads like the C++ header it mirrors ([04-python.md](04-python.md), [02-structure.md](02-structure.md), Names).

- **C++ Names for Modules:** user decision 2026-12-15.
  - `08-Python` modules are `005-name.py`, their Lite forms `005-name_lite.py`, their evidence `Docs/005-name.md` and the aggregates `998-basic.py` and `999-all.py`, as in the C++ folders.
  - The importable-identifier rule (Refinements and Superseded Proposals above) went.
  - Since `import 005-name` is a syntax error, the aggregates, testers and tools load a module by path through `importlib.util.spec_from_file_location`, registering it in `sys.modules` (a `dataclass` needs it), which CPython 3.14.10, PyPy 8.0.1 and `trace` accept (checked 2026-12-16).
  - The rename reached the inventory, the plan's PY targets, the backlog, duplicates and scope-statements ledgers, the search corpus, the other folders' documents and the tools reading module names (`plan.py`, `03-consistency.py`, `07-checks.py`, `_11_search.py`, `06-site.py`, `gaps.py`, `merge_pr.py`, `items.py`), which now accept only the new form, with their testers' fixtures.
  - The historical ledgers keep their old paths as keys, and their current-side destinations (`path-updates.json`, `archive-map.json` targets) follow the rename as the validator requires.
  - This log and `History/` keep the names they recorded.
  - Tool helper modules imported by name keep `_05_name.py`.
- **Python Layout:** user decision 2026-12-15. Line length as C++ (135 for code, 120 for comments); a block header carries at most one simple statement after its colon and no `;`, while other lines may join tightly coupled statements with `;`; no blank line inside a method group and one between groups and between top-level definitions; methods in the C++ group order, with dunder protocols among the operators and `_` helpers last.

## 2026-12-18 Restructure Review Fixes

Package SUP46 reviewed restructure R1 to R5 (commits since a0b124d, SUP40 and SUP46's rename), as the user asked on 2026-12-15, and fixed every finding; the findings and their evidence are the git-ignored `.claude/finish/SUP46-review/`. The user decided on 2026-12-18 that the fixes run in that session in review order; the rule texts below changed under that request.

- **Scope Matching First:** user decision 2026-12-18. A Priority reason keeps a slower algorithm only for an operation a contest source asks for exactly ([01-principles.md](01-principles.md), Priority; `@researcher` step 5 in `.claude/agents/researcher.md` lists such an algorithm under `backlog`).
- **Unstated Parameters:** user decision 2026-12-18. A source fixing endpoints or a parameter the row's text does not state is an instance; a row stating a parameter's range falls under Special Cases ([09-sources.md](09-sources.md), Scope Matching, restoring the research call of R3).
- **Contributor Dry Run:** user decision 2026-12-18. The end-to-end dry run of the contributor flow is a follow-up on SUP19, which owns `/merge-pr`.
- **Alias-Only Search Results:** user decision 2026-12-18. When `grab --find` matches a row only through an alias none of whose names shares a word, it keeps showing the row's first free function (user decision 2026-12-10), not the header path the review proposed.
- **SUP46's Own Review:** `@reviewer` (2026-12-18) found no wrong answer or undefined behavior; its fixes: the coverage stage's g++ wrapper adds `-Wno-error` (its debug-container builds raise false warnings under `-fkeep-inline-functions`), `bodies()` finds trailing requires-clauses and braced initializers, a Python Lite form counts against its module's row (`03-consistency.py --row-of`), `/merge-pr` takes a suite's `g++-14` mode from the library file it tests, the consistency hook watches only `99-Workspace/template.cpp` there, and never-run test classes (`Inspect`, `Alias`, `Focus`, `BuildRetry`) run again; `CLAUDE.md` (Start Here) names the hook's patterns.
- **Tools and Texts Fixed:** the user's request of 2026-12-15 to fix every finding.
  - Lite forms share their header's coverage and mutation stages and record `lite blob` lines ([05-testing.md](05-testing.md), Coverage; `07-checks.py`, `04-mutation.py`, `.claude/skills/finish/gaps.py`).
  - `07-checks.py` adds `extraction ops` for an `08-Python` module (its Lite form's cap).
  - `.claude/skills/merge-pr/merge_pr.py` runs a Core full suite's g++-14 pass in quick mode and reruns `04-mutation.py check` when it carries gates.
  - `.claude/hooks/consistency.py` also watches the test sources, `97-Online Testing/src/` and `99-Workspace/`.
  - `.claude/skills/package/items.py` and `gaps.py` resolve `next`.
  - The validator checks topics without a table, rows before their table head, Core's Basic cell and the `02`–`07` aggregates against the rows' tiers ([05-testing.md](05-testing.md), Layout and Modes), which made `07-Strings/999-all.hpp` list its Basic headers instead of including `998-basic.hpp`.
  - [03-cpp.md](03-cpp.md) (Core Type Parameters) says that a planned mini entry silences `waiting`.
  - [02-structure.md](02-structure.md) keeps prefix 22 free for rationalmini and [00-index.md](00-index.md) names topics.
  - [08-contest-tools.md](08-contest-tools.md) says that only the hooks go uncounted.
  - [04-python.md](04-python.md) names the modules as SUP46's rename does.
  - `/duplicate-sweep` (`.claude/skills/duplicate-sweep/SKILL.md`) lists targets by topic.
  - `.claude/skills/omission-sweep/scope.py` refuses an OUTDIR in the repository outside `.claude/` and `scan.js` takes the new module names.
  - `.claude/skills/setup-check/setup_check.py` probes PyYAML.
  - `CLAUDE.md` names the validator's trigger and `04-mutation.py sample`.
  - `grab --find` names the row's name sharing the matched alias entry's words before its first free function, and never a name after `missing:` or `required:`.
  - Grab prints no namespace block without kept code.
- **Checks:** 2026-12-18, after the fixes. Every tool tester in `96-Local Testing/00-Tools` passed in full mode, `08-plan_tester.py` alone (98 tests), but for `06-site_tester.py`, whose three Python-Markdown 3.11.4 cases (`test_emphasis_python_markdown`, `test_heading_pipeline_python_markdown`, `test_table_cell_links`) fail at HEAD too and stay follow-up 2 on SUP08; `03-consistency.py` reported no errors and `05-extraction.py lite` kept its totals (66 rows, 1557 names, 466 over 88 lines in 35 rows).

## 2026-12-19 Landing beside Live Sessions

The commit hook stages a watched file only whole, so a session landing in the main checkout while others held uncommitted edits to the shared plan files could not commit its plan entries: SUP06 (8a371c2) and SUP07 (7376d37) left theirs behind, and SUP23 landed its own by hand from a temporary worktree (77da41f). Package SUP47 made that the rule.

- **Rule-Freeze Exception:** user decision 2026-12-19. This rule, and only it, changes `/finish` before the next process batch, because the user runs many parallel sessions.
- **Land What Is Complete:** user decision 2026-12-19.
  - In the main checkout a landing session commits its own files at once, then the shared plan files (`packages.json`, `finish-log.tsv`, and `01-prompts.md` and the root `00-index.md` topic block rendered from them) with its own entries and every complete entry of others, and messages every other live session in the checkout ([`/finish`](../.claude/skills/finish/SKILL.md) step 7; `.claude/skills/finish/land.py`, whose docstring defines complete).
  - Another package's own changes count once it has ended: no live session named after it, no `/finish` file, prototype or `/pause` handoff of it, and its last landing commit, made before `land.py`, left `packages.json` out.
  - While a file of the package waits because another session also edits it, the package is not complete and does not land.
- **Filings Land:** user decision 2026-12-19. A new follow-up line or a new package counts as complete even when a live session filed it, since it changes nothing else; a reworded or closed follow-up waits for its package.
- **Rewordings and Session Journal:** user decisions 2026-12-19.
  - An added follow-up line at least 60% similar (`difflib` ratio) to a line its package lost is a rewording and waits; a heavier rewording lands as a filing.
  - `plan.py` and the edit guard journal which session changed which entry, and an ended package's changes wait while a live session that edited them runs.
  - The package refuses to land while one of its own files waits on another session.
  - `/reflect`, `/tidy` and the sweeps move to `land.py` in the next process batch (`23-Sweep Ledgers/process.md`).
  - A finish-log line of the landing package on `master` that its working copy has lost or changed stops the landing until it is put back, rather than being removed from `master`.
- **Process Line Withdrawn:** user decision 2026-12-19. SUP23 had added to the Open list of `23-Sweep Ledgers/process.md`, in a commit never pushed and then undone, the narrower idea "first commit the package's own files, then commit its plan entries from a temporary worktree at `master` [...]; leftovers of packages already landed may ride along, named in the message, and the sessions whose edits stay uncommitted are told"; this decision replaces it.

## 2026-12-19 Compact Minis

The user found the modint mini rewritten by C16 under the scalar-win rule at 746 lines, too long to type by hand, and decided what a Core mini is, outside the process batch because it shapes every mini still to come (C16, C17 to C19, C39 to C42, C08, C10, C14).

- **Measurements:** GCC 15, `-O2` scalar build, one pinned core, eight interleaved runs, the least per row.
  - Scratch rig of C16, 2026-12-19.
  - Against the 229-line mini of 2026-10-12, the 746-line port and the full type built without ISA flags ran products, chains and sums within about 20% of it either way, and ran `pow` 1.7 to 3.6 times, construction from 64-bit integers 3 to 6 times and 32-bit inverses 6 to 9 times faster.
  - The port ran 64-bit inverses 1.1 to 1.3 times slower than the old mini.
  - A first unpinned run that showed the port slower on products was disturbed by thermal throttling and is withdrawn.
  - Most of the port's lines bought gains that need tables, primality tests, Pollard's rho or dispatch on the modulus class.
- **Compact Minis:** user decision 2026-12-19. A Core mini is the compact scalar counterpart of its full type and the form typed by hand:
  - Every operation and the whole domain, the same complexity and identical results, each operation the shortest direct implementation of its algorithm.
  - A constant-factor speed-up enters only when it costs at most 8 lines and runs a main row at least 20% faster with no main row 3% slower.
  - The full type keeps the rest, and a solution that needs its speed names it (`using mint = ModInt<998244353>;`), since pasted code costs nothing in length.
  - This replaces "a Core mini takes every scalar win of its full type" of 2026-11-26 (Rules instead of Questions) and keeps the parity of Minis First (2026-11-05).
  - The budget bounds constant factors only, never the algorithm a complexity needs ([01-principles.md](01-principles.md), Profiles).
- **Main Rows:** user decision 2026-12-19. The rows a speed-up must win are the operations contest code calls in loops: for a modint construction from integers, the operators in element-wise loops and dependent chains, power, inverse, division and stream I/O; for other minis the row operations used likewise; never internals or a rare operand class alone ([05-testing.md](05-testing.md), Benchmarks).
- **No Rounds for Minis:** user decision 2026-12-19. Optimization rounds belong to Core full headers alone, replacing the 3 rounds of a mini of 2026-12-12; a mini keeps its scaling and full-type ratio record and one final review.
- **No Core Lite Forms:** user decision 2026-12-19. `01-Core` holds no Lite form but Debug Lite: a Core type's hand-typed form is its mini. SUP35's follow-up for the Core rows is withdrawn, and `05-extraction.py lite` leaves `01-Core` out ([03-cpp.md](03-cpp.md), Lite Forms).
- **The Modint Mini:** user decisions 2026-12-19. Two structs replace the four: one static and one dynamic, each templated on its word, with `ModIntMini`, `ModInt64Mini`, `DynModIntMini` and `DynModInt64Mini` as aliases; it takes `<<` and `>>` now with its comment conversion. C16's follow-ups 1 and 2, the scalar-win ports, are superseded.

## 2026-12-19 Reflect

The second `/reflect` read 343 of the user's messages in 33 sessions since 2026-12-11. Of 110 corrections, 100 had reached their owning files or are tracked by a planned package (the contributor dry run, PY49's generated Python template), and 2 were already recorded elsewhere (the modint division row gives the user's reason). The user applied the remaining 8.

- **Unchanged Code Reruns Nothing:** user decision 2026-12-18. SUP45's include renames still ran coverage and mutation samples. Any header whose change only moves declarations or changes access labels, include paths or comments now skips the tests, coverage run, mutation sample and timing it already passed, once the machine code comparison of 2026-12-11 shows identical code ([05-testing.md](05-testing.md), Benchmarks).
- **Batches Cut Steps:** user decision 2026-12-11. The Process Audit's standard, every step necessary, was recorded only here. Each process batch now proposes the cuts it allows ([01-principles.md](01-principles.md), Rule Freeze). `/finish` step 5 drops the validator run the audit had already removed elsewhere.
- **Fetch Before Asking:** user decisions 2026-12-12, 2026-12-19. A source counts as unopenable only after the fallback order of [09-sources.md](09-sources.md) (Judge Access) has been tried. Every step of that order runs without asking, because a sweep recorded an auto-mode refusal of its curl retry as awaiting the user's approval. The allow list stays unchanged: an allow rule for every curl command was declined as too broad.
- **Fixes in the Session, Questions Unbundled:** user decisions 2026-12-16, 2026-12-18. A session fixes review findings itself, in review order, on every model. Independent items are separate questions, each with its own recommendation ([CLAUDE.md](../CLAUDE.md)).
- **SUP35 Scope:** user decision 2026-12-19. SUP35 converts only the files of verified packages with no open follow-up; every other file is converted by its package when it next changes it ([03-cpp.md](03-cpp.md), Comments, Conversion). `CONVERTED` and the 2026-12-01 rule are therefore deleted by whichever package converts the last file, not by the later of SUP35 and SUP36.
- **Process Ideas:** user decisions 2026-12-19, SUP44's review of `23-Sweep Ledgers/process.md`.
  - The validator checks each local link's `#fragment` against the target's headings as GitHub numbers them (`03-consistency.py --links`): R2 broke 294 fragments it did not see, and all 599 resolved when the check landed.
  - A contributor's `/finish` report and `CONTRIBUTING.md` give the commands that remove their worktree and claim branch after landing.
  - `/finish` step 5 reviews a fix of its review's findings only when the fix changes a contract or the review found a wrong answer: from 2026-12-16 the reviewer took 25–45% of each package's usage, most where rounds repeated (SUP23 9 reviews, SUP17 7, C03 6).
  - A main session batches its reads and ends a turn while it waits, since every turn re-reads about 200k tokens (C16: 478 turns, 220 separate reads) ([CLAUDE.md](../CLAUDE.md), Output economy).
  - Two ideas need tools first and became plan work: a `land.py` mode for `/reflect`, `/tidy` and the sweeps (a SUP47 follow-up; `land.py` holds an entry whose package is open, as it would have held this batch's SUP35 edit), and SUP48, which measures which build variants catch what no other does and splits large Core testers (compiles are most of a package's wall time: C03's g++-14 modint tester 6,666 s compiling against 253 s running).

## 2026-12-19 SUP35 First Run

Asked before SUP35's first run, which the user scoped to the contest headers whose inventory rows were verified that day (67 headers in `02` to `07`, some of them owned by packages still in progress), the user decided ([03-cpp.md](03-cpp.md), Comments, Conversion; Lite Forms; Printing):

- **Scope:** This run converts those 67 headers in full and writes their Lite forms; unverified headers, the minis, `01-template.hpp` and the Python modules wait for a later run. A Lite form of a header outside the 67 waits too, and `05-Mathematics/005-combinatorics.hpp` keeps its follow-up's condition (remeasure once its default is the mini).
- **LCA Helpers:** `check` and `covers`, which `04-Graphs/007-lca.hpp` inherits from its detail base and its row does not name, go under `protected:`; the three other headers that call them (`014-tree_algorithms.hpp`, `085-levelancestor.hpp`, `027-blockcuttree.hpp`) move to an index assertion and the row's `isAncestor`.
- **Printing Now:** Each struct a converted row names gets `<<` printing what it represents (an array structure its values, a DSU each vertex's leader, a hash its digest), a `debugView` hook where `<<` prints more than one token, and `>>` only where a row type is read from contest input. Until the debug rework (SUP41) calls the hooks, each tester checks them through a recording `out`.
- **Lite Inputs:** Data structures take the element type as a template parameter, build from a `vector<T>` and take the operation as a callable; geometry forms open with one `template<class T> struct PointLite { T x, y; }` with `+`, `-`, scalar `*`, `dot`, `cross` and `<`, byte for byte the same; graph forms take 0-based `vector<vector<int>>` or `vector<vector<pair<int, lng>>>`; string forms take any random-access sequence as a template parameter.
- **GraphLite:** The Lite form of `001-graph.hpp` keeps the edge list with ids and the adjacency of `(to, edge id)` pairs, filled by `addEdge` or `read` from contest input, and nothing else; other graph forms are fed a plain adjacency list built in the solution.

## 2026-12-20 SUP35 Process Ideas and Check Costs

Asked in SUP44's process batch about SUP35's thirteen process ideas (`23-Sweep Ledgers/process.md`, 2026-12-19) and about the time the mutation sample and the coverage run take, the user adopted every idea and four cuts ([03-cpp.md](03-cpp.md), Lite Forms, Printing, Comments; [04-python.md](04-python.md); [05-testing.md](05-testing.md), Coverage; [07-notebook.md](07-notebook.md)):

- **88 Lines per Form:** Each Lite form counts its own lines with what it uses, one file per header holding every form of its row; this replaces the count of the whole file SUP40 chose without the user on 2026-12-15, which left `TrianglePrefixSum` without a form and `005-prefix_sum_lite.hpp` without assertions. Python forms count the same way; Debug Lite, pasted whole, counts its file.
- **Printing Counts Nowhere:** `<<`, like the hooks since 2026-12-12, counts in no line limit, the 88 lines that give an operation a form included, and the notebook prints it marked optional: it is skipped when typing, and SUP35's new `<<` code alone had pushed `PrefixSumND`, `DifferenceArrayND`, `TrianglePrefixSum` and `SortedBlocks` over 88 lines. A Lite form has no `<<`, since `debug` prints it through the hooks it keeps.
- **What a Form Holds:** A form copies its operation with the header's fastest algorithm, or the standard simpler one when that cannot fit in 88 lines (a suffix array by prefix doubling), its complexity line giving its own bound.
  - It fills its lines with the members contests use most, its evidence naming those left out.
  - Rows are not reordered by priority: readers, reviews and the Contracts walk a row beside its header, and priority already lives in the `Basic` tier, the notebook selection and each form's evidence.
  - A form keeps every assertion that keeps memory access in bounds, and its tests call the full type's test functions, written once as templates over the type.
- **Printing:** `<<` writes plain contest output, each value as the stream formats it, with no brackets, `INF` or limits, which the earlier wording left open.
  - The debug format applies to what debug prints from the hooks.
  - What `<<` prints is fixed by shape (SUP35's choices D2 to D17 for `02-Data Structures`), and rows write `<<` and `>>` (`<< (stream)` only beside a shift `<<`), an inherited operator standing in its base's row alone.
  - `01-template.hpp` gives `lll` and `ulll` a stream `<<`, which SUP35 adds when it converts the template.
  - A conversion runs comments and layout (with the unchanged token sequence), access, printing and its test, then the Contracts, in that order.
- **Advanced Rows Too:** Operations of `Advanced` rows get Lite forms like those of `Basic` rows; `Esoteric` ones only when the notebook selects them, from the session that selects them.
- **Review Fixes:** an independent audit of these rules the same day. A form keeps `<<` when its full type has no hook, fits its hooks to its own fields and probes only the assertions it keeps; the printing test covers an empty value and every branch; `lll` and `ulll` are the named exception to aliases without `<<`; Python's `__repr__` counts nowhere and stays in forms; a form's simpler algorithm needs no Priority reason (`01-principles.md`); a declaration another listed operation uses stays in the notebook.
- **Notebook:** A Lite form replaces only the declarations it copies, and `<<` prints marked optional beside the hooks; the builder's changes are follow-ups on SUP04.
- **Check Costs:** Measured on SUP35's final checks for `02-Data Structures` (`~/.cache/cp-checks/SUP35-ds/`):
  - A mutation sample takes 150–550 s and one campaign runs per machine, so the samples queue.
  - 17 of 459 mutants survived, all equivalent but one cost-only defect of `005-prefix_sum_lite.hpp`.
  - Rewrapped lines counted as changed, so `005-prefix_sum.hpp` offered 3,434 candidates for a change whose only new code was printing.
  - A coverage run takes 75–420 s in six builds (three configurations on each of two tools).
  - Neither is removed: on 2026-12-11 the coverage run would have found 3 to 20% of the 293 test gaps mutation found.
  - SUP48 makes these cuts in its tools before SUP35 converts its next folder, and states them in `05-testing.md`:
    - The mutation sample counts a line as changed only when its comment-stripped tokens changed (the token check becomes a command) and skips `<` to `!=` on a counter that evidently starts at or below its bound and steps by one.
    - A change whose only new code is printing runs its tests, the printing test included, and no coverage run or mutation sample when every other function keeps its machine code, recording the skip in its evidence.
    - The coverage run drops its sanitized builds on both tools (four builds of six), since they reach no line the checked build misses and the plain full runs keep their sanitizers.
    - `07-checks.py` fails a target row whose operation prints over 88 lines without a Lite form, also when the row waited on SUP35 (whoever changes a header writes its form), unless its folder's notes say why none fits.
  - A fifth cut, the coverage run's g++ builds replacing the plain g++ full run, was adopted and then dropped on the review of the same day: it saved only that run's test time, since the stress round would compile the builds it shared, and it would have lost `-Werror` on g++ 16 and the only uninstrumented full run of a Core full header.

## 2026-12-20 Migration Owners and Rechecks

Asked in SUP44's process batch whether every file still waiting on the conversions has someone to convert it, the user decided:

- **SUP35 Scope:** SUP35 converts every header of a `verified` row of `02`–`07` (67 on 2026-12-19, and any row verified since), whatever follow-ups their packages hold, beside the template, the aggregates (whose one comment line no row's package owns; added by SUP44 the same day) and the minis and Python modules of verified packages with no open follow-up; this settles the two readings `03-cpp.md` (Comments, Conversion) and SUP35's brief gave.
- **Migration Tracker:** `96-Local Testing/08-migration.py` lists for each implemented library file the conversion work it has left and the package that owns it, and `03-consistency.py` fails on a file with work left and no owner, which a follow-up naming the file on its package resolves. It was built here rather than in SUP48 (`96-Local Testing/Docs/00-migration.md`).
- **Rechecks:** An answer that nothing is missing comes only after a check pass finds nothing new, the last pass of a change to rules, tools or several packages an independent agent given the files and not the earlier conclusions; after four passes that still find something the answer lists what remains (`01-principles.md`, Scope Discipline, Impact). Asking again had cost the user a turn each time a pass had stopped early. One Check Pass (below) replaced the four passes the same day.

## 2026-12-20 SUP18 Setup Check and Platforms

Asked in SUP18's Limits recheck, after an Ubuntu 26.04 container ran every install line `/setup-check` prints and the quick suite, the user decided:

- **Setup Check:** `setup_check.py` keeps the two changes of that run: the Ubuntu VS Code entry is `sudo snap install code --classic`, since its old note inside the combined `apt` line broke the line in bash, and each package is named once; and a `clone filesystem` row WARNs when the clone sits on a Windows drive under WSL (`00-Guidelines/13-Plan/Docs/00-contribution.md`, Contracts).
- **Platforms:** arm64 stays checked by the quick suite of Arch's cross compiler under qemu-user, with no native hardware, sanitizer run or Ubuntu arm64 packages, and the WSL2 and macOS routes stay documented, not run; the macOS answer was confirmed after its premise was corrected.
- **Grab:** SUP18 fixed `10-grab.py`'s crash on Ubuntu's clang 21 bindings itself rather than filing it on SUP22.

## 2026-12-20 Tidy Answers

Asked in SUP44's `/tidy` how to settle the calls its audits collected, the user decided:

- **Three Agents at Once:** A session runs at most 3 agents at once, replacing the 5 of 2026-12-12 (Blindspot Check, Background Agents); `CLAUDE.md` (Models and Delegation) owns the count, and `/tidy`, `/reflect` and `/duplicate-sweep`, which said 8, and `/speed-sweep`, which said 4, link it instead of stating one. A Workflow run, such as `/omission-sweep`'s, is bounded by its own size setting, not by this count (user decision 2026-12-20).
- **Own Part, Then a Link:** A document restating a rule another file owns keeps only its own part (such as a folder-specific clause) and links the owner (`01-principles.md`, Scope Discipline).
- **Superseded Records:** Superseded figures and records (old benchmark tables, run narratives, per-review fix lists) are deleted, except a dated table that is the sole evidence for a current threshold or decision, which stays with its date and a follow-up on its package (`02-structure.md`, Names).
- **Source Ledgers:** Undated left-out lists in a folder's `Docs/00-sources.md` (Not Adopted, Covered by Existing Rows) move to its `Docs/00-notes.md`, and the dated sections sort by date (`02-structure.md`, Names).

## 2026-12-20 One Check Pass

After SUP44's `/tidy` needed four check passes on one restructure and the last still found wording items, the user decided that a change gets one complete check pass, an independent agent for rules, tools or several packages, and no second pass; its report names what the pass found and fixed (`01-principles.md`, Scope Discipline, Impact). Four passes had not made a clean result more likely.

## 2026-12-20 SUP19 Landing beside Live Sessions

Asked in SUP19's follow-ups, after its review found that a landing which left other sessions' uncommitted plan files untouched would let their `land.py` re-file follow-ups the landing had closed, the user decided:

- **Merge into Kept Copies:** `worktree.py --finish`, which `/merge-pr` and maintainer worktree landings use, fast-forwards `master` beside other sessions' uncommitted edits as `land.py` does (user decisions 2026-12-19) and merges the landing three ways into their uncommitted copies of the shared plan files; each live session gets a `notify` line, which `.claude/skills/finish/SKILL.md` (step 7) and `.claude/skills/merge-pr/SKILL.md` (step 6) send with SendMessage (user decision 2026-12-20; `00-Guidelines/13-Plan/Docs/00-contribution.md`, Contracts).
- **Dry Run:** The contributor flow's dry run simulates a contributor `/finish` step 7 instead of running a real `/finish` session, and the bubblewrap overlay stays a limit, probed in an Ubuntu 26.04.1 container but not on a real Ubuntu host.

## 2026-12-20 Migration Work in the Package Brief

Asked in GE01's session why the package had implemented its operations without converting its headers although `03-cpp.md` (Comments, Conversion) required it, the user decided to put the rule in front of every package instead of waiting for a process batch: `/package`'s brief runs `96-Local Testing/08-migration.py --brief <id>`, which lists the files the package owns with conversion work left and, for a package targeting `02`–`08`, the command that measures its Lite forms, and step 4 does that work (`.claude/skills/package/SKILL.md`; `96-Local Testing/Docs/00-migration.md`, Brief).

The same recheck found that GE01 also owed Lite forms for its four headers, which nothing had named either. Asked next whether to enforce it too, the user decided that `07-checks.py` gets a `migration` stage for a package id, `08-migration.py --check <id>`, which fails while a file the package owns still needs its conversion or row spelling (`05-testing.md`, Package Checks).

Carrying both out, the compaction hook `.claude/hooks/resume.py` re-injects the brief's migration lines after the package brief, and `/merge-pr`'s check selection (`.claude/skills/merge-pr/merge_pr.py`) runs the `migration` stage too. The brief and the stage also take the files the package changes and, while it is not verified, those it targets whoever owns them, since `03-cpp.md` (Comments, Conversion; user decision 2026-12-05) already has a package write every header it creates or changes converted; this applies that rule and adds none (`/finish GE01`, its tools review, 2026-12-21).

## 2026-12-21 Lite Form Names

Asked whether the Lite forms keep the names of their full types, a check of the six Lite files of `02-Data Structures` and the four of GE01 found their fields and parameters consistent but for the constructors of `SegmentTreeLite` and `PersistentSegmentTreeLite`, which took `(N, f, id)` and stored `op(f), e(id)`, `id` naming the monoid's identity where the acted monoids' `id` is the action's, and the lazy form then being written, which took `(N, o, x, g, h, f)`. The general rule (`03-cpp.md`, Style: the same name for the same concept) covered it, but nothing checked it.

The user decided that each constructor parameter takes the name of the field it initializes, filed on DS01 and DS23 (DS23 applied it at once), and that the rule is enforced now rather than recorded in `process.md` for the next process batch.

`03-cpp.md` (Lite Forms) states it, and `lite_name_violations` in `96-Local Testing/03-consistency.py` checks a Lite struct's fields against its full type's and its bases' (the monoid's replacement fields beside a stored `m`; no field check when the full type holds a struct of its include closure, whose representation a form inlines) and each member initializer of a field against the field's name or the parameters the full type's constructors pass to it.

A form whose findings wait on a follow-up is listed in `LITE_NAMES_PENDING` with their count and counted in `lite_names_pending`, so the known `SegmentTreeLite` constructor waits on DS01 without failing every commit; a changed count is an error, and so is the entry once its file has no finding left. The independent check pass found a crash on an unclosed parameter list, declarations read from one line only, delegating and base initializers taken for fields, a looser parameter test than the rule's, `std::move` and `noexcept(...)` unread, and gaps in the tests; all were fixed and tested.

Asked whether the check should also cover function parameters, the user first leaned to leaving them to review; measured on the 18 Lite files, comparing each public `fooLite` or `XLite::f` with the full `foo` or `X::f` only where an overload has as many parameters found one real difference among 106 compared functions (`maxPointsInDiskLite(p, r2)` against `maxPointsInDisk(pts, r2)`, renamed by SUP35) and no false positive, since the documented interface changes all change the count, so the user decided to add that comparison too.

## 2026-12-21 No Mutation Sample

Asked whether the mutation testers catch anything, a recheck of every record (the 53 evidence documents of the 2026-11-03 to 2026-12-05 campaigns, this log and the 73 sample logs of DS11, DS23, SUP35, GE01 and C16 under `~/.cache/cp-checks`) found no wrong answer or undefined behavior caught by a mutant in the library's whole history: first runs killed 86–100% of their mutants, and the survivors were equivalent mutants, guards past a violated precondition, one cost-only change (`005-prefix_sum_lite.hpp`) and untested boundaries of correct code (the 293 of 2026-12-12 Blindspot Check).

A sample took about 7 minutes a header alone and up to two hours under load, and held packages from landing. The user dropped it (user decision): `07-checks.py` has no `<stem> mutation` stage, `/finish` (`gaps.py`) and `/merge-pr` require no `Mutation sample` line, and `@reviewer` checks none ([05-testing.md](05-testing.md), Mutation Testing, replacing the Mutation Sample of 2026-12-12 Blindspot Check).

Recorded lines stay as history; `04-mutation.py` stays for hand checks. The independent check of the change made mewt optional in `/setup-check` (a hand-check tool, no longer installed by every clone) and cut the plan notes that asked for a sample, among them the tests of the 2026-11-05 runtime-only survivors GR04, GR05 and GR70 were to get before verification.

The mutation history then left the evidence and notes documents (user decision 2026-12-21: `Mutation sample` lines, survivor notes, campaign and hand-mutant records); the full records stay in git at bfa4ff3 and later. Documents another session was editing keep theirs until it lands.

## 2026-12-22 Reflect

The process batch's `/reflect` read the sessions of 2026-12-19 to 2026-12-22 and the three open lines of `process.md`; the user approved every proposal:

- **Small Fixes Elsewhere:** A fix of a few lines that changes no contract, in another package's file no live session is editing, is made on the spot and recorded in that package's evidence, beside wrong answers and undefined behavior (`01-principles.md`, Scope Discipline): filing SUP18's one-line follow-up cost more than the fix.
- **No Identity Omissions:** Being an identity, a one-line formula or a step inside another operation is no reason to leave out an operation a contest source names; such an omission is asked (`01-principles.md`, Conservative Default), after the user rejected omissions argued that way.
- **Landing While Away:** When the user allows it before leaving, `/finish` lands once every check passes and reports the decisions made meanwhile as not yet seen.
  - The ledger's `away` row ends `; may land`, which `gaps.py --not-done` honors for the latest absence.
  - The deferred live checks run on the user's return, and `/finish` step 7 prints the Decided Alone and Not Done lists before it deletes the ledger, which the report had needed after the deletion all along (`01-principles.md`, Away; `/finish`, Ledger and step 7).
  - The user had twice allowed it and sessions refused.
  - To keep the facts room of `/finish` (SUP33), its Ledger section drops two sentences describing what the compaction hook re-injects and what the facts warn on, which `gaps.py` (`SHOWN`) and `.claude/hooks/resume.py` own.
- **Unlanded Work Rechecked:** New rules apply to work not yet landed, which is rechecked against each rule adopted while it ran (`01-principles.md`, Rule Freeze), as the user asked for SUP44's Lite forms.
- **Mutation Records:** `05-testing.md` (Mutation Testing) no longer says `Mutation sample` lines stay as history, which contradicted their deletion of 2026-12-21.
- **Finishing:** A doomed or duplicate job is raised at once with its fix; an interruption that only adds information cancels just the interrupted call; work that cannot meet the standard stops and says what falls short instead of landing (`CLAUDE.md`, Finishing).
- **Next Step:** A final report says plainly whether the task is done and ends with the exact command that starts the next step (`CLAUDE.md`, Final reports), after the user repeatedly had to ask what to run.
- **Parts Land:** A package done in parts lands each finished part after its checks and review, never parked on a branch (`CLAUDE.md`, Git).
- **Tell Live Sessions:** A session that files a follow-up on a package another live session works on, or changes a rule or tool it uses, tells it at once with SendMessage (`01-prompts.md`, Shared changes and other sessions).
- **Follow-up Sweeps:** A follow-up run of a verified package does `/package` step 3 for each row its follow-ups add to or change (`/package`, Workflow; `plan.py show`), after DS11's skipped sweep would have missed four operations.
- **Sweep Marks Its Package:** An omission sweep that is a plan package sets it verified for the same commit (`/omission-sweep`, step 7).
- **Pinned Download URLs:** A manifest `download_url` names content that cannot change: a GitHub file at a commit SHA or `refs/tags/<tag>`, which `00-sources.py file` and the validator (through `check`) enforce, a blob page refused too, and none for a live page or API response (`95-Resources/00-index.md`, Storage), after a contributor's `fetch` failed on two changed pages; the gcc 15.2.0 entry moved to its `refs/tags/` form (same SHA-256).
- **Mechanical Checks:** The Not Done reason tags with a Stop hook (`process.md`, SUP44) and the clean-tree check of direct commits (`process.md`, SUP35) are approved and built together as SUP49 ([00-mechanical-checks.md](13-Plan/Docs/00-mechanical-checks.md)). The tags are `asked:`, `waits:`, `follow-up on <id>:` and `blocked:` (`01-principles.md`, Scope Discipline); this Stop hook reads the reply alone, unlike the model guard's Stop hook dropped on 2026-12-12.

## 2026-12-22 Opus 5.6

Claude Code 2.1.354 brought Claude Opus 5.6 and Sonnet 5.6 (the client lists `claude-opus-5-6` and `claude-sonnet-5-6`; the earlier clients here do not). The user moved the library from Opus 5.5 to Opus 5.6: `models.opus` in `packages.json`, the `model:` of the agent files and skill front matter that named `claude-opus-5-5`, and `CLAUDE.md` (Models and Delegation).

Following the model guard's rule for a model change (`CLAUDE.md`, Models and Delegation), `claude-opus-5-5` stays in `.claude/harness.json`: first for the sessions started on it, then as the known fallback of Opus 5.6's safety reroutes, which send cryptography-adjacent math (the library's discrete-log and factorization rows) to Opus 5.5. A reply rerouted to it will warn and continue, and a reroute to any other model stops the turn (user decision 2026-12-22; built by SUP28's follow-up). Sonnet names no role in the library, so nothing changes for it. Fable stays Fable 5.2.

## 2026-12-22 Mutants Only on Request

SUP28's reviewer ran 16 hand-made mutants, and the session started a second run to confirm the tests written for the survivors, although the user had dropped mutation testing the day before (2026-12-21 No Mutation Sample). The texts said only that no check requires it and called hand runs optional, which reads as permission, so the user made it a ban: mutants run only when the user asks for them in that session ([05-testing.md](05-testing.md), Mutation Testing; user decision 2026-12-22).

## 2026-12-22 Experiment Guard

- **Fable Stops, Others Warn:** A Fable session of 2026-12-17 ran under experiment `ba9b33b1067dcd6b` with 58% less thinking per main-thread reply than usual, which the user noticed only from its behavior. Core full types depend on that thinking, so a Fable session under an experiment nobody accepted stops, keeping only what it needs to explain itself, and any other session warns (user decision; [00-harness-audit.md](13-Plan/Docs/00-harness-audit.md), Experiment Guard).
- **Acceptance Is the User's:** The acceptance command refuses a shell Claude Code started, as a push does, since a session that could lift its own stop would have none (user decision).
- **Listed Reroutes Continue:** Opus 5.6's classifiers send cryptanalysis and LLM-research requests to Opus 5.5, a model the library used until this day, so stopping would block the number-theory packages for no gain; cybersecurity (Opus 4.8) and biology (Opus 5) reroutes still stop (user decision; Reroutes there). So does a cryptanalysis request that Opus 5.5 flags too and sends on to Opus 5, as the first real reroute did: Opus 5 stays unlisted, since work would go on unnoticed on an older model (user decision 2026-12-22).

## 2026-12-22 Merge Gates beside Landings

Landing pull request 5 took most of a day: its gates ran 80 minutes and counted only on the exact `master` they started from, so five landings of other sessions each threw them away, and six sessions were asked to hold theirs. The user asked why integration had to rerun when no landing had touched C++, asked for merges that let other worktrees land, and approved the whole proposal (user decisions; SUP50, [00-contribution.md](13-Plan/Docs/00-contribution.md), Slow Gates).

- **Reuse by Input:** A slow gate keeps its result while its files, command and tools are unchanged, instead of while `master` stands still. A path the tool cannot place reruns everything, since a wrong guess would land an untested combination. Of the 60 `master` commits up to `1caaa30`, 42 would have rerun nothing for its files; of that day's landings after SUP35's, only SUP22's would have, and only extraction.
- **Land Follows:** `land` rebases onto a moved `master` itself and lands after the short gates; no session holds its landing for a merge.
- **Resume:** Each gate is recorded as it passes, so a stopped run continues.
- **Extraction Apart:** The extraction stages are a gate of their own, since tools and inventory rows that change often concern them alone.
- **Sanitizers for Core:** Integration builds its sanitizer tests only for a Core change, as `05-testing.md` (Package Checks) already had it for packages.
- **Review Once:** The review and the landing question repeat only after a conflict resolved by hand or a change to library code the pull request uses.
- **Kept:** Gates stay serial, since parallel ones overload the machine, and without the shared compiler cache, which untrusted code must not reach; `/finish` landings keep their rules.

## 2026-12-22 Contest Algorithms beside Core

The rule said Mathematics "may intentionally duplicate" Core's scalar functionality. The user found it vague, since it named neither what is duplicated nor when, and feared that algorithms were left out because Core has them. They were: the notes left the trigonometric power series, matrix algebra modulo 2 and `diagonalizeTriangular` to Core, and the index re-read accepted Core rows as owners of others.

- **Core Is No Reason:** Every algorithm a contest source names is implemented in `02`–`07`, also when Core has it or is faster, as its own short implementation and never a copy of Core code; only the Core types themselves stay in Core alone (user decision; `02-structure.md`, Tiers and Core Order). `@researcher` and the omission sweep no longer count Core as an owner.
- **Applied:** The folder notes, the index re-read and the Library Checker map were searched for operations only Core had: 38 joined Mathematics rows 013, 014, 016, 043, 044 and 052, each a follow-up on MA06, MA07, MA08, MA20, MA22 or MA36 (`05-Mathematics/Docs/00-notes.md`, Core-Only Operations (2026-12-22)); an independent check found 16 of them, mostly floating-point decompositions. Operations of Core that no contest source is recorded for, such as the hyperbolic series, stay in Core alone.

## 2026-12-22 Debug Lite at 188 Lines

SUP42 found that Debug Lite cannot hold what the 2026-12-12 decision asks of it in 88 lines: a draft that builds text directly, without the node tree of `02-debug.hpp`, took 138 with library hooks (24 lines) and number padding (23), and each 88-line version lost one of the two and most of `trace`, structs, limits and adaptors. The user kept both features and, asked again after wondering about a higher number, set a cap of 188 lines for Debug Lite alone; every other Lite form stays at 88 ([03-cpp.md](03-cpp.md), Lite Forms).

- **All Extras:** With that room it also has `debugv`, the stop after 1,000 prints of a line, escaped and shortened strings, enums, structs of up to 8 members, colour on a terminal, `std::variant` and several `trace` calls in one scope (user decision). What stays out: [02-debug.md](../01-Core/Docs/02-debug.md) (Debug Lite); single-pass ranges, structs over 8 members or with a member without a default, hashed keys without `<` and `std::nullopt` stay compile errors rather than raise the cap again (user decision 2026-12-23).
- **Own Keys Do Not Pad:** Comparing the two headers showed `02-debug.hpp` padding a matrix that is the value of a map's only entry to the width of its own key, which stands outside the matrix; fixed there by SUP42.

## 2026-12-23 Random Default Seeds

Reviewing the decisions `/finish SUP35` made alone for `06-Miscellaneous` and `07-Strings`, the user kept all but the fixed default base of the string hashes. Anyone who reads a submission can build a collision for a fixed base, and the Lite forms had copied the one of `StringHash`, while `wildcardMatchLite` had refused a fixed seed for the same reason.

- **Random by Default, Fixed on Request:** A default seed or base is drawn once per process, and the caller passes a value for a reproducible run (user decision; [03-cpp.md](03-cpp.md), API Contracts). Once per process and not per object, since hashes compare only under one base.
- **Where It Applies:** Most seeds already follow it. The fixed ones are follow-ups: the string hashes on ST02 and the checks of `016-linear_algebra.hpp` on MA08, where an input can force a wrong answer; `17-sparsematrix.hpp` on C13; and those that affect only the time on SUP35, MA03, MA17 and C11.
- **Kept as Decided:** Among the others: a `char` beside an integer compares as its unsigned byte (016, 021), rotation sorting takes n < 2^30 (029), and `build` of the palindromic tree copies its vector (013) (user decision).

## 2026-12-22 DS05 Monoid Scope and Names

Asked during `/package DS05`, after the day's two catalog sweeps, the user decided (user decisions 2026-12-22):

- **`combine`:** The point update `x = op(x, y)` of the lazy tree is named `combine`: `apply` takes an action there, and maspypy's `multiply` already means a range multiplication in row 06 (`SqrtRangeSum`). It closes the first item of the open question in `omissions.md`.
- **`monoidPow` as a Free Function:** It takes any monoid and belongs to no preset, so it joins `batchSqrt` as an exception to the type-header rule (`03-cpp.md`, API Contracts) instead of moving into a companion struct.
- **Eight Monoids Here, Four in Row 70:** `RangeAffineRangePowerSums`, `RangeAssignRangeProduct`, `TopKDistinct`, `RangeAddRangeTopKCount`, `PrefixFold`, `OptionalMonoid`, `PermutationComposite` and `TableMonoid` are general tools of contest libraries and join `000-monoids.hpp`; four historic sums that each come from the solutions of one problem go to the Esoteric row 70 (DS57), so the Basic header stays general.
- **`get(p, x)`:** The dual trees also return the value a start value `x` has under the action at `p`, as four contest libraries do.

Asked during `/finish DS05`, after its full review, the user decided (user decisions 2026-12-23):

- **Domain of `AddChminChmax`:** A value or bound plus any sum of consecutive adds must fit 64 bits. The overflow check that would allow more cost about 45% more cycles on every input, and contest values stay far below the limit.
- **`StarrySkyTree` with an Index:** The range minimum or maximum with its leftmost position joins row 012 through `MinIndex` and `MaxIndex`, instead of being left to the lazy tree.
- **No Prefix, Suffix or Whole-Array Updates:** They differ from the range `apply` only in the shape of their arguments (`03-cpp.md`, One API per Operation).

## 2026-12-23 Shape Check of `gh pr view`

`merge_pr.py` trusted the output of `gh pr view`, so an answer such as `{"message":"rate limited"}` ended `/merge-pr` with a traceback. The user approved the fix outside a process batch (user decision; SUP19, [00-contribution.md](13-Plan/Docs/00-contribution.md), Merging Pull Requests): `merge_pr.py` now stops with one line, as `plan.py` does for `gh pr list`. No rule or skill text changes.

## 2026-12-23 SUP34 Follow-Ups

Asked during `/package SUP34`, which closes the limits recheck of the harness review ([00-harness-review.md](13-Plan/Docs/00-harness-review.md)), the user decided (user decisions 2026-12-23):

- **KWin Alone:** `.claude/hooks/notify.py` raises the editor's window on KDE only. Commands for Sway and Hyprland could not be tested here.
- **Folder in the Linux Click:** The URI that shows the session's terminal names the window's folder on Linux as on Windows, so that a window that gets it by mistake passes it on. After the live check showed the terminal some 3 s after the click, the user asked for a fix: the URI now opens before the folder.
- **Old Gate Entries:** `_00_memory_gate.py` no longer converts the wall-clock entries written before 2026-11-24, which no checkout or branch writes any more.

The third follow-up, filed by `/finish GE01`, changed a skill's tools: `/package`'s `!` line runs one script, `.claude/skills/package/brief.py` (formerly `items.py`), which shares the room left after a compaction among the brief, the duplicates section and the migration work, in place of four scripts, three of which each took all of it. `.claude/skills/finish/gaps.py` lost its `--start` option, whose work `brief.py` calls, and the validator warns of a `!` line that runs several scripts. No step of `/package` changes.

## 2026-12-23 Module Comment Checks

Records how SUP35 carried out the user decision of 2026-12-05 (Comment Shapes Everywhere, above), no new rule: the validator holds Python modules to the comment shapes as it holds headers.

- **What Changed:** `03-consistency.py` checks each `.py` file in `CONVERTED` for the shapes, the 120 characters, docstrings and the line length of [03-cpp.md](03-cpp.md) (Style, as [04-python.md](04-python.md) asks), and `--braces` does so for a converted module; [03-cpp.md](03-cpp.md) (Comments, Enforcement) and [05-testing.md](05-testing.md) (Layout and Modes) say so in one phrase each. `01-template.hpp` is held to its motto line.

## 2026-12-23 Site Markdown as on GitHub

Asked during `/package SUP08`, which closes the limits recheck of the site generator ([00-site.md](<../98-Team Notebook/Docs/00-site.md>)), the user decided (user decisions 2026-12-23):

- **Written Heading Ids:** The generator writes every heading's id into the page (`## Title {#title}`, read by the `attr_list` extension) in place of its port of Python-Markdown's inline rules (user decision 2026-10-25), which broke when Python-Markdown went from 3.11.2 to 3.11.4.
- **Every Markdown Form:** The generator reads all the forms its limits listed: headings underlined or inside quotes, items and admonitions, link titles, nested brackets, reference links, indented code, code spans over two lines, raw HTML and display math.

Comparing the copied documents with GitHub's own parser then showed at least 99 of 190 displayed differently, mostly nested lists flattened by the renderer's indentation of four, so the generator reads every document by GitHub's rules and rewrites it whole for the renderer (`98-Team Notebook/_06_markdown.py`; decided by the session). Repeated heading ids are numbered `-1` as on GitHub, before `_1`. No rule or skill text changes; `.claude/skills/setup-check/setup_check.py` declares two more tools (`CLAUDE.md`, Toolchain): OpenSSH, which resolves an SSH alias in the site's repository links, and `cmarkgfm`, GitHub's parser, which the site tester compares with (decided by the session).

## 2026-12-23 Readable Headers and Documents

The user asked that a contestant find a function, understand it at first sight, and copy it, without a change to any code (SUP51; [00-readability.md](13-Plan/Docs/00-readability.md) holds the brief, its reasons, and the trials; the user agreed with every decision of its section 9).

- **Order, Spacing, and Labels:** Headers group their functions by task, with a label above each group where a file or struct is large, and detail helpers stand directly above their first user ([03-cpp.md](03-cpp.md), Style, Comments). Code only moves: blocks and machine code stay the same.
- **An Overview for People:** Each header's document opens with an Overview: a summary, a table that finds the right call, tested examples, a table of all functions, and a list for copying by hand. The rest takes one fixed shape without losing a fact ([02-structure.md](02-structure.md), Header Documents). Agents start at `## Contracts`.
- **Checked, Not Trusted:** `96-Local Testing/09-overview.py` writes the tables, line counts, and line numbers from the header, so they cannot go stale unnoticed. A new agent that knows nothing explains every sentence at first sight, with planted mistakes to test the reader itself ([05-testing.md](05-testing.md), Overview Checks).
- **One Conversion:** From now on a conversion covers comments, access labels, layout, printing, Lite forms, and the document in one visit. SUP51 does the layout and documents of the headers converted before, SUP36 those of the Core full headers.
- **Order of the Work:** `02-Data Structures` and the tools came first, with four pilots there in place of five across the folders (user decision 2026-12-23).

## 2026-12-24 One Read Only

The user reviewed the first converted documents, `000-monoids.md` in detail (SUP51), and decided (user decisions 2026-12-24):

- **Three Principles:** Every paragraph, comment, and line of code is clear after one read, natural, and necessary, in this order (`01-principles.md`, Readability).
- **One Order, Fixed Introductions:** Every table, example, and copy list of an Overview follows the header. The tool writes the introduction of each part, the shared terms read the same everywhere, and no fact stands twice (`02-structure.md`, Overview).
- **Plain Examples:** No `using` shortcuts and no generic lambdas; helpers are template functions, and a note says what is computed and what each argument means.
- **Names:** An operation that changes ranges is named `Range<changes>Range<results>`: `RangeAssignFlip` became `RangeAssignFlipRangeProduct`. `TopKDistinct` became `TopKDistinctKeys`.
- **Monoids:** The adapters stand last. `Min2`, `MinSubarray`, `MinGain`, `MinPlusMatrix`, and the other missing minimum forms were written at once, an exception to SUP51's rule that code only moves.
- **Definitions:** A definition never speaks to the reader as "you". The two word lists of How the Names Work hold every word that a name uses, each explained in the same form (`02-structure.md`, Overview).
- **Most Common Tasks:** The introduction of Which One to Use says that the table shows a selection, and that Functions lists everything.
- **Order, Second Look:** `000-monoids.hpp` got new groups: Basic Operations, Minimum and Maximum, Subarrays and Runs, and among the operations that change ranges Add, Assign and Flip, Affine, Bitwise and GCD, and Add with History; `TableMonoid` joined the adapters. `clear` stands last among the methods that change an object. A file that mixes structs with free functions gets labels too. Pairs stand in one fixed order (`03-cpp.md`, Order and Labels).
- **Title and Link:** A document with an Overview has the name of its header as its title, without `— Evidence`, and its inventory row links it as `guide`.
- **Files the Rules Reached:** The two decisions of 2026-12-23 and 2026-12-24 also changed the steps that apply them in `.claude/agents/reviewer.md`, `.claude/skills/setup-check/setup_check.py`, `.claude/skills/tidy/SKILL.md`, `00-Guidelines/07-notebook.md`, `00-Guidelines/08-contest-tools.md`, and `CLAUDE.md`.

## 2026-12-24 Debug Review

The user asked whether debug lacks anything. Two independent agents answered, one using both headers as a contestant does, one comparing them with other debug tools; the user approved the follow-ups they led to (user decision 2026-12-24) and left the session to carry them out. Contracts: [02-debug.md](../01-Core/Docs/02-debug.md).

- **Wrong Pictures:** `Debug::dot` read what every hook reported as targets by vertex, so a trie, the string automata and an edge list gave a wrong graph and `wrote`. It now draws nodes as trees, takes an edge list through `Debug::edges`, and names what is no graph instead of writing a file. The types of a map tell where its targets are; reading that from the printed keys, as the first form did, drew wrong graphs for keys whose text varies.
- **Names Beside Values:** A call of several values that prints on several lines names each, as most contest debug macros do.
- **Values and Masks:** `Debug::rooted` prints values of the caller at each vertex, and `Debug::masks` a table by bitmask.
- **One Hook, Two Views:** A type can print as its plain value and still be drawn:
  - `out.edge` exists only where nodes are drawn, in `Debug::tree` and `Debug::dot`, so a hook asks for it with `requires`, reports nodes there and its values elsewhere ([03-cpp.md](03-cpp.md), Printing).
  - A first form let nodes after a lone value be left out of the text.
  - It needed a rule in both debug headers, and a plain `debug` still built every node to drop it: 480 to 640 ms for a segment tree of a million elements, where the values alone take 1 to 10 ms.
  - A second hook would have changed the testers' recorder and every tool that knows `debugView` by name.
- **Edges From a Hook:** `SuffixAutomaton` and `PalindromicTree` draw their transitions and suffix links. `Debug::dot` alone draws what they give to `out.edge`; `Debug::tree` lists the states, and no other reader of a hook changed. A type of edges both headers know, or a field name with a meaning, would have put drawing into every plain print.
- **Debug Lite at 200 Lines:** The names take 14 lines, and the file stood at its cap of 188. Read line by line for room, it gave up 2; every other line is a supported type, the layout, a contract or a form the brace rule asks for. The cap rose by the 12 missing, as the user had approved in principle, the number decided by the session while the user was away: the alternatives drop a feature the user had chosen to keep on 2026-12-22 or let the two headers print different text.
- **Trees Draw Their Nodes:** The segment trees of rows 3 and 12 report their nodes to `Debug::tree` and `Debug::dot`. An end past `n` is cut to `n`, as the Li Chao trees do; a lazy tree shows what it stores, the waiting action on a line `tag`, since a wrong push shows only there; a starry sky tree shows the true extremes, its stored differences meaning nothing alone.
- **A Second Template:** `99-Workspace/template_lite.cpp` is `template.cpp` with Debug Lite in place of debug (user decision 2026-12-24). One script generates both.
- **An Optional Viewer:** `/setup-check` lists `xdot`, which opens the files of `Debug::dot`; it is optional, since no script runs it.

## 2026-12-24 Reflect

The process batch's `/reflect` read the sessions of 2026-12-22 to 2026-12-24 and the five open lines of `process.md`. The user decided each row (user decisions 2026-12-24):

- **Closing a Session:** A final report says whether the session can be closed or what still needs it (`CLAUDE.md`, Final reports): the user had asked "can I exit?" more than 40 times since the rule of 2026-12-22, which names only the next command.
- **Finish Times:** A wait on a background job ends the turn with the job and its expected finish (`CLAUDE.md`, Turns), after about ten "How long left?".
- **Leaving and Returning:** "Commit if no issues" allows landing, since two sessions read the same words differently, and decisions of a landing made while the user was away are walked through on the first message back, after SUP35's 23 were not (`01-principles.md`, Away).
- **Doubtful First:** Decided Alone puts the doubtful decisions first, with a recommendation (`01-principles.md`, Scope Discipline). It replaces the sentence in `CLAUDE.md` that named them only when the user asked.
- **Interim Commits:** A session that stops with its package unfinished commits its edits to its own branch (`CLAUDE.md`, Git), a standing yes after the user asked three sessions for it in a row. `/pause` got `git add` and `git commit` for it. A session on `master` leaves its edits uncommitted, since unfinished work does not belong there and a new branch would disturb other sessions' landings.
- **Work under an Experiment:** It is rechecked in full before it lands (`CLAUDE.md`, Model guard), as the user asked for pull request 5.
- **Mirror Forms:** The mirror form of an operation its header has joins without a contest source (`01-principles.md`, Completeness), after four such exceptions. A wider rule, any operation a sibling type has, was not chosen, and the backlog is not reopened.
- **Sharing the Queue:** While others wait, a session has at most two heavy compiles queued or running and reserves nothing for queued work (`05-testing.md`, Memory Safety); SUP48 builds this into the shared runner. A machine-wide hold on timing runs is a follow-up on SUP33.
- **Cause before Coverage:** When the printing check fails, the session finds the cause before the coverage run of several hours (`05-testing.md`, Coverage); the script change is a follow-up on SUP48.
- **Tool Fixes and Messages:** A fix of a shared tool that harms live sessions lands at once, and a message asking sessions to hold asks for a one-line reply (`01-prompts.md`, Workflow). Others wait for a merge only when the user says so (`/merge-pr`, step 3).
- **Fetch First:** A source file is tried from its source page before the user is asked, and a page that changes with every download is filed as a fresh copy (`95-Resources/00-index.md`, Storage).
- **No Judge Problem:** `/speed-sweep` measures such a header against the fastest comparable library and files the targets without asking (Scout, step 2).
- **`typename` Everywhere:** Template parameters are declared with `typename`, never `class` (`03-cpp.md`, Style). Template template parameters are included: both forms mean the same since C++17, and a rule without an exception is simpler to remember and to check. SUP52 converts all headers, the shared test headers and the quoted signatures at once, chosen over a gradual change, and adds a validator check; `07-modint.hpp` is a follow-up on SUP36.
- **Smaller Edits:** Text to forward is one complete block (`CLAUDE.md`, Questions to the user), and `/finish` step 7 gives the true reason for `/exit`.
- **Reader of `/reflect`:** `reflect.py` missed messages typed while Claude was working and cut long ones at 2,000 characters; both are fixed.
- **From `process.md`:** The build memory of the printing check and the missing `Comparison:` line of a gate with 0 rows are follow-ups on SUP48.
- **Declined:** A rule for two versions of one header in `/merge-pr` (it happened once, and claims prevent it), and naming agents as the first readers of a document from Contracts on (the present sentence is better, and the one-read principle already rules out ambiguity).

## 2026-12-24 Testing Audit

An audit of the kept test logs and of 1,639 session transcripts showed which checks run again without finding anything new. The user decided what may run less often, on the condition that no answer lowers the quality or consistency of the code (user decisions 2026-12-24). SUP48 implements it; the figures are in [00-parallel.md](<../96-Local Testing/Docs/00-parallel.md>).

- **Landing Run:** The full modes of a contest header and the quick modes of the testers that include it run once, on the files that land, instead of with every final check (`05-testing.md`, Landing Run). Stress mode does not replace full mode, since several testers check inputs only there. Until then nothing checked at landing that any test had run.
- **Extraction Unchanged:** `05-extraction.py testers` stays in every final check.
- **Quick Coverage First:** Coverage runs a contest header's tester in full mode only when quick mode leaves something unexplained (`05-testing.md`, Coverage).
- **Tests of the Changed Part:** Tool testers take `-k`, and the whole tester runs once at the end (`05-testing.md`, Package Checks). None is deleted. A tool script that no tester named used to start no test when it changed.
- **Refused Repeats:** The shell hook refuses three commands that would find nothing new (`05-testing.md`, Recorded Passes). A test writes down its own result, because an exit code seen by the hook can belong to the last command of a pipe.
- **One Client Notice:** The notice that Claude Code is newer than the audited version shows once per version and clone. The wrong-model notice and the notice of instruction-like text stay as they are, false alarms included.
- **Unchanged:** Reviews of tools, the amount of work on tools, and the validator, brace, and workspace stages of `07-checks.py`.

## 2026-12-25 AI-Assisted Libraries

A scan of the libraries linked on Library Checker profiles ([00-profile-libraries.md](<23-Sweep Ledgers/Docs/00-profile-libraries.md>)) found signs of AI writing in 19 of 74 new libraries and in 8 already tracked. The user asked for a rule, since operations an AI adds without a contest behind them would defeat the restriction to what contests ask, and decided its parts the same day (`09-sources.md`, Scope Matching):

- **Any Single Sign:** One marked commit, one instruction file or one note is enough. Judging each file by its own commits would have kept more, but unmarked AI code would pass, and every cited file's history would have to be read.
- **Public for a Year:** Older code counts only if the library had been public for a year before its first sign. 46 of the 58 operations this decides come only from libraries without such a year, most of them created days to months before their first marked commit, so nothing shows that the code before it was written by hand.
- **Contributors' Libraries:** An operation only a contributor's own library has stays a lead, since anyone could otherwise justify an operation by adding it there first.

## 2026-12-26 Landing Follow-Ups

SUP47's follow-ups changed tools and skills under the rule freeze, so the user decided these three changes (user decisions 2026-12-26; [00-landing.md](13-Plan/Docs/00-landing.md), Contracts):

- **Skills without a Package:** `/reflect`, `/tidy`, `/omission-sweep` and `/speed-sweep` land the plan fields they edited with `land.py --fields` (`.claude/skills/finish/land.py`), as decided on 2026-12-19. `/optimization-check` and `/judge-sources` do so too, for the same reason: committing `packages.json` whole takes in what other sessions are editing there.
- **Edits during a Landing:** While `worktree.py --finish` holds the saved copy of a shared plan file, `.claude/hooks/guard.py` refuses Claude's Edit and Write of that file (`CLAUDE.md`, Start Here), since the landing writes the copy back over it. A file that waits for a merge by hand stays editable. Letting only `plan.py` and `land.py` refuse would lose such an edit silently.
- **Entries a Landing Changed:** `.claude/hooks/shell.py` no longer journals them for a Bash command that was running meanwhile. The wrong session was named, and the package's later changes waited until that session ended.

## 2026-12-26 Landing Run and Recorded Passes

SUP48 put the decisions of the Testing Audit (2026-12-24) into force: the rules stand in `05-testing.md` (Landing Run, Recorded Passes, Coverage), and `CLAUDE.md`, `/finish`, `/package`, and `@reviewer` name them. `gaps.py`, `land.py`, and `merge_pr.py` apply them at landing, `shell.py` refuses the repeats, and `harness.py` shows the client notice once. The user settled three open cases (user decisions 2026-12-26):

- **Skipped Tests:** A pass with a skipped test counts for the landing run, which names each skip. Refusing it would keep any change to `land.py` from landing out of a worktree, where one of its tests cannot run.
- **Listed Lines:** A line that a header's document lists excuses each condition on it that quick mode saw going only one way, since requiring full mode would run both modes of such headers every time.
- **Headers without a Tester:** A changed contest header without a tester lands with a note, so that a change across all headers is not blocked by one that still waits for its tests.

## 2026-12-26 Readable Documents

SUP53 rewrites every document that people read and that is no header's document. The user approved its plan with six samples (user decisions 2026-12-26; [00-documents.md](13-Plan/Docs/00-documents.md)). The rules stand in `02-structure.md` (Other Documents):

- **All Kinds:** Pages, tool and sweep documents, folder notes, lists, records, and guides each get a short plain opening and one fixed shape. The decision log, `History`, the sweep ledgers, the source lists, the contest notes, and the legacy indexes are included. Header documents, `CLAUDE.md`, `AGENTS.md`, the skills, and the agent files are not rewritten.
- **Dense Parts Too:** Only the opening of most documents, and a whole page, must read easily. The exact parts below keep their detail but take one form of item and one order.
- **Guides Keep Their Meaning:** No rule becomes weaker, stronger, or ambiguous.
- **A Package of Its Own:** SUP53 runs beside SUP51, which does the header documents.
- **What Changed with the Rules:** The validator checks each document that is not on `DOCUMENTS_PENDING`. `00-Guidelines/00-index.md` names when `02-structure.md` loads. `CLAUDE.md` has agents skip the Overview of a tool's document as well. `.claude/skills/omission-sweep/SKILL.md` and `scan.js` write and read the new Left Out, `.claude/skills/tidy/SKILL.md` audits by the new section, and `.claude/agents/reviewer.md` reviews by it.
- **The Guides Rewritten:** user decision 2026-12-26. `00-Guidelines/01-principles.md`, `00-Guidelines/02-structure.md`, `00-Guidelines/03-cpp.md`, `00-Guidelines/04-python.md`, `00-Guidelines/05-testing.md`, `00-Guidelines/06-online.md`, `00-Guidelines/07-notebook.md`, `00-Guidelines/08-contest-tools.md`, and `00-Guidelines/09-sources.md` have an opening and one item for each rule.
  - Labels that other files cite take Title Case, so `CLAUDE.md`, `.claude/skills/finish/SKILL.md`, `.claude/skills/finish/gaps.py`, `.claude/skills/package/SKILL.md`, `.claude/skills/reflect/SKILL.md`, and `.claude/skills/optimization-check/SKILL.md` cite them so.
  - Two sentences could be read in two ways, and the user accepted the reading that practice shows. An established name goes before all four suffixes of a further algorithm (`edmondsKarp`; `02-structure.md`, Operation Names). "Commit only the summary table" speaks of a benchmark's results, so its driver is committed too (`05-testing.md`, Benchmarks).
  - Four vague spots keep their meaning and wait in `23-Sweep Ledgers/process.md`.
  - `03-cpp.md` and the plan's `00-index.md` and `Docs/00-plan.md` were rewritten before C28 landed, since no session works on it (user decision 2026-12-26). A follow-up on C28 holds the new wording of its two changes.
