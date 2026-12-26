---
paths:
  - "**/00-index.md"
  - "**/Docs/*.md"
  - "00-Guidelines/13-Plan/**"
  - "00-Guidelines/23-Sweep Ledgers/**"
  - "00-Guidelines/10-decisions.md"
  - "00-Guidelines/History/**"
  - "01-prompts.md"
  - "98-Team Notebook/03-notes.md"
  - "**/998-basic.hpp"
  - "**/999-all.hpp"
  - "08-Python/998-basic.py"
  - "08-Python/999-all.py"
---

# Structure, Naming, Inventories

This guide says how folders, files, documents, operations, and inventories are arranged and named. Open it before you add, name, or move one of them. The rules for the code itself are in `03-cpp.md` and `04-python.md`.

## Layout

Algorithm folders are `01-Core` … `07-Strings` and `08-Python`; `09-Contest Testing` holds contest tools; `95-Resources` holds reference PDFs; `96`–`99` hold tests, judge solutions, the notebook with the documentation site, and the workspace; `OLD` is the archive. Do not add top-level folders.

## Names

### Files and Folders

- **Numeric Prefix:** files and folders sort by a numeric prefix and a hyphen (user decision 2026-11-28):
  - three digits for the rows of `02`–`08`, for every file named after one (`001-dsu.hpp`, `Docs/001-dsu.md`, `001-dsu_tester.py`), and for filed sources (`95-Resources/00-index.md`, Filing);
  - two digits elsewhere (`07-modint.hpp`, `04-Graphs`, `00-index.md`).
- **Aggregates:** those of every folder, Core included, are `998-basic.hpp` and `999-all.hpp` (`998-basic.py` and `999-all.py` in `08-Python`), so that they sort after every row (user decision 2026-11-28).
- **Case:** folders are Title Case with spaces (`02-Data Structures`, `13-Plan`, `Docs`, `Ledgers`, `History`). Files are lowercase (`998-basic.hpp`, `00-notes.md`, `duplicates.md`).
- **Python Modules:** `08-Python` modules take the same names (`005-name.py`, its Lite form `005-name_lite.py`, its evidence `Docs/005-name.md`) (user decision 2026-12-15). These are no Python identifiers, so the aggregates, testers, and tools load a module by path (`04-python.md`). A helper module that tools import by name keeps an importable `_05_name.py`; other scripts take `05-name.py`.
- **Header Names:** a header with one main algorithm takes its lowercase established name without underscores (`001-dsu.hpp`). One with several related algorithms takes a lowercase use-case stem with underscores (`004-sieve_algorithms.hpp`).
- **Folder-Level Files:** inside a folder they take prefix `00` (`00-index.md`, `Docs/00-notes.md`, `00-foundations_benchmark.py`).
- **Header-Level Files:** they take the header's prefix and stem (`Docs/07-modint.md`, `07-modint_tester.py`, `07-modint_benchmark.py`), a Lite form too, with the suffix `_lite` (`005-shortest_path_lite.hpp`; `03-cpp.md`, Lite Forms).
- **Exceptions:** these keep their own names:
  - `CLAUDE.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `LICENSE`, `THIRD-PARTY.md`, and `__init__.py`;
  - `OLD` and its contents, and `95-Resources` user-provided filenames;
  - `src` and `expanded` under `97-Online Testing`;
  - `template.cpp` and `template_lite.cpp`;
  - `Articles` (with its image files) and the generated `site` under `98-Team Notebook`;
  - the contents of `00-Guidelines/13-Plan`, `23-Sweep Ledgers`, `Ledgers`, and `History`;
  - `.claude`, and tool and config names.

### Prefixes, Ids, and Order

- **Prefixes:** a prefix is a stable identifier. It is assigned once and never reused. A new row takes the next number above every prefix that its folder's inventory and backlog section (`23-Sweep Ledgers/backlog.md`) use, so a row moved to the backlog keeps its prefix should it return. 998 and 999 belong to the aggregates.
- **Subfolders:** algorithm folders nest only `Docs/` and `97-Legacy/`.
- **Order of Rows:** rows run in importance order within their topic and tier (Topics), not in numeric order.
- **Renaming a File:** rename or renumber an existing file only as an explicitly scoped task that updates includes, imports, tests, judge sources, notebook selection, maps, and inventory together.
- **Package Ids:** these rules hold (user decision 2026-12-11, One Kind of Package):
  - A plan entry's id is its folder's prefix and the next number of that prefix (`C03`, `SUP37`), assigned once by `plan.py add` and never reused.
  - The prefixes are `C`, `DS`, `GE`, `GR`, `MA`, `MI`, `ST`, `PY`, `SUP` for support, and `RE` for research.
  - A claim branch is `<id>-<user>` (`CLAUDE.md`, Git).
  - Old `P001`–`P352` ids are decoded by `00-Guidelines/History/2026-12-14-package-ids.md`.

### Writing

- **Readers:** documents are written for a human reader: plain full sentences, each fact once, concise but complete (user decision 2026-11-22). In a header's document that holds for its Overview. The rest may be dense, but a person can still follow it, and it still states each fact once (Header Documents; user decision 2026-12-23).
- **What Goes and Stays:** run narrative, restated rules, resolved findings, and superseded figures go. Every contract, decision (with its date and who made it), reason, number, and source stays.
- **Title Case:** headings and the bold run-in labels that open list items (user decision 2026-11-24) are Chicago-style Title Case.
  - Major words are capitalized. Articles, coordinating conjunctions, and prepositions are lowercase unless first or last.
  - After a prefix such as re-, pre-, or auto- the second element stays lowercase (`Commands and Results`, `Feature-to-Test Map`, `Boundedness without Assertions`, `Re-audit Retired`).
  - Code spans, identifiers, file names, and package labels keep their case, so a heading that names operations keeps them as written.
- **Citations:** a prose citation of a section uses its current heading text (user decision 2026-11-22).
- **Commas:** a list of three or more takes a comma before its "and" or "or" in all text written from now on. Old text gets it when its line is rewritten anyway (user decision 2026-12-23).

### Companion Documents

- **Place:** companion documents live in the folder's `Docs/`:
  - `00-notes.md`: folder-wide contracts, and ownership inside the folder and across folders;
  - `00-sources.md`: the source ledger, its source keys first, then dated sections in date order, while candidates left out go to `00-notes.md` (user decision 2026-12-20);
  - one `<NN-name>.md` per header or module, with its prefix and stem (`04-python.md`, Evidence): Overview, contracts, feature-to-test map, commands and results, benchmarks, and provenance, in the shape of Header Documents.
- **Every Other Document:** it follows Other Documents. A package's evidence is its headers' documents, and a support pass records its evidence in `Docs/00-<topic>.md` of the folder it owns. Site articles (`07-notebook.md`) are not evidence.
- **Latest Run Only:** an evidence document records the latest run only: current contracts, the feature-to-test map, the commands with their most recent results and date, current benchmark tables, sources, and open limits.
- **What Is Deleted:** resolved findings, superseded tables, and old hashes. One exception is a dated table that is the sole evidence for a current threshold or decision: it stays, captioned with its date, until the follow-up filed on its package replaces it (user decision 2026-12-20).
- **History:** `## History` lists every run, the latest included, one line each, sorted by date (`2026-10-07: re-audit, 3 findings fixed, full suite passed on g++ and g++-14`).

