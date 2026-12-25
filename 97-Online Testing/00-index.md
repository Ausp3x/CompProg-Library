# Online Testing

This folder holds solutions to problems of online judges. They show that the library's code works on real problems. It also holds the tool that turns such a solution into one file that you can submit.

To test your own solution during a contest, use the tools in [`09-Contest Testing`](<../09-Contest Testing/00-index.md>). The tests of the library itself are in [`96-Local Testing`](<../96-Local Testing/00-index.md>).

## What Is Here

- **`src`:** the solutions, in folders by judge and topic. There are 72, all in C++ and all for Library Checker, the judge at [judge.yosupo.jp](https://judge.yosupo.jp/). Of these, 11 are about linear algebra, 9 about big integers, 46 about polynomials, and 6 about number theory.
- **[`01-expander.py`](01-expander.py):** turns each solution into one file without library includes.
- **[`03-workspace.py`](03-workspace.py):** writes the two contest templates in `99-Workspace`, `template.cpp` and `template_lite.cpp`.
- **[`04-submit.py`](04-submit.py):** submits solutions to Library Checker. Only the maintainer of the library uses it.

The solutions about linear algebra and big integers come from an earlier version of the library. The others were written later, and were run here on a copy of the judge's tests.

Each solution names its problem in the first line. Its `Status` line says how far it was tested. The judge has accepted a solution only if this line names the submission.

The [page about the solutions](Docs/00-judge-sources.md) says which part of the library they test, and which problems were left out. The [document of `07-modint.hpp`](../01-Core/Docs/07-modint.md) describes the solutions `03` to `06` about number theory, under Judge Sources on the Type Alone.

## Common Tasks

Run these commands in the main folder of the library.

| Command | What It Does |
|---|---|
| `python3 '97-Online Testing/01-expander.py'` | Writes one file for each solution into the folder `expanded`. |
| `python3 '97-Online Testing/01-expander.py' --bundler oj-bundle` | Does the same with the tool `oj-bundle`. You can also give the path of that tool. |
| `python3 '97-Online Testing/03-workspace.py'` | Writes both contest templates again. |
| `python3 '97-Online Testing/03-workspace.py' --check` | Shows the difference and fails if a template is out of date. |

## Bundling a Solution

1. Put your solution into a folder under `src`. It can include the library's headers directly.
2. Run the first command of the table.
3. Submit the file from `expanded`. The solution `src/a/b.cpp` becomes `expanded/a/b.expanded.cpp`.

The expander copies only the library code that the solution uses. It finds this code with [`grab`](<../09-Contest Testing/00-index.md>), which needs libclang. Without libclang it copies whole headers and says so.

- **Your changes are safe:** the expander never overwrites or deletes a file in `expanded` that you changed by hand.
- **Not in the repository:** Git ignores the folder `expanded` and the expander's list of its files, `02-expansion.json`. Neither exists until you run the expander.
- **Python:** a Python solution can stand in `src` if it needs no other file. The expander counts such solutions but does not bundle them.
- **`oj-bundle`:** install it with `python -m pip install online-judge-verify-helper`. It copies whole headers. It gets 120 seconds for each file, and `--timeout` changes this limit.

## Submitting

The maintainer signs in once. After that, `list` shows every solution and whether its last accepted submission is still up to date:

```bash
python3 '97-Online Testing/04-submit.py' login
python3 '97-Online Testing/04-submit.py' list
python3 '97-Online Testing/04-submit.py' <selection>
```

Without a selection, the tool shows the list and asks. Claude, the AI assistant that works on this library, never submits. So the tool refuses to run in a shell that Claude Code started. Inside such a session, the maintainer types `! CP_USER=1` and then the command.

## Where to Read More

- **Rules:** the [guide on online testing](../00-Guidelines/06-online.md) holds the rules for solutions, bundles, submissions, and templates.
- **Tests of the tools:** one page covers [solutions and submissions](Docs/00-judge-sources.md), and another the [templates](Docs/00-workspace-verification.md).

## Planned

[A list](../00-Guidelines/Ledgers/library-checker-coverage.json) names, for each kind of problem on Library Checker, the library file that should solve it. The list contains no solutions, and it does not say that anything was accepted.

Once the functions and tests of a file no longer change, a short solution for a fitting problem is added here. It says which function it tests.

| Planned Solutions | What They Would Test |
|---|---|
| Library Checker: data structures and trees | Weighted DSU and range products where the order matters, persistent and dynamic operations, sorting a range, mode and LIS of a range, updates in several dimensions, tree contours, and dynamic DP on trees |
| Library Checker: graphs | Circulation with demands, weighted general matching, ranked walks, three-edge-connected components, recognition of chordal graphs, spanning trees of minimum diameter, and restricted dynamic cuts |
| Library Checker: arithmetic, strings, and geometry | Exact and modular algebra, formal power series and transforms, suffixes, palindromes, and runs, and those exact geometry problems that exist. Not every operation has a problem, so look it up in the list. |
| CSES, AtCoder, AOJ, Codeforces, Luogu, SPOJ, Kattis, and other suitable judges | Other kinds of input and practical limits. Where they fit, also checkers for constructive or numerical answers, and adapters for interactive or scored problems. No folder and no accepted submission exists yet. |
| Python | Programs for selected Python algorithms that need no other file. No tool bundles Python yet. |

The automatic checks on GitHub do not run the solutions.
