# Readable Documents (SUP53)

The brief of SUP53. The user approved the scope, the plan, and six samples on 2026-12-26. They also asked for two more things: the dense parts are standardized, and the guides keep their exact meaning without becoming ambiguous. Sections 4 and 5 answer the first request, section 6 the second. The rules of section 4 count once SUP53 has landed them in `02-structure.md`, where they then stand. This file is deleted when SUP53 lands.

The samples are in the main checkout only, because Git ignores them: `.claude/finish/SUP53-proto/samples.md`. In VS Code, open it and press Ctrl+Shift+V. The `README.md` beside it holds the state of that work. `git worktree list` names the main checkout first. Where a sample differs from section 4, section 4 counts.

## 1. The Idea

SUP51 gives every header document an Overview for people and one fixed shape below it. SUP53 does the same for the other documents that people read:

- **Opening:** short, plain sentences say what the document is and how to use it. New readers test it.
- **Body:** it may be dense, but a person can follow it. Every document of one kind has the same sections, tables, and form of item.

The three principles of `01-principles.md` (Readability) hold for both: clear, natural, necessary, in this order.

## 2. The Six Kinds

These are 90 files with about 221,000 words outside tables, code, and History. The list is made again on the day SUP53 starts. A document added since then joins its kind.

| Kind | Files | Words | Which |
|---|---|---|---|
| Pages | 10 | 6,600 | `00-index.md` of `00-Guidelines`, `13-Plan`, `23-Sweep Ledgers`, `09-Contest Testing`, `95-Resources`, `96-Local Testing`, `97-Online Testing`, and `98-Team Notebook`; `01-prompts.md`; `98-Team Notebook/03-notes.md` |
| Tool and sweep documents | 32 | 93,500 | `96-Local Testing/Docs` (11); `13-Plan/Docs` without the two briefs (6); `97-Online Testing/Docs` (2); `98-Team Notebook/Docs` (2); `09-Contest Testing/Docs/00-verification.md`; `01-Core/Docs/00-renumber.md`; `23-Sweep Ledgers/Docs` without `00-scope-statements.md` (9) |
| Folder notes | 9 | 33,400 | `Docs/00-notes.md` of `01` to `09` |
| Lists | 24 | 16,600 | `Docs/00-sources.md` of `01` to `09` (9); `00-index.md` of `01` to `08` (8); `backlog.md`, `duplicates.md`, `omissions.md`, `process.md`, and `Docs/00-scope-statements.md` of `23-Sweep Ledgers` (5); `04-Graphs/97-Legacy/00-index.md`; `OLD/00-index.md` |
| Records | 6 | 44,500 | `10-decisions.md` and the five files of `History` |
| Guides | 9 | 26,100 | `00-Guidelines/01` to `09` |

**Not in SUP53:**

- **Header documents** belong to SUP51, SUP36, and the packages of their headers. The Tidy follow-up on SUP44 keeps those that nobody converts.
- **Root pages** (`README.md`, `CONTRIBUTING.md`, `THIRD-PARTY.md`, `00-index.md`) are done since 2026-12-26. SUP53 only puts them under the check of section 8 and repairs what section 10 lists.
- **`CLAUDE.md`, `AGENTS.md`, the skills, and the agent files** are instructions for Claude and other agents. Only their citations change when a heading does.
- **`00-readability.md` and this file** are briefs that are deleted.
- **The links in `.claude/rules`** are the guides themselves.

## 3. What You Decided

User decisions of 2026-12-26:

- SUP53 is a package of its own beside SUP51.
- Every document that people may read is cleaned up, with rules for each kind. That includes the decision log, `History`, the sweep ledgers, the source lists, the contest notes, and the legacy indexes.
- The six samples have the right level.
- The dense parts are standardized.
- In the guides, the meaning stays the same, and nothing becomes ambiguous.

The session chose the shapes of section 4 and the check of section 6 to carry this out.

## 4. The Rules

This text goes into `02-structure.md` as a new section, Other Documents, after Header Documents. In the item on companion documents in Names, "Every other document follows Other Documents" replaces "No other document shape exists". The Inventory Contract gets the change that 4.3 names. The other rules of Names stay, such as Title Case and what counts as a limit. *(judged)* marks what a person or `@reviewer` decides. A script checks the rest.

