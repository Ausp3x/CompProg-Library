---
name: speed-sweep
description: Optimality research for Core full types against the fastest judge submissions of their problems (Library Checker first). `scout` (default) ranks the leaders, reproduces our solutions with the judge's flags, has @speedscout explain the gaps and writes an "Optimality Gap" section; `verify` refreshes the numbers once, after the package has landed.
disable-model-invocation: true
argument-hint: "<id> | <header path> [scout | verify]"
model: claude-fable-5-2
effort: high
---

`$ARGUMENTS` is a package id or a header path, optionally followed by `scout` (the default) or `verify`. `J` stands for `python3 '96-Local Testing/00-Tools/07-judge.py'` (usage: `J --help`; endpoints and judge recipe: `00-Guidelines/09-sources.md`, Fastest Submissions). The sweep writes only the evidence and sources documents named below, and files the follow-ups that Scout step 2 and Verify name. Findings become `/package` work, never code edits here; the tool never submits.

## Scout

1. **Headers.** For a package, `python3 '00-Guidelines/13-Plan/plan.py' show <id>` gives the targets. Keep the `01-Core` non-mini headers. If none is left, say that the skill covers Core full types only and stop.
2. **Problems.** For each header, collect:
   - the `// PROBLEM:` judge URLs of the `97-Online Testing/src` sources that include it (`rg -l '<header file name>' '97-Online Testing/src'`);
   - the problems named in its evidence document's Library Checker section;
   - the problems from `J problems <word>` that the header's family solves but no source covers. List these as candidates in the report; adding a judge source is `/package` work.

   A header without any problem in scope (fast I/O, rationals) is measured against the fastest comparable library instead, such as GMP (user decision 2026-12-24): step 3 falls away; step 5 times both on the same inputs with a scratch program, checking that the results agree; step 6 reads that library's source; step 7 names the library in place of the judge standing and the leaders; and the targets are filed with `plan.py follow-up <package>` without asking. For such a header Verify repeats step 5 against that library and appends its row.
3. **Leaders.** Per problem:
   - `J fastest <problem>` gives the distinct users, with similar sources merged.
   - `J submission <id>` for the top five gives each cached source path and per-case table.
   - `J mine Ausp3x <problem>` gives our standing and latest per-case table (`Ausp3x` is the maintainer's judge account).
4. **Archives.** Search GitHub and the web for speed archives, write-ups and library verify files of the same problems. Check these secondary sources before listing them: AtCoder Library Practice Contest standings, Luogu/LibreOJ/UOJ template-problem speed rankings, SPOJ MUL/VFMUL, Kattis fastest lists, and GMP as the ruler. Keep only pages you fetched that bear on a problem in scope.
5. **Reproduce.** Per problem:
   - `J reproduce <problem> <our source> --label ours` builds with the judge's flags, takes the minimum of three wall times per regenerated test and checks each output with the problem's checker.
   - `J compare <problem> --user Ausp3x` gives the per-case table.
   - Leaders' local times run on the user's standing yes (user decision 2026-11-26, `09-sources.md`, Fastest Submissions): `J reproduce <problem> <cached source> --untrusted` for each of the top five ids. It builds and runs the source under bwrap, with a read-only filesystem and no network. Rerun `compare`. A leader whose source does not build is noted, not fixed.
6. **Analyse.** Start one `@speedscout` agent per header, as many at once as the session limit allows (`CLAUDE.md`, Models and Delegation). Give each its web-search cap (`09-sources.md`, Judge Access) and:
   - the header and our solution paths, the problems, the compare tables;
   - the leaders' ids with their cached source paths;
   - the archive URLs from step 4.
7. **Write.** In the header's evidence document (`<folder>/Docs/<NN-name>.md`), replace or create `### Optimality Gap` at the end of `## Benchmarks` with:
   - the conditions (date, CPU, compiler, flags, runs, tests commit);
   - per problem: the judge standing, the compare table's max and sum rows, and the cases with a gap above 1.5;
   - each leader's kernel and exactness status;
   - the ranked causes;
   - the targets: per problem, the per-case times that would reach the best exact leader;
   - an empty `Verify runs` table: `| Date | Commit | Problem | Local max ms | Judge max ms | Rank | Best leader ms |`.

   Add `- YYYY-MM-DD: speed sweep, <one-line standing>` to `## History`. List every fetched URL under `## Fetched YYYY-MM-DD (Speed Sweep)` in the folder's `Docs/00-sources.md`.
8. **Report** to the user:
   - the standing per problem and the top causes;
   - the targets the next `/package` session should take, and any candidate problems;
   - fetches that failed;
   - `git add <evidence document> <sources document> && git commit -m "Speed sweep <scope>"`, with `00-Guidelines/13-Plan/packages.json` and `01-prompts.md` added when follow-ups were filed; in the main checkout without the shared plan files, which `land.py speed-sweep` then lands (its docstring, Without a package);
   - last the two lists `01-principles.md` (Scope Discipline) ends every report with.

## Verify

1. **Scope.** Steps 1–2 of Scout. It runs once, after the package has landed, and what it finds becomes a follow-up on the package (`05-testing.md`, Benchmarks, Rounds; user decision 2026-12-07, replacing the run at the end of the optimization sweep). If a header's evidence document has no `### Optimality Gap`, stop and suggest `scout`.
2. **Refresh.** Per problem:
   - `J fastest <problem>`, then `J mine Ausp3x <problem>` for the maintainer's latest per-case table;
   - `J reproduce <problem> <our source> --label ours`, then `J compare <problem> --user Ausp3x`.

   Rerun `--untrusted` for the leader ids the section records.

   Indirect includers (user decision 2026-12-14): a `97-Online Testing/src` source that reaches the header only through another header (`g++ -MM <source>` names the header, the source's own `#include` lines do not) is rerun without leaders: `J reproduce <problem> <source> --label verify --runs 5`, then `J reproduce <problem> <cached source> --untrusted --label <id> --runs 5` on the accepted submission its `// Status:` line names (`J submission <id>` caches it). A source whose line names no submission is reported.
3. **Append.** Add one row per problem to the `Verify runs` table, with the date and the header's commit (`git log -1 --format=%h -- <header>`). Note any leader newer than the section's table, and any case whose gap grew by more than 10%. Below the table, give the number of indirect includers rerun and each problem whose maximum or sum came out more than 10% slower than its submission in two reruns. Add a `## History` line.
4. **Escalate.** A problem escalates when a package stage took its targets (the header's commit is newer than the section's tests commit), it still has a case with a gap above 1.5, and the section's ranked causes no longer account for that gap. For each such problem, rerun Scout step 6 with one `@speedscout` at Agent `effort: xhigh`, giving it the refreshed tables and the section's causes. Replace that problem's causes and targets in the section, and mark the `## History` line `(xhigh scout)`. A problem whose xhigh rerun explains nothing new is reported, not rerun.
5. **File and Report.** File each grown gap, slower indirect includer and escalation as `python3 '00-Guidelines/13-Plan/plan.py' follow-up <package> '<problem: what grew>'`. Report the changes in standing and gaps, any slower indirect includer and any escalation, the follow-ups filed, the commit command of Scout step 8, and last the two lists `01-principles.md` (Scope Discipline) ends every report with.
