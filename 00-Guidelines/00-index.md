# Guidelines

Claude Code loads rules `01`–`08` through `.claude/rules/` symlinks: `01-principles.md` in every session, the others when a matching file is opened. Other agents read them by hand, following `AGENTS.md`.

| File | Loads for | Content |
|---|---|---|
| [01-principles](01-principles.md) | always | Four requirements, profiles, evidence, scope discipline |
| [02-structure](02-structure.md) | indexes, evidence documents, folder notes, sweep ledgers, records, aggregates, plan | Layout, naming, stable prefixes, the shape of every kind of document, topics, tiers, aggregates, inventory row format, archive |
| [03-cpp](03-cpp.md) | `.hpp`, `.cpp`, C++ test scripts | Toolchain and judges, headers, Lite forms, printing, types, contracts, one API per operation, style, comments, complexity comments |
| [04-python](04-python.md) | `08-Python` | Baseline, PyPy idioms, style, contracts |
| [05-testing](05-testing.md) | `96-Local Testing` | Suites, modes, package checks, memory safety, oracles, case classes, builds, coverage, mutation testing, extraction, benchmarks |
| [06-online](06-online.md) | `97-Online Testing`, `99-Workspace` | Judge sources, expander, generated workspace template |
| [07-notebook](07-notebook.md) | `98-Team Notebook` | Notebook selection, rendering, notes |
| [08-contest-tools](08-contest-tools.md) | `09-Contest Testing` | Stress, interactive, scored and shrinking tools, extraction (`10-grab.py`) |
| [09-sources](09-sources.md) | on request | Completeness sweep catalogs, scope matching, source keys, judge access, fastest judge submissions (`/speed-sweep`), provenance rules |
| [10-decisions](10-decisions.md) | on request | Decision log and rationale |
| [13-Plan](13-Plan/00-index.md) | via `plan.py` | Work manifest: packages and steps in order, statuses, models; worktree and context-usage tools |
| [23-Sweep Ledgers](<23-Sweep Ledgers/00-index.md>) | via skills | Sweep ledgers with the user's binding decisions: `duplicates.md` (`/duplicate-sweep`, `/package`), `omissions.md` (`/omission-sweep`), `backlog.md` (candidates no contest catalog asks for exactly, `09-sources.md`, Scope Matching), `process.md` (process ideas, `/reflect`) |
| [History](History/2026-09-27-migration.md) | on request | Dated migration and audit records: migration, monolith transfer, inventory audit, Core migration, package ids |
| `Ledgers/` | never whole | Machine-readable maps, checked by the validator: `path-map`, `monolith-map`, `path-updates`, `core-path-updates`, `archive-map` (archive accounting), `library-checker-coverage` (judge families to owners); unchecked: `research-sources` (read scopes). Query with `rg` or Python |
