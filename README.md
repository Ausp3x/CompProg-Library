# CompProg Library

A library for competitive programming, written in C++20. It covers number types, data structures, geometry, graphs, mathematics, strings, and general utilities. It also has a smaller Python version for PyPy and tools for testing during a contest. A printable team notebook and a website are on the way.

The [folder index](00-index.md) shows where everything is and lists every topic. Each library folder has its own `00-index.md`, which lists its headers, their operations, and their status. A `verified` header has a documented contract, and its tests compare it with independent solutions.

## Using It in a Contest

1. Start from [`template.cpp`](99-Workspace/template.cpp). [`template_lite.cpp`](99-Workspace/template_lite.cpp) is the same file with a shorter debug printer.
2. Find what you need in the [folder index](00-index.md#topics) or with `grab --find`.
3. Read how to use it in the header's document, which the folder's index links.
4. Paste the code with `grab`, described below.
5. Compile with GCC 14 or newer and `-std=gnu++20`.

Many documents open with an Overview: what the header does, examples, and a table of all its functions. The contract follows, with the allowed inputs, the complexity, and the results that mean "no answer".

[`09-Contest Testing`](<09-Contest Testing/00-index.md>) has tools for stress tests, checkers, and interactive problems.

### Pasting Code with `grab`

`grab` copies the functions and structs you name, with the smallest part of the library they need to work. Of any other struct they use, it takes only the members they need. The result expects the template from step 1. To set `grab` up, run this once and open a new terminal. It adds an alias to your `~/.bashrc` or `~/.zshrc`:

```bash
python3 '.claude/skills/setup-check/setup_check.py' --alias
```

`grab` then works in any folder:

| Command | What It Does |
|---|---|
| `grab bellTable DSU` | Prints and copies the code for these names. |
| `grab --into a.cpp` | Adds the library code that `a.cpp` uses to the file itself. Save the file first, and run the command again after using another library name. |
| `grab --into a.cpp --min` | Does the same, but keeps only the members that `a.cpp` calls. |
| `grab --find shortest path` | Lists the closest matches and the name to grab for each. Abbreviations such as `lca`, small typos, and Chinese such as `线段树` or `線段樹` work too. |

All commands except `--find` use libclang, and without it `grab` pastes whole headers. The setup check below prints the command that installs it. The first run takes a few minutes to index the library, and later runs are fast. The [tools index](<09-Contest Testing/00-index.md>) explains `grab` in full.

If your source includes headers by relative path, the expander in [`97-Online Testing`](<97-Online Testing/00-index.md>) turns it into one file to submit.

## Working on It

The library is developed on Linux x86-64. Check your machine and run the tests with:

```bash
python3 '.claude/skills/setup-check/setup_check.py'      # finds missing tools and prints how to install them
python3 '96-Local Testing/01-run.py' --mode quick        # runs all tests in quick mode
```

[CONTRIBUTING.md](CONTRIBUTING.md) explains the setup on each platform and how to contribute. The work is split into packages, each done in a Claude Code session ([`01-prompts.md`](01-prompts.md)).

## Licence

The original work is in the public domain under [CC0-1.0](LICENSE). This does not cover `95-Resources`, `OLD`, and the code taken from other projects. [THIRD-PARTY.md](THIRD-PARTY.md) lists their terms.