### 4.1 Opening

1. **Place:** the opening stands directly under the title, without a heading. Only a tool or sweep document has the heading `## Overview`, because agents skip it and start at `## Contracts`.
2. **Content:** it says what the document is, when to open it, and where to go instead for something else. It explains every word that a newcomer to this project does not know. *(judged)*
3. **Voice:** the rules of the Overview hold (`02-structure.md`, Overview, Voice). No sentence has more than 25 words, the average is at most 15, and there is no semicolon. It holds no dates, package ids, or decisions, except where one is the name of something.
4. **Length:** at most 150 words before the first list, table, or heading. A guide has at most three sentences.
5. **Pages** keep the voice of the opening from top to bottom, except in tables, code, generated blocks, `## Details`, and `## Decisions`.

### 4.2 Body

1. **One fact, one place.** Paragraphs and list items have at most 100 words. A longer one becomes a list. Table cells and History lines are not counted.
2. **One form of item.** A list item that states a rule or a contract starts with `**Label:**`. The label has one to five words in Title Case and names what the item is about. The same matter has the same label in every document of the kind *(judged)*. Sub-items, steps, and items that complete the sentence above them have no label.
3. **One order inside an item** *(judged)*: what holds, when it holds with the exceptions, numbers and limits, the reason, and the file or test. Last comes who decided it, as `(user decision 2026-12-24)`.
4. **One order of sections** for each kind, given in 4.3. A section that a document does not need is left out, except where 4.3 says otherwise. No other `##` heading appears. A topic of its own is a `###` inside one of them.
5. **One set of columns** for each table that 4.3 names, always in the given order. A column that no row fills is left out.
6. **Nothing is lost:** every contract, condition, exception, decision with its date and who made it, reason, number, and source stays. What Names lets go may still go, such as superseded figures. A fact that the code shows to be wrong is corrected, and the History names the correction.

### 4.3 The Shape of Each Kind

**Pages** start with the opening and say what is here. Then come the common tasks, as numbered steps or a table `Command`, `What It Does`, and then the rules. The headings are free, but these have a fixed place at the end, in this order:

- `## Details`: exact details of a tool that has no document of its own. Section 4.2 holds there. Details of a tool that has one move into its document, which the page links.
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

**Lists.** Cells are reworded only where they are unclear. Names, numbers, links, and the format that scripts read stay.

- **Source lists:** the title is `# NN Folder — Sources`. The first section is `## Source Keys`, a table `Key`, `Source`, `What Was Read`. One section for each fetch follows in date order. Its heading is `## Fetched YYYY-MM-DD (<sweep or package>)`, or `Read` or `Returned from the Backlog` in place of `Fetched`. Its tables take their columns from this list, in this order: `Row`, `Operation`, `Contract`, `Key`, `Source`, `URL`, `Fetched`, `Filed Copy`, `SHA-256`, `Read`, `Finding`, `Used For`, `Items`. `Fetched` appears only when the dates of the rows differ from the heading.
- **Inventories:** the opening is the Scope paragraph, one line that starts with `Scope:`. The limits of 4.1 replace the four sentences that the Inventory Contract allows. The tables and the rest of that contract stay.
- **Sweep ledgers:** the opening explains every column and the form of a line. Sections, headings, tables, and the beginnings of lines stay as scripts read them (section 7). An item over 100 words gets sub-items, and each repeats the package or row it is about.
- **Legacy indexes:** a table `File`, `What It Holds`, `Replaced By`, `Known Problems`. `OLD/00-index.md` has no such table and gets only an opening and a list.

**Records.** After the opening, `10-decisions.md` has one `##` for each entry, in the order of today. The files of `History` keep their own headings. Headings, facts, dates, numbers, and who decided stay. Only long sentences and items are split, and labels take the form `**Label:**`. A record says what was true on its date, so it is not brought up to date. SUP53 shortens no entry. Where an outdated one could mislead, one short note with its date follows it.

