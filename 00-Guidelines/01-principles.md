# Principles

These rules are for all work. Every implementation satisfies all four requirements. Priority orders them by kind of code (Profiles).

| Requirement | Meaning |
|---|---|
| Correctness | Right answer for every input in the stated domain, including boundaries, with no undefined behavior. A violated precondition (assert) and a valid input with no answer (sentinel/status) differ. |
| Optimality | Each family reaches the best asymptotic bound for its domain, and each operation the best bound and practical constant its algorithm and profile allow. Choose thresholds for real workloads and record them. Compilation time never matters. |
| Completeness | Every public operation of the family is named in the folder inventory and either implemented or marked planned. Python is a documented subset, never a silent one. Completeness is measured against the contest catalogs (judge problem sets, contest libraries and notebooks, contest wikis; `09-sources.md`, Source Keys); software libraries, textbooks, papers and encyclopedias inform algorithms, optimality and correctness but add no operation, and a candidate only they show waits in the searchable backlog (`23-Sweep Ledgers/backlog.md`) until a contest source asks for exactly it (`09-sources.md`, Scope Matching) (user decision 2026-12-11). The mirror form of an operation its header has (minimum beside maximum, left beside right) joins without a contest source, and the backlog is not reopened for it (user decision 2026-12-24). A wrapper in another context, a named composition and a one-problem algorithm a contest catalog names are operations; another form in the same context, a second implementation, a Lite form and a printing hook are not (`03-cpp.md`, One API per Operation). |
| Elegance | Direct control flow, short meaningful names, few variables, no duplication or gratuitous abstraction. Compression never hides an invariant or repeats expensive work. |

## Readability

Every paragraph, comment, and line of code follows three principles; where they conflict, the earlier one wins (user decision 2026-12-24):

1. **Clarity:** a reader understands it after one read.
2. **Naturalness:** it reads the way a person would say it to another.
3. **Necessity:** nothing is said twice, and nothing stands there that the reader does not need.

## Priority

Core full puts Optimality before Completeness: a family keeps only its fastest algorithms, and a slower one only for less memory (leaner, below). A Core mini mirrors its full type (Profiles). The Contest profile puts Completeness first: beside the fastest algorithm, a family keeps each standard slower one that is:

- lighter: fewer dependencies, or at most half the lines with its dependencies counted;
- wider: a larger domain (another ring, any modulus, fewer preconditions);
- faster below a measured crossover;
- more capable: it offers what the faster one lacks (online updates, the whole table, reconstruction); or
- leaner: it uses asymptotically less memory (user decision 2026-12-11).

A Priority reason keeps a slower algorithm only for an operation a contest source asks for exactly (`09-sources.md`, Scope Matching), which applies first (user decision 2026-12-18). Any other slower algorithm, in any profile, stays out unless the maintainer, or a contributor in a pull request the maintainer lands, records an exception under Recorded Decisions in `23-Sweep Ledgers/omissions.md`. A Lite form's simpler algorithm needs neither, since a form is no operation (`03-cpp.md`, Lite Forms; user decision 2026-12-20). Every kept algorithm is implemented as efficiently as its own bound allows.

## Profiles

| Profile | Scope | Required behavior |
|---|---|---|
| Core full | Non-mini headers in `01-Core` but the template, debug and Lite headers | Extreme optimization: AVX2/FMA/BMI2 or other specialized kernels behind compile-time guards, scalar fallback with identical results, measured crossover thresholds, Barrett/Montgomery wherever beneficial. |
| Core mini | `*mini.hpp` in `01-Core` | Compact scalar counterpart of its full type, the form typed by hand (user decision 2026-12-19): every operation and the whole domain except the backend internals its row names (`02-structure.md`, Inventory Contract), with the same complexity and identical results, each operation the shortest direct implementation of its algorithm, without handwritten SIMD or ISA-specific code. A constant-factor speed-up (a table, cache, threshold, special form or dispatch by operand or modulus class) enters only when it costs at most 8 lines and runs a main row at least 20% faster with no main row 3% slower (`05-testing.md`, Benchmarks); the full type keeps the rest, and a solution that needs its speed names it. Includes only `01-template.hpp` and other minis. |
| Contest | `02`–`07`, `08-Python`, every Lite form (`03-cpp.md`, Lite Forms) and the `01-Core` template, debug and Debug Lite headers | Completeness first (Priority), each operation an efficient direct implementation of its algorithm. No handwritten SIMD, assembly or ISA-specific code; ordinary compiler optimization only. Core types are template parameters defaulting to minis or dependency-free code (`03-cpp.md`, Headers); a full type the caller passes works through its scalar fallback without special flags. |

