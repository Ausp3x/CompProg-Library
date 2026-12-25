# Resources

This folder holds books and notes about algorithms that you can read offline. Open only the book, chapter, or page you need. The code printed in them has not been tested here. The folder is also where the maintainer keeps the papers and web pages that the library's documents cite. The rules for writing library code are in the [guidelines](../00-Guidelines/00-index.md).

## What Is Here

- **Books and notes:** the files and folders `01` to `12`, listed under [Books and Notes](#books-and-notes).
- **`13-Papers` and `14-Web Pages`:** the cited papers and web pages. Your clone does not contain them, because Git ignores both folders.
- **`00-Inbox`:** files that a person downloads by hand. Claude, the AI assistant that works on this library, asks its user for a file when it cannot open the source itself. The user then puts the file here. Git ignores this folder too.
- **[`99-sources.json`](99-sources.json):** the list of sources. Each entry gives the title, the web page of the source, the date of the download, and a checksum (SHA-256). Entries for books and notes also give the edition. Entries for papers and web pages name the documents that cite them. Books and notes that the maintainer provided have no entry.

A few of the papers and web pages can be downloaded with one command. Run it in the main folder of your clone:

```bash
python3 '95-Resources/00-sources.py' fetch
```

The command compares each download with its checksum and lists those that failed. It also names the files that it cannot download, because their entry has no `download_url`. The maintainer keeps private copies of them. To read one, open the `source_page` that its entry gives.

## Books and Notes

| Book or Notes | Useful For | Source |
|---|---|---|
| [Competitive Programmer's Handbook, Antti Laaksonen](<01-competitive_programmers_handbook-laaksonen.pdf>) | Contest algorithms in general | provided by the maintainer |
| [Algorithms, Jeff Erickson](<02-algorithms-erickson.pdf>) | Proofs, dynamic programming, graph algorithms, flows, and NP-hardness | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Open Data Structures (C++), Pat Morin](<03-open_data_structures-cpp.pdf>) | Data structures, how to choose between two ways to build one, and amortized analysis | [project page](https://opendatastructures.org/) |
| [Mathematics for Computer Science, Lehman, Leighton, and Meyer](<04-mathematics_for_computer_science.pdf>) | Proofs, counting, number theory, graphs, and probability | [course page](https://courses.csail.mit.edu/6.042/spring18/) |
| [Modern Computer Arithmetic, Brent and Zimmermann](<05-modern_computer_arithmetic.pdf>) | Multiplication and division of big integers, gcd, roots, and numerical arithmetic | [author's page](https://members.loria.fr/PZimmermann/mca/pub226.html) |
| [KACTL, the team notebook of KTH](<06-kactl.pdf>) | Short code for contests. A team notebook is the printed code that a team takes to a contest, and this one shows how to choose and lay it out. | [project page](https://github.com/kth-competitive-programming/kactl) |
| [Team notebook of Stanford, 2015–16](<07-stanford_notebook.pdf>) | More contest code, and another example of a notebook. It is older. | [project page](https://github.com/jaehyunp/stanfordacm) |
| [Optimizing software in C++, Agner Fog](<08-optimizing_cpp.pdf>) | Making C++ faster with the compiler, the cache, and vector instructions, which work on several numbers at once. In this library, only the fast number types and other types in the folder `01-Core` use such instructions. | [author's page](https://www.agner.org/optimize/) |
| [CPU microarchitecture, Agner Fog](<09-microarchitecture.pdf>) | How processors work inside: pipeline, caches, and execution ports. It is used to speed up `01-Core`. | [author's page](https://www.agner.org/optimize/) |
| [Instruction tables, Agner Fog](<10-instruction_tables.pdf>) | How long each processor instruction takes, how many can finish per clock cycle, and into how many smaller steps (micro-operations) the processor splits it. The numbers hold only for the processors measured. | [author's page](https://www.agner.org/optimize/) |
| [NOI.PH lecture notes](<11-NOI.PH Notes>) | Lecture notes on contest algorithms, in 29 files. The first two are about C++. | provided by the maintainer |
| [Fast Fourier Transforms, Jeff Erickson](<12-Advanced Notes/01-fft.pdf>) | How the FFT works, and what it is used for | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Advanced Dynamic Programming, Jeff Erickson](<12-Advanced Notes/02-advanced_dp.pdf>) | Faster dynamic programming, and what each optimization assumes | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Matroids, Jeff Erickson](<12-Advanced Notes/03-matroids.pdf>) | Why some greedy algorithms are correct. It explains the theory from the start, with independence systems and exchange properties. | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Minimum-Cost Flows, Jeff Erickson](<12-Advanced Notes/04-min_cost_flow.pdf>) | The basics of minimum-cost circulations and flows | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Linear Programming, Jeff Erickson](<12-Advanced Notes/05-linear_programming.pdf>) | Writing a problem as a linear program, its geometry, and duality | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |
| [Linear Programming Algorithms, Jeff Erickson](<12-Advanced Notes/06-simplex.pdf>) | The simplex algorithm, and ideas behind other algorithms for linear programs | [author's page](https://jeffe.cs.illinois.edu/teaching/algorithms/) |

To read online: [Algorithms for Modern Hardware](https://en.algorithmica.org/hpc/) by Sergey Slotin is about writing fast programs. [Robust geometric predicates](https://www.cs.cmu.edu/~quake/robust.html) by Jonathan Richard Shewchuk is about geometry tests that rounding errors cannot make wrong.

The [research guide](../00-Guidelines/09-sources.md) lists the judges, libraries, notebooks, and other references that are searched for missing functions. Some of them are not in English. The guide also names the sources that are not used.

When the library was planned, many more sources were searched. An [audit](../00-Guidelines/History/2026-09-27-inventory-audit.md) describes that search. Its [list of sources](../00-Guidelines/Ledgers/research-sources.json) includes algebra systems, geometry and graph toolkits, succinct data structures, contest libraries, and research papers. It says which sources were read in detail, and in which ones only the names of functions were looked at.

Of these sources, only the contest libraries can be the reason to add a function. The others help with algorithms and correctness. The [principles](../00-Guidelines/01-principles.md) say so under Completeness.

## Adding a File

1. **Check that you may use it.** Download it only from its publisher, its author, or another source you are entitled to use. Read its terms before you adapt or share it.
2. **Choose the copy.** Prefer the author's or the project's own download. Keep one edition, and do not change its contents or its notices.
3. **Name it** by the patterns under [Names](#names).
4. **File it** as soon as a document cites it, with the command below. A new paper, report, or book goes into `13-Papers`, and a saved web page into `14-Web Pages`. The command puts nothing into `01` to `12`. It moves the file and adds its entry to `99-sources.json`. If the source has an edition, add that to the entry by hand.
5. **Cite it** by its place in these two folders, never by its place in `00-Inbox`.

```bash
python3 '95-Resources/00-sources.py' file <file> '<folder>/<name>' --title <title> --url <address> --cited-in <document>
```

For `<document>`, give the path of the document that cites the file, from the main folder and without a line number, such as `04-Graphs/Docs/007-lca.md`. If several documents cite the file, repeat `--cited-in` for each. Every document given there must name the file.

**Exception to step 4:** a search for missing functions may read hundreds of problem statements. A statement is filed only if it is the reason why a function is in the library or planned. Documents cite the others by judge, problem id, and address.

## Names

In these patterns, `NN` is a number with two digits, and `NNN` one with three. Names are lowercase, with `_` between words.

- **`13-Papers`:** `NNN-short_title-author_year`, with the surname of the first author.
- **`14-Web Pages`:** `NNN-website_page-short_title`, where `page` is the website's own number or name for the page. For example, `007-codeforces_blog_83467-queue_like_undoing.pdf` is blog 83467 of Codeforces.
- **Books `01` to `10` and the notes in `12`:** `NN-short_title-author_year`. The files that were here from the start have no year, and most of them have no author.
- **Notes in `11`:** `NN`, then the original title as it was.

In `13-Papers` and `14-Web Pages`, the number tells the order in which files were asked for. Web pages that were asked for together share a number.

## What May Be Public

This repository is public. A file goes into it only when its terms allow anyone to share it. Any other file, such as a paper behind a paywall or a book from a library, stays on your computer. Put it into `13-Papers` or `14-Web Pages`, because Git ignores everything there.

**Exception for now:** the three PDFs by Agner Fog are still in this repository. Their terms allow you to study a copy, but not to publish one.

**Warning:** never commit, upload, or share a file that Git ignores here. The one exception is the maintainer's private backup.

## Details

These are the rules of [`00-sources.py`](00-sources.py), and of the sessions of Claude that use it.

### Storage

- **Private Backup:** every file here but those in `00-Inbox`, committed or not, is backed up in the maintainer's private repository CompProg Library Sources (`https://github.com/Ausp3x/CompProg-Library-Sources`). It is a second git history over this folder, which `00-sources.py` keeps in `.git/sources`. `init` creates it once per clone and restores the files this clone lacks. `status` lists what is not saved yet, `commit` saves it, and the user pushes.
- **When to Save:** a change that adds or replaces a resource updates the backup in the same session. `/finish` runs `commit` for the maintainer. Anyone who adds a resource outside `/finish` runs it by hand.
- **Worktrees:** `/finish` also runs `commit` from a worktree, whose git-ignored sources it first copies to the main checkout. The `00-Inbox`, `13-Papers`, and `14-Web Pages` of a linked worktree are links to those of the main checkout, made at session start by `.claude/hooks/resume.py` (user decision 2026-11-26). So only a local-only file elsewhere is copied.
- **Contributor's Setup:** it runs `fetch` once for the files with a download URL ([CONTRIBUTING.md](../CONTRIBUTING.md)). `fetch` needs no private history, and it names the local-only entries without a URL instead of failing on them.
- **Download URL:** a `download_url` names content that cannot change. For a GitHub file that is a commit SHA or `refs/tags/<tag>`, never a branch, which `file` refuses and `check` reports. A live page or an API response gets none and stays local-only with its `source_page` (user decision 2026-12-22).
- **Contributor's Sources:** a contributor commits only the entry (title, `download_url`, SHA-256, `committed: false`). `/merge-pr` runs `fetch`, which downloads each missing file and checks its SHA-256, before `commit`.
- **Failed Downloads:** a file that fails, or that has no `download_url`, goes through these steps (user decision 2026-12-24):
  1. It is tried from its `source_page`.
  2. A page whose bytes change with every download is filed as a fresh copy, checked against what the entry describes, with its own SHA-256 and a note.
  3. Only what still fails is asked of the user through `00-Inbox/`. The next `fetch` takes the file with the entry's SHA-256 from there.

### Inbox

- **One Folder:** `00-Inbox/` is one folder for every session, the main checkout's (user decision 2026-11-26).
- **Requests:** it receives only files that a session asks the user for because it could not open them. The question names the folder's absolute path. The session appends one line per request to `00-Inbox/00-requests.md`: `- YYYY-MM-DD | package or batch | title | URL | file name`.
- **Own Files Only:** a session takes only the files it requested, and downloads into its scratchpad, never into `00-Inbox/`.

### Filing

- **Start of the Numbers:** the files that were here from the start date from 2026-09-27. The numbers in `13-Papers` and `14-Web Pages` start on 2026-11-22.
- **When:** every source file the work reads is filed when it is first cited, whether the user placed it or the session downloaded it. That holds in any checkout, with or without a skill (user decision 2026-11-27).
- **What `file` Does:** it moves the file into `13-Papers` or `14-Web Pages`, adds its entry, and deletes its request line. For the maintainer it also commits the file to the private repository at once.
- **Statements Not Filed:** the exception for a research pass over many statements (restructure R3) is a user decision of 2026-12-12. The cache of the statements it does not file stays git-ignored on the maintainer's machine.
- **`cited_in`:** an entry lists the citing documents by their paths from the repository root, without line numbers, which drift (user decision 2026-11-27).
- **Validator:** `03-consistency.py` rejects a citation of an inbox file. It also rejects an entry whose `cited_in` names a missing document, or one that no longer names the file.
- **Before Landing:** `/package` and `/finish` land nothing while `00-sources.py check`, the Sources section of their facts, lists any of these:
  - a citation or an entry that the validator rejects;
  - an inbox file placed for the work, or one without a request line;
  - a copy of a filed file;
  - a filed file without an entry, or one that is not backed up;
  - an entry whose file is missing.
- **Evidence:** what the citing document records stands in [01-principles.md](../00-Guidelines/01-principles.md), Evidence.

## Decisions

The maintainer decided these rules:

| Rule | Date |
|---|---|
| `13-Papers` and `14-Web Pages` stay out of the public repository | 2026-11-22 |
| The PDFs by Agner Fog stay in the public repository for now | 2026-11-22 |
| A file is filed when a document first cites it | 2026-11-27 |
| `--cited-in` names documents without line numbers | 2026-11-27 |
| Three digits in `13-Papers` and `14-Web Pages` | 2026-11-28 |
| The exception to step 4 | 2026-12-12 |