**Guides.** The front matter stays. After the opening come `##` sections, and in them one item for each rule. Section 6 says how the meaning is kept.

## 5. Where Today's Sections Go

The words of a section move with it. A heading that other files cite is searched with `plan.py impact '<old heading>'`, and every citation changes in the same commit. The validator finds broken `#` links but not citations in prose.

| Kind | Today | New Section |
|---|---|---|
| Tool | What It Does; Design; Rules; Writing a Rig; Tool Selection; Sample; Procedure; Selection; Expansion; Submission Tool; Scope and Contracts; Experiment Guard; Weekly Scan; Context Integrity | a `###` of Contracts |
| Tool | Roles and Claims; Setup, Portability and Licensing; Merging Pull Requests (each with sections of its own) | one `###` of Contracts each; their tests, runs, and limits join the document's one section for each |
| Tool | Counts; Sample Comparison; One-Pass Tests; Copy Lists Compiled by Hand; Baseline Audit; Trace; Verification of the Hook Timing; Strip Test; Provenance Audit; Sources and Local Results | a `###` of Results |
| Tool | Campaign Cost; Evaluation; Measurements and Removals; tables that compare runs | a `###` of Benchmarks |
| Tool | Tester; Provenance; Completeness Sweep | Feature-to-Test Map; Sources; Results |
| Tool | the recipe in Sources of `00-search.md`; Removals of `00-harness-audit.md` | a `###` of Contracts; History |
| Sweep | Scope; Method | `### Scope` and `### Method` of Contracts |
| Sweep | Compared, Applied, Sampled and Applied; Findings; Coverage per Catalog; Unsorted Special Cases; I/O Match Only; Libraries; AI Signs; Names in Two Rows; Renames; Kept, with Reasons; User Decisions; and in `00-profile-library-ideas.md` Best First, Tools and Documents, and the ideas for each folder | a `###` of Results |
| Sweep | Limits | Limits and Handoffs |
| Notes | Common Contracts; GR01/GR02 Common Contract; Basic Contracts; Advanced and Esoteric Contracts; Structural and Domain Contracts; Foundations Rows 01–08; Numeric Policy; Numeric and Algebraic Policies; Domains; Topology and Domains; Representation; Problem Classes; Hashes and Randomness; Names; Interpreter and Baseline; and in `01-Core` Aggregates, Reduction and Modular Types, Reduction Family, Integers, Matrices, Polynomials and FPS, Template and Debug, Bitset, and Fast I/O | a `###` of Shared Contracts, with its name kept |
| Notes | Ownership; Ownership inside the Folder; Ownership across Folders; Bounded-Flow Ownership; Tree Ownership | Ownership Boundaries |
| Notes | Placement Decisions Recorded; Row Notes; the Handoffs lines of `07`; the parts of a Package Record about what a row has | Row Notes |
| Notes | Verification Rules; Validation Rules; Verification Policy; Evidence Rules; Test Matrix; Test Infrastructure | Testing |
| Notes | Testing and Omissions of `08` | Testing, and a `###` of Left Out |
| Notes | the list of mirrored rows in `08` | `### Mirrored Rows` of Ownership Boundaries |
| Notes | Migration Obligations; Legacy Migration Obligations; Legacy and Migration; Legacy Migration | Legacy Obligations |
| Notes | every section on a sweep, a re-audit, a re-review, omissions, follow-ups, Core-only operations, research decisions, completeness decisions, or what was not adopted; the rest of each Package Record | a `###` of Left Out |
| Sources | Prior Audit, Earlier Source Record, Previous Ledger, and the like | `## Read 2026-09-27 (Inventory Audit)` |
| Sources | the headings of sweeps, re-sweeps, and re-audits in another form | `## Fetched YYYY-MM-DD (<sweep or package>)` |
| Sources | columns File and SHA-256; Source and Local Copy | `Filed Copy` and `SHA-256`; `Source` and `Filed Copy` |
| Sources | columns Title, Pages; Counts; Links; Outcome; Asked Case and Source | `Source`; `Key`; `URL`; `Finding`; `Finding` and `URL` |

A section that fits no line is asked, not forced into one.

## 6. Keeping the Meaning of the Guides