A Barrett or Montgomery reduction written outside Core needs a recorded end-to-end benchmark showing at least 20% lower runtime on a representative workload and no meaningful common-case regression. A smaller gain needs a written reason such as a judge limit.

A Core full header decides its optimizations in a bounded number of rounds (user decisions 2026-11-17 and 2026-12-07): while the rounds last, every candidate anyone names for one of its operations is adopted, rejected or handed to its owning package on recorded evidence, and one still open when they end is filed as a follow-up (`05-testing.md`, Benchmarks, Rounds); `Not tried`, `unmeasured` and `deferred` are not verdicts. `01-template.hpp`, `02-debug.hpp` and `02-debug_lite.hpp` are exempt from this and from the sweep: they are boilerplate, not algorithms, held to correctness and ordinary efficiency under the Contest profile's rules, on Opus (user decision 2026-12-12).

Single-threaded contest execution is the baseline. Static caches and dynamic-modulus state are allowed when their lifetime and invalidation rules are documented.

## Evidence

- **Status Claims:** evidence backs them: verified means every operation in the inventory row has a test with an independent oracle and the recorded commands pass. Existing code, old tests or one accepted judge submission prove nothing alone.
- **Missing Operation:** a package with one is never `verified`: its row is `partial` and the package `in-progress` with a note, unless the operation joined the row after the package was verified and is an open follow-up on it (`plan.py follow-up`; user decision 2026-11-26).
- **Records:** record domains, omissions, provenance, test commands with results, and benchmark conditions. Never state that a source was read, a test run or a submission accepted when it was not.
- **Finite Tests:** they prove nothing about untested inputs; pair them with a correctness argument.
- **Sources:** the work needs one when its content would decide an operation's inclusion, contract or correctness. One it cannot open (a paper, PDF, page or data file whose download fails, is blocked or sits behind a paywall) is never skipped silently or replaced by memory (user decision 2026-11-18).
  - It counts as unopenable only after the fallback order of `09-sources.md` (Judge Access) has been tried, and a page a catalog sweep is refused goes into the sweep's ledger with its URL instead (user decision 2026-12-12).
  - For any other unopenable source, the work first checks that the URL or DOI names the requested work (user decision 2026-11-22). It then asks the user through AskUserQuestion, with the title and URL, to place the file in the main checkout's `95-Resources/00-Inbox/`, named by its absolute path and logged there (`95-Resources/00-index.md`, Storage), and continues meanwhile with work that does not depend on it.
  - A subagent reports the source, and the session that started it asks. Each placed file is checked against its request before filing.
  - If the user declines, the evidence says `not fetched` beside each claim that cites the source, and no claim rests on it alone.
- **Filing:** every source file the work reads is filed when first cited (`95-Resources/00-index.md`, Filing; user decision 2026-11-27). Evidence citing it records its filed path, title, URL, SHA-256 and the pages read.

## Scope Discipline