### Limits and Handoffs

- **What Belongs There:** `## Limits and Handoffs` lists only work that the package could do within its scope and did not: a missing or partial operation, an untested input class, a run, measurement, or source not done, a stale probe, or work handed to another package.
- **What Does Not:** a property inherent in the algorithm or the contract goes under `## Contracts` and needs no decision.
- **Decision:** each item names its `user decision <date>`, which `/merge-pr` (DECISIONS) confirms for a contributor.
- **Handed Over:** an item that a rule hands to another package (`01-principles.md`, Scope Discipline) names instead the follow-up filed there (`follow-up on <id>`), which counts only while that package has an open follow-up. `plan.py follow-up <id> --done` lists the items citing `follow-up on <id>`, which are then deleted or updated.
- **Check:** `plan.py` enforces the decision or follow-up of each item in `set`, `check`, and `follow-up --done` (`13-Plan/Docs/00-plan.md`; user decisions 2026-11-26, 2026-11-27).

## Header Documents

- **Two Parts:** the document of every header of `01`–`07` (`Docs/<NN-name>.md`) opens with an Overview for people and continues in one fixed shape (user decisions 2026-12-23). A header takes both when it is converted (`03-cpp.md`, Comments, Conversion).
- **Tool:** `python3 '96-Local Testing/09-overview.py'` writes the tables and checks the document:
  - `new <header>` starts an Overview with every section and row;
  - `text <doc>` prints the cells a person writes as plain lines, and `write <doc>` puts them back as tables;
  - `lines` rewrites the line numbers in every document.
