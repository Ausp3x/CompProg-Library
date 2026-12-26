# Readability Conversion (SUP51)

The brief of SUP51, approved by the user on 2026-12-23. "You" is the user, and "I" is the session that planned it. The rules of section 4 count once SUP51 has landed them in the guides, where they then stand. This file is deleted when SUP51 lands.

The user's review of the first documents changed parts of sections 4 and 9: `00-Guidelines/10-decisions.md`, 2026-12-24 One Read Only. Where they differ, that entry and the guides count.

The approved sample and the scripts of the trial are in the main checkout only, because git ignores them:

- `.claude/finish/SUP51-proto/readability-sample.md` is the sample. In VS Code, open it and press Ctrl+Shift+V.
- The same folder holds the scripts, with a `README.md`.

A worktree does not have these two. `git worktree list` shows the path of the main checkout first.

## 1. The Idea

- **Large headers** get named groups, a sensible order, and more space between functions.
- **Each header's doc** opens with an Overview written for people: what the header does, how to use it, and every function in one table.
- **The rest of each doc** stays dense, but every section gets one fixed shape.
- **Methods too, in large structs.** 15 structs get labels inside. Smaller structs stay as they are.
- **Code only moves.** It never changes.

I tried this on a scratch copy of `006-mst.hpp`. All 7,401 code tokens were still there, and all 9,097 compiled functions were identical.

## 2. Approval

You approved the sample and this plan on 2026-12-23. The sample is the model for all other docs until `006-mst` is converted, which then takes its place. `02-structure.md` names `02-Data Structures/Docs/005-prefix_sum.md` in its place, since git ignores the sample and other checkouts lack it.

## 3. Example: `006-mst.hpp`

| Label | Functions and structs |
|---|---|
| *(above the first label)* | `SpanningForest`, then the helpers that need it |
| SPANNING FORESTS | `kruskal`, `kruskalMaximum`, `primSparse`, `primSparseMaximum`, `primDense`, `boruvka`, `boruvkaMaximum`, `kargerKleinTarjan`, `kargerKleinTarjanMaximum` |
| CONSTRAINED FORESTS | `kruskalComponents`, `kruskalComponentsMaximum`, `kruskalVertexCosts` |
| BOTTLENECK QUERIES | `BottleneckResult`, `KruskalReconstruction`, `ultrametricTree`, `bottleneckMatchingSum` |
| PATH SUMS | `pathMinimumSumAllPairs`, `pathMaximumSumAllPairs`, `pathRangeSumAllPairs`, `pathMaximumSums`, `minimumCompleteGraphWeight` |

In the file, a group starts like this:

```cpp
    return res;}


// --- PATH SUMS ---

// T: O(n + m * log(m + 1)); M: O(n + m)
// D: g undirected; R: sum over connected u < v of the greatest minimum edge of a u-v path, ...
template<typename G = Graph>
lll pathMinimumSumAllPairs(const G &g) { ... }
```

## 4. The Rules

This text goes into the guides. *(judged)* marks what a person or `@reviewer` decides. A script checks the rest.

### 4.1 Order (`03-cpp.md`, Style)

1. At file scope and in detail namespaces, a function stands below everything it calls. This rule wins over the others there. *(judged for templates, where the compiler does not complain)*
2. Functions and structs at file scope stand in groups, one task per group. Groups run from the most basic task to the most specialised. *(judged)*
3. Within a group, a base form comes first and its variants directly after it. A variant is a name that adds a word to the base name, or its inverse or mirror. A variant that its base form calls stands directly above it. *(judged)*
4. A result struct stands above the first function that returns it.
5. A detail block stands directly above the first declaration that uses it. If that declaration opens a group, the block stands above the label.
6. An alias or a deduction guide follows its type.
7. A new function that these rules leave open goes at the end of its group. *(judged)*

### 4.2 Spacing (`03-cpp.md`, Style)

1. Exactly one blank line separates two declarations at file scope or in a detail namespace.
2. No blank line separates overloads of one name, a type from the alias or deduction guide after it, or one-line aliases, constants, variables, and forward declarations that follow each other.
3. A label has two blank lines above it at file scope and one in a struct. It always has one below.

### 4.3 Labels (`03-cpp.md`, Comments)

