# Comment Shapes

## Overview

Comments in the library's headers follow a few fixed forms, such as one line for the running time of a function. Older headers did not. This document describes how the headers were changed to these forms, and the check that keeps them. Read it when the check reports a comment, or to see what the change touched. The forms themselves are in [03-cpp.md](../../00-Guidelines/03-cpp.md), under Comments.

**Terms:**

- **Aggregate:** a file that includes other files of its folder: all of them (`999-all`) or the basic ones (`998-basic`).
- **Lite file:** a file with short copies of a header's operations, for pasting into a program and for the printed notebook.
- **Validator:** the script `03-consistency.py`, which checks the whole repository.
- **Module:** a Python file of `08-Python`.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/03-consistency.py' --comments <files>` | Checks the comments of the given headers or modules |
| `python3 '96-Local Testing/08-migration.py' --files` | Lists the files that still wait for the change |

## Contracts

### Scope

SUP35 converted the contest headers, the template, the aggregates, and the Python aggregates to the comment shapes of 2026-12-04 (`03-cpp.md`, Comments and Complexity Comments; `04-python.md`; user decisions 2026-12-05, 2026-12-19, and 2026-12-20). It went folder by folder.

- **Converted:** every header of a verified row of `02`–`07`, the aggregates `998-basic` and `999-all` of every folder, `01-Core/01-template.hpp`, and the two aggregates of `08-Python`.
- **Not Its Work:** no mini or Python module was left to it. Each belongs to a package that is not verified or has an open follow-up, and that package converts it ([00-migration.md](00-migration.md#owners), Owners). The Core full headers are SUP36's, and `02-debug.hpp` was SUP41's.
- **Records:** each header's own record (its Contracts, its printing test, its coverage run) stands in its evidence document. This one holds the counts and the checks of the whole.

### Checks

- **Which Files:** `03-consistency.py --comments FILE...` holds any header or module to the shapes. The whole run holds every file of `CONVERTED` to them.
- **End of the List:** `CONVERTED` stays until the last file is converted. The package that converts it then deletes the list and the rule of 2026-12-01 (SUP35's focus, item 5).
- **Python Modules:** a module takes the header's checks with `#` (`module_lines`): the shapes, the 120 characters, the tag `# guard` and its Internals, and `as name` inside the module. A docstring, any other string that is a statement, and a comment inside open brackets are rejected.
- **Line Length:** in a module it is that of `03-cpp.md` (Style), 135 characters from the indentation of the statement, which here ends where Python ends it.
- **Template:** `01-template.hpp` holds its motto line and no other comment, a well-formed complexity line included.

## Results

### Files Converted (2026-12-21 to 2026-12-23)

Files SUP35 converted, against commit `938c662`, the last before its first conversion. Comment lines are comment-only lines. They grow because each operation of a row now carries its complexity line and its contract line, while prose moved to the Contracts.

| Folder | Headers | Lite files written | Aggregates | Comment lines before | After | Landed |
|---|---|---|---|---|---|---|
| `01-Core` | 1 | 0 | 2 | 3 | 1 | 2026-12-23 |
| `02-Data Structures` | 17 | 6 | 2 | 182 | 447 | 2026-12-21 |
| `03-Geometry` | 8 | 8 | 2 | 89 | 172 | 2026-12-21 |
| `04-Graphs` | 10 | 9 | 2 | 161 | 330 | 2026-12-22 |
| `05-Mathematics` | 2 | 0 | 2 | 17 | 72 | 2026-12-22 |
| `06-Miscellaneous` | 6 | 1 | 2 | 30 | 69 | 2026-12-23 |
| `07-Strings` | 16 | 10 | 2 | 144 | 406 | 2026-12-23 |
| `08-Python` | 0 | 0 | 2 | 0 | 0 | 2026-12-23 |

- **Cut by Hand (2026-12-23):** the one comment of each Core aggregate, whose content is now `01-Core/Docs/00-notes.md` (Aggregates), and the docstring of each Python aggregate. That docstring said that no module exists yet, as `08-Python/00-index.md` shows by its statuses.
- **Other Folders:** what was shortened or moved there is in the Contracts of each header's document.

## Commands and Results

The folders `02` to `07` were checked when each landed, and their evidence documents hold those runs. The last part (the template, the aggregates, the printers and default seeds that waited for them, the module checks) ran on 2026-12-23. The machine was an Intel Core i9-11900H beside other sessions, with GCC 16.2.1, GCC 14.4.1, GCC 15.3.0 (the machine-code comparison), clang 23.1.5 with llvm-cov, and CPython 3.14.

The final checks (logs `~/.cache/cp-checks/SUP35-final`) ran after the fixes of the review: 289 of 291 stages passed in 7.5 h, on 761 files unchanged during the run.

| Run | Result |
|---|---|
| full mode on g++ and g++-14, one stress round and the coverage run of `01-template` and the 15 headers changed | PASS, except the stress round of `005-closestpair`: it exceeded the time limit of 1,500 s under sanitizers and succeeded in the rerun below, its tester split in two processes ([005-closestpair.md](../../03-Geometry/Docs/005-closestpair.md)) |
| extraction `ops`, `testers` and `lite` of the same headers | PASS |
| quick mode of the other testers that include them | PASS |
| full mode of `001-point_tester.py` and `007-lca_tester.py`, whose testers changed | PASS, three configurations each; run on their own after the final checks, which had run only their quick mode |
| `02-integration.py --sanitizers` | PASS, 1,686 s |
| tool testers `03-notebook`, `08-plan`, `10-merge`, `12-hooks`, `20-consistency`, `24-migration` | PASS |
| tool tester `06-site` | FAIL, two comparisons with the installed Python-Markdown 3.11.4, which the site generator's model of 3.11.2 does not follow: it fails the same way without this change (fixed 2026-12-23, SUP51) |
| `03-workspace.py --check`, `03-consistency.py` and `--braces`, `08-migration.py --check SUP35` | PASS |
| rerun after the split of the tester of `005-closestpair` and a rebase onto `c381320` (logs `~/.cache/cp-checks/SUP35-land`) | 93 of 93 stages passed in 3.5 h, queued beside other sessions |
| after the last rebase, onto `7f3e375`, which changed tools and documents only | PASS: tool testers `05-runner`, `08-plan`, `12-hooks`, `17-reap`, `20-consistency`, and `24-migration`, the validator, `--braces`, `03-workspace.py --check`, and `08-migration.py --check SUP35` |

The rerun held `005-closestpair` in full mode on both compilers, stress and coverage, the extraction of every changed header, the quick mode of the testers that `master` or the change affect, `02-integration.py --sanitizers`, and the tool testers `10-merge`, `13-grab`, `20-consistency`, and `24-migration`. One file changed during it, one sentence of the feature map of `03-Geometry/Docs/005-closestpair.md`, and the validator passed again after it.

```bash
python3 '96-Local Testing/07-checks.py' --headers 01-Core/01-template.hpp --jobs 6 --also "migration SUP35=python3 '96-Local Testing/08-migration.py' --check SUP35"
python3 '96-Local Testing/00-Tools/03-notebook_tester.py' --mode full
python3 '96-Local Testing/00-Tools/06-site_tester.py' --mode full
python3 '96-Local Testing/03-consistency.py' --comments 01-Core/01-template.hpp 08-Python/998-basic.py 08-Python/999-all.py
```

## Limits and Handoffs

None.

## History

- 2026-12-21: until 2026-12-23, SUP35 converted the folders `02` to `07` one after another, each landed after its review and checks.
- 2026-12-23: the template, the aggregates of `01-Core` and `08-Python`, the module checks and this document; reviewed, checked and landed. One `@reviewer` pass over this last part found no wrong answer and no undefined behavior; its eleven findings are fixed. The main ones: `001-point_tester.cpp` asserted that a point of `lll` is not writable and no longer compiled; the validator used an f-string that Python 3.11, the scripts' floor, cannot parse; and the module check missed a comment at the end of a function body, a comment inside open brackets, a string standing as a statement and the line length.
- 2026-12-26: written in the shape of Other Documents (SUP53).