- **Checks:** which one runs where is in `05-testing.md`, Overview Checks. Below, *(judged)* marks what a person or `@reviewer` decides; the tools check the rest.
- **Model:** `02-Data Structures/Docs/008-monotone_stack.md`, and for a header of operations `000-monoids.md` (user decision 2026-12-24).

### Overview

- **Three Principles:** every sentence, note, and row keeps the three principles of `01-principles.md` (Readability): a reader understands it after one read.
- **Title:** it is the header's name, `# 001-dsu.hpp`, and nothing stands between it and `## Overview`.
- **Agents:** they skip the Overview. They read a header's document from `## Contracts` on (`sed -n '/^## Contracts/,$p' <doc>`) and the Overview only to change, check, or review it.
- **Limits:** the limits below are ceilings, not targets.
- **Contracts Win:** the Overview may repeat a contract. If the two differ, the Contracts are right, and both are fixed together.
- **One Order:** groups and rows of every table, example blocks, and the copy list follow the header (user decision 2026-12-24). The tool sorts the rows, and the check compares the finished page with the header. Inside a block, the calls of one struct may follow the order of use.
- **Introductions:** each part opens with a fixed introduction that the tool writes. A document adds a sentence of its own only for what is special in it.
- **No Fact Twice:** a term, a rule of Good to Know, or an introduction is not repeated in the rows.

The Overview has these parts, in this order:

1. **Summary**, without a heading, at most 100 words: first what the header works on, then what it finds or does, then when another header is better. With a Lite file it ends "Short versions for typing by hand are under Lite Forms." A type from another header links that header's document.
2. **Terms**, a list without a heading, when the header uses words a beginner may not know *(choice judged)*.
   - A term is one bullet: the word in bold, a colon, then its meaning in at most four sentences, one of which may be a small example with numbers. It says what the word means and never addresses the reader (`you`; user decision 2026-12-24).
   - It stands below the terms its text uses.
   - A term that several documents need reads word for word the same in each (`TERMS` of the tool; the check compares all documents).
   - No abbreviations, except names in code and those the summary explains. The tool explains `lng` and the other aliases of the template.
   - `### Shared Functions` and `### How the Names Work` may follow, only in a header whose structs share their functions or whose names follow a scheme (`000-monoids.md`). Each lists every shared function or every word of a name, and each item says in the same form what it returns or does (user decision 2026-12-24).
3. **`### Which One to Use`**, only when a reader has to choose among three or more calls *(need judged)*: a table of at most ten rows with the most common tasks, as its introduction says.
   - `You Want To` starts with a verb and names the goal, not the algorithm and no problem's story.
   - `Use` holds the full call, or the calls it takes, with those that make an element or a change (`leaf`, `assign`).
   - `Example` links the block that shows it. A header with one group has no such column.
4. **`### How to Use It`**, always: the line that includes the header (written by the tool), then the examples.
5. **`### Good to Know`**, at most eight bullets *(choice judged)*.
   - Order: the most important first, that is, what leads to a wrong answer or a crash, then what stops at an `assert`, then how to read the results, then the rest, with **Printing** last.
   - Each bullet starts with a bold topic of one to three words, the same words for the same matter on every page (**Large numbers**, **Valid positions**, **Empty range**), then says what happens and what to do.
   - A bullet that uses a variable of an example names its struct. A rule that turns around in some case is shown with a real call.
6. **`### Functions`**, always: how to read the table (written by the tool), then two sorted lists, `Names in the Calls` (each letter that stands for a type, size, or operation) and `Symbols in the Last Column`, one line per name, then the table.
7. **`### Lite Forms`**, with a Lite file: what differs in general, one example of the input, then the table.
8. **`### Copying by Hand`**, always, for people without `grab`: fixed steps, then the folded list. A header with a single piece gets one sentence instead.

Rules for the examples:

- **Blocks:** one code block per group of the function table, under a `####` heading with the group's name. A header with one group needs no heading. A labelled struct gets one block per label, headed `Struct: Label` when the file has other groups.
- **Length:** a block has at most 30 lines of at most 100 characters, and a longer group is split into several.
- **Names:** every name of the function table appears in an example. The blocks of a group continue each other on tiny inputs. A block uses only names from itself, from its own group, and from the first block.
- **Compiling:** all blocks compile in order inside one function, each group in a scope of its own, after the template and the header. An example may include one more header, which it names.
- **Helpers:** a helper is an ordinary `template<typename T>` function in a step of its own, never a generic lambda, and `using` never shortens a name (user decision 2026-12-24).
- **Comments:** there are two kinds: a note above each step, one or two lines of full sentences, and a result after its line, `// = 12`, as `debug` prints it, or `// ≈ 0.7071` for an approximate one. The tool aligns the results of a block. A result that `debug` prints on several lines stands on one. A random or timed result is described in the note.
- **Notes:** a note names the input when it is not on the screen, says what is computed, and explains each argument whose meaning the call does not show *(judged)*. Where it lists several values for several lines, it says which belongs to which. It writes "count the number of", gives a changed list as it is now ("The list is now 2, 7, 14, 1"), and never describes a call by its code.