1. **Shape.** `// --- NAME ---`, alone on its line. The name has one to four words and at most 36 characters. It uses only capitals, digits, spaces, and hyphens. No name repeats in the same file scope or struct.
2. **Name.** It says what the group is for. `OTHER` and `MISCELLANEOUS` are not allowed. *(meaning judged)*
3. **When a file gets labels.** When 8 or more functions and structs at file scope carry a complexity line. Overloads count once.
4. **When a struct gets labels.** When it has 15 or more public member functions. Overloads count once. All operators together count once, `friend` operators included. Helpers and `debugView` do not count.
5. **What stands above the first label.** In a file: detail blocks and the types they need. In a struct: fields, nested types, aliases, constants, and `static_assert`. Everything else public stands under a label.
6. **Group size at file scope.** Two to ten functions and structs. One alone is allowed only when it fits no other group. *(the exception is judged)*
7. **Names in structs.** In this order, leaving out empty ones. *(which method goes where is judged)*
   - `CONSTRUCTION`: fills the object from nothing. Constructors, destructor, copy and move, `static` builders, `build`, `rebuild`, `reserve`, `reset`, `clear`.
   - `ACCESS`: reads or copies out what is stored. `[]`, `size`, `empty`, `begin`, `end`, `forEach`, `values`, `snapshot`.
   - `MUTATION`: changes the stored content. `insert`, `erase`, `extend`, `split`, `join`, `rollback`, `swap`. A method that changes the object and also returns something, such as `pop`, belongs here.
   - `QUERIES`: computes an answer, `()` included. A cache that the caller cannot see is not a change.
   - `OPERATORS`: all other operators, conversions included, then `<<`, `>>`, and `debugView`.
   - `ALGORITHMS`: `friend` functions that are not operators, and `static` functions that build nothing.

   `19-poly.hpp` keeps its exception from `03-cpp.md`: a `static` builder stays with its algorithm family.
8. **More than ten queries.** `QUERIES` is then replaced by task names in the same place, such as `SUBSTRINGS` and `OCCURRENCES`, with two to ten methods each.
9. **Small structs.** A struct below the limit of rule 4 gets no labels, and nobody moves its methods. They already follow the method order in `03-cpp.md`, Style. Helpers stay under `protected:` without a label everywhere.
10. **Lite files.** A Lite file or struct gets labels by its own count. Its order follows the full header either way. A helper stands directly above its first user and is not counted.

### 4.4 Overview (`02-structure.md`)

1. `## Overview` is the first section of every header's doc and is written for people. Nothing stands between the title and the Overview.
2. It has these parts, in this order:
   - **Summary**, without a heading, at most 100 words: what the header does and what it takes. If there is a Lite file, it ends with "Short versions for typing by hand are under Lite Forms." A type from another header links to that header's doc.
   - **Terms**, a short list without a heading, when the header uses words that a beginner may not know. It stands here so that each word is explained before its first use. *(choice judged)*
   - **`### Which One to Use`**, a table with at most ten rows. Only when a reader has to choose among three or more calls. *(need judged)*
   - **`### How to Use It`**, always: the examples.
   - **`### Good to Know`**, at most eight bullets. *(choice judged)*
   - **`### Functions`**, always: the symbols, then the table.
   - **`### Lite Forms`**, when the header has a Lite file: what differs in general, one example of the input, then a table.
   - **`### Copying by Hand`**, always: for people without `grab`. The list is folded.
3. **Which One to Use** has the columns `You Want To`, `Use`, and `Example`.
   - `You Want To` starts with a verb and names the goal, not the algorithm. Words from one problem's story, such as water or wells, do not belong here.
   - `Use` holds the full call, or the two calls it takes.
   - `Example` links to the block that shows it. A header with one group has no such column. The first row is the usual choice.
4. **Examples.**
   - One code block for each group of the function table, under a `####` heading with the group's name. A header with a single group needs no such heading. A labelled struct gets one block for each of its labels.
   - Every name in the function table appears in an example, so a search finds a real call.
   - A block has at most 30 lines of at most 100 characters. A longer group is split into several blocks. The number of blocks has no limit.
   - The blocks continue each other and use tiny inputs. A sentence above the first block says what stays the same, such as "`g` is the same graph throughout". All blocks compile in order inside one function, after the template and the header. An example may include one more header and names it, such as a segment tree for the monoids.
   - A block uses only names from itself, from its own group, and from the first block.
   - **There are two kinds of comments.** A note stands above each step. It starts with what the step does, in full sentences, and covers every line below it. It is one line of at most 100 characters, like the code. A result stands behind its line as `// = 12`, written as `debug` prints it. No other comment stands behind code.
   - All results of a block start in one column, four spaces behind the longest line that has one. The tool aligns them.
   - A result that `debug` prints on several lines stands on one, with a space between the lines. An approximate result is written `// ≈ 0.7071` and checked with a tolerance. A random or timed result is described in the note instead.
5. **Good to Know.** Each bullet starts with a bold topic of one to three words. Then it says what happens and what to do.
   - The order is fixed: first what leads to a crash or a wrong answer, then how to read the results, then the rest. *(judged)*
   - A rule that turns around in some case is shown with a real call, such as `t.componentAt(u, 5)`.
6. **Look of the tables.** Every table in an Overview has the same look and colours, from one shared file. Headings are centred. `Example`, `Lines`, and the time and memory column are centred too, and all other text starts at the left.
   - The group names run up the left side. The groups are the file's labels in Title Case. A file without labels uses its structs, and its free functions form a last group, Functions.
   - A labelled struct gets a table of its own, grouped by its labels. Its public fields stand in the first group. A label whose methods have no row gets no group and no block, such as `OPERATORS` with only `<<`.
   - When a file has two labelled structs, each heading carries the struct's name, such as `#### Affine2: Queries`. Otherwise two headings would share one link.
   - A result struct never forms a group of its own.
   - A table with a single group has no group column. The copy list is grouped by file.
