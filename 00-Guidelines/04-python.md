---
paths:
  - "08-Python/**/*.py"
---

# Python

- Baseline: Python 3.10 syntax and standard library; must run on CPython 3.10+ and PyPy 3.10+. PyPy is the primary performance target: avoid per-element Python-object churn, prefer lists of ints over tuples, pack pairs into one int when it is hot, use iterative traversal or the generator-trampoline pattern instead of deep recursion.
- Algorithm modules import only the standard library. Python `int` and `fractions.Fraction` replace custom numeric types.
- `08-Python` is a deliberate subset of `01`–`07`: practical algorithms a PyPy contestant uses, plus PyPy performance idioms. The inventory lists inclusions; `Docs/00-notes.md` lists omissions. A ported operation follows its C++ algorithm, and the slower alternatives its C++ row keeps for it, as fast as PyPy allows.
- Keep C++ semantics where they transfer; use idiomatic Python where they do not, and state the difference in the Contracts of the module's evidence document (floor division, unbounded ints, mutability, recursion limits); a module not yet converted states it in the docstring.
- Modules are importable and copy-pasteable. Relative imports inside packages; no `sys.path` edits in modules.
- Wrapped lists: a bracketed list, tuple, set or dict that does not fit one line takes the two forms of `03-cpp.md` (Style, Wrapped lists) with its own brackets (user decision 2026-11-21).
- Style: four spaces; classes `CamelCase`; operations keep the library's `camelCase` names for cross-language consistency: an operation, type or member with a C++ counterpart takes its exact C++ name (acronyms included: `RollbackDSU`, `LCA`, `findSet`) and contract, and one C++ operation stays one Python operation (user decision 2026-11-10); a row may carry a search alias as a qualifier (`longestIncreasingSubsequence (LIS)`, `combiNR (binomial)`); fields and locals `snake_case`; constants `ALL_CAPS`; dunder protocols as required. Helpers and state live in the class; no name mangling (`__name`) or property boilerplate. Stateless algorithms are functions. Light annotations where they clarify a contract.
- Helpers (user decision 2026-12-11, as `03-cpp.md`, API Contracts): a function, method or class that its module's row does not name, special methods (`__init__`, `__lt__`) aside, starts with `_`; data stays without it. A module not yet converted (Comments below) keeps its names until its conversion.
- Printing (user decision 2026-12-12): every class gets `__repr__` with the contents and names `03-cpp.md` (Printing) gives its C++ counterpart, and the debug helper of `08-Python` prints by the format of `01-Core/Docs/00-notes.md` (Template and Debug), both added in each module's conversion.
- Lite forms (`03-cpp.md`, Lite Forms) apply to `08-Python` too: `_NNN_name_lite.py` beside its module, names ending in `Lite`, at most 88 lines (user decision 2026-12-11).
- Coverage: a module's coverage run uses the standard library's `trace` under CPython (`05-testing.md`, Coverage); modules take no mutation sample.
- The validator parses every `08-Python` and `09-Contest Testing` file with `ast.parse(..., feature_version=(3, 10))`, so syntax newer than the baseline fails; newer library calls are not caught.
- Evidence (user decision 2026-11-22): a module with a verified or partial row has `Docs/_NNN_name.md`, named like the module, holding its feature-to-test map, commands with results, limits and History in the shape of `02-structure.md` (Names). Contracts shared with the C++ counterpart link that header's document instead of repeating it; only differences and contracts without a counterpart are stated.
- Contracts: explicit valid-input domain; `None` or a documented sentinel for a valid no-answer; `assert` for programmer preconditions only, since `-O` removes it. Exact and approximate variants are distinct functions. Seeds and cache lifetimes are controllable.
- `03-cpp.md`, One API per Operation, applies; standard-library functions count as existing operations (`bisect` with `key=`).
- Comments follow `03-cpp.md` (Comments, Complexity Comments) with `#` in place of `//` (user decision 2026-12-05): the same shapes without the namespace closer, `# T: O(n * log(n)); M: O(n)` with big-integer and output costs counted, and no docstring, the module's included; what one held goes to the contract line or to the module's Contracts. A module not yet converted (`03-cpp.md`, Comments, Conversion) keeps the rule of 2026-12-01 with `, ` between components and a docstring that holds what a note line holds.
