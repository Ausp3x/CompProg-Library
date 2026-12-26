# 08-migration.py

## Overview

The library changes its files to newer rules one by one, such as rules for comments or for printing. This script lists the files that still need such work and names who does it. Use it to see how much is left, or what one package must convert. The rules themselves are in [03-cpp.md](../../00-Guidelines/03-cpp.md), under Comments and Lite Forms.

**Terms:**

- **Package:** a unit of planned work with an id. It changes certain files of the library.
- **Conversion:** the change of one file to the newer rules.
- **Owner:** the package that converts a file.
- **Orphan:** a file that needs a conversion and has no owner. The checks do not allow one.
- **Lite form:** a short copy of an operation, for pasting into a program and for the printed notebook.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/08-migration.py'` | Counts the files with work left, by owner (0.2 s) |
| `python3 '96-Local Testing/08-migration.py' --files --lite` | Lists each file with its findings and the operations that need a Lite form (10 s to a minute) |
| `python3 '96-Local Testing/08-migration.py' --owner SUP35 --files` | Lists the files that one package owns |
| `python3 '96-Local Testing/08-migration.py' --package GE02 --files --lite` | Lists the files that a package converts, and those that it writes or changes in its planned work |
| `python3 '96-Local Testing/08-migration.py' --brief GE02` | Prints the open conversions of a package, as someone sees them who starts work on it |
| `python3 '96-Local Testing/08-migration.py' --check GE02` | Fails while the package has a file with work left |
| `python3 '96-Local Testing/08-migration.py' --orphans` | Lists the orphans, and fails when there is one |

## Contracts

### Scope

This document covers [08-migration.py](../08-migration.py), tested by [24-migration_tester.py](../00-Tools/24-migration_tester.py). SUP44 built it in a process batch (user decision 2026-12-20). It lists what each implemented library file still needs of the conversions decided since 2026-12-04 (`03-cpp.md`: Comments, Conversion; Lite Forms; Printing) and which package owns that work, so that no file is left with work and nobody to do it.

### Files

The tracker looks at:

- every file of an inventory row of `01-Core` … `08-Python` that exists
- the aggregates `998-basic` and `999-all` of each folder, which have no row but hold comments
- the Lite form beside such a file, which shares its row and so its owner, and is converted like any header it creates (`03-cpp.md`, Lite Forms; Comments, Conversion)
- Debug Lite (`01-Core/02-debug_lite.hpp`), which has no row
- any other file of `01`–`08` that a package names as a support target without a row, which the validator accepts (none on 2026-12-20)

### Items