7. **Rows of the function table.** One row for each function or method in the header's inventory row and for each constructor. `Call` is what you would type.
   - Below the call stands the type of its result in the quiet colour, such as `pair<int, int>`. The tool reads it from the header. A constructor and a result struct have none. A fixed sentence above the table explains the line, and what `lng` and `lll` are.
   - Two calls share a row only if every line of `Gives` is true for both, as for `kruskal` and `kruskalMaximum`. Every name is still written in full.
   - A result struct has a row with one line per field. Other fields that callers read have rows below their struct.
   - An alias that callers type has a row beside its type.
   - A type above the first label goes to the group of the first function that uses it.
   - The operators of a struct share a row, and `<<` has none.
   - When two structs have the same methods, such as `Affine2` and `Affine2Approx`, the "Use it" line stands once, on the struct.
8. **`Gives`** has up to five short lines in this order. A line says one thing, has at most 88 characters, and ends without a full stop. *(content judged)*
   - What comes back. The row stands on its own: no "the same", and no pointing at other rows.
   - Facts needed to read it, such as what a special number means.
   - The value when there is no answer, value first: "`nullopt` if there is no such forest".
   - A line that starts with "Use it". It is required when another row gives the same result, and when the function only works on some inputs. It names the reason to pick this one: speed, memory, the kind of graph, or a pattern to build on.
9. **Time and Memory** share the last column: time on top, memory below it in a quieter colour. Both are set like mathematics: O(*n* + *m* log *m*).
   - A script takes them from the complexity line. It leaves out `*` and a small number added inside a logarithm, such as `+ 1`. A case (`for ...`) gets its own line. `as name` is replaced by the bound it stands for. `NA` and the time of a result struct become a dash.
   - The table shows what `S`, `U`, `Q`, and `M` say, but not the letters. The constructor's row has the time to build (`S`) and the memory the struct keeps (`M`). The other rows have their own time (`U` or `Q`) and the extra memory of one call.
   - A method without its own complexity line takes the matching time of its struct, unless the writer enters a smaller one. `size()` is O(1), whatever the other queries cost. The writer also enters its memory, usually O(1). *(judged)*
   - A fixed sentence above the table explains the column.
10. **Symbols and terms.**
   - Symbols stand above the function table and are italic everywhere: "**Symbols:** *n* is the number of vertices, and *m* is the number of edges." A symbol that only one call uses names the call. A symbol is one letter, or a short word such as *out* for the size of the output. It means one thing in the whole Overview. If the header uses a letter twice, the writer picks another one for one of the two. Arguments of a call stand in code, such as `limit`.
   - A term is one bullet: the word in bold, a colon, then what it means in at most four sentences. A small example with numbers may be one of them. No abbreviations, except names in code and those the summary explains.
11. **The Lite table** has the columns `Call`, `What Is Different`, and `Lines`. No cell is empty. Fixed sentences above the table say what `Lines` counts for the rows it has: all the code one call needs, without blank lines. A constructor counts its whole struct.
   - A form with another time or memory bound says so.
   - A function without a Lite form gets a red row only when its full version is too long to type (more than 88 lines). The row names the form to use instead, or says that there is none.
   - One sentence covers the others: it names up to five of them, such as "`f` and `g` are short enough to copy as they are.", and says "All other structs and functions of this header" for more. Without this rule, 31 of the 33 rows for `001-graph` would be red.
12. **Copying by Hand** starts with fixed steps: the template first, how to read the list, and how to write a `..._detail` namespace around what you paste. Then comes the folded list, "Show the List".
   - Each row holds numbered steps in the order of pasting. The function itself is the last step.
   - Pieces from one file and one namespace that follow each other share a step. A new namespace or file starts a new step.
   - A piece that several functions need from another file, such as `Graph`, has its own row with its file. Other rows only say "All of `Graph`". This removes most of the repetition.
   - Behind every piece stand its first and last line, such as `edgeLess` 25–28 or `DSU` 7–65. That includes the shared pieces. "All of `Graph`" has no numbers of its own, because the row of `Graph` has them.
   - A shared piece links its file.
   - A header with a single piece, such as `DSU`, gets one sentence instead of all this.
13. **Voice.** Natural means that a reader understands it the first time. *(judged, except the limits)*
   - No sentence has more than 25 words, and the average is at most 15. No sentence has a semicolon.
   - One idea per sentence. Say what happens, then what to do.
   - Every sentence is true on its own, also for special cases such as a graph with cycles.
   - Use everyday words. Never point at something without naming or linking it.
   - Name the whole with its part: "each leaf of the merge tree is one vertex of `g`", not "its leaves are the vertices".
   - Say what a comparison compares. "Heaviest edge" stands only where Terms or the same sentence says that it means the greatest weight.
   - Keep one word for one idea in the whole Overview. An edge is not "cheapest" in one row and "lightest" in the next.
   - Explain with general words first. A case from a problem may follow after "such as".
   - A list of three or more takes a comma before its "and" or "or". This holds for all text written from now on. Old text gets it when a line is rewritten anyway.
   - Leave out dates, package ids, decisions, tests, measured numbers, and internal helpers.
