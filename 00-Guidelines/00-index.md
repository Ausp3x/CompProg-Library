# Guidelines

This folder holds the rules of the library: how code, tests, and documents are written. Start here to find the file for your question. People read a file when they need it. Claude Code loads most of them by itself.

## The Rules

Claude Code finds the files `01` to `08` through links in `.claude/rules/`. It reads `01-principles.md` in every session. It reads each of the others when it opens a file that the rule is for. Other agents read them by hand, as `AGENTS.md` says.

| File | Loads For | Content |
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

## The Records

| File or Folder | Loads For | Content |
|---|---|---|
| [10-decisions](10-decisions.md) | on request | Decision log and rationale |
| [13-Plan](13-Plan/00-index.md) | via `plan.py` | Work manifest: packages and steps in order, statuses, models; worktree and context-usage tools |
| [23-Sweep Ledgers](<23-Sweep Ledgers/00-index.md>) | via skills | What the searches for missing and duplicate operations found, with the user's binding decisions |
| [History](History/2026-09-27-migration.md) | on request | Dated migration and audit records: migration, monolith transfer, inventory audit, Core migration, package ids |
| `Ledgers/` | never whole | Maps that scripts read, listed below |

The validator checks these maps in `Ledgers/`. Search them with `rg` or Python instead of opening them:

- `path-map`, `path-updates`, `core-path-updates`: old paths and new ones
- `monolith-map`: where the parts of the two old single-file libraries went
- `archive-map`: what became of each archived file
- `library-checker-coverage`: which header owns each Library Checker problem family

`research-sources` records what was read of each source. Nothing checks it.
