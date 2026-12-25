# 09 Contest Testing — Sources

This list names the tools and documents that were read for the contest tools, and when. They showed how other test tools work. No code was copied from them. What was taken over, and what was left out, is in the [notes](00-notes.md).

## Source Keys

The sources of this folder have no short names, because no list of functions cites them. Each table below names them in full.

## Fetched 2026-09-27 (SUP01)

| Source | Used For |
|---|---|
| [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html) (Python 3.14.7) | How processes start and end, timeouts, and closing pipes. A timeout of `communicate` does not kill the child, so the tools clean up themselves. |
| [testlib.h](https://github.com/MikeMirzayanov/testlib) (v0.9.45) | The kinds of helper programs: generator, validator, interactor, and checker |

## Fetched 2026-10-06 (SUP01 Re-audit)

| Source | Used For |
|---|---|
| [testlib.h](https://github.com/MikeMirzayanov/testlib) (v0.9.45) | The input validator `registerValidation` |
| [Kattis problem package format](https://www.kattis.com/problem-package-format/spec/legacy.html) | Input validators, `data/sample/*.in/.ans`, tolerance for floats, and limits |
| [online-judge-tools `oj test`](https://raw.githubusercontent.com/online-judge-tools/oj/master/onlinejudge_command/subcommand/test.py), [getting started](https://github.com/online-judge-tools/oj/blob/master/docs/getting-started.md), [`generate-input`](https://raw.githubusercontent.com/online-judge-tools/oj/master/onlinejudge_command/subcommand/generate_input.py) | Sample tests with a saved answer, `-e`, `--mle`, and generator commands |
| [cf-tool](https://github.com/xalanq/cf-tool), [CPH](https://github.com/agrawal-d/cph) | Sample tests with saved inputs and answers |
| [PyRival stress tester](https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/tools/stress_tester.py), [interactive runner](https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/tools/interactive_runner.py) | Comparing how stress tests and interactive runs work |