- **Package:** do the assigned one only. Update its inventory rows, tests, aggregates, evidence, plan entry and dependent paths in the same change.
- **Other Packages:** a finding in their files becomes a follow-up on that package. Only a wrong answer, undefined behavior or a fix of a few lines that changes no contract, in a file no live session is editing, is made here, and recorded in that package's evidence (user decisions 2026-11-26, 2026-12-22). A fault of a shared tool that harms live sessions is fixed at once wherever it is (`01-prompts.md`, Workflow). The call-site migrations `/package` records (step 4 and its Duplicates procedure) are made here.
- **Conservative Default:** its rules (user decision 2026-11-26):
  - Every gap the package can close within its scope and on its model is fixed when found, without asking, a shortfall against its brief included (user decision 2026-11-10).
  - Add rather than omit: an operation no rule excludes and no other row owns is implemented unless it needs another model, package or source, and then becomes a follow-up on its owner, named in the report. One left out gets a one-line reason in the folder's `Docs/00-notes.md`.
  - Being an identity, a one-line formula or a step inside another operation is no reason to leave out an operation a contest source names; such an omission is asked (user decision 2026-12-22).
  - An optimization is decided by `05-testing.md` (Benchmarks), taking the faster correct form.
  - A decisions list, follow-up note or passing exit code never stands in for a fix.
- **Away:** its rules (user decisions 2026-11-24, 2026-11-25, 2026-12-12):
  - The user says when they leave and return, and the session records both in its ledger and marks the decisions made between.
  - Before the user leaves, the work runs the checks that need them and asks every open question.
  - While they are away it asks nothing, decides as their recorded decisions do and fixes every fixable limit. On their return it walks them through the Decided Alone list and runs the deferred live checks before landing.
  - Every file or setup a live check made outside the scratchpad (a VM folder, an editor window, a cache) is removed before the report, except the durable copy of scratch work (`CLAUDE.md`, Output economy).
  - Nothing lands until the user has seen the decisions made while away, unless before leaving they allowed landing, which "commit if no issues" does too: then it lands once every check that needs no live check passes, the deferred live checks run on their return, and the report shows those decisions as not yet seen (user decision 2026-12-22).
  - After such a landing, the user's first message back, even one that only asks to exit, is answered with that walk-through first (user decision 2026-12-24).
- **Request Checklist:** before starting, the work states in its first reply the full extent of the request (user decision 2026-12-11):
  - each item the user named;
  - everything the same reason covers (asked for ICPC, every contest of that kind);
  - for "complete", "everything" or "anything else" the fixed list it is measured against (the impact areas below, the Completeness Sweep catalogs, the source lists of `09-sources.md`, Source Keys).
- **Items:** a skill's brief or ledger is its checklist, with what the user adds. The report shows each item done or asked, and one not done goes under Not Done with one of the four reasons below, with no separate table (user decision 2026-12-12).
- **Choices:** nothing is dropped or decided silently (user decision 2026-11-23). Leaving out an operation or candidate, narrowing a domain, changing a contract, weakening or skipping a check, departing from the brief, and any other choice that changes what the work delivers and no rule or recorded user decision settles, is the user's.
  - The work asks it through AskUserQuestion, once, after the work that does not depend on the answer (user decision 2026-11-26).
  - When the work cannot wait for the answer, it takes the option that keeps the most and the fastest correct result and is easiest to undo, and says so.
- **Lists:** every final report closes with these, each `none` when empty (user decision 2026-11-27):
  - **Decided Alone:** each decision made without the user with its alternatives, doubtful ones first, each with what Claude recommends and why it doubts it (user decisions 2026-11-24, 2026-12-24);
  - **Not Done:** everything left out, deferred, skipped, weakened or unverified.
- **Four Reasons:** each Not Done item starts with the tag of one (user decisions 2026-12-11, 2026-12-22); the Stop hook refuses a reply whose list lacks one:
  - `asked:` the user declined or postponed it when asked through AskUserQuestion, with the date;
  - `waits:` for a job still running or a limit that resets (the web-search budget, a usage limit), named with the command that resumes it, in backticks, and when the limit resets or, where no time is known (as for the web-search budget), the condition that resumes it;
  - `follow-up on <id>:` it needs another package or model and is filed as an open follow-up on it, some of whose text the item quotes;
  - `blocked:` a deliberate blocker stops it, named (a hook refusal, `OLD/`, a push, a submission).
