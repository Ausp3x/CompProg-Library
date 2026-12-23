# Migration Tracker — Evidence (SUP44)

Built in the process batch SUP44 (user decision 2026-12-20): one command that lists, for each implemented library file, what it still needs of the conversions decided since 2026-12-04 (`03-cpp.md`: Comments, Conversion; Lite Forms; Printing), and which package owns that work, so that no file is left with work and nobody to do it. Tool: [`08-migration.py`](../08-migration.py); tester: [`24-migration_tester.py`](../00-Tools/24-migration_tester.py).

## Contracts

### Files

- Every file of an inventory row of `01-Core` … `08-Python` that exists; the aggregates `998-basic` and `999-all` of each folder, which have no row but hold comments; the Lite form beside such a file, which shares its row and so its owner and is converted like any header it creates (`03-cpp.md`, Lite Forms; Comments, Conversion); Debug Lite (`01-Core/02-debug_lite.hpp`), which has no row, once SUP42 creates it; and any other file of `01`–`08` a package names as a support target without a row, which the validator accepts (none on 2026-12-20).

### Items

- `convert`: the file is not in `CONVERTED` of `03-consistency.py`, read with `ast` without running the validator; once the list is deleted (SUP35's focus, item 5), no file has this item, since the validator then applies the shapes to every file. A conversion is one unit (`03-cpp.md`, Comments, Conversion): comment shapes, the 135-character line length, helpers under `protected:`, printing with its test and the Contracts. The validator checks the first two on converted files and `@reviewer` the rest, so the tracker does not judge those; with `--files` it counts the findings of `03-consistency.py --comments` on each unconverted header: comment shapes and line length, with the brace, access-label and other style findings that mode also reports.
- `layout`: the file is in `LAYOUT_PENDING` of `03-consistency.py`, a converted header that still waits for its order, spacing, and group labels (`03-cpp.md`, Style, Comments) and for the document of `02-structure.md` (Header Documents). Only its owner has this item in its brief and its check: a package that targets or changes the header does not wait for it (user decision 2026-12-23).
- `spelling`: the row's Operations cell writes `operator<<` or `operator>>`, `<< (inherited)`, or `<< (stream)`/`>> (stream)` in a row that names no shift `<<` (`03-cpp.md`, Printing). The cell is split at top-level `,` and `;`; `operator<<` is found anywhere in an entry, a qualifier is read from the entry's end, so a head such as `S (alias T):` or `Mo::Query:` changes nothing.
- `lite` (`--lite` only; it needs libclang and takes from 10 s with a warm grab index to a minute without): a name of a `Basic` or `Advanced` row, or a notebook-selected one, outside `01-Core`, that grab prints in more than 88 lines while the header has no Lite form (`03-cpp.md`, Lite Forms). It counts as grab counts today; until SUP48's follow-up lands, grab still counts printing, so the list may name an operation whose count without printing fits.

### Brief

`--brief ID` prints the lines `/package`'s brief shows for one package (user decision 2026-12-20, after GE01 implemented its operations without converting its four headers, which nothing in the brief or the skill named): a heading, then each file the package owns or, while it is not `verified`, targets (target or support target, with its Lite form, whoever owns it: the package writes it converted, `03-cpp.md`, Comments, Conversion) with `convert` or `spelling` work left, a conversion with its `--comments` findings counted, or `- no conversion` (`- none` for a package without the Lite line below; an unknown id, or `next` with no ready package, prints one line saying so); then, for a package owning a file of `02`–`08` or, not yet verified, targeting one, the `--package ID --files --lite` command that measures their Lite forms (`--package` keeps the files the package owns or, not yet `verified`, targets), which the brief only names since libclang takes 10 s to two minutes. `next` resolves as `plan.py next` prints it. `/package`'s `brief.py` calls `brief()` for the whole lines and shares the room of its `SKILL.md` among them and the other parts of the brief (`plan.share`; 2026-12-23); `--brief` fits them to that whole room (`plan.fit`), keeping the Lite line, and the compaction hook `.claude/hooks/resume.py` prints it again after the package's brief. `/package` step 4 does the work it lists.

### Check

`--check [ID] [--changed FILE...]` is `07-checks.py`'s `migration` stage (user decision 2026-12-20, asked in GE01's session so that a package cannot land with its conversion undone): one `FAIL migration:` line per file with `convert` or `spelling` work left that the package owns or, not yet `verified`, targets, or that `--changed` names, exit 1, else one `PASS` line. `07-checks.py` passes the changed library files, since a package converts each file it changes, so with `--headers` (`/merge-pr`'s gate) the stage checks those alone. `next` resolves as for `--brief`; an unknown id, or `next` with no ready package, fails. Lite forms stay the work of the `extraction lite` stages.

### Owners

A file with `layout` work belongs to SUP51, a Core full header to SUP36 (user decision 2026-12-23). For any other work:

1. `01-Core/01-template.hpp` SUP35 (`03-cpp.md`, Comments, Conversion); `01-Core/02-debug.hpp` SUP41 (the same); Debug Lite SUP42, which creates it; an aggregate SUP35, Core's included (decided by SUP44 on 2026-12-20: its one comment line breaks the shapes, and no row's package owns it).
2. A Core full header (`plan.core_full`) SUP36.
3. A header of a `verified` row of `02`–`07` SUP35, whatever follow-ups its package holds (user decision 2026-12-20; 67 headers on 2026-12-19, and any row verified since).
4. A mini or `08-Python` module whose packages (targets and support targets) are all `verified` without an open follow-up SUP35.