Rules for the function table:

- **Groups:** they are the file's labels in Title Case.
  - A file without labels uses its structs, and its free functions form a last group, Functions; a result struct never forms one.
  - A labelled struct gets a table of its own, grouped by its labels, its public fields in the first group; when the file has other groups, each heading carries the struct's name.
  - A label none of whose methods has a row gets no group and no block. A type above the first label goes to the group of the first function that uses it.
- **Rows:** one for each function or method of the header's inventory row and for each constructor. `Call` is what one types, with the type of its result below.
  - Two calls share a row only if every line of `Gives` is true for both.
  - A result struct has one line per field; other fields that callers read have rows below their struct.
  - An alias callers type has a row beside its type.
  - The operators of a struct share a row, and `<<` has none.
- **`Gives`:** at most five lines of at most 88 characters without a full stop at the end, one fact each *(content judged)*:
  - what comes back, never by pointing at another row;
  - facts needed to read it;
  - the value when there is no answer, value first;
  - a line that starts with "Use it", required when another row gives the same result and when the function works only on some inputs. For two structs with the same methods it stands once, on the struct.
- **Small Functions:** one that only serves its struct, such as `leaf`, needs no row: a line `` `leaf(x)`: the element `x` `` in the row of the struct describes it, beside the five lines.
- **Last Column:** it holds time and, below it, memory, which the tool takes from the complexity line. A method without its own line takes the matching bound of its struct unless the writer enters a smaller one, and the writer enters its memory *(judged)*.
- **Symbols:** they are italic everywhere. A symbol is one letter, or a short word such as *out*, and means one thing in the whole Overview. One that a single call uses names the call. Arguments of a call stand in code.

Rules for the two other tables:

- **Lite Table:** it has the columns `Call`, `What Is Different`, and `Lines`, and no empty cell. A form with another bound says so. A function without a form gets a red row only when its full version is too long to type (more than 88 lines), naming the form to use instead or saying that there is none; one sentence covers the others.
- **Copy List:** it has one row per function, struct, or alias, never several in one, its pieces as numbered steps in the order of pasting, each with its first and last line. Pieces of one file and namespace that follow each other share a step. A piece that several functions need from another file has its own row, which the others cite as "All of `Graph`".

**Voice** *(judged, except the limits)*: a reader understands every sentence the first time. These rules hold:

- **Sentences:** every sentence is true on its own, special cases included. None has more than 25 words, the average is at most 15, and none has a semicolon. One idea per sentence: what happens, then what to do.
- **Words:** everyday words in British spelling (colour, neighbour); one word for one idea in the whole Overview; general words first, a case after "such as".
- **Names for Things:** never point at something without naming or linking it. Name the whole with its part, and say what a comparison compares.
- **Left Out:** no dates, package ids, decisions, tests, measured numbers, or internal helpers.

### The Rest of the Document

The sections run in this order, each in one shape. Their tables stay plain Markdown.

| Section | Shape |
|---|---|
| Contracts | `### Scope` first, which also names the owner package and links the shared contracts. Then rules for the whole header, such as `### Domains` (the sizes and values it takes), the last of them always `### Violated Preconditions` (what happens then under `NDEBUG`; user decision 2026-12-24). Then one `###` per function family or struct, in the header's order. Last, where they exist: `### Lite Forms` (one item per form), `### Printing` (one item per struct), `### Internals` (`03-cpp.md`, Comments), `### Legacy Mapping` (a table `Removed`, `Replacement`). |
| Feature-to-Test Map | A line that names the tester and its modes, then a table `Operation`, `Test`, `Oracle`. |
| Commands and Results | The latest run only: a line with date, machine, and compilers, a table `Run`, `Result`, the commands in one code block, then the coverage lines. A second package's run gets its own `###`. Notes on a conversion or a review go to History. |
| Benchmarks | One `###` per question: a line with date and conditions, a table with columns of its own, and a line that starts with **Conclusion:**. |
| Sources | A table `Source`, `Use`. |
| Limits and Handoffs | Bullets, one open point each, or `None.` |
| Aliases | One line of search words. |
| History | Bullets that start with their date, oldest first. |

