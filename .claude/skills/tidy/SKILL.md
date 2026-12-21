---
name: tidy
description: Documentation and configuration hygiene, in the process batch after /reflect. Read-only audits per scope unit changed since the last run, then fixes backed by a rule (stale or contradicted claims, dead references, restated rules, superseded run narrative, contract violations); judgement calls go to the user. Code and tests are out of scope.
disable-model-invocation: true
argument-hint: "[.claude | 00-Guidelines | folder prefixes | evidence | tools] (default: the units changed since the last Tidy commit)"
model: claude-opus-5-6
effort: high
---

Scope units: `.claude` with `CLAUDE.md`, `AGENTS.md`, the root `00-index.md`, `01-prompts.md` outside its plan block and the auto-memory; `00-Guidelines` with its ledgers; each library folder (`00-index.md`, `Docs/00-notes.md`, `Docs/00-sources.md`, `97-Legacy/00-index.md`); `evidence`, the `Docs/<NN-name>.md` documents, one unit per folder; `tools`, the indexes and documents of `09`, `95`–`98` and `OLD/00-index.md`. Without a scope, only the units holding a file changed since the last `Tidy` commit (`git log -1 --format=%h --grep='^Tidy '`, then `git diff --name-only <it>`) are audited, every unit when there is none (user decision 2026-11-26).

1. **Audit.** One read-only `general-purpose` agent per unit, as many at once as the session limit allows (`CLAUDE.md`, Models and Delegation). It checks the unit against `01-principles.md` (each rule stated once, in its owning file) and `02-structure.md` (companion documents, latest-run rule, readable writing and Title Case headings), leaving paths, rows and statuses to the validator, and returns file:line, class, evidence and the minimal fix, confirmed findings apart from judgement calls. Omission lists in `Docs/00-notes.md` and dated source sections are intended (`01-principles.md`, Scope Discipline; `09-sources.md`).
2. **Ask** the judgement calls with AskUserQuestion.
3. **Fix** the confirmed findings and the answered calls, and rewrite the unit's prose to the writing rule of `02-structure.md` (Names), one editing agent per unit on disjoint files. Inventory operations are never removed (that is `/package` with `duplicates.md`, or the user); vague ones go to `/omission-sweep`. A contract, decision rationale or omission reason moves to its owning file instead of disappearing, and a deleted run narrative must already have its `## History` line (`02-structure.md`, Names). `OLD/` and `97-Legacy/` follow `01-principles.md`, Scope Discipline; editing `OLD/00-index.md` also updates its record in `00-Guidelines/Ledgers/archive-map.json`.
4. **Verify.** An independent read-only agent reviews `git diff` for lost contracts, decisions or reasons and for new contradictions; `96-Local Testing/03-consistency.py` prints no errors.
5. **Report** per unit the fixes and words removed, the open items, `git add <every touched path> && git commit -m "Tidy <scope>"`, an impact table for any rule, name or layout changed (`01-principles.md`, Scope Discipline, Impact), and last the two lists `01-principles.md` (Scope Discipline) ends every report with.