14. The limits are ceilings, not targets. A small header may need three bullets and one block.
15. The Overview may repeat a contract. If they differ, the Contracts are right, and both are fixed together.
16. **Agents skip the Overview.** They read a header's doc from `## Contracts` on, with `sed -n '/^## Contracts/,$p' <doc>`. They read the Overview only to change, check, or review it. `CLAUDE.md` says so, and the package brief prints the command.

### 4.5 The Rest of the Doc (`02-structure.md`)

The sections run in this order, and each has one shape. Tables here stay plain, but each kind always has the same columns.

| Section | Shape |
|---|---|
| **Contracts** | `### Scope` first. It also names the owner package and links the shared contracts, which stand under the title today. Then rules that hold for the whole header, such as `### Numeric Policy`. Then one `###` for each function family or struct, in the header's order. Last, where they exist: `### Lite Forms` (one item per form), `### Printing` (one item per struct), `### Internals` (the shape the validator already checks), `### Legacy Mapping` (a table `Removed`, `Replacement`). |
| **Feature-to-Test Map** | A line that names the tester and its modes, then a table `Operation`, `Test`, `Oracle`. |
| **Commands and Results** | The latest run only: a line with date, machine, and compilers, then a table `Run`, `Result`, then the commands in one code block, then the coverage lines. A second package's run gets its own `###`. Notes on a conversion or a review go to History. |
| **Benchmarks** | One `###` for each question. In it: a line with date and conditions, a table, and a line that starts with **Conclusion:**. These tables choose their own columns. |
| **Sources** | A table `Source`, `Use`. |
| **Limits and Handoffs** | Bullets, one open point each, or the word `None.` |
| **Aliases** | One line of search words. |
| **History** | Bullets that start with their date, oldest first. |

1. **The heading** of a family or struct lists its names, separated by commas. Any other heading holds rules for the whole header and stands before them. The four that the table above puts last are the exception.
2. **The text** below it is a list. Each item starts with one of these bold words, in this order. Only those that apply appear.
   - What it does: **Input**, **Result**, **Fields**, **Methods**, **No Answer**, **Changes**, **Valid Until**, **Cost**.
   - Why it is right: **Algorithm**, **Why It Works**, **Uses**, **Left Out**.
   - **Methods** holds one item per method, which starts with its call. Any other bold word may also hold one item per method.
   - **Valid Until** says when a view, an iterator, or a built state stops being usable.
3. A paragraph or list item has at most 100 words. A longer one becomes a list. Aliases and History are exempt.
4. Every fact stays. Sentences may be split and moved, and the words around them may change.
5. What a tool reads stays exactly as it is, such as `Coverage run`, `Machine code`, and `### Optimization Candidates`.

The last part of the sample shows a struct and a function family in this shape.

### 4.6 Sentences These Rules Replace

| File | Today | Change |
|---|---|---|
| `03-cpp.md`, Comments | "a header holds no other comment" | The label joins the list of allowed shapes. |
| `03-cpp.md`, Comments | a comment must stand "directly above its declaration" | Labels are the exception. |
| `03-cpp.md`, Comments, Conversion | comments and layout, access labels, printing, Contracts | Order, spacing, and labels follow the access labels. The Overview follows the Contracts. So later packages do this work too. |
| `03-cpp.md`, Comments and Style | a conversion shows "the unchanged token sequence" | A reorder shows unchanged blocks and machine code instead. |
| `03-cpp.md`, Style | "one blank line between groups" of methods | A labelled struct has its label there. |
| `03-cpp.md`, Lite Forms | 88 lines "as `grab` prints it" | Blank lines are not counted. |
| `03-cpp.md`, Comments | Contracts have "one subsection per struct or free function" | One per struct or function family. |
| `04-python.md`, Layout and Comments | "one between groups and between top-level definitions" | A module takes the same rules, with `# --- NAME ---`. |
| `05-testing.md`, Coverage | a Lite form "keeps the coverage stage" | A Lite form that only moved keeps its earlier coverage result. |
| `02-structure.md`, Names | "Documents are written for a human reader" | In a header's doc, that holds for the Overview. The rest may be dense, but a person can still follow it, and it still states each fact once. |
| `02-structure.md`, Names | no rule on commas | Lists take the Oxford comma in every document. |
| `02-structure.md`, Names | the list of what a header's doc contains | The Overview and the shapes of 4.5 join it. |
| `07-notebook.md` | A site page has its own Operations and Complexity lists. | The Overview takes their place. |

## 5. How It Is Checked