- **Headings:** the heading of a family or struct lists its names, separated by commas. Any other heading holds rules for the whole header and stands before them, except the four that Contracts puts last.
- **Items:** under the heading of a family or struct stands a list. Each item starts with one of these bold words, in this order, and only those that apply appear: **Input**, **Result**, **Fields**, **Methods**, **No Answer**, **Changes**, **Valid Until**, **Cost**, then **Algorithm**, **Why It Works**, **Uses**, **Left Out**. **Methods** holds one item per method, which starts with its call; any other word may too, and a struct with **Methods** has an **Input**. **Valid Until** says when a view, an iterator, or a built state stops being usable.
- **Length:** a paragraph or list item has at most 100 words, Aliases and History excepted; a longer one becomes a list.
- **What a Tool Reads:** it stays exactly as it is (`Coverage run`, `Machine code`, `### Optimization Candidates`).

## Other Documents

- **Two Parts:** every document that a person may read and that is no header's document opens with a few plain sentences and continues in the one shape of its kind (user decision 2026-12-26).
- **Kinds:** they are pages, tool and sweep documents, folder notes, lists, records, and guides. The root pages `README.md`, `CONTRIBUTING.md`, `THIRD-PARTY.md`, and `00-index.md` are pages too. `CLAUDE.md`, `AGENTS.md`, the skills, the agent files, and the site's articles are none of them.
- **Checks:** `python3 '96-Local Testing/_00_documents.py' <doc>` checks a document, `--kinds` lists every document with its kind, and the validator checks all of them but those still listed in `DOCUMENTS_PENDING`. Below, *(judged)* marks what a person or `@reviewer` decides.

### Opening

1. **Place:** the opening stands directly under the title, without a heading. Only a tool or sweep document has the heading `## Overview`, because agents skip it and start at `## Contracts`.
2. **Content:** it says what the document is, when to open it, and where to go instead for something else. It explains every word that a newcomer to this project does not know. *(judged)*
3. **Voice:** the rules of the Overview hold (`02-structure.md`, Overview, Voice). No sentence has more than 25 words, the average is at most 15, and there is no semicolon. It holds no dates, package ids, or decisions, except where one is the name of something.
4. **Length:** at most 150 words before the first list, table, or heading. A guide has at most three sentences.
5. **Pages** keep the voice of the opening from top to bottom, except in tables, code, generated blocks, `## Details`, and `## Decisions`.

### Body

1. **One fact, one place.** Paragraphs and list items have at most 100 words. A longer one becomes a list. Table cells and History lines are not counted.
2. **One form of item.** A list item that states a rule or a contract starts with `**Label:**`. The label has one to five words in Title Case and names what the item is about. The same matter has the same label in every document of the kind *(judged)*. Sub-items, steps, and items that complete the sentence above them have no label.
3. **One order inside an item** *(judged)*: what holds, when it holds with the exceptions, numbers and limits, the reason, and the file or test. Last comes who decided it, as `(user decision 2026-12-24)`.
4. **One order of sections** for each kind, given in The Shape of Each Kind. A section that a document does not need is left out, except where that part says otherwise. No other `##` heading appears. A topic of its own is a `###` inside one of them.
5. **One set of columns** for each table that The Shape of Each Kind names, always in the given order. A column that no row fills is left out.
6. **Nothing is lost:** every contract, condition, exception, decision with its date and who made it, reason, number, and source stays. What Names lets go may still go, such as superseded figures. A fact that the code shows to be wrong is corrected, and the History names the correction.

### The Shape of Each Kind

**Pages** start with the opening and say what is here. Then come the common tasks, as numbered steps or a table `Command`, `What It Does`, and then the rules. The headings are free, but these have a fixed place at the end, in this order:

- `## Details`: exact details of a tool that has no document of its own. The rules of Body hold there. Details of a tool that has one move into its document, which the page links.
- `## Planned`: open work.
- `## Decisions`: the rules on the page that the maintainer decided, in a table `Rule`, `Date`. In the text they stand without dates.

`01-prompts.md` keeps its generated block. `98-Team Notebook/03-notes.md` is printed, so it keeps its length and gets no opening, no labels, and no such sections.

**Tool and sweep documents.** The title is the name of the file, or the topic when the document covers several files.