- **All Else:** every other item is done, or asked, before the report. An item a subagent reports as not done enters this checklist the same way and is never relayed as it is.
- **Handed Over:** work a skill hands to its next step (`/package` to `/finish`, a `/pause` handoff to the next session) is listed under that heading, before the two lists, with the command that continues it; the next session's checklist starts with it.
- **Report:** items a sweep ledger lists in full appear as counts with its path. Brevity rules shorten wording, never Decided Alone and Not Done: a skill's report step never replaces them, and a line cap counts only the text above them (user decision 2026-12-12). A report's headings and bold labels, those two included, take the Title Case of `02-structure.md` (Names) (user decision 2026-11-27).
- **Archive:** `OLD` is never deleted. A `97-Legacy` excerpt is deleted once the row it informs is verified, and untouched until then.
- **Online Judges:** Claude never submits to one; the maintainer does, by hand or with `04-submit.py` (`06-online.md`; user decision 2026-11-15).
- **Impact:** a change to a rule, a name, a file layout or a tool ends with an impact table, and so does every review or answer that says nothing is missing (a package review by `@reviewer` is not one; user decision 2026-12-12). Its rules (user decision 2026-12-11):
  - The table has one row per area, each marked changed (its files, or the package that will change them) or unchanged. Each mark comes from searching the whole tree for every term the change touches (`plan.py impact TERM ...`), never from memory.
  - Areas: folders `01`–`07` (headers, inventories, `Docs/`); `08-Python`; `96-Local Testing` with its tools and documents; `09-Contest Testing`; `97-Online Testing`; `98-Team Notebook` and the site; `99-Workspace`; the plan (`13-Plan`); the guides and sweep ledgers; `.claude` (skills, agents, hooks, git hooks); `.github`; `95-Resources`; the root documents (`CLAUDE.md`, `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `01-prompts.md`); work in flight (`/finish` ledgers, `/pause` handoffs, worktrees, pull requests); every other tracked file (`git ls-files`, `OLD` included).
  - A decision about library content also counts the rows, operations or packages it applies to, and states how many the current work covers and which package takes the rest.
  - A change to a tool, hook or skill also names how it keeps working when Claude Code or its inputs change later, such as a version check or a test of the format it reads (user decision 2026-11-11).
- **Check Pass:** an answer that nothing is missing comes after one complete check pass (user decision 2026-12-20): it covers the whole change, runs the impact search and fixes or asks what it found, and no second pass follows. For a change to rules, tools or several packages, the pass is an independent agent given the files, not the author's conclusions. The report names what it found and fixed.
- **Rules:** guideline, skill and document edits state each rule once, in its owning file, as briefly as unambiguity allows; other files link it.
- **Rule Freeze:** its rules (user decision 2026-11-26):
  - Guidelines, skills, agents, hooks and `CLAUDE.md` change only in a process batch or by a user decision, recorded at once in its owning file (`CLAUDE.md`, Start Here).
  - A batch comes about every ten packages: `/reflect`, a review of `23-Sweep Ledgers/process.md` and `/tidy` on the units changed since its last run. A process idea found meanwhile goes into `process.md`.
  - Each batch also proposes cutting a step that another step duplicates, or one that caught nothing in its recorded runs while another step guards the same failure, each cut with the user's yes (user decision 2026-12-11).
  - The source-key table and the QOJ mirror list of `09-sources.md` are data outside the freeze: any session updates them with a dated note (user decision 2026-12-12).
  - A proposed rule names the text it replaces, or why none can go (user decision 2026-11-27).
  - New rules apply forward, including to work not yet landed, which is rechecked against each rule adopted while it ran (user decision 2026-12-22). Landed verified work reopens only for a wrong answer or undefined behavior, as a follow-up.
  - After Restructure R1 to R5 (`10-decisions.md`) the rules freeze for about ten packages, except for a wrong answer or undefined behavior (user decision 2026-12-11).