A changed word can change a rule, so the guides come last, one guide for each commit, and the commit holds nothing else.

1. **List the statements first.** Before a guide changes, every rule, condition, exception, number, and decision in it gets a number in a git-ignored file. When the rewrite is done, each number names its new place. None is left without one, and the new text states nothing that has no number.
2. **Keep the strength.** Words such as must, never, only, may, at most, at least, unless, and "or" keep their force. "Must run" does not become "runs", "is" does not become "should", and an "and" does not become an "or".
3. **Never settle an ambiguity silently.** An old sentence may allow two readings. The code, the decision log, or the recorded practice then shows which one counts. If they do not, the user is asked. Every such sentence is listed in the report, with the old and the new wording.
4. **Keep the names.** Section headings stay. Labels that other files cite keep their words, and a change of case changes every citation too (`plan.py impact`).
5. **Compare by script.** A script lists each number, date, code span, citation, and strong word of step 2 whose count differs between the versions. Each difference is explained or undone.
6. **Compare by reading.** An independent agent gets both versions and compares them statement by statement, strength included. It also checks that the list of step 1 is complete.
7. **Test blind.** A second agent gets only the new version. It answers at least 20 questions, and at least three for each section, on conditions, exceptions, and who decides. They are written from the old version before the rewrite. A wrong or unsure answer means that the new text lost something or is unclear. Claude Code loads `01-principles.md` into every agent, so for that guide the agent starts from a session begun after the rewrite.
8. **Show the doubtful ones.** Every rule that a script or an agent flagged, and whose wording is still open to doubt, is shown to the user in both wordings before the guide lands.

The samples show why: the sample of `04-python.md` had turned "must run on CPython 3.10+" into "runs on", and its opening had added a rule. Two readers did not notice, and neither did the first comparison. Both are corrected.

**Size:** `01-principles.md` is loaded in every session, so it does not grow. `03-cpp.md` (45,918 bytes) and `05-testing.md` (43,926, and 47,498 once SUP48 lands) stay below 48 KB, the most that agents may read at once. `09-sources.md` (52,446) is above it already and does not grow. `02-structure.md` takes the new section and stays below 48 KB too.

## 7. What Scripts Read

These formats stay, or the script changes in the same commit with its tester:

- **`duplicates.md`:** `brief.py` and `gaps.py` read the `##` headings with package ids and the columns. `brief.py` also reads the lines of `## Recorded Decisions` that start with `- ` or `|`.
- **`omissions.md` and `duplicates.md`:** `gaps.py` reads both line by line and skips Recorded Decisions, Kept by the Sweep, and Conventions by name. A sub-item must therefore repeat the package or row it is about. `merge_pr.py` reads what a pull request adds to `omissions.md`, and what it adds below `## Recorded Decisions` in every sweep ledger.
- **`backlog.md`:** `grab` and the validator read its tables.
- **Inventories:** `grab`, the validator, and `plan.py` read their tables. `06-site.py` copies the line that starts with `Scope:` to the folder's page, so it stays one line.
- **`04-Graphs/97-Legacy/00-index.md`:** `plan.py` reads the rows that start with `| [` and name a header's stem or `Informs row 12`. `File` stays a link, and `Replaced By` names the header.
- **Folder notes:** `05-extraction.py` and `merge_pr.py` look for a line that says `no Lite form` and names the header and the operation. It stays one line. `06-site.py` turns each folder's notes into a page of the site.
- **Omissions in the folder notes:** `gaps.py` finds those without a user decision by words such as `left out` on the line that names the package. In the new shape these words stand only above the list, so the script reads the items under `**Left Out:**` instead.
- **`/omission-sweep`:** its step Apply writes `## Omission Sweep YYYY-MM-DD` and unlabelled items into the folder notes, and `scan.js` sends agents to the dated lists. Both take the new shape.
- **`09-sources.md`:** the validator and `_22_catalogs/_18_manifest.py` read the columns `Key` and `Kind` of `## Source Keys`.
- **`## Overview`:** `07-checks.py` and `merge_pr.py` take every `Docs/[0-9]*.md` of `01` to `07` with this heading for a header's document. They must skip names that start with `00-`, because `01-Core/Docs/00-renumber.md` gets an Overview. `09-overview.py` compares the terms of that document with those of the header documents.
- **Limits:** `plan.py` reads every `##` and `###` section whose heading holds `Limits` or `Handoffs` in a package's evidence. Each item there names its user decision or an open follow-up. An item that is split in two names it twice.
- **`10-decisions.md`:** `gaps.py` finds an entry by the date in its heading, the file names in its text, and the words "user decision". The entry of SUP53 therefore names every guide, skill, and agent file that it changes.
- **`01-prompts.md`:** `plan.py render` writes the block between its markers.
- **`98-Team Notebook/03-notes.md`:** `01-notebook.py` prints it. It knows only `# `, `## `, `- `, and plain lines, and prints any other Markdown as it stands.
- **`OLD/00-index.md`:** an edit also updates its record in `00-Guidelines/Ledgers/archive-map.json`.
- **`95-Resources/99-sources.json`:** `cited_in` names documents, and each must keep naming the file.

