# _00_documents.py

## Overview

This script checks the documents of this repository that people read and that describe no single header. It looks at two things. The first is whether a document opens with a short, plain text. The second is whether it then has the sections, tables, and lists of its kind. Use it after you edit such a document, to see at once what breaks a rule. The rules themselves stand in [02-structure.md](../../00-Guidelines/02-structure.md), under Other Documents. For the document of a header, use `09-overview.py` instead.

**Terms:**

- **Validator:** the script `03-consistency.py`. It checks the whole repository after an edit and before each commit.
- **Kind:** what sort of document a file is, such as a page, a guide, or the notes of a folder. The path of the file decides it.
- **Strict text:** the part that must be easy for a newcomer. Its sentences are counted.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '96-Local Testing/_00_documents.py' <doc>` | Prints each rule that the document breaks |
| `python3 '96-Local Testing/_00_documents.py' --strict <doc>` | Also prints how long the sentences of the strict text are |
| `python3 '96-Local Testing/_00_documents.py' --kinds` | Lists every document with its kind |
| `python3 '96-Local Testing/_00_documents.py' --lost <commit> <doc>` | Lists numbers, dates, code names, and links that the document had at that commit and now has less often |

## Contracts

### Scope

This document covers [_00_documents.py](../_00_documents.py) and its use in [03-consistency.py](../03-consistency.py). SUP53 owns both parts. The sentence counter and the reader of headings are those of [09-overview.py](../09-overview.py), described in [00-layout.md](00-layout.md).

### Kinds

- **Path Decides:** `kind` derives the kind from the path alone, so a new document is checked from its first commit without being registered.
- **Outside the Rules:** header documents, `CLAUDE.md`, `AGENTS.md`, the skills, the agent files, and the site's articles have no kind, and nothing here checks them.
- **Two Briefs:** `00-readability.md` and `00-documents.md` in `00-Guidelines/13-Plan/Docs` have no kind either. They are deleted when SUP51 and SUP53 land.
- **Printed Notes:** `98-Team Notebook/03-notes.md` has the kind `printed`, for which no rule can be checked.

### Checks

- **Opening:** its place, at most 150 words, at most three sentences in a guide, and no date, package id, or decision outside code spans and link targets. A name that looks like a package id, such as that of the language `C17`, therefore stands in a code span.
- **Strict Text:** no sentence over 25 words, an average of at most 15, and no semicolon outside code spans. A page is strict from top to bottom, except in Details, Decisions, tables, code, and generated blocks, and there it names no date, package id, or decision either.
- **Sections:** their names and their order, and for the kinds that need them the sections that are always there.
- **Tables:** the columns that Other Documents names, in their order. A missing column passes, because a column that no row fills is left out. A table of a page that starts with `Command` has exactly the columns `Command` and `What It Does`.
- **Labels:** each outer list item in the sections that hold rules starts with `**Label:**`. A list whose sentence directly above ends in a colon completes that sentence and needs none. A heading, a table, or a code block between them ends that.
- **Length:** at most 100 words in a paragraph or an item. Table cells and History are not counted.
- **Front Matter:** a guide starts with the `paths` that say for which files Claude Code loads it, all but `01-principles.md` and `09-sources.md`.
- **Judged Rules:** what the guide marks as judged is not checked. A pass says nothing about whether a text is clear or true.

### Lost Facts

- **What Is Compared:** `--lost` counts numbers, dates, code names, and links in both texts. Further old paths after the document name the files its text came from.
- **Candidates Only:** a listed fact may have been said twice before or be superseded. A person decides, and a changed sentence without such a fact is not found.

### Validator

- **Pending Documents:** `DOCUMENTS_PENDING` in `03-consistency.py` lists the documents that have not taken their shape yet. The validator checks every other one. A document leaves the list in the commit that rewrites it.
- **Stale Entries:** an entry that names no document of a kind is an error, so a renamed or deleted file cannot stay on the list.

## Feature-to-Test Map

[20-consistency_tester.py](../00-Tools/20-consistency_tester.py), class `Documents`, runs the same tests in quick and full mode. Each case changes one place of a clean document made by hand, and the expected message is written in the test.

| Feature | Test |
|---|---|
| A clean document of each kind passes | `test_clean` |
| The kind of a path | `test_kind` |
| Opening and strict text | `test_opening`, `test_page` |
| Labels and the length of items | `test_items` |
| Sections and tables of tool documents | `test_tool` |
| Folder notes | `test_notes` |
| Source lists | `test_sources` |
| Inventories, legacy indexes, and the other lists | `test_lists` |
| `--lost` | `test_lost` |
| The command line and its exit status | `test_cli` |
| The pending list and the real documents | `test_real` |

## Commands and Results

On 2026-12-26, with CPython 3.14.10:

| Run | Result |
|---|---|
| `20-consistency_tester.py`, quick mode | 48 tests passed, 12 of them in `Documents` |
| `20-consistency_tester.py`, full mode | 48 tests passed, 12 of them in `Documents` |
| `03-consistency.py` | no errors |

```bash
python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode quick
python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode full
python3 '96-Local Testing/03-consistency.py'
```

## Limits and Handoffs

None.

## History

- 2026-12-26: Script, validator check, and tests written with the rules of Other Documents (SUP53).
- 2026-12-26: Pages and lists rewritten (SUP53): the inventories' Scope lines and the source lists of `02` to `08`, the Guidelines index, the sweep lists except the backlog, the testing page, and the indexes of `OLD` and of the Graphs excerpts. Four blind readings, two per text, found 11 of 12 planted mistakes; the twelfth contradicted nothing. Every stumble was rewritten. Two comparisons with the old text and the code confirmed 25 findings, all fixed, and no row of a source table lost a word. The independent review found no fact lost and 11 points, all fixed.
- 2026-12-26: Tool and sweep documents rewritten (SUP53): 26 of 27, all but the one on `plan.py`, which another session was changing. The comparison with the old text and the scripts confirmed 103 findings, all fixed. Two blind readings of every opening found all 6 planted mistakes, and every stumble was rewritten. The independent review found no fact lost and 11 points, all fixed; the user accepted ten old open points of three documents (user decision 2026-12-26).
- 2026-12-26: Folder notes of `02` to `08` rewritten (SUP53); those of `01` wait for another session. The comparison with the old text confirmed 34 findings, all fixed, and 223 citations of old headings in 102 files were changed. Two blind readings of the openings found all 6 planted mistakes and two sentences to rewrite. The independent review found no fact lost and 8 points, all fixed.
- 2026-12-26: Records rewritten (SUP53): the decision log and the five files of `History` got an opening, and the log's long paragraphs became items. The independent review compared every entry, found no fact lost and 13 points, among them sentences placed under a colon that had not introduced them, and all were fixed. Two blind readings of the log's opening found both planted mistakes.
- 2026-12-26: Eight of the nine guides rewritten (SUP53); `03-cpp.md` waits for another session. For each, an independent agent compared old and new statement by statement, and every finding was repaired. Another agent then answered questions written from the old text alone: 527 of 532 answers on eight guides were plainly right, and the other five pointed at places the old text leaves vague or were answered in part. The independent review found no rule lost or changed and 18 points, all fixed; the most serious was the front matter of `02-structure.md`, which the rewrite had dropped, and it is now checked.
- 2026-12-26: `03-cpp.md` and the two documents of the plan rewritten (SUP53). An independent comparison of the guide with its old text gave 18 repairs, and all 150 answers of the blind test were right. The independent review found no rule lost and 15 points, and a blind reading of the plan's page found all three planted mistakes and seven places to improve; all were fixed.