| Check | What it proves | Where it runs |
|---|---|---|
| Block check, new | The same blocks are there, with the same code. | `07-checks.py`, new stage `moved` |
| Machine code check, exists already as `06-compare.py same` | Every function compiles to the same machine code in every build of the header's tester. | the same stage |
| Example check, new | Every example runs, and each result is what `debug` prints. | `07-checks.py`, new stage `overview` |
| Copy check, new | The pieces of each row in Copying by Hand, pasted in that order, compile with a real call. The calls come from the probes that `05-extraction.py` already has. | the same stage |
| Stale text check, new | It lists the rows whose code or contract comment changed since the text was written. The session confirms or rewrites each one. | the same stage |
| Layout check, new | Order that a script can see, spacing, labels, counts, and group size | the validator |
| Doc check, new | Overview: parts, limits, and tables equal to what the tool writes. Reference: section order, columns, and bold words. | the validator |
| Nothing lost, new | Every number, code name, date, and link of the old doc is still in the new one, as often as before. Only the part from `## Contracts` on counts, because the Overview repeats many names. Line numbers that a script updates and line counts of Lite forms are exempt. Anything else missing is listed, and each entry needs a reason. | once per doc, in SUP51 only |
| One-pass test, new | A reader who has never seen the header understands every sentence and row at first sight. Described below. | for every new or rewritten Overview |
| Quick gate, exists already | The moved headers still work everywhere, and every Lite form still fits. Described below. | once per folder, before it lands |
| `@reviewer` | The groups make sense, the prose reads well, and no fact was lost. | as today |

The validator runs after edits, at every commit, and on GitHub. `/package`, `/finish`, and `/merge-pr` run the two new stages.

**A new tool writes the tables.** `96-Local Testing/09-overview.py` takes the order, groups, and bounds from the header, and the line counts and copy lists from `grab`. It also aligns the results in the examples. A person writes the calls, the text cells, the symbols, and which struct bound applies. The tool checks every name against the header.

The doc holds the only copy of these cells. `09-overview.py text <doc>` prints them as plain lines, and `write` puts them back as a table. So nobody types HTML. `new <header>` starts an Overview with all sections and rows, for whoever writes the next header.

**Line numbers stay right.** Every edit of a header can shift them, also in the docs of other headers. `001-graph.hpp` alone is included by 27 headers.

- One command rewrites the numbers in all docs at once.
- The validator refuses a doc with an old number, also on GitHub. It finds the first and last line of a piece with its own parser, because GitHub has no `libclang` for `grab`. Which pieces a list needs is checked by the stage `overview`.
- `/finish` and `/merge-pr` run the command after every rebase, because a clean rebase can shift lines too. If a copy list has a conflict, either side is fine, since the command writes it again.

**The one-pass test.** It is the measure for "natural": one pass, understood at once. A script, `09-overview.py read`, shows the Overview to a new agent in small parts.

1. The next part appears only after the agent has said, in its own words, what every sentence, row, and note of the last part means.
2. It marks each item CLEAR or STUMBLED. STUMBLED means that it stopped, read again, guessed, or met a word that nothing had explained yet. It names the words that stopped it.
3. **Three mistakes are planted** in its copy: an unknown word, a missing "of what", and a contradiction. If the reader calls one of them CLEAR, it was not careful, and its result does not count. The same holds if it opened any other file.
4. The session compares every meaning with the header. A wrong meaning fails, even if it was marked CLEAR.
5. The agent then solves about ten tasks with the page open, as in a contest. Four of them are short programs on new inputs, and a script checks what they print.
6. A doc passes when no meaning is wrong, no item is STUMBLED, and every task is right.
7. **At most two readers per doc.** If the first reader fails nothing, there is no second one. Otherwise the session rewrites each failed item, and a second new agent gets the page up to the last changed item. It explains only the items that changed.
8. There is no third reader. The session rewrites whatever the second one fails, and the folder's report shows you the old and the new wording. Nothing waits for that.
9. A reader whose result does not count is replaced once. If the replacement does not count either, the report says so.
10. When a later package changes only some items of an Overview, one reader explains those items, and that is all.

**The agents.** Every reader is a new `general-purpose` agent on Opus 5.6 that knows nothing of this conversation. Up to three run at once.

**The trial on the sample:**

| Reader | Test | Understood at first sight | Tasks |
|---|---|---|---|
| 1 | without planted mistakes | 89 of 99 items | 12 of 12 calls right |
| 2 | with three planted mistakes, all found | 98 of 99 real items | 6 of 6 calls right, and all 4 programs compiled at once and printed the right numbers |
| 3 | the last failed row, with only two other parts of the page | 36 of 40 items, and the new words of that row were clear | |

Both full readers explained every item correctly that they had marked CLEAR. The third reader stumbled twice only because parts of the page were missing, so later rounds now show the page up to the changed item. Its two real stumbles were "for the maximum" and what `Lines` counts. Both are reworded, but no reader has seen the new wording yet. `006-mst` takes the whole test again when its folder is converted. A first reader costs about 50,000 tokens, and a second one about 36,000. The 69 docs therefore need between 3.5 and 6 million tokens.