## 8. How It Is Checked

| Check | For | What It Finds |
|---|---|---|
| Validator (`03-consistency.py`) | every document of the six kinds that is off the list `DOCUMENTS_PENDING`, and the root pages | an opening over its limits, a section or column out of order, a paragraph over 100 words, a label in another form |
| Readers | every strict text | what a newcomer does not understand |
| Comparison with the old text | every document | a lost or changed fact |
| Comparison with the code | tool documents and guides | a statement that is no longer true |
| Blind questions | guides | a rule that became unclear (section 6) |
| Tool testers | every changed script | `07-checks.py SUP53` runs them |

- **`DOCUMENTS_PENDING`** works like `LAYOUT_PENDING`. It starts with every document of section 2, and a document leaves it when it is done. The list is deleted when it is empty. The check reuses the sentence counter of `09-overview.py` and gets tests in `20-consistency_tester.py`.
- **Readers** follow the one-pass test (`05-testing.md`, Overview Checks) without its tasks. A reader gets up to 2,000 words, with three planted mistakes. A strict text has at most two readers. The session rewrites what the second one fails and reports it.
- **Comparison:** one independent agent for each batch of about 3,300 words. The other kinds are compared with their old text only.
- **Testers of real documents:** `07-checks.py` starts a tool tester only when a script changed. After each step, `06-site_tester.py`, `08-plan_tester.py`, and `14-search_tester.py` therefore run in full mode too, because they read the real documents.

**What it costs,** measured on the samples: a reader took 90 seconds and about 43,000 tokens for 2,000 words. A comparison that also read the code took six minutes and 213,000 tokens for 3,300 words. The strict texts are about 15,000 words, so two readers for each need about 0.7 million tokens. Tool documents and guides are about 120,000 words, so their comparison may need up to 8 million. The comparison of the other 101,000 words is cheaper but not measured.

## 9. Order of Work

Each step lands on its own, after its checks and `@reviewer`.

1. **Rules and check:**
   - Other Documents goes into `02-structure.md`. Its `paths` get `**/00-index.md`, `00-Guidelines/23-Sweep Ledgers/**`, `00-Guidelines/10-decisions.md`, `00-Guidelines/History/**`, `01-prompts.md`, and `98-Team Notebook/03-notes.md`, and `00-Guidelines/00-index.md` says so. The guides are not among them, because `@researcher` opens one on every run and would load this guide each time.
   - The validator gets its check, and the scripts of section 7 change with their testers.
   - `/tidy`, `/omission-sweep`, `@reviewer`, and `CLAUDE.md` name the new shapes, and `10-decisions.md` gets its entry.
   - The repairs of section 10 to `CONTRIBUTING.md` are made.
2. **Pages and lists.**
3. **Tool and sweep documents,** folder by folder: `97`, `98`, `09`, `01-Core/Docs/00-renumber.md`, the sweep ledgers, `96`, then `13-Plan`.
4. **Folder notes,** one folder at a time.
5. **Records.**
6. **Guides,** one at a time, from the smallest to the largest, and `01-principles.md` last.

A file that another session is editing waits until that work has landed. On 2026-12-26 these are:

- **SUP47:** `10-decisions.md`, `01-prompts.md`, `00-contribution.md`, `00-landing.md`, and `00-plan.md` of `13-Plan/Docs`, `plan.py`, and the skills `tidy` and `omission-sweep`
- **SUP48:** `05-testing.md`, `10-decisions.md`, `96-Local Testing/00-index.md`, `00-parallel.md`, `00-contribution.md`, `00-landing.md`, `00-harness-audit.md`, `00-harness-review.md`, `CLAUDE.md`, `reviewer.md`, `03-consistency.py`, `07-checks.py`, `plan.py`, `gaps.py`, and `merge_pr.py`
- **C28:** `03-cpp.md`, `10-decisions.md`, and `00-plan.md`
- **C04, C23, C26, and Bitset:** `00-notes.md`, `00-sources.md`, and `00-index.md` of `01-Core`, and `backlog.md`

Step 1 therefore starts after SUP47 and SUP48 have landed. Until then SUP53 can rewrite documents that no session edits, by section 4 of this brief: the pages of `09`, `95`, `97`, and `98`, and the documents of `09`, `97`, and `98`. They land after step 1.

SUP51 works on header documents and can run beside SUP53.

## 10. Errors Found Already

Found on 2026-12-26 while the samples were checked, and confirmed in the code:

- **`CONTRIBUTING.md`:** commit `ff969c0` dropped the setup step `python3 '95-Resources/00-sources.py' fetch`. `95-Resources/00-index.md` and the docstring of `00-sources.py` still name it there.
- **`95-Resources/00-index.md`:** it says that only files with fitting terms are committed. The three PDFs by Agner Fog are committed although their terms forbid it (`10-decisions.md`, 2026-11-22: they stay for now). Files `03` to `10` and those of `12` have no author in their names either. `00-sources.py file` cannot record an edition.
- **`96-Local Testing/Docs/00-migration.md`:** Debug Lite exists by now. `grab` no longer counts printing and blank lines. `--check` counts `layout` for the owner too, and so does the validator's search for files without an owner.
- **`10-decisions.md`, 2026-11-16 Leftover Processes:** the click helper no longer carries `CP_REAP_KEEP`, and `/package` no longer runs `/reap` as its last step. As a record it gets a dated note.

## 11. Left Out

- **What was left out, sorted by header:** Left Out stays sorted by sweep. Many items do not say which row they belong to, so sorting them would mean guessing.
- **New oracles:** eight tool documents name no oracle for their tests. SUP53 does not invent them.
- **Docstrings and comments of the tools:** they are code.

## 12. Impact

| Area | Mark |
|---|---|
| Folders `01`–`07` | changed: `Docs/00-notes.md`, `Docs/00-sources.md`, `00-index.md` (Scope only), `01-Core/Docs/00-renumber.md`, and links and citations of moved headings in the header documents |
| `08-Python` | changed: the same three documents |
| `96-Local Testing` | changed: its index and documents, `03-consistency.py`, `07-checks.py`, and the testers `08-plan`, `10-merge`, `20-consistency`, and `21-checks` |
| `09-Contest Testing` | changed: its index and documents |
| `97-Online Testing` | changed: its index and documents |
| `98-Team Notebook` and the site | changed: its index, documents, and contest notes; `06-site.py` only if a page of the site breaks |
| `99-Workspace` | unchanged |
| The plan | changed: `plan.py` only if a format of section 7 changes, SUP53, its index and documents |
| Guides and sweep ledgers | changed: all of them |
| `.claude` | changed: `reviewer.md`, the skills `tidy` and `omission-sweep` with its `scan.js`, `gaps.py`, `merge_pr.py`, and citations of moved headings |
| `.github` | unchanged |
| `95-Resources` | changed: `00-index.md` and the docstring of `00-sources.py` |
| Root documents | changed: `CLAUDE.md` (agents skip the Overview of a tool's document too), `CONTRIBUTING.md` (section 10), `01-prompts.md` |
| Work in flight | the sessions of section 9 land first |
| Other tracked files | changed: `OLD/00-index.md` with its record in `archive-map.json` |
