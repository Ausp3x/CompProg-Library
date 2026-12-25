# 09 Contest Testing — Notes

These notes say which features of other test tools this folder took over, and which it left out and why. Look here before you add an option to one of the tools.

To learn how to use the tools, open the [folder's page](../00-index.md). [Another document](00-verification.md) says exactly what they do and how they were tested. The tools and websites that were compared are in the [list of sources](00-sources.md).

## Left Out

### SUP01 Re-audit (2026-10-06)

Other tools were compared with this folder (the section of the same date in [00-sources.md](00-sources.md)).

**Added:**

- **`--input-validator`:** testlib has `registerValidation`, and Kattis has input validators.
- **`--replay ... --expected`:** oj, cf-tool, and the samples of Kattis compare with a saved answer file.

**Left Out:**

- **Built-in floating-point tolerance (`oj -e`, Kattis `float_tolerance`):** the folder's rule leaves tolerances to an explicit custom checker, so that exact integers can never be compared as floats.
- **Peak-memory reports (`oj --mle`, Kattis limits):** the figures of `sys/resource` are not those of a judge.
- **Generator arguments passed through (testlib `opt<>`):** generators are templates to edit, and with the seed as their only argument the replay data stay exact.
- **Parallel jobs:** the folder's rule forbids them ([08-contest-tools.md](../../00-Guidelines/08-contest-tools.md)).
- **Sample download and submission:** Claude never submits.
- **Raw exit codes of testlib and Kattis, interactor-to-checker output files, and test groups and points:** they are adapters or the work of a problem package, too heavy for this short toolkit.
- **Diff display and line-sensitive comparison:** the first is presentation, and the second the job of a custom checker.
- **Going on after a failure, and finding duplicate inputs:** only one of the compared tools has them.

### SUP01 Limits Recheck (2026-11-27)

The user decided these additions (user decisions 2026-11-27).

**Added:**

- **`--output-limit`:** a bound on what each program may print.
- **`--memory-limit`:** a bound on the memory of the candidate and the reference.
- **The interrupted seed:** Ctrl-C prints the seed that the run had reached.
- **`08-shrink.py --total-timeout`:** a bound on the time of the whole search.
