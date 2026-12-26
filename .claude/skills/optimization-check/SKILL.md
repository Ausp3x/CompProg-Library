---
name: optimization-check
description: Look for speed in Core full headers that the judge leaders do not show, measure each candidate by the A/B rule and record the verdicts in the evidence documents only, the kept ones filed as a follow-up for /package.
disable-model-invocation: true
argument-hint: "<id> <header paths>"
model: claude-fable-5-2
effort: high
---

`$ARGUMENTS` is a package id and its Core full headers. The check measures and reports, and edits only the headers' evidence documents: no header, tester or driver. Out of scope: any change to the public contract, and the trade-offs the evidence records as user decisions.

1. **Read** each evidence document (Benchmarks with its Optimality Gap if any, Limits and Handoffs, History) and list what it already measured, rejected or targeted, so nothing is tried twice. Then read the hot paths of the operations its Benchmarks time.
2. **Profile** with `perf stat` and `perf record` under `96-Local Testing/_00_memory_cap.py`: each judge source that includes a header (`rg -l '<header file name>' '97-Online Testing/src'`) through `python3 '96-Local Testing/00-Tools/07-judge.py' reproduce <problem> <source> --label ours`, and the benchmarks the evidence records for the operations no judge problem covers.
3. **Candidates.** List the candidates for every operation of the header's inventory row as `05-testing.md` (Benchmarks, Optimization Candidates) says, then prototype each in the session scratchpad and judge it by that file's A/B rule. Every candidate ends with a verdict of that section. Keep only gains outside noise; an allocation, alignment or page-size gain stays judge-unverified until the maintainer submits it.
4. **Record** one `## History` line in each evidence document with what was tried and found, and under its Benchmarks the `### Optimization Candidates` table with every candidate's verdict and numbers, kept ones with the verdict `follow-up`, their Evidence quoting the line filed here, one follow-up for all of them (the speed stage): `plan.py follow-up <id> 'Speed stage: <kept candidates of the YYYY-MM-DD optimization check>'`.
5. **Report** each kept candidate with its gain, its cost to the Core contract (exactness, scalar twin, domain), whether it changes an operation's complexity (its mini must then follow) and a recommendation, or that nothing was kept with what was tried; the commit command (in the main checkout without the shared plan files, which `land.py optimization-check` then lands (its docstring, Without a package)); and last the two lists `01-principles.md` (Scope Discipline) ends every report with.