When none of these applies, or the package it names is already `verified`:

5. A package that targets the file, as target or support target, and is not `verified`.
6. Else a `verified` package that targets the file and has an open follow-up naming the file or, on a `partial` row, one of the row's `missing:` operations: such an operation is an open follow-up on its package (`01-principles.md`, Evidence), whose work changes the file and so converts it.

A file with work left and no owner is an orphan: `03-consistency.py` reports each as an error asking for a follow-up on its package that names the file, which rule 6 then reads, and `08-migration.py --orphans` lists them and exits 1. The validator reads `convert` and `spelling` only, since `lite` needs libclang; a header whose only work left is a Lite form is held by the Lite check of its package's final checks (SUP48's follow-up) instead.

## Commands and Results

```bash
python3 '96-Local Testing/08-migration.py'                 # files with work left, by owner (0.2 s)
python3 '96-Local Testing/08-migration.py' --files --lite  # each file with its findings and Lite names (10 s to a minute)
python3 '96-Local Testing/08-migration.py' --owner SUP35 --files
python3 '96-Local Testing/08-migration.py' --package GE02 --files --lite   # what GE02 owns or targets, with its Lite names
python3 '96-Local Testing/08-migration.py' --brief GE02       # the brief's lines for one package (0.2 s plus its files' findings)
python3 '96-Local Testing/08-migration.py' --check GE02       # 07-checks.py's migration stage: exit 1 while GE02 owns or targets work left
python3 '96-Local Testing/00-Tools/24-migration_tester.py'
```

2026-12-20, at the commit adding the tool: 194 files, 192 with conversion work left and none without an owner; SUP35 owns 84 (the template, the 16 aggregates and the 67 headers of verified rows of `02`–`07`, one of them, `02-Data Structures/004-sparsetable.hpp`, also with the spelling `operator<<` in its row; DS12's `023-range_query_offline.hpp` has the same spelling), SUP36 the 10 unconverted Core full headers, SUP41 `02-debug.hpp`, and each remaining file its own package. With `--lite`, 39 of SUP35's files name an operation over 88 lines without a Lite form, counted with printing; on 2026-12-20, after SUP48's follow-up 1 left printing out of grab's count, again 39 (ST34 1), 5 s. 13 files of partial rows are owned through their verified packages' follow-ups, each naming the file. The tester passed its 8 tests.

## Limits and Handoffs

None.

## History

- 2026-12-20: built in SUP44, rechecked by an independent pass (two latent owner and list bugs, Lite forms, spelling heads fixed); then a third (aggregates owned, hand-offs recorded) and a fourth (SUP36's brief, support targets without a row, the tester's Lite and owner cases); tester 8 tests passed, validator clean, no orphans.
- 2026-12-20: `--brief` for `/package`'s brief and `--check` for `07-checks.py`'s `migration` stage added (user decisions 2026-12-20, in GE01's session), with `test_brief`; an independent check pass found `next` unresolved and the Lite line missing for owned files, both fixed; a second pass found files changed but not owned unchecked, `/merge-pr`'s gate without the stage and unknown ids accepted, all fixed; `24-migration_tester.py`: 9 tests OK, `21-checks_tester.py --mode full`: 16 tests OK.
- 2026-12-21 (`/finish GE01`, its tools review): the brief, `--check` and the new `--package` also take the targets of a package not yet `verified` that another package owns (GR13's brief had named none of its conversions), following `03-cpp.md` (Comments, Conversion); the PASS line says `owns or targets or the change touches`; `test_brief` covers both; `24-migration_tester.py`: 9 tests OK.
- 2026-12-23: the item `layout` with its owners added (SUP51), with `test_layout`; `24-migration_tester.py`: 10 tests OK.