**Tests.** Your testing rules already let a pure move skip new test and coverage runs when the machine code is identical. If it differs anywhere, the header goes back to its old order until the cause is found. So SUP51 repeats no test, coverage, or benchmark run for a header that only moved. This is shown for `006-mst` so far, and the stage `moved` shows it for each other header.

**The quick gate.** Once per folder, before it lands, two things run:

- `01-run.py --mode quick`: the quick tests of every folder, then the integration build and the validator.
- `05-extraction.py ops` and `lite --check` for each moved header. They count the lines of every Lite form. The validator does not.

The machine code check looks only at a header's own tester. The quick tests also cover the other headers that include it, such as the 27 that include `001-graph.hpp`. If one fails, the folder does not land until the cause is found.

**The list you asked for.** The validator gets `LAYOUT_PENDING`. On the first day it holds every header whose comments are converted, so nothing fails at once. A header leaves the list when it is done, and every converted header off the list must pass. `08-migration.py` shows what is left and who owns it. A header on the list never stops its package from being verified, because SUP51 converts it. The list is deleted when it is empty.

Never on the list and never checked for layout: the template, both debug headers, and the `998-basic` and `999-all` files. They hold no groups of functions.

## 6. Files That Change

| File | Change |
|---|---|
| `96-Local Testing/09-overview.py`, new | writes and checks the Overview tables, and runs the examples and the copy lists |
| `98-Team Notebook/07-overview.css`, new | the one look of all Overview tables, for the site and VS Code |
| `03-consistency.py` | layout check, doc check, `LAYOUT_PENDING`, labels allowed, links inside HTML tables checked |
| `07-checks.py`, `merge_pr.py` | the stages `moved` and `overview`. An identical move skips tests and coverage. |
| `06-compare.py` | the block check. The machine code check also records Lite files. |
| `plan.py`, `gaps.py` | The brief prints the command that skips the Overview. A moved Lite file keeps its earlier coverage result. `verified` waits for the headers that the package converts itself. |
| `25-overview_tester.py`, new | the tests of the new tool, in `96-Local Testing/00-Tools`. The indexes of `96-Local Testing` and `98-Team Notebook` list the new files. |
| `08-migration.py` | shows layout work by owner |
| `10-grab.py`, `05-extraction.py` | labels left out of printed code, blank lines not counted |
| `06-site.py` | The theme changes from cyan to the sunset colours. The Overview comes first and replaces the Operations and Complexity lists on that page. Each page shows a ready-to-paste `grab` command. Links inside HTML tables and to a heading after a folded list have to work. The source block shows line numbers, so the copy list can be used there. The search words of the doc go on the page, so that a search for "MST" finds it. A folder page shows the first sentence of each summary. Nested bullets have to stay nested: the site shows those of 59 docs flat today. |
| `01-notebook.py` | prints at most one blank line in a row. Labels stay, because they help on paper too. |
| `.vscode/settings.json` | labels in the minimap, table look in the preview |
| `reviewer.md`, and the `tidy`, `package`, `finish`, and `merge-pr` skills | the new shape and stages |
| `CLAUDE.md`, `README.md` | Agents start at `## Contracts`. People find a header's use in its Overview. |
| Guides `02`, `03`, `04`, `05`, `07`, `08`, and `10` | the rules of section 4, the checks, the site page, and the decision log |

Each tool change gets a test in that tool's own tester, and the tool's own document is updated. SUP51 records its results in `96-Local Testing/Docs/00-layout.md`.

## 7. Scope

### One Conversion

From the day the rules land, "converted" has one meaning. Every header gets all steps in one visit: comments, access labels, order, group labels, spacing, printing, Lite forms, the Overview, and the shape of its doc. `08-migration.py` shows for each header which steps are left and who does them. No package does half of it any more.

| Headers | Number | Still missing | Who converts them |
|---|---|---|---|
| Verified packages, comments done | 84 | order, labels, spacing, Overview, doc shape | SUP51 |
| Packages in progress, header finished | 28 | the same steps | SUP51 |
| Core full | 11 | everything for 10, the new steps for `07-modint` | SUP36, once the rules have landed |
| Verified packages, comments not done | 17 | everything | their own follow-ups |
| Packages in progress, header not finished | 81 | everything | their own package |

The last two groups wait on purpose. Their headers still change, so converting them now would mean doing it twice.

### The 112 Headers of SUP51

This is the same scope as SUP35's. It has 43 Lite files, and 69 docs with about 263,600 words. 36 files and 15 structs get labels. The list is made again on the day SUP51 starts. L marks a Lite file.

**84 headers of 28 verified packages**, with or without follow-ups.

C16: 08. DS01: 001 002 003 003L 004. DS02: 005 005L 006 007 007L 008. DS11: 021 021L 022 022L. DS23: 018 018L. DS26: 030. DS28: 032 032L. DS31: 035. GE01: 001 001L 002 002L 003 003L 004 004L. GE02: 005 005L 007 007L 008 008L. GE23: 009 009L. GE24: 016 016L. GE44: 054 054L. GR01: 001 001L 002 002L 003 003L 004. GR02: 005 005L 006 006L. GR03: 007 007L 008 008L 009 009L 010 010L. MA01: 001 003. MI01: 001 002. MI02: 004. MI17: 014. ST01: 002. ST02: 004 004L 005. ST04: 010 010L. ST06: 012. ST07: 013 013L 014 014L 015. ST19: 009. ST21: 021 021L. ST23: 029 029L.

