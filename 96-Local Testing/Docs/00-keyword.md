# Template Keyword

## Overview

A C++ template can declare a type with the word `class` or with the word `typename`. Both mean the same. The library once used `class` and now uses `typename` in its headers and tests, except in one header that still waits. This document describes that change and the check that keeps the old word out. Read it when the check reports a line, or when you wonder why a file still says `class`. The rule is in [03-cpp.md](../../00-Guidelines/03-cpp.md), under Style.

**Terms:**

- **Validator:** the script `03-consistency.py`, which checks the whole repository.
- **Machine code:** what the compiler makes of a program. If it is the same before and after a change, the program behaves the same.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/03-consistency.py'` | Checks every file, and with it this rule |
| `python3 '96-Local Testing/03-consistency.py' --braces <files>` | Checks only the given files, for this rule and the other rules of style |
| `python3 '96-Local Testing/06-compare.py' same <header> --base <commit>` | Compares the machine code of a header with that of an older version |

## Contracts

### Scope

SUP52 changed every `class` that declares a template type or template template parameter to `typename` (user decision 2026-12-24; `03-cpp.md`, Style). It covered the headers and Lite forms of `01`–`07` and the test files of `96-Local Testing`. No header's machine code changed.

### The Check

- **Old Form Rejected:** `keyword_violations` in `03-consistency.py` rejects the old form in every header of `01`–`07` and every C++ file of `96-Local Testing`, in the whole run and with `--braces`. `97-Online Testing` is not checked, since its sources are kept as they were submitted.
- **Header Still Waiting:** `CLASS_PENDING` there lists the one header still on `class`, `01-Core/07-modint.hpp`, with the signature its document quotes. They change with the follow-up on SUP36, which then deletes the entry: the validator reports an entry whose header no longer needs it.
- **Both Forms Read:** `grab` reads both forms, because a contestant's own file may use either. Two fixtures of `13-grab_tester.py`, `ABBREVIATED` and `LATE_TEXT`, stay on `class` for that reason. Their expected columns are also counted by hand.
- **Old Records:** dated lines of the evidence documents and of the decision log keep the form they were written in.

### Coverage Records

These headers needed no coverage run (`05-testing.md`, Coverage). `gaps.py` accepts an `identical` `Machine code` line whose base blob is the header's blob at the merge base with `master` when the two texts differ only in the keyword and whitespace. The machine code alone would not be enough: a new template that no test calls leaves it unchanged.

## Results

### What Changed (2026-12-25)

Keywords changed, against commit `ed5217f`:

| Folder | Headers | Lite forms | Keywords |
|---|---|---|---|
| `01-Core` | 1 | 0 | 2 |
| `02-Data Structures` | 17 | 6 | 79 |
| `04-Graphs` | 30 | 12 | 407 |
| `06-Miscellaneous` | 12 | 1 | 91 |
| `07-Strings` | 21 | 8 | 319 |
| `96-Local Testing` | 87 C++ files | | 751 |
| Total | 195 files | | 1,649 |

- C01 converted the debug headers, `00-print.hpp`, and rows 003 and 012 of `02-Data Structures` and 010 and 013 of `07-Strings` with their testers. They are not counted here.
- `03-Geometry` and `05-Mathematics` had none in their headers.
- Seven lines passed 135 characters and were wrapped.
- The C++ inside the Python testers of `00-Tools`, `09-overview.py`, and five documents of `07-Strings` changed too.

## Commands and Results

Run on 2026-12-25 on Linux x86-64, Intel Core i9-11900H, beside other sessions, on `ed5217f` with the changes of SUP52.

| Run | Result |
|---|---|
| Tokens of the 195 C++ files | each equals its version in `ed5217f` once the keyword and whitespace are set aside |
| `06-compare.py same` for each of the 81 headers, its Lite form in the same run, g++-15 15.3.0 | all identical, 247 builds and 118,141 functions; each header's document holds its `Machine code` lines |
| `06-compare.py run` on the rig of `07-modint` | 0 symbols differ, so the speed record of `07-modint` stands for the converted rig (`01-Core/Docs/07-modint.md`). The record of `08-modintmini` was stale before this change |
| `03-consistency.py` | passed |
| `05-extraction.py ops` | 176 rows, 3,921 operations in 3,045 distinct extractions on g++ and g++-14, 0 failures |
| `05-extraction.py lite --check` | exit 1, with 440 names over 88 lines that have neither a Lite form nor a note. They belong to rows whose conversion waits for its package. None comes from this change: only the wrapped files gained lines, and their two names listed print 113 and 126 |
| `13-grab_tester.py`, `20-consistency_tester.py`, `08-plan_tester.py` | 97 tests passed; 36 passed; 98 passed, 1 skipped |
| `01-run.py --mode quick` | 199 suites, integration, and the validator passed |

```bash
python3 '96-Local Testing/06-compare.py' same <header> --base ed5217f
python3 '96-Local Testing/06-compare.py' run '96-Local Testing/01-Core/07-modint_compare.cpp' --gate --since ed5217f --base ed5217f
python3 '96-Local Testing/03-consistency.py'
python3 '96-Local Testing/05-extraction.py' ops --mode full -j 4
python3 '96-Local Testing/05-extraction.py' lite --check
python3 '96-Local Testing/00-Tools/13-grab_tester.py' --mode quick
python3 '96-Local Testing/01-run.py' --mode quick
```

## Limits and Handoffs

None.

## History

- 2026-12-25: SUP52 changed the keyword; one `@reviewer` pass over the whole change found no wrong answer and no undefined behavior, and the conversion complete. Its eight findings are fixed. The main ones: the first version of the coverage rule in `gaps.py` relied on machine code alone; the validator's check missed macros and commented parameter lists and rejected a templated `class`; the speed record of `07-modint` named the old rig.
- 2026-12-26: written in the shape of Other Documents (SUP53).
