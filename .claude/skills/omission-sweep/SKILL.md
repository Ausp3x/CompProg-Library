---
name: omission-sweep
description: Library-wide completeness sweep. A read-only workflow checks every inventory row and folder against the contest catalogs and writes 00-Guidelines/23-Sweep Ledgers/omissions.md; `apply` moves the decided items into rows, packages and folder notes.
disable-model-invocation: true
argument-hint: "[folder prefixes or inventory paths] (default: 01 to 08) | apply"
model: claude-opus-5-6
effort: high
---

The ledger is `00-Guidelines/23-Sweep Ledgers/omissions.md`; its `## Recorded Decisions` are the user's and bind every step. `$ARGUMENTS` starting with `apply` selects Apply; anything else is a sweep scope.

## Sweep

This session writes only the ledger.

1. **Scope.** `python3 .claude/skills/omission-sweep/scope.py <session scratchpad>/omission-sweep $ARGUMENTS` (`CLAUDE.md`, Output economy) writes the chunk files and prints the manifest. A run starts about three agents per chunk and per folder swept whole; if that exceeds the session's workflow size setting, say so and sweep folder by folder.
2. **Scan.** Call Workflow with `scriptPath: .claude/skills/omission-sweep/scan.js` and the manifest as `args`. It returns every candidate with a decision; relaunch with `resumeFromRunId` while `missingItems` is not empty.
3. **Write.** Keep Recorded Decisions and replace earlier rows for the swept scope. Per owning package (`plan.py show <id>`) a section `## <id> — <label> (<status>)` with `| Id | Operation | Row | Purpose | Sources | Decision | Reason |`; proposed rows under `## New Rows` with `| Id | Proposed header | Tier | Operations | Sources | Owner | Decision | Reason |`, Owner being a `planned` package of that folder whose focus covers it, or `new`. Merge duplicates; list every `ask` under `## Open Questions` with the fact to decide.
4. **Report** counts by folder and decision, every `ask`, failed fetches with their URLs (also in the ledger; `01-principles.md`, Evidence), `git add '00-Guidelines/23-Sweep Ledgers/omissions.md' && git commit -m "Omission sweep <scope>"`, and last the two lists `01-principles.md` (Scope Discipline) ends every report with.

List finished scopes under a temporary `## Sweep Progress` in the ledger as they finish; after a compaction (`CLAUDE.md`, Compact Instructions), resume from it.

## Apply

1. **Settle** each `ask` with AskUserQuestion; record the answer in its row and, dated, under Recorded Decisions.
2. **Adopt into a Row:** add the operation to the row. An open owning package gets `Omission sweep YYYY-MM-DD: implement <operations> in <header>.` appended to its existing note (`plan.py set`); a `verified` one stays verified, its row goes `partial` with the operations after `missing:`, and it gets that text as a follow-up (`plan.py follow-up <id> "<text>"`; `01-principles.md`, Evidence; user decision 2026-11-26).
3. **Adopt a New Row:** next free prefix of its folder (`02-structure.md`, Names), in its task's topic section with its tier (`02-structure.md`, Topics), status `planned; <source keys>`, owned by exactly one package: the named `planned` one (widen its `targets`, `focus` and `tiers` in `packages.json` with the Edit tool, whose changes the commit check and `land.py` count as this session's, then `plan.py render`), or a new one: `plan.py add <folder> '<label>' --size <S|M|L|XL> --model <model> --targets <header> --focus '<focus>'` (model per `CLAUDE.md`, Models and Delegation), which takes the next id of the folder, adds the prerequisites its includes imply and places it at the end of its track, or `--after <id>` beside the open package of its family.
4. **Omit:** one bullet per item, `- **<operation>:** <reason> (<source keys>)`, in the list **Left Out:** of `### Omission Sweep (YYYY-MM-DD)` under `## Left Out` in the folder's `Docs/00-notes.md`, whose **Added:** names what step 2 added and **Kept:** what a second look kept (`02-structure.md`, The Shape of Each Kind); an item whose reason starts `backlog:` goes instead into the folder's section of `00-Guidelines/23-Sweep Ledgers/backlog.md` in its format (owning header or `-`, tier, operation, reference keys and lead).
5. **Sources:** `## Fetched YYYY-MM-DD (Omission Sweep)` in each touched `Docs/00-sources.md`, listing the fetched URLs behind steps 2–4; rows of the swept scope that have no source keys get the keys of the catalogs that showed their family, added to the library list (`09-sources.md`, Source Keys) when missing.
6. **Ledger:** delete applied rows and empty sections.
7. **Validate and Report:** `96-Local Testing/03-consistency.py` prints no errors; a sweep that is a plan package runs `plan.py set <id> verified --evidence <ledger>` in the same commit (user decision 2026-12-22; in the main checkout, in the `land.py` commit right after it); report the changes, `git add <every touched path> && git commit -m "Omission sweep: apply <scope>"` (in the main checkout without the shared plan files, which `land.py omission-sweep` then lands (its docstring, Without a package); for a sweep that is a plan package the key is its id), and last the two lists `01-principles.md` (Scope Discipline) ends every report with.