| Section | Shape |
|---|---|
| Overview | What it does and when to use it, then **Terms:** as in a header's document, then `### How to Use It` with a table `Command`, `What It Does`. A sweep document says instead what was searched, what came of it, and where the result is used. |
| Contracts | `### Scope` first: what the document covers, its files as links, and its package. Then one `###` for each command or part, in the order a user meets them. |
| Results | Only for work done once, such as a sweep or a count: one `###` for each question, with its date, then a table or a list. |
| Feature-to-Test Map | A line that names the tester and its modes, then a table `Feature`, `Test`, `Oracle`. One oracle for all rows stands in the line above the table. The column is left out when the document names no oracle today. Without a list of features, the line stands alone. |
| Commands and Results | As in a header's document: the latest run only, a table `Run`, `Result`, then the commands in one block. A run on another day has its date in `Run`. A table that compares runs may have other columns and stands under Benchmarks. |
| Benchmarks | As in a header's document: one `###` for each question, the conditions, a table, and a line that starts with **Conclusion:**. |
| Sources | A table `Source`, `Use`. |
| Limits and Handoffs | Bullets, one open point each, or `None.` This section is always there. |
| History | As in a header's document: bullets that start with their date, oldest first. This section is always there. |

**Folder notes.** The title is `# NN Folder — Notes`.

| Section | Shape |
|---|---|
| Shared Contracts | Rules for the whole folder, then one `###` for each topic. |
| Lite Forms | The input form that all Lite forms of the folder share, then its exceptions. |
| Ownership Boundaries | A table `Folder`, `What It Owns`, `What Stays Here`, then `###` for boundaries inside the folder. In `08-Python`, `### Mirrored Rows` names the C++ rows that each module mirrors. |
| Row Notes | One item for each row, in numeric order, with the header's name as the label. |
| Testing | Rules for the testers of the folder. |
| Legacy Obligations | What must still be taken over from `OLD`. |
| Left Out | One `###` for each sweep or package, in date order: `### <Packages or Sweep> (<date>)`. A first line gives the source, the rows, and any reason or decision that holds for all items. Then come up to three lists, **Added:**, **Left Out:**, and **Kept:**. An item is `**<operation>:** <reason>`, with its source keys and its decision in brackets at the end. The label is the operation as its source names it, in any length and case. |
| Backlog | The link to the folder's section of the backlog, what moved there and when, and which text decides. |

**Lists.** Their cells may be terse. Scripts read them, so their format stays.

- **Source Lists:** the title is `# NN Folder — Sources`. The first section is `## Source Keys`, a table `Key`, `Source`, `What Was Read`. One section for each fetch follows in date order. Its heading is `## Fetched YYYY-MM-DD (<sweep or package>)`, or `Read` or `Returned from the Backlog` in place of `Fetched`. Its tables take their columns from this list, in this order: `Row`, `Operation`, `Contract`, `Key`, `Source`, `URL`, `Fetched`, `Filed Copy`, `SHA-256`, `Read`, `Finding`, `Used For`, `Items`. `Fetched` appears only when the dates of the rows differ from the heading.
- **Inventories:** the opening is the Scope paragraph, one line that starts with `Scope:`. Its tables follow the Inventory Contract.
- **Sweep Ledgers:** the opening explains every column and the form of a line. Sections, headings, tables, and the beginnings of lines stay as scripts read them. An item over 100 words gets sub-items, and each repeats the package or row it is about.
- **Legacy Indexes:** a table `File`, `What It Holds`, `Replaced By`, `Known Problems`. `OLD/00-index.md` has no such table and gets only an opening and a list.

**Records.** After the opening, `10-decisions.md` has one `##` for each entry, in the order in which they were made. The files of `History` keep their own headings. Headings, facts, dates, numbers, and who decided stay. Labels take the form `**Label:**`. A record says what was true on its date, so it is not brought up to date. Where an outdated one could mislead, one short note with its date follows it.

**Guides.** The front matter stays. After the opening come `##` sections, and in them one item for each rule.

## Operation Names

- **Established Name:** an operation takes the established name of its task or algorithm in the catalogs (`hungarian`) in `03-cpp.md` (Style) case, with no `get` prefix except a point read named `get`. A word means the same thing in every folder.
- **Variants:** a variant keeps its operation's name and appends what distinguishes it:
  - `Approx` (floating-point result) or `Exact` (big-integer or rational result beside a modular or floating default);
  - `Real` (real-valued domain, `binSearchRealBracket`);
  - `Mod` (result modulo a parameter);
  - `Count`, `All`, or `Witness` (only the count, every solution, a reconstruction);
  - `Table` (every value up to a bound);
  - `InRange` (a subrange query);
  - `Sorted` (presorted input);
  - `Dense` or `Sparse` (input representation);
  - `Offline` or `Online`;
  - `Weighted` (weighted input beside an unweighted operation);
  - `2`, `3`, or `D` (dimension).
