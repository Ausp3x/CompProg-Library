# Contest Testing

This folder holds tools for a contest. `grab` pastes library code into your solution. The other tools test a solution on many small inputs, and find one on which it fails.

The solutions to problems of online judges are in [`97-Online Testing`](<../97-Online Testing/00-index.md>). The tests of the library itself are in [`96-Local Testing`](<../96-Local Testing/00-index.md>).

## What Is Here

| File | What It Is |
|---|---|
| [`10-grab.py`](10-grab.py) | Copies the library code that a solution needs. It also searches the library for a function. |
| [`01-stress.py`](01-stress.py) | Tests a solution with one input after another until it fails. |
| [`09-quick.py`](09-quick.py) | A shorter form of `01-stress.py` with only the most important options. |
| [`08-shrink.py`](08-shrink.py) | Makes an input on which a solution fails smaller. |
| [`02-gen.py`](02-gen.py), [`03-gen.cpp`](03-gen.cpp) | Examples of generators, one in Python and one in C++. A generator is a program that writes a random input. |
| [`04-checker.py`](04-checker.py) | An example of a checker, a program that decides whether an answer is right. |
| [`05-interactor.py`](05-interactor.py) | An example of an interactor, a program that plays the judge in an interactive problem. |
| [`06-validator.py`](06-validator.py), [`07-scorer.py`](07-scorer.py) | Examples for problems in which an answer gets a score. The validator decides whether an answer is allowed, and the scorer computes its score. |

The examples are small, so copy one and change it for your problem. The files `_11_search.py` and `_11_search_t2s.tsv` belong to `grab`.

The tools need Linux or macOS, and Python 3.10 or newer. For solutions in C++ they also need a compiler for GNU C++20. Keep `08-shrink.py` and `09-quick.py` beside `01-stress.py`, because they use its code.

## Copying Library Code

In the commands below, `grab` stands for `python3 '09-Contest Testing/10-grab.py'`. The [README](../README.md) shows how to set up this short name. It also shows how to install libclang, a library that reads C++ code. `grab` uses it to find the code that a function needs.

| Command | What It Does |
|---|---|
| `grab bellTable DSU` | Prints the code for these names and copies it to the clipboard. |
| `grab bellTable --no-copy` | Only prints the code. |
| `grab ModInt::sqrt` | Prints one function of a struct. The struct is cut down to what this function needs. |
| `grab --into a.cpp` | Writes the library code that `a.cpp` uses into the file itself. |
| `grab --into a.cpp --min` | Does the same, but keeps only the members of each struct that `a.cpp` calls. |
| `grab --find shortest path` | Lists the ten closest functions, each with the name to grab and its file. `-n 20` lists twenty. |

- **What is left out:** `grab` does not print the library's short names, such as `lng` for a 64-bit integer, or the `debug` function. The [files from which a solution starts](<../99-Workspace>) already hold both. A struct keeps its small function `debugView`, with which `debug` prints it.
- **The block in your file:** `--into` puts the code between the lines `// grab begin:` and `// grab end`, above its first use. The file must have a function `void solve(`. Run the command again after you use another library name. With `--min`, also run it again after you call another member.
- **Your own names:** `--into` skips names that `a.cpp` defines itself. It also skips names that are only local variables, parameters, or members there. So a local variable `rng` stays yours.
- **Types that a function takes:** `grab dijkstra` also prints the struct `Graph`, but only the members that `dijkstra` uses. To build the graph, name that member too, as in `grab dijkstra Graph::addEdge`. With `--into` you do not need this.
- **Mistyped names:** `grab DUS` asks whether you meant `DSU`. It also searches the library for the word, and lists up to three functions that `--find` finds.
- **Searching:** `--find` takes a name, an idea, or an abbreviation such as `lca`, `scc`, or `crt`. It forgives small typos such as `dijkstar`. It also understands Chinese, such as `最短路`, `線段樹`, or `樹狀陣列`. If a function has a Lite form, which is a shorter version to type by hand, this form comes first.
- **Not there yet:** the search also lists functions that are only planned, and Python modules, which `Python` at the end of the line marks. The third column says how common a function is, from `Basic` to `Esoteric`. The fourth is the status of its file:
  - `verified`: finished and tested.
  - `partial`: some functions are still missing.
  - `existing-unverified`: the code exists, but not all of it is tested.
  - `planned`: nothing exists yet.
  - `backlog`: an idea that no contest has asked for yet. Up to three of these stand at the end.