**28 finished headers of 14 packages in progress.** Their comments are converted already: DS03, DS05, DS13, DS25, GE03, GE05, GR06, GR13, MI32, MI34, ST03, ST05, ST08, and ST09. `LAYOUT_PENDING` is therefore empty when SUP51 ends.

**The 17 headers with follow-ups.** C05: 10. C12: 20. GE02: 006. GR26: 011. MA01: 002. MA02: 004 005 006. MA06: 013. MI02: 006 007 059 060. MI15: 012. MI16: 013. ST01: 001. ST02: 003.

**Handled elsewhere:**
- **Core full headers** run on Fable, in SUP36.
- **`02-debug`** and `02-debug_lite` keep their layout. Nearly all of it sits inside one `#ifdef`, and the contest template is generated from it. Their docs still get an Overview, and so does the doc of `01-template`. That work is one follow-up on C01.
- **Python.** No module exists yet, so each one follows the rules from its first day.

### What SUP51 Fixes on the Way

SUP51 makes the library easier to read. It does not look for bugs, but it reads every line of 112 headers and will find some. What happens then depends on one question: does the fix change the compiled code?

| Found | What SUP51 does | New tests |
|---|---|---|
| Something SUP35 missed in the comments, or a wrong or unclear sentence in a doc | fixes it in the same visit | none, the machine code is the same |
| A wrong answer or undefined behavior | fixes it at once, in a commit of its own after the move is proven | that header's tests, with a case that failed before |
| Any other change to code, however small | files a follow-up on the package that owns the header | none |

- The second row is the only one that costs test time. A move and a fix never share a commit, because the move could then no longer be proven.
- If a contract and the code disagree, the code is run first. The wrong one of the two is fixed, by the table above.
- A fix that needs more than one header, or changes a contract, is shown to you before it is made.
- The report of each folder lists what was fixed and what was filed.

## 8. Order of Work

You agreed to land the rules before SUP36. On 2026-12-23 you replaced the five pilots and the stop after them, which stood here before. SUP51 now runs in these steps:

1. **SUP35 lands.** SUP42 and DS05 change some of the same files, so they land first too, or SUP51 rebases onto them.
2. **The rules, the tools, and the checks**, with their tests. The new tool must write the same tables as the approved sample of `006-mst`, apart from what SUP35 changed there. The site's tester, which fails with the installed Markdown version (SUP08, follow-ups 2 to 4), is fixed before the site changes.
3. **Four pilots in `02-Data Structures`**, converted completely, with the one-pass test: `001-dsu`, `005-prefix_sum`, `007-ordered_set`, and `008-monotone_stack`. What they show about the tools and the rules is fixed before the next header. `006-mst` is not a pilot any more. It is converted with its folder.
4. **The rest of SUP51's headers in `02-Data Structures`**, one at a time. `000-monoids` and `012-lazysegmenttree` belong to them once DS05 has landed.
5. **Review and quick gate.** If nothing is open, everything lands together. If a check or a finding is still open, or if a rule needs a real change and not only a clearer wording, the work is committed to the branch and waits for you.
6. **Folder by folder, `03` to `07`, then `08-modintmini`.** For each folder: convert, check, review, land. SUP36 can run beside this, because it works on other headers, each in its own worktree. It gives the Core full headers everything in one visit.

SUP51 stays in progress until the last folder has landed.

Before a folder starts, open work on its headers lands. For the later folders that is GR26, MA01, MI01, and GE01. The random seed follow-up of ST02 changes two headers of `07-Strings` and is best done before that folder. C03 comes before SUP36. SUP48 splits slow testers. It saves time if it lands before step 6, but nothing waits for it. Of `03-Geometry`, the eight headers that no pull request holds land first, and `001` to `004` follow once pull request 10 (GE01) has landed (user decision 2026-12-26).

**What can run in parallel.** Readers need no processor time. Only the machine code check, the examples, and the copy lists compile, and those wait in the shared memory queue.

**After SUP51:** SUP04 (the notebook) and SUP09 to SUP15 (the site articles). Each article stands on the same page as an Overview and should not repeat it.

**Converting one header:**
- Move and space its blocks. Where the order rules leave a choice, today's order stays.
- Some things never move: data members, code inside functions, the parts of an `#if` block, and file-scope variables relative to each other. Helper blocks are never merged or split, and no forward declaration is added.
- Write the Overview, and let the tool write its tables.
- Bring the rest of the doc into the shapes of 4.5, then run the "nothing lost" check. This is the largest part of the work.
- A script updates the line numbers that the doc quotes, and the links from other files to a heading that changed.

It runs on Opus 5.6 at effort high, in its own worktree.

## 9. Decisions