- **Further Algorithms:** a further algorithm for the same task keeps its own name when that is the established one (`huntSzymanski`, `edmondsKarp`). Otherwise it appends:
  - its bound when that is the difference (`garsiaWachsQuadratic`);
  - `Naive` when it is the direct definition (`convolutionNaive`);
  - `Simple` when it is another lighter algorithm that `01-principles.md` (Priority) keeps (`dominatorTreeSimple`);
  - otherwise its short name (`convexHullGraham`, `closestPairRandomized`).
- **Range Changes:** an operation that changes ranges (a struct with `F` and `mapping`) is named `Range<changes>Range<results>`, one word for each kind of change and each kind of result: `RangeAddRangeSum`, `RangeAssignFlipRangeProduct`. `Product` stands for the result of any operation the caller chooses. An `assign` that the named changes make together is not named, nor is a further field of the result. The validator checks the form; adapters, which name no change, are exempt (user decision 2026-12-24).
- **One Owner per Name:** four rules hold. `03-consistency.py` rejects a breach of the first three and only reports a breach of the fourth:
  - a type name belongs to one inventory row of `01`–`07`;
  - a `08-Python` type belongs to one module (it may mirror a C++ row, `04-python.md`, Names);
  - a name that `01-template.hpp` defines belongs to that row alone (a member may reuse it), since every header includes it;
  - a free function that another row also names must take other argument types (`distanceApprox` on 2D and 3D points).
- **Changing a Name:** an existing name that breaks these rules changes only in a scoped rename that updates rows, code, tests, call sites, `08-Python` mirrors, judge sources, and notebook selection together.

## Topics

- **Rows by Topic:** an inventory groups its rows by topic. Each `## <Topic>` section holds every row of one task or family whatever its tier, so that the segment-tree rows of `02-Data Structures` (plain, lazy, dynamic, beats, 2D, persistent, problem-specific) sit together (user decision 2026-12-11).
- **Order:** inside a topic the rows run Basic, then Advanced, then Esoteric, each tier in importance order. A topic with Basic rows comes before one without. Core's topics follow Core order.
- **Names of Topics:** a topic is named in Title Case after its task (`Segment Trees`, `Shortest Paths`), once per folder. A task in several folders has the same topic name in each (`Bits` in Core, Miscellaneous, and Python). Rows whose task no other row of the folder shares may sit in one topic named `Other …` (`Other Geometry`). A new row joins its task's topic or opens one.
- **Python Topics:** a Python module takes the topic holding most of the C++ rows it mirrors (`Docs/00-notes.md` of `08-Python`), on a tie the topic of its main task.
- **Table of All Topics:** the root `00-index.md` lists every topic with the folders holding its rows and their counts, linked to each section. `plan.py render` writes the table, `plan.py check` (and so the validator) fails while it is stale, and the site's home page shows the same table.

## Tiers and Core Order

- **Tiers:** Basic, Advanced, and Esoteric are the values of each inventory row's Tier cell outside Core, never sections, directories, or filename labels. A header belongs to exactly one tier:
  - Basic is what a strong contestant uses in most contests;
  - Advanced is used in harder rounds;
  - Esoteric is research-level or rarely needed, and holds every standalone one-problem algorithm; a one-problem composition of a row's own operations stays in that row.
