# Contest Testing Notes

Contracts live in [00-index.md](../00-index.md); evidence in [00-verification.md](00-verification.md).

## Completeness Decisions

Added after the reference sweep in [00-sources.md](00-sources.md) (SUP01 re-audit, 2026-10-06): `--input-validator` (testlib `registerValidation`, Kattis input validators) and `--replay ... --expected` answer-file comparison (oj, cf-tool, Kattis samples). Added by the limits recheck (user decisions 2026-11-27): `--output-limit`, `--memory-limit`, the interrupted seed and `08-shrink.py --total-timeout`.

Left out on purpose:

- Built-in floating-point tolerance (`oj -e`, Kattis `float_tolerance`): the folder rule assigns tolerances to an explicit custom checker so exact integer tokens can never be compared as floats.
- Peak-memory reports (`oj --mle`, Kattis limits): `sys/resource` figures are not judge-faithful.
- Generator argument passthrough (testlib `opt<>`): generators are editable templates; a seed-only argv keeps replay metadata exact.
- Parallel jobs: forbidden by the folder rule ([08-contest-tools.md](../../00-Guidelines/08-contest-tools.md)).
- Sample download and submission: Claude never submits.
- Raw testlib and Kattis exit-code conventions, interactor-to-checker output files, and test groups and points: adapter or package work, too heavy for the short toolkit.
- Diff display and line-sensitive comparison: presentation, or a custom checker's job.
- Keep-going after a failure and duplicate-input detection: present in only one surveyed tool.
