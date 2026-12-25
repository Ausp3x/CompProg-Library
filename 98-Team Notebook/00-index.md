# Team Notebook

This folder makes two things from the library. The first is a printed notebook for contests that allow one. You choose the files, and it becomes a PDF. The second is a website with a page for every library file. Both are still in progress.

Both read the library's own files, so no second copy of the code exists. To paste code into a solution instead, use `grab` from [`09-Contest Testing`](<../09-Contest Testing/00-index.md>).

## What Is Here

- **[`01-notebook.py`](01-notebook.py):** makes the notebook, in your browser or on the command line.
- **[`02-selection.json`](02-selection.json):** the chosen files and settings. At the start it holds the contest notes and two library files. One is the template, the short names and helpers that every solution starts from. The other is Debug Lite (`01-Core/02-debug_lite.hpp`), the short form of the code that prints values for debugging. Add what your team needs.
- **[`03-notes.md`](03-notes.md):** the contest notes, printed at the front. They hold a checklist and some facts from mathematics.
- **[`05-dependencies.py`](05-dependencies.py):** shows which library files a C++ file includes.
- **[`06-site.py`](06-site.py):** makes the website. It uses [`_06_markdown.py`](_06_markdown.py), which prepares the texts.
- **[`07-overview.css`](07-overview.css):** the colours and the layout of the function tables in the library's documents. The website uses it, and so does the preview of VS Code.

## Making the Notebook

You need Python 3.10 or newer. A PDF also needs LuaLaTeX and two fonts. Unless you choose others, these are Inter for text and JetBrains Mono for code. If LuaLaTeX or a font is missing, the tool names it. `python3 '.claude/skills/setup-check/setup_check.py'` in the main folder prints how to install it.

1. Go to this folder and run `python3 01-notebook.py serve`.
2. Open the address that it prints. Only your own computer can reach it.
3. Tick the files you want. A ticked file also ticks the files that it includes.
4. Sort them with the arrows in **Notebook order**.
5. Set the paper, columns, fonts, sizes, colours, and the largest number of pages you want.
6. Click **Save selection**, **Generate .tex**, or **Build PDF**. Each of them saves your choice, and the page shows the result.
7. Stop the program with Ctrl+C.

Everything also works without a browser. Run these commands in this folder:

| Command | What It Does |
|---|---|
| `python3 01-notebook.py list` | Lists the files that you can choose. |
| `python3 01-notebook.py save --select '01-Core/01-template.hpp' --select '01-Core/07-modint.hpp' --pages 25 --paper a4 --columns 2` | Saves these files and settings, and adds the files that they include. The files chosen before are replaced. |
| `python3 01-notebook.py save --help` | Lists every setting. |
| `python3 01-notebook.py generate` | Writes the LaTeX file. |
| `python3 01-notebook.py build` | Writes the PDF and tells you how many pages it has, and how many of them are too many. |

- **What to print:** the library is much too large to print. Choose what fits the rules of your contest and your number of pages. The lists of `02` to `07` mark each file as Basic, Advanced, or Esoteric. Choose from the first two. The list of `01-Core` marks only which files are basic. A rare algorithm is worth its lines only if it really helps you.
- **Order:** files are printed in the order that you choose. Files that the tool adds stand before the file that needs them. Files that you chose yourself are never moved.
- **Whole files:** each chosen file is printed in full. Files of `01-Core` whose name ends in `mini` are short versions, which save space. Above each file, a line `Needs:` names the files it includes, and marks those you did not choose.
- **Code for printing:** many library types have code that only prints their values, with `cout` or for debugging. It is grey, with a line beside it. Type it only if you print such a value. `save --no-printing` leaves it out.
- **After a change:** make the notebook again when a library file or the notes change.

## Seeing What a File Includes

Run these commands in this folder:

| Command | What It Does |
|---|---|
| `python3 05-dependencies.py closure '05-Mathematics/012-combinatorics_advanced.hpp'` | Lists all files that you have to type to use this one, in order, with their number of lines. Without a name, it does so for every file. |
| `python3 05-dependencies.py chart '07-Strings'` | Prints a chart of the includes of a folder, in the language Mermaid. Without a name, it does so for every folder. |

Both commands know the C++ files in `01` to `07`. To type only what one function needs, use `grab` instead.

## Making the Website

