---
name: judge-sources
description: Write Library Checker judge sources for verified Core full headers under SUP03, check each locally with the judge's checker, and list the expanded files the maintainer submits. Never submits.
disable-model-invocation: true
argument-hint: "<header paths>"
model: claude-opus-5-6
effort: high
---

Work under SUP03, scoped to the verified Core full headers in `$ARGUMENTS`. `J` stands for `python3 '96-Local Testing/00-Tools/07-judge.py'`.

1. **Problems.** For each header, find the Library Checker problems whose bottleneck is that header's operations (`J problems <word>` and the header's evidence document). Where no header in scope is the bottleneck, list it instead of forcing a source.
2. **Sources.** Write one source per problem under `97-Online Testing/src/01-Yosupo/<NN-Topic>/` in the form of the existing sources and `00-Guidelines/06-online.md` (problem URL, features exercised), using the full type on its fastest path for Library Checker's flags.
3. **Check** each with `J reproduce <problem> <source> --label ours`: the checker must accept every test. Then run the expander and its check (`06-online.md`).
4. **Record** the local runs in SUP03's evidence and leave SUP03 `in-progress` with a note listing what is done (`plan.py set SUP03 in-progress --note '...'`).
5. **Report** the sources written, the problems listed without a source and why, the expanded files the maintainer submits by hand (`04-submit.py`, `06-online.md`), the commit command for the touched paths (in the main checkout without the shared plan files, which `land.py SUP03` then lands (its docstring)), and last the two lists `01-principles.md` (Scope Discipline) ends every report with. Never submit.