- **Core Order:** Core keeps a fixed order in which every full type has a mini right after it (user decision 2026-12-15): 01 template, 02 debug, 03 barrett, 04 barrettmini, 05 montgomery, 06 montgomerymini, 07 modint, 08 modintmini, 09 infint, 10 infintmini, 11 rational, 12 rationalmini, 13 matrix, 14 matrixmini, 15 bitmatrix, 16 bitmatrixmini, 17 sparsematrix, 18 sparsematrixmini, 19 poly, 20 polymini, 21 bitset, 22 bitsetmini, 23 fastio, 24 fastiomini. 12 stays free for rationalmini, which C40 adds.
- **Full Type without a Mini:** only by a `No mini (user decision <date>)` record in its evidence. The template, debug, and Debug Lite are not full types.
- **New Core Types:** add one only for a demonstrated shared need.
- **Core Does Not Replace:** Core having an operation, or having a faster one, is never a reason to leave it out elsewhere. These rules hold (user decision 2026-12-22):
  - Every algorithm a contest source names is implemented in the folder of `02`–`07` that owns its task, as its own short, direct implementation under the Contest profile (`matrixPower` on a `vector<vector<T>>` beside Core `Matrix`'s `pow`), never as a copy of the Core type or its kernels.
  - Only the Core types themselves (modular, big-integer, rational, bitset, and fast I/O types, with their basic operations) stay in Core alone; their minis are the contest form.

## Aggregates

- **`998-basic.hpp`:** it includes every Basic header of its folder, never a Lite form. Core Basic includes minis where they exist plus full types that Basic consumers need.
- **`999-all.hpp`:** it includes every implemented header of its folder once, full and mini, transitively; never aggregates, Lite forms, tests, or planned files.
- **Algorithms:** they include their direct dependencies, never an aggregate.
- **Python:** `998-basic.py` and `999-all.py` load their modules by path and re-export explicit public names only. Loading them performs no work beyond the definitions.

## Inventory Contract

Each algorithm folder has `00-index.md` with this exact shape:

1. Title line `# NN Folder — Inventory`.
2. One `Scope` paragraph on one line: what the folder owns and what neighbouring folders own instead, within the limits of an opening (Other Documents).
3. Topic sections `## <Topic>` (Topics), each one table with columns `Header | Tier | Operations | Status` (Core: `Header | Basic | Operations | Status`; Python: `Module | Tier | Operations | Status`).
4. No other section: ownership rules beyond the Scope paragraph, contracts, proofs, source ledgers, and audit narrative live in companion documents (`Docs/00-notes.md` owns ownership rules), not in the index.

Rules for the rows:

- **`Header`:** the filename in a code span.
- **`Tier`:** `Basic`, `Advanced`, or `Esoteric` (Tiers and Core Order). Core's `Basic` cell instead says whether its `998-basic.hpp` includes the header (`yes`, `no`, `yes when implemented`, `yes until mini exists`).
- **`Operations`:** every public struct, function, operator, and named variant the row must provide (a Core full type's cell also names its backend variants, profiles in `01-principles.md`), as short identifier-like names separated by `;`, grouped by struct where several exist (`DSU: find, unite, same, size, count, groups`).
  - Give a domain qualifier in parentheses only when it changes the algorithm (`kth (persistent)`).
  - A struct's constructors are `ctor` (`ctor (vector)`) and its operators their symbols (`+=`, `==`, `<<` and `>>` for contest output and input), so the extraction check (`05-testing.md`, Extraction) finds each entry in the header.
  - The `debugView` hooks and Lite forms are not listed (`03-cpp.md`, Printing; Lite Forms).
  - Name variants explicitly instead of writing "and extensions", "where meaningful", or "research". A planned research item lists the concrete operations it would provide or does not appear.
- **Mini Rows:** a mini row (`*mini.hpp`) lists every operation of its full type's row under the same operation names, except the full type's backend internals (ISA kernels, reduction contexts, arenas, and the backend variants its dispatch chooses among), which it names after `internals:` at the end of its Operations cell. Its types, companion, concepts, and detail namespace keep mini names (`03-cpp.md`, API Contracts).
- **`Status`:** exactly one of `planned`, `partial`, `existing-unverified`, `legacy-reference`, `verified`.
  - Evidence links follow it for verified and partial rows: a header document with an Overview is linked as `[guide](Docs/001-dsu.md)`, any other as `[evidence](...)` (user decision 2026-12-24).
  - Rows without an evidence link carry `legacy:` paths or source keys (`09-sources.md`, Source Keys), while a verified row's archive accounting lives in `Ledgers/archive-map.json` and its evidence document.
  - `partial` lists the missing operations after `missing:`.
  - In an `existing-unverified` Core row, `required:` groups list operations the existing header does not yet provide; they stay planned until implementation and evidence establish otherwise.

All-solution and enumeration APIs return compact parameterizations or explicitly bounded enumerations and are charged by output size.

## Archive

- **`OLD`:** it keeps original bytes of superseded code and notebooks and is excluded from aggregates, discovery, and notebook selection.
- **`97-Legacy/`:** an excerpt there is a working copy of an `OLD` range. Deleting it (`01-principles.md`, Scope Discipline) means `git rm`, dropping its row from the legacy index, and removing an empty folder; its verified row has accounted for its features, and `OLD` keeps the bytes.
- **Accounted For:** it means that each archived feature maps to a kept operation or is recorded as not adopted, never that an old name, signature, or convention survives (`03-cpp.md`, One API per Operation).
