# Guidelines

This folder holds the rules of the library: how code, tests, and documents are written. Start here to find the file for your question. People read a file when they need it. Claude Code, the AI assistant that works on this library, loads most of them by itself.

## The Rules

Claude Code finds the files `01` to `08` through links in `.claude/rules/`. It reads `01-principles.md` in every session. It reads each of the others when it opens a file that the rule is for. Other AI assistants must open them on their own, as `AGENTS.md` says.

The last column gives the topics, mostly by the names that each file uses. The list below the table explains the less common ones.

| File | Loads For | Content |
|---|---|---|
| [01-principles](01-principles.md) | always | Four requirements, profiles, evidence, scope discipline |
| [02-structure](02-structure.md) | indexes, evidence documents, folder notes, sweep ledgers, records, aggregates, plan | Layout, naming, stable prefixes, the shape of every kind of document, topics, tiers, aggregates, inventory row format, archive |
| [03-cpp](03-cpp.md) | `.hpp`, `.cpp`, C++ test scripts | Toolchain and judges, headers, Lite forms, printing, types, contracts, one API per operation, style, comments, complexity comments |
| [04-python](04-python.md) | `08-Python` | The baseline (oldest supported Python), PyPy idioms, style, contracts |
| [05-testing](05-testing.md) | `96-Local Testing` | Suites, modes, package checks, memory safety, oracles, cases, builds, coverage, mutation testing, extraction, benchmarks |
| [06-online](06-online.md) | `97-Online Testing`, `99-Workspace` | Solutions for judges, the expander, which packs one into a single file, generated workspace template |
| [07-notebook](07-notebook.md) | `98-Team Notebook` | Notebook selection, rendering, notes |
| [08-contest-tools](08-contest-tools.md) | `09-Contest Testing` | Tools that test a solution (also interactive and scored ones), shrink a failing input, or copy code out of the library (`10-grab.py`) |
| [09-sources](09-sources.md) | on request | Completeness sweep catalogs, scope matching, source keys, judge access, fastest judge submissions (`/speed-sweep`), provenance rules |

What some of these names mean:

- **Inventory:** the page of a folder that lists every file with its operations. Each file has one row there.
- **Tier:** how often a contest needs a file: Basic, Advanced, or Esoteric.
- **Stable prefix:** the number at the start of a file name. It never changes and is never used again.
- **Aggregate:** a file that includes the other files of its folder.
- **Contract:** what an operation promises, and what it expects from its input.
- **Lite form:** a short version of an operation, made for typing by hand.
- **Cases:** the kinds of input that a test must cover, such as empty or very large ones.
- **Extraction:** copying one operation, with all it needs, out of the library.
- **Completeness sweep:** a search through contest sites and libraries for operations that are missing here.
- **Scope matching:** the rules that say when such a source justifies a new operation.
- **Source key:** the short name of a source, such as `OI` for OI Wiki.
- **Sweep ledger:** a list of what such searches found and what was decided.

## The Records

| File or Folder | Loads For | Content |
|---|---|---|
| [10-decisions](10-decisions.md) | on request | Decision log and rationale |
| [13-Plan](13-Plan/00-index.md) | via `plan.py` | The planned work in order, cut into packages, with the status and the AI model of each; tools for parallel checkouts (worktrees) and for measuring context use |
| [23-Sweep Ledgers](<23-Sweep Ledgers/00-index.md>) | via the commands that use them | What the searches for missing and duplicate operations found, the backlog of ideas for operations, and ideas for the rules, with the maintainer's binding decisions |
| [History](History/2026-09-27-migration.md) | on request | Records of past work, one file each: the move to this layout, the split of the old single-file libraries, an audit of the inventories, the merge of old Core headers, the renumbering of packages |
| `Ledgers/` | never whole | Maps between old and new files, listed below |

The script `96-Local Testing/03-consistency.py`, called the validator, checks these maps in `Ledgers/`. Search them with `rg` or Python instead of opening them:

- `path-map`, `path-updates`, `core-path-updates`: old paths and new ones
- `monolith-map`: where the parts of the two old single-file libraries went
- `archive-map`: what became of each archived file
- `library-checker-coverage`: which header owns each Library Checker problem family

`research-sources` records what was read of each source. Nothing checks it.
