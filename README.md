# CompProg Library

A library for competitive programming, written in C++20. It covers number types, data structures, geometry, graphs, mathematics, strings, and general utilities. It also has a smaller Python version for PyPy and tools for testing during a contest. A printable team notebook and a website are on the way.

The [folder index](00-index.md) shows where everything is and lists every topic. Each library folder has its own `00-index.md`, which lists its headers, their operations, and their status:

- **`verified`:** the header is finished. Its document says exactly what it does, and its tests compare it with independent solutions.
- **`planned`:** the header is not written yet.
- **Any other status:** the header still needs work, so test it before you rely on it.

## Using It in a Contest

1. Clone this repository. Run every `python3` command on this page in the main folder of your clone.
2. Start your solution from [`template.cpp`](99-Workspace/template.cpp). [`template_lite.cpp`](99-Workspace/template_lite.cpp) is the same file with a shorter debug printer.
3. Find what you need in the [list of topics](00-index.md#topics), or search with [`grab`](#pasting-code-with-grab), the library's command for finding and pasting code. It needs a short setup first, described below.
4. Read the document of the header to learn how to use it. The `00-index.md` in the header's folder links to it.
5. Paste the code with `grab`.
6. Compile with GCC 14 or newer and `-std=gnu++20`.

Many documents open with an Overview: what the header does, examples, and a table of all its functions. The exact rules follow: the allowed inputs, the complexity, and what a function returns when there is no answer.

[`09-Contest Testing`](<09-Contest Testing/00-index.md>) has tools for stress tests, checkers, and interactive problems.

### Pasting Code with `grab`

`grab` copies the functions and structs you name, with the smallest part of the library they need to work. A struct that you name is copied whole. From any other struct, `grab` copies only the members that the code needs. It leaves out the template, so paste the code below the template in your solution.

To set `grab` up, run these two commands once. If the second one says that libclang is missing, install it with the command it prints. Then open a new terminal.

```bash
python3 '.claude/skills/setup-check/setup_check.py' --alias      # adds an alias for grab to your ~/.bashrc or ~/.zshrc
python3 '.claude/skills/setup-check/setup_check.py'              # checks for tools; grab needs only libclang
```

`grab` then works in any folder:

| Command | What It Does |
|---|---|
| `grab bellTable DSU` | Prints the code for these names and copies it to the clipboard. |
| `grab --into a.cpp` | Adds the library code that `a.cpp` uses to the file itself. Save the file first, and run the command again after using another library name. |
| `grab --into a.cpp --min` | Does the same, but keeps only the members that `a.cpp` calls. |
| `grab --find shortest path` | Lists the closest matches and the name to grab for each. Abbreviations such as `lca`, small typos, and Chinese such as `线段树` or `線段樹` work too. |

Without libclang, `grab` pastes whole headers, but `--find` works as usual. The first time you paste code, `grab` needs a few minutes to index the library. After that it is fast. The [tools index](<09-Contest Testing/00-index.md>) explains `grab` in full.

Solutions that you keep under `97-Online Testing/src` can include the headers directly. The expander in [`97-Online Testing`](<97-Online Testing/00-index.md>) turns each of these solutions into one file to submit.

## Working on It

The library is developed on Linux x86-64. Check your machine and run the tests with:

```bash
python3 '.claude/skills/setup-check/setup_check.py'      # finds missing tools and prints how to install them
python3 '96-Local Testing/01-run.py' --mode quick        # runs all tests in quick mode
```

[CONTRIBUTING.md](CONTRIBUTING.md) explains the setup on each platform and how to contribute.

## Licence

The original work is in the public domain under [CC0-1.0](LICENSE). This does not cover the books and papers in `95-Resources`, the old files in `OLD`, or the code taken from other projects. [THIRD-PARTY.md](THIRD-PARTY.md) lists the terms for each.