- **Speed:** the first run reads the whole library, which takes a few minutes. Later runs take less than a second.
- **Without libclang:** `grab` prints whole library files instead of the parts you need, and says `SKIP`. `--find` works as usual.
- **Clipboard:** copying needs one of the programs `wl-copy`, `xclip`, `xsel`, or `pbcopy`.

## Testing a Solution

You need three programs: a generator, your solution, and a slow solution that you trust. Each can be a Python file, a C++ file, or a program that is already compiled. Run these commands in this folder, or give the full paths of the tools:

```bash
python3 01-stress.py 02-gen.py optim.cpp brute.py                               # until a wrong answer or Ctrl-C
python3 01-stress.py 02-gen.py optim.cpp brute.py --count 1000 --seed 42        # 1000 inputs, from seed 42 on
python3 01-stress.py 02-gen.py optim.cpp brute.py --checker 04-checker.py       # a checker decides
python3 01-stress.py 02-gen.py optim.cpp brute.py --replay /tmp/contest-stress-artifacts/CASE/input.txt    # one saved input again
```

The generator gets a number, the seed, as its argument, and prints one whole input. The same seed must always give the same input. The next input uses the next seed.

- **Comparing answers:** two answers are equal if they have the same words in the same order. Spaces and line breaks do not count. With `--exact` they do. A number is a word too, so `1.0` and `1` differ.
- **Several right answers:** give a checker. It gets the paths of three files: the input, your answer, and the answer of the slow solution. It ends with exit code 0 if your answer is right and 1 if it is wrong. With a checker, you can leave the slow solution out, and then the third file is empty.
- **Testing the samples:** `--replay sample.in --expected sample.ans` runs one input and compares with a saved answer. It needs no slow solution. A generator must still be named, but it does not run.
- **Checking the inputs:** `--input-validator` names a program that looks at each input before your solution runs. It gets the path of the input, and ends with 0 if the input is allowed and 1 if not.
- **Time:** each run may take 2 seconds, and `--timeout` changes that. Compiling may take 60 seconds.
- **Memory:** `--memory-limit 256` allows your solution and the slow one 256 MiB each. A program that needs more crashes. Give more than the judge does for Python solutions that run with PyPy, because PyPy itself needs memory. Do the same for programs compiled with a sanitizer, a compiler option that finds errors such as a wrong index.
- **Deep recursion:** if the judge has a large stack, run `ulimit -s unlimited` in the shell first.
- **Too much output:** a program that prints more than 256 MiB is stopped. `--output-limit` changes that.

`09-quick.py` takes the same three programs. It has only four options: `--count`, `--seed`, `--timeout`, and `--artifacts`, the folder for failed inputs.

## When a Test Fails

The tool stops at the first input that fails. It saves the input, all answers, and the settings in a new folder under `/tmp/contest-stress-artifacts`. The option `--artifacts` names another place. Run the saved input again with `--replay`.

The printed line and the file `case.json` say what went wrong. An error of the generator, the slow solution, or a checker is reported as such. It says nothing about your solution.

| Exit Code | Meaning |
|---|---|
| 0 | Every input passed. |
| 1 | An input failed and was saved. The fault can also lie with one of the other programs. |
| 2 | The tool could not start or could not save a file. |
| 130 | You pressed Ctrl-C. If the tool was testing generated inputs, it prints the seed it had reached, and `--seed N --count 1` repeats that input. |

These tools are made for your own programs. They do not protect your computer from a harmful one.

## Interactive Problems

```bash
python3 01-stress.py unused solution.cpp --mode interactive --interactor 05-interactor.py --replay hidden.in
```