- **Convert:** the file is not in `CONVERTED` of `03-consistency.py`. The tracker reads that list with `ast`, without running the validator. Once the list is deleted (SUP35's focus, item 5), no file has this item, since the validator then applies the shapes to every file.
- **One Unit:** a conversion is one unit (`03-cpp.md`, Comments, Conversion): comment shapes, the 135-character line length, helpers under `protected:`, printing with its test, and the Contracts. The validator checks the first two on converted files and `@reviewer` the rest, so the tracker does not judge those.
- **Findings:** with `--files`, the tracker counts the findings of `03-consistency.py --comments` on each unconverted header. These are comment shapes and line length, with the brace, access-label, and other style findings that mode also reports.
- **Layout:** the file is in `LAYOUT_PENDING` of `03-consistency.py`. It is a converted header that still waits for its order, spacing, and group labels (`03-cpp.md`, Style, Comments) and for the document of `02-structure.md` (Header Documents). Only its owner has this item in its brief and its check: a package that targets or changes the header does not wait for it (user decision 2026-12-23).
- **Spelling:** the row's Operations cell writes `operator<<` or `operator>>`, `<< (inherited)`, or `<< (stream)`/`>> (stream)` in a row that names no shift `<<` (`03-cpp.md`, Printing).
- **Reading a Cell:** the cell is split at top-level `,` and `;`. `operator<<` is found anywhere in an entry. A qualifier is read from the entry's end, so a head such as `S (alias T):` or `Mo::Query:` changes nothing.
- **Lite:** only with `--lite`. It lists a name that grab prints in more than 88 lines while the header has no Lite form (`03-cpp.md`, Lite Forms). The name stands in a `Basic` or `Advanced` row or is selected for the notebook, outside `01-Core`. The option needs libclang and takes from 10 s with a warm grab index to a minute without. It counts as grab does, so printing and blank lines are left out.

### Brief

- **What It Prints:** `--brief ID` prints the lines that `/package`'s brief shows for one package. First comes a heading, then each file with `convert` or `spelling` work left, a conversion with its `--comments` findings counted. Without such a file it prints `- no conversion`, or `- none` for a package without the Lite line below. (User decision 2026-12-20, after GE01 implemented its operations without converting its four headers, which nothing in the brief or the skill named.)
- **Which Files:** the files the package owns, with `layout` work too. While it is not `verified`, also the files it targets (target or support target, with their Lite forms), whoever owns them, since the package writes them converted (`03-cpp.md`, Comments, Conversion).
- **Lite Line:** a package that owns a file of `02`–`08`, or targets one and is not yet verified, also gets the command `--package ID --files --lite`, which measures the Lite forms of the files it owns or, while it is not `verified`, targets. The brief only names it, since libclang takes 10 s to two minutes.
- **Ids:** `next` resolves as `plan.py next` prints it. An unknown id, or `next` with no ready package, prints one line saying so.
- **Room:** `/package`'s `brief.py` calls `brief()` for the whole lines and shares the room of its `SKILL.md` among them and the other parts of the brief (`plan.share`; 2026-12-23). `--brief` fits them to that whole room (`plan.fit`), keeping the Lite line.
- **After a Compaction:** the hook `.claude/hooks/resume.py` prints the lines again after the package's brief. `/package` step 4 does the work they list.

### Check

- **What It Does:** `--check [ID] [--changed FILE...]` is the `migration` stage of `07-checks.py`. It prints one `FAIL migration:` line for each file with work left and exits with 1, else one `PASS` line. (User decision 2026-12-20, asked in GE01's session so that a package cannot land with its conversion undone.)
- **Which Files:** those with `convert` or `spelling` work left that the package owns or, not yet `verified`, targets, or that `--changed` names. `layout` work counts for its owner alone.
- **Changed Files:** `07-checks.py` passes the changed library files, since a package converts each file it changes. With `--headers` (`/merge-pr`'s gate) the stage checks those alone.
- **Ids:** `next` resolves as for `--brief`. An unknown id, or `next` with no ready package, fails.
- **Lite Forms:** they stay the work of the `extraction lite` stages.

### Owners

A file with `layout` work belongs to SUP51, a Core full header to SUP36 (user decision 2026-12-23). For any other work the first rule that applies decides:

1. `01-Core/01-template.hpp` belongs to SUP35 and `01-Core/02-debug.hpp` to SUP41 (`03-cpp.md`, Comments, Conversion). Debug Lite belongs to SUP42, which created it. An aggregate belongs to SUP35, Core's included (decided by SUP44 on 2026-12-20: its one comment line breaks the shapes, and no row's package owns it).
2. A Core full header (`plan.core_full`) belongs to SUP36.
3. A header of a `verified` row of `02`–`07` belongs to SUP35, whatever follow-ups its package holds (user decision 2026-12-20; 67 headers on 2026-12-19, and any row verified since).
4. A mini or `08-Python` module belongs to SUP35 when its packages (targets and support targets) are all `verified` without an open follow-up.

When none of these applies, or the package it names is already `verified`:

5. The file belongs to a package that targets it, as target or support target, and is not `verified`.
6. Else it belongs to a `verified` package that targets it and has an open follow-up naming the file or, on a `partial` row, one of the row's `missing:` operations. Such an operation is an open follow-up on its package (`01-principles.md`, Evidence), whose work changes the file and so converts it.

### Orphans

- **Error:** `03-consistency.py` reports each orphan as an error. It asks for a follow-up on the file's package that names the file, which rule 6 then reads.
- **List:** `08-migration.py --orphans` lists them and exits with 1.
- **What Counts:** the validator reads `convert`, `layout`, and `spelling`, since `lite` needs libclang. A header whose only work left is a Lite form is held by the Lite check of its package's final checks instead.

## Feature-to-Test Map

[24-migration_tester.py](../00-Tools/24-migration_tester.py) runs every test in every mode. Its oracles are hand-written Operations cells, packages whose owners each rule above names, a made-up inventory and validator, and the real tree.

| Feature | Test |
|---|---|
| Splitting a cell, and the spelling of stream operators | `test_entries`, `test_spelling` |
| Rows, statuses, and `CONVERTED` read from a fixture | `test_rows_converted` |
| Each rule of Owners | `test_owner` |
| The survey of a made-up tree, and orphans | `test_survey_fixture` |
| `--brief`, `--package`, and `--check` | `test_brief` |
| `layout` and its owners | `test_layout` |
| `--lite` without libclang, and with a stand-in for it | `test_lite_skip`, `test_lite_stub` |
| The real files, inventories, and packages | `test_real_tree` |

## Commands and Results

| Run | Result |
|---|---|
| 2026-12-26: `08-migration.py` | 192 of 238 files with work left, none without an owner |
| 2026-12-26: `08-migration.py --orphans` | PASS |
| 2026-12-23: `24-migration_tester.py` | 10 tests OK |
| 2026-12-20: `08-migration.py --lite`, after printing left grab's count | 39 of SUP35's files name an operation over 88 lines without a Lite form (ST34 1), 5 s |

```bash
python3 '96-Local Testing/08-migration.py'
python3 '96-Local Testing/08-migration.py' --orphans
python3 '96-Local Testing/08-migration.py' --files --lite
python3 '96-Local Testing/00-Tools/24-migration_tester.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-20: built in SUP44. 194 files, 192 with conversion work left and none without an owner: SUP35 owned 84 (the template, the 16 aggregates and the 67 headers of verified rows of `02`–`07`), SUP36 the 10 unconverted Core full headers, SUP41 `02-debug.hpp`, and each remaining file its own package; 13 files of partial rows were owned through follow-ups that name them. Rechecked by an independent pass (two latent owner and list bugs, Lite forms, spelling heads fixed); then a third (aggregates owned, hand-offs recorded) and a fourth (SUP36's brief, support targets without a row, the tester's Lite and owner cases); tester 8 tests passed, validator clean, no orphans.
- 2026-12-20: `--brief` for `/package`'s brief and `--check` for `07-checks.py`'s `migration` stage added (user decisions 2026-12-20, in GE01's session), with `test_brief`; an independent check pass found `next` unresolved and the Lite line missing for owned files, both fixed; a second pass found files changed but not owned unchecked, `/merge-pr`'s gate without the stage and unknown ids accepted, all fixed; `24-migration_tester.py`: 9 tests OK, `21-checks_tester.py --mode full`: 16 tests OK.
- 2026-12-21: `/finish GE01`, its tools review: the brief, `--check` and the new `--package` also take the targets of a package not yet `verified` that another package owns (GR13's brief had named none of its conversions), following `03-cpp.md` (Comments, Conversion); the PASS line says `owns or targets or the change touches`; `test_brief` covers both; `24-migration_tester.py`: 9 tests OK.
- 2026-12-23: the item `layout` with its owners added (SUP51), with `test_layout`; `24-migration_tester.py`: 10 tests OK.
- 2026-12-26: written in the shape of Other Documents (SUP53). Corrected: Debug Lite exists, grab's count leaves out printing and blank lines, and `--check` and the search for orphans count `layout` for its owner too.