The website needs [Zensical](https://zensical.org/) or [MkDocs Material](https://squidfunk.github.io/mkdocs-material/). Install one of them with `pipx install zensical` or `pipx install mkdocs-material --include-deps`. Then run these commands in this folder:

| Command | What It Does |
|---|---|
| `python3 06-site.py generate` | Writes the pages into the folder `site`. This needs only Python. |
| `python3 06-site.py build` | Also builds the website. Open `site/html/index.html`, which works without the internet. |
| `python3 06-site.py serve --port 8000` | Builds the website and shows it at `127.0.0.1:8000`. Start it again after a change. |
| `python3 06-site.py build --engine mkdocs` | Uses MkDocs even if Zensical is installed. |

Each library file gets a page. It shows how to use the file, what its functions accept and promise, the files it includes, its tests, its sources, and its code. Each folder gets a page with its list of files and, for C++, a chart of the includes. The notes of a folder have a page of their own. The first build needs the internet to download fonts and scripts.

If the code has no colours and no line numbers, the Python that runs Zensical or MkDocs lacks the package Pygments. It is called `python-pygments` on Arch and `python3-pygments` on Ubuntu. If you installed with `pip` or `pipx`, you already have it.

**Writing an article:** an article is a longer text with explanations, examples, and problems to practise. An article about a library file goes into `Articles/<folder>/<name>.md`, where both names are those of the library file. For example, the article for `02-Data Structures/001-dsu.hpp` is `Articles/02-Data Structures/001-dsu.md`. It appears on the page of that file. `Articles/<folder>/00-index.md` appears on the page of the folder. Put images beside the article. An article for a file that does not exist stops the tool.

## Where to Read More

- **Rules:** the [guide on the notebook and the website](../00-Guidelines/07-notebook.md).
- **Exact details:** the documents on the [includes](Docs/00-dependencies.md) and on the [website](Docs/00-site.md) say what the tools do and how they were tested. The details of the notebook are below.

## Details

These are the exact rules of `01-notebook.py`.

- **Sources:** a source is a regular C++ or Python file in a folder `01` to `08`. The subfolders `OLD`, `97-Legacy`, `build`, and `__pycache__` are skipped. A path elsewhere, a symlink, and an id that no longer exists are rejected. So tests, workspace files, archived material, and arbitrary paths cannot be printed.
- **Listings:** the generated TeX reads the files directly with `\lstinputlisting`. The notebook is a collection of sources and does not compile as one unit.
- **Includes:** `save --select` puts each missing include dependency before the first source that needs it, unless it is selected later, and prints what it added. `--no-deps` keeps the selection as given. The line `Needs:` names the direct includes, the template only when it is not selected.
- **Settings:** `save --clear` removes every source. Its options `--notes`, `--printing`, and `--print-mode`, each also with `--no-`, set the three checkboxes. The other commands do not take them. Repeated `--select` flags are printed in their order, as is the array in `02-selection.json`.
- **Printing Code:** this is the `debugView` hooks, the stream operator `<<`, and the helpers that only they call. It is printed grey beside a rule. `save --no-printing` leaves it out and keeps the line numbers of the rest. The files `02-debug.hpp` and `02-debug_lite.hpp` are never marked.
- **Contest Notes:** `03-notes.md` may use `#`, `##`, `-`, and plain paragraphs. Any other Markdown is printed as it stands.
- **Written Files:** the tool writes only its fixed files. `04-notebook.tex` and the PDF are build results.
- **Server:** it listens only on the loopback interface, on a free port unless `--port` names one.
- **Requirements:** `generate` uses only the standard library. `build` needs `lualatex` and the chosen fonts, installed for LuaLaTeX and fontconfig, and names a missing `lualatex` or font.
- **Page Budget:** `build` reports the number of pages and how many are over the budget, `--pages`. It keeps a PDF that is over the budget and exits with status 2.
- **Other Characters:** some files hold characters outside ASCII in their comments. In the main folder, `rg -l '[^\x00-\x7F]' -g '*.{hpp,cpp,py}' 0[1-8]-*/` lists these files. The first build (2026-10-15) showed all of them except the Chinese motto of the template, because Inter and JetBrains Mono have no such characters. SUP04 adds a font that has them.

## Planned

- **Chinese motto:** the template begins with a motto in Chinese, which the two fonts cannot show. A third font will show it.
- **Status in the list:** the page in the browser will show how common each algorithm is and whether its file is verified. Today it shows only the paths. A planned file cannot be chosen before it exists.
- **Checking the print:** nobody has checked a whole printed notebook yet. This needs a real PDF. Someone must look for missing characters, for which only the first build was checked, and for long lines, and cut-off text. They must also check the balance of the columns, the number of pages, the fonts, and how it reads without colour.
- **Checking the selection:** do this after files are renamed or finished. Look for old names in the selection, missing includes, and files listed twice. Look for outdated references in the contest notes too. The tool adds includes by itself, but it does not notice code that stands in two files. The library itself has two orders, by number in `01-Core` and by topic in the other folders. When you check, do not take one for the other.
- **Comparing notebooks:** compare this notebook with those of two universities, KTH (called KACTL) and Stanford. Both are saved among the [books and notes](../95-Resources/00-index.md), and the others there help too. If something is taken from one, say from which. Some sources must not be used, and the [research guide](../00-Guidelines/09-sources.md) names them.
- **Older notebooks:** the folder `OLD` keeps earlier versions of this library, notebooks included. They may hold algorithms that the library lacks. The [archive map](../00-Guidelines/Ledgers/archive-map.json) must say what became of each such algorithm. The [first search for missing functions](../00-Guidelines/History/2026-09-27-inventory-audit.md) says what it covered and what it left open.