The interactor gets the path of a file with the secret input. Your solution sees only what the interactor prints. What your solution prints goes to the interactor. The interactor ends with exit code 0 if it accepts and 1 if it rejects.

In the example, `hidden.in` holds one whole number from -100 to 100. The interactor first prints `guess`. Your solution may then ask up to eight times. For `? y`, the interactor answers `<`, `=`, or `>`, which compares the secret number with `y`. At the end, your solution prints the number alone on a line.

- **Flush:** both programs must flush their output after each message. Otherwise each waits for the other until the time is up.
- **Waiting:** the whole talk may take 10 seconds, and a pause 2 seconds. `--whole-timeout` and `--idle-timeout` change that.
- **Everything is saved:** after a failure, the folder also holds what each side sent, with times.
- **Random secrets:** they need a generator that writes the interactor's kind of input. `02-gen.py` does not fit the example, and the word `unused` stands in its place.

## Problems with a Score

```bash
python3 01-stress.py 02-gen.py heuristic.cpp baseline.cpp --mode scored --validator 06-validator.py --scorer 07-scorer.py --objective maximize --count 100
```

The validator and the scorer both get the paths of the input and of the answer. The validator ends with exit code 0 if the answer is allowed and 1 if not. The scorer prints one number.

The tool prints your score, the score of the second solution, and the gap between them. The gap is positive if your solution is worse. If a smaller score is better, use `--objective minimize`. A worse score is not a failure, so the run goes on. You can leave the second solution out.

In the example, the input starts with a number `n`, and an answer is a permutation of `1` to `n`. Its score is the number of neighbours in increasing order.

## Making a Failing Input Smaller

`08-shrink.py` needs three small programs that you write for your problem, in Python or already compiled:

```bash
python3 08-shrink.py failing.in --propose my_proposer.py --valid my_input_validator.py --probe my_failure_probe.py --max-steps 100
```

1. **`--propose`** gets the path of the current input and the number of the step, from 0. It prints a smaller input, or ends with exit code 3 to skip the step.
2. **`--valid`** gets the path of an input. It ends with 0 if the input is allowed and 1 if not.
3. **`--probe`** gets the path of an input and prints a word for the kind of failure. If the solution does not fail, it must print another word. It always ends with exit code 0.

A proposed input is kept if it is allowed, shorter, and fails in the same way. The word of `--probe` is compared exactly, spaces included. After at most 100 steps, the best input is saved as a new file. The original does not change. The result need not be the smallest input possible.

Each of your programs may take 2 seconds per call, and `--timeout` changes that. `--total-timeout` limits the whole run.

## Where to Read More

- **Changing a tool:** the [guide on contest tools](../00-Guidelines/08-contest-tools.md) holds the rules for these programs.
- **The test tools in detail:** [their document](Docs/00-verification.md) says exactly what they do in every case, and how they were tested.
- **`grab` in detail:** one document covers [copying](<../96-Local Testing/Docs/00-extraction.md>), and one covers [searching](<../96-Local Testing/Docs/00-search.md>).
- **Options that do not exist:** the [notes](Docs/00-notes.md) say which options of similar tools were left out, and why.

## Planned

These are made only when a problem needs them:

- **Generators:** for graphs and trees, strings, and sequences of operations. Others would write difficult values, such as the largest integers or points on one line. For a field, these are its extreme elements, such as 0 and `p - 1` modulo a prime `p`. Every generator would mix all tiny cases, special shapes, and random ones. It keeps to the allowed inputs, and `--input-validator` checks that separately.
- **Checkers:** for paths, cuts, matchings, decompositions, and other answers that are not unique. Checkers for real numbers would state the error they allow, as an absolute, a relative, or another bound. Whole numbers are still compared exactly.
- **Interactors and scorers:** for other kinds of problems than the two examples, which show the usual course of an interactive problem.
- **Smaller inputs:** programs for `08-shrink.py` that keep a graph a graph and a tree a tree, or a sequence of operations allowed. Today, smaller always means fewer bytes. Interactive problems and problems with a score have no such tool yet.
