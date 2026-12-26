---
paths:
  - "08-Python/**/*.py"
---

# Python

These rules hold for every file in `08-Python`, the smaller Python version of the library. They say what belongs there, how a module is written, and how it is tested. Some rules refer to a section of the C++ guide, `03-cpp.md`.

## What Belongs Here

- **Baseline:** Python 3.10 syntax and standard library. A module must run on CPython 3.10+ and PyPy 3.10+.
- **PyPy First:** PyPy is the primary performance target.
  - Avoid per-element Python-object churn, which means creating and discarding an object for each element.
  - Prefer lists of ints over tuples, and pack pairs into one int when it is hot.
  - Use iterative traversal or the generator-trampoline pattern instead of deep recursion.
- **Subset:** `08-Python` is a deliberate subset of `01`–`07`: practical algorithms a PyPy contestant uses, plus PyPy performance idioms. The inventory lists inclusions, and `Docs/00-notes.md` lists omissions.
- **Same Algorithms:** a ported operation follows its C++ algorithm, and the slower alternatives its C++ row keeps for it, as fast as PyPy allows.
- **Same Meaning:** keep C++ semantics where they transfer, and use idiomatic Python where they do not. State the difference in the Contracts of the module's evidence document (floor division, unbounded ints, mutability, recursion limits). A module not yet converted states it in the docstring.
- **One API per Operation:** `03-cpp.md`, One API per Operation, applies. Standard-library functions count as existing operations (`bisect` with `key=`).
- **Lite Forms:** `03-cpp.md`, Lite Forms, applies to `08-Python` too, in `NNN-name_lite.py` beside its module. `__repr__` counts in no line limit and stays in the forms (user decisions 2026-12-11, 2026-12-20).

## How a Module Is Written

- **Imports:** algorithm modules import only the standard library. Python `int` and `fractions.Fraction` replace custom numeric types.
- **Loading by Path:** modules are copy-pasteable and named as C++ headers (`02-structure.md`, Names), so no `import` statement reaches one (user decision 2026-12-15). The aggregates, testers, and tools load a module by path:
  1. Call `importlib.util.spec_from_file_location(stem, path)`.
  2. Register the module in `sys.modules` under its stem, which a `dataclass` needs.
  3. Run `spec.loader.exec_module`.

  CPython 3.14, PyPy 8.0.1, and the coverage run's `trace` accept this. Modules contain no `sys.path` edits.
- **Wrapped Lists:** a bracketed list, tuple, set, or dict that does not fit one line takes the two forms of `03-cpp.md` (Style, Wrapped Lists) with its own brackets (user decision 2026-11-21).
- **Layout:** these rules hold (user decision 2026-12-15):
  - The line length is that of `03-cpp.md` (Style).
  - A block header (`if`, `for`, `def`, `class`, and the like) carries at most one simple statement after its colon and no `;`. Other lines may join tightly coupled statements with `;`.
  - No blank line stands inside a method group. One stands between groups and between top-level definitions.
  - Methods stand in the C++ group order, with dunder protocols among the operators and `_` helpers last.
  - The order, spacing, and group labels of `03-cpp.md` (Style, Order; Comments, Labels) hold too, a label written `# --- NAME ---` (user decision 2026-12-23).
- **Style:** four spaces of indentation. Helpers and state live in the class, and stateless algorithms are functions. There is no name mangling (`__name`) or property boilerplate. Light annotations stand where they clarify a contract.
- **Names:** classes are `CamelCase`, fields and locals `snake_case`, and constants `ALL_CAPS`. Dunder protocols as required.
  - Operations keep the library's `camelCase` names for cross-language consistency.
  - An operation, type, or member with a C++ counterpart takes its exact C++ name (acronyms included: `RollbackDSU`, `LCA`, `findSet`) and contract, and one C++ operation stays one Python operation (user decision 2026-11-10).
  - A row may carry a search alias as a qualifier (`longestIncreasingSubsequence (LIS)`, `combiNR (binomial)`).
- **Helpers:** a function, method, or class that its module's row does not name, special methods (`__init__`, `__lt__`) aside, starts with `_` (user decision 2026-12-11, as `03-cpp.md`, API Contracts). Data stays without it. A module not yet converted (Comments below) keeps its names until its conversion.
- **Printing:** every class gets `__repr__` with the contents and names that `03-cpp.md` (Printing) gives its C++ counterpart. The debug helper of `08-Python` prints by the format of `01-Core/Docs/00-notes.md` (Template and Debug). Both are added in each module's conversion (user decision 2026-12-12).
- **Contracts:** each states an explicit valid-input domain.
  - A valid no-answer gives `None` or a documented sentinel.
  - `assert` is for programmer preconditions only, since `-O` removes it.
  - Exact and approximate variants are distinct functions.
  - Seeds and cache lifetimes are controllable.
- **Comments:** they follow `03-cpp.md` (Comments, Complexity Comments) with `#` in place of `//` (user decision 2026-12-05).
  - The shapes are the same, without the namespace closer: `# T: O(n * log(n)); M: O(n)`, with big-integer and output costs counted.
  - There is no docstring, the module's included. What one held goes to the contract line or to the module's Contracts.
  - A module not yet converted (`03-cpp.md`, Comments, Conversion) keeps the rule of 2026-12-01, with `, ` between components and a docstring that holds what a note line holds.

## Checks and Evidence

- **Coverage:** a module's coverage run uses the standard library's `trace` under CPython (`05-testing.md`, Coverage). No module or header takes a mutation sample (`05-testing.md`, Mutation Testing).
- **Syntax Check:** the validator parses every `08-Python` and `09-Contest Testing` file with `ast.parse(..., feature_version=(3, 10))`, so syntax newer than the baseline fails. Newer library calls are not caught.
- **Evidence:** a module with a verified or partial row has `Docs/NNN-name.md`, named like the module. It holds the module's feature-to-test map, commands with results, limits, and History in the shape of `02-structure.md` (Names). Contracts shared with the C++ counterpart link that header's document instead of repeating it. Only differences and contracts without a counterpart are stated (user decision 2026-11-22).