**Yours (user decisions 2026-12-23):**
- Both exceptions: rules may change during the freeze, and verified headers may be reopened for this work.
- Labels in capitals, up to 36 characters. Bullet lists up to eight. `Gives` starts with a capital and has up to 88 characters.
- SUP35 first, then SUP51's rules, tools, and pilot headers, then SUP36. Packages that are not verified convert their own unfinished headers.
- Blank lines do not count toward the 88 lines of a Lite form. Every Lite form that exists today stays.
- Lite forms belong in the Overview. All Overview tables share one look: the first style, without the blue border, in sunset colours, with centred headings.
- Which One to Use, the notes in examples, Good to Know, `Gives`, and the copy list each follow one fixed form. Reference tables stay plain but consistent.
- Your earlier DS05 answer is replaced. You told it that headers hold no group names.
- On the site, the Overview replaces two lists. That includes the Complexity list you asked for on 2026-10-25.
- The `grab` command goes on the site, not in the docs.
- Lists take the Oxford comma.
- The function table shows memory too, and the copy list shows line numbers for every piece, shared ones included.
- SUP51 has the same scope as SUP35, so it also takes the 28 finished headers of packages in progress.
- The whole site changes from cyan to the sunset colours. The printed notebook keeps its cyan.
- The tables take colour version 1, with the gradient band.
- A note in an example is one line with a length limit, like a comment in the code.
- Docs may get longer. Agents skip the Overview and start at Contracts.
- The one-pass test decides whether a text is natural: one pass, understood at once. All 69 docs take it in full.
- The function table shows the type of each result.
- At most two readers per doc.
- The quick gate runs once per folder, although the machine code is proven identical.
- SUP51 moves code and organizes docs. What else it finds becomes a follow-up, unless it is critical.

**Mine, for you to check:**
- **Comment and doc slips are fixed on the spot.** You asked for follow-ups unless something is critical. A slip in a comment or a doc needs no test, so filing it would cost more than fixing it.
- **The inventory does not change.** Each folder's `00-index.md` has one table row per header, which lists its operations and its status. I called these "index rows" before. The order inside such a row decides which function a Lite form starts with, so I leave it alone.
- **Tables are HTML in the file.** Markdown tables cannot span rows. The cost is that the raw text of these tables is harder to read. That is why a tool writes them.
- **Italic letters instead of LaTeX.** VS Code does not render LaTeX inside such a table. Italics look nearly the same and work everywhere.
- **A mirror shares a row with its base form**, because one text is true for both. Overloads with different meanings get their own rows.
- **`minimumCompleteGraphWeight` moves to Path Sums.** It had a group of its own before. It is computed from a path sum, and a single tall row looked odd.
- **Time and memory share one column.** A fourth column squeezed the text so much that most rows doubled in height.
- **No `S`, `U`, `Q`, `M` letters in the table.** Their content is all there, but a reader would have to learn the letters first.
- **The copy list is folded.** It is the longest part, and few people need it.
- **Docs get longer.** The sample's Overview is about 38 KB, and most of that is table code. The hook refuses to load files over 48 KB whole, and more docs will pass that size. That is why agents start at `## Contracts`.
- **Five pilot headers instead of three.** The review showed that a header with two large structs, and one with a single small struct, need rules of their own. You replaced this on 2026-12-23 with the four pilots of section 8.
- **SUP44's document tidy skips these 69 docs.** SUP51 already goes through every sentence of them.

## 10. Left Out

You agreed to all three on 2026-12-23.

- **Moving helpers next to their group** by splitting a detail block. That adds code.
- **A leading `assert` on its own line.** It makes the code you print and type longer.
- **Testers, tool scripts, and judge solutions.** Nobody browses them for functions.

## 11. Impact

| Area | Mark |
|---|---|
| Folders 01–07 | changed: the headers and docs of section 7. Inventories stay the same. |
| `08-Python` | unchanged: no module exists yet |
| `96-Local Testing` | changed: the tools of section 6, with their testers and documents |
| `09-Contest Testing` | changed: `10-grab.py` |
| `97-Online Testing` | unchanged |
| `98-Team Notebook` and the site | changed: `01-notebook.py`, `06-site.py`, `07-overview.css`, `00-index.md`, and `Docs/00-site.md` |
| `99-Workspace` | unchanged, `template.cpp` included |
| The plan | changed: `plan.py`, SUP51 with this file, and follow-ups on SUP36, SUP44, and C01 |
| Guides and sweep ledgers | changed: guides `02`, `03`, `04`, `05`, `07`, `08`, and `10` |
| `.claude` | changed: `gaps.py`, `merge_pr.py`, `reviewer.md`, and the `tidy`, `package`, `finish`, and `merge-pr` skills |
| `.github`, `95-Resources` | unchanged |
| Root documents | changed: `CLAUDE.md` (agents skip the Overview), `README.md` (where people find how to use a header), and the plan block of `01-prompts.md`, which `plan.py` writes |
| Work in flight | the packages of section 8 land first |
| Other tracked files | changed: `.vscode/settings.json` |
