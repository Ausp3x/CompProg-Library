# plan.py, setup_check.py, and merge_pr.py for Contributors

## Overview

Several people can work on this library. Each one takes a package, a unit of planned work, and sends the result as a pull request. Three groups of scripts help with that. The first shows who works on which package. The second checks that a computer has every tool the library needs. The third tests a pull request in a closed environment and adds it to the library. Read this document before you change one of these scripts. To take part yourself, open [CONTRIBUTING.md](../../../CONTRIBUTING.md) instead.

**Terms:**

- **Maintainer:** the person who decides what enters the library. Each clone of the repository says with a Git setting, `compprog.role`, whether its user has this role.
- **Contributor:** everyone else.
- **Pull request:** a request on GitHub to add the commits of a branch to `master`, the main branch.
- **Claim:** an open pull request whose branch is named after a package. It tells the others that the package is taken.
- **Worktree:** a second folder with files of the same repository, on a branch of its own.
- **Gate:** a check that a pull request must pass.
- **Sandbox:** an environment in which a program can change nothing outside.
- **Landing:** adding finished commits to `master`.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 '00-Guidelines/13-Plan/plan.py' show <id>` | Shows a package, who claims it, and, for a contributor, the commands to claim it |
| `python3 '00-Guidelines/13-Plan/plan.py' next` | Shows the next package that is ready and free |
| `python3 .claude/skills/setup-check/setup_check.py` | Checks the tools and prints how to install what is missing |
| `python3 .claude/skills/setup-check/setup_check.py --alias` | Adds the short command `grab`, which copies code out of the library, to the shell's startup file |
| `python3 .claude/skills/merge-pr/merge_pr.py files <N>` | Fetches pull request N and lists what it changes |
| `python3 .claude/skills/merge-pr/merge_pr.py narrowing <N>` | Lists what the pull request removes or weakens |
| `python3 .claude/skills/merge-pr/merge_pr.py checkout <N>` | Puts the pull request into a worktree |
| `python3 .claude/skills/merge-pr/merge_pr.py gates <N>` | Runs the gates in the sandbox. A slow gate that passed before is skipped until something it reads changes (`--fresh`: runs all of them) |
| `python3 .claude/skills/merge-pr/merge_pr.py run <N> -- <command>` | Runs one command in the sandbox |
| `python3 .claude/skills/merge-pr/merge_pr.py land <N>` | Lands the pull request and prints the commands to push and close it |
| `python3 .claude/skills/merge-pr/merge_pr.py drop <N>` | Removes the worktree of the pull request and the saved results of its gates |

## Contracts

### Scope

The decisions behind all three parts stand in [10-decisions.md](../../10-decisions.md), 2026-10-29 Contribution, those on merging under its Merging.

- **Roles and Claims (SUP17):** [plan.py](../plan.py) reads the clone's role and the open pull requests that claim packages, [gaps.py](../../../.claude/skills/finish/gaps.py) tells `/finish` where step 7 commits, [worktree.py](../worktree.py) advises a contributor's worktree, and the rules live in [CLAUDE.md](../../../CLAUDE.md) (Git), [finish](../../../.claude/skills/finish/SKILL.md) step 7, [package](../../../.claude/skills/package/SKILL.md) step 1, [01-prompts.md](../../../01-prompts.md) (Workflow) and the [plan index](../00-index.md).
- **Setup, Portability, and Licensing (SUP18):** [setup_check.py](../../../.claude/skills/setup-check/setup_check.py) and the [/setup-check](../../../.claude/skills/setup-check/SKILL.md) skill; the x86 target gate in [_00_cpp_test_runner.py](<../../../96-Local Testing/_00_cpp_test_runner.py>) and the runners that use it; two checks in [03-consistency.py](<../../../96-Local Testing/03-consistency.py>); [README](../../../README.md), [CONTRIBUTING](../../../CONTRIBUTING.md), [LICENSE](../../../LICENSE), [THIRD-PARTY](../../../THIRD-PARTY.md) and `.gitattributes`.
- **Merging Pull Requests (SUP19):** the [/merge-pr](../../../.claude/skills/merge-pr/SKILL.md) skill and [merge_pr.py](../../../.claude/skills/merge-pr/merge_pr.py), the `packages.json` merge in [worktree.py](../worktree.py) `--sync` and its landing beside live sessions (`--finish`), and the pointers in [CLAUDE.md](../../../CLAUDE.md) (Git), [01-prompts.md](../../../01-prompts.md), [CONTRIBUTING](../../../CONTRIBUTING.md) and the [plan index](../00-index.md).

### Role and Login

- **Role:** `role(root)` returns `git config compprog.role` read in `root`: `contributor` when it is unset, otherwise `contributor` or `maintainer`. Any other value stops with a message naming it. This clone is set to `maintainer` (user decision 2026-10-29).
- **Calls of `gh`:** `gh(root, *args)` returns `(stdout, '')`, or `(None, reason)` when the reason is "gh not installed", the first stderr line of a non-zero exit, or "gh <cmd> timed out" after 10 s, or "gh <cmd> failed: <error>" when it cannot be executed.
- **Failed Lookup:** the claim lookup never fails a command: it reports `SKIP (<reason>)`, including `gh pr list printed no JSON`. After a SKIP the login does not call gh.
- **Longest Wait:** a brief therefore waits at most two gh timeouts (20 s), and `gaps.py` with its brief at most four (40 s), both within the 60 s SessionStart hook, which runs only the brief.
- **Login:** `login(root, ask=True, why=False)` is the GitHub login from `gh api user` (only when `ask`), falling back to `git config user.name` when that output is empty.
- **Form:** it is slugged to `[A-Za-z0-9-]` with runs joined by `-`, and becomes `user` if nothing is left; with `why` it returns `(slug, reason)`, the reason being gh's failure line or `gh api user printed no login` when gh was asked and gave none, else empty.
- **Use:** it provides the `<user>` part of a claim branch.
- **Without a GitHub Login:** when `gh api user` fails or prints no login after `gh pr list` succeeded, the login is the `user.name` slug, and where that differs from the GitHub login the user's own claim reads as STOP; while claims are open the claims line then ends `; login <slug> from git user.name (<reason>)`, or `; login user by default, git user.name giving no slug (<reason>)` when `user.name` leaves none (unset, or no ASCII letter or digit), so the cause shows.

### Claims

- **Lookup:** `claims(root, packages)` runs `gh pr list --repo <repo> --state open --limit 1000 --json number,headRefName,isDraft,author`, where `<repo>` is `git config compprog.repo` or `Ausp3x/CompProg-Library` (`REPO`; user decision 2026-10-29), so a fork's clone reads the canonical pull requests.
- **What Claims a Package:** an open pull request, draft or ready, claims a package when its head branch fullmatches `<id>-<user>` or `<id>-FU<yymmdd>-<user>` (`CLAIM`, `claim_of`) and the id, in any case, is a package's (restructure R2, 2026-12-14).
- **Two Claims:** the lowest number wins per package, so two contributors who both run `show` before either opens a pull request can both claim, and the lower number holds it.
- **Full Page:** `--limit 1000` (`CLAIM_PAGE`) reads at most 1000 open pull requests, newest first, so a full page may have cut the oldest claims, which win: it is a SKIP (`gh pr list reached its limit of 1000 open pull requests`).
- **Reserved Logins:** a login of `fu` and digits (`fu7`, `FU7-x`) cannot claim, since its branch reads as a malformed follow-up part.
- **Unreadable Output:** output that is no JSON, or JSON nested deeper than the parser recurses, is a SKIP (`gh pr list printed no JSON`), and so is valid JSON other than a list of pull requests, each with an integer `number`, string `headRefName` and `author.login`, and a boolean `isDraft` (`gh pr list printed JSON of another shape`), one bad entry included, claim or not.
- **End of a Claim:** a ready pull request stays a claim until it is merged or closed (user decision 2026-10-29).
- **Forks:** with `--repo` pinned the lookup reads the canonical repository whatever the clone's `origin` is, as a fork's clone needs.
- **Blocked Packages:** `gate(root, packages)` blocks a package claimed by someone else (the author differs from the login, case-insensitively). For a contributor it also blocks every package on Fable (model `fable`) as maintainer-only, including one the contributor claimed.
- **Claims Line:** it returns the claims line `Role: <role>; claims: none open | <k> open | SKIP (<reason>)`, after `<k> open` with the login note of Login when gh gave no login.
- **Login Lookup:** the login is looked up only when there are claims or the role is contributor.

### Commands of `plan.py`

- **`next` and `status`:** `next`, `status` and `show next` take the first ready package the gate does not block; `show next` looks the claims up once.
- **`show`:** `show` prints the claims line second, then one of four lines.
  - `STOP: <id> is <why>` when blocked.
  - `Claimed by you: pull request #n on <branch>` when the user holds the claim, with `git fetch origin <branch> && git switch <branch>` when the current branch differs.
  - For a contributor and any other package (verified ones included, for a pruning or conversion edit; user decision 2026-10-29), `Unclaimed:`, or `Claims unknown:` after a SKIP, with the claim commands to run in the checkout the session will work in: `git switch -c <branch>`, an empty claim commit, `CP_USER=1 git push -u origin <branch>` ([CLAUDE.md](../../../CLAUDE.md), Git), then `gh pr create --draft --fill --repo <repo>`.
  - The branch is `claim_branch` of the package, with the follow-up part for a verified package with open follow-ups.
- **`ready`:** `ready` starts with the claims line and marks held packages, which never enter the disjoint set. Live and claimed packages, whoever claimed them and whether ready or still waiting on a prerequisite, reserve their folders, and its Live here line names every live package; a package that is only maintainer-only does not.

### Role Line of `gaps.py`

- **Line:** `gaps.py` prints `role maintainer: step 7 lands on master`, or `role contributor: step 7 commits on branch <b> and stops before landing; repository <repo>; ` followed by `pull request #n; ` when the user holds a claim on the package, then `mark the pull request ready once verified` (user decision 2026-10-29: the pull request stays a draft until the package is done, so a merge cannot release the claim early).
- **Branch:** `<b>` comes from `claim_branch`, which `show` uses too: the user's own open claim's branch; else the current branch when it is a claim branch of the package; else `<id>-<login>`, or `<id>-FU<yymmdd>-<login>` for a verified package's follow-ups.
- **What Follows:** what step 7 then does is defined in [finish](../../../.claude/skills/finish/SKILL.md) step 7, whose `allowed-tools` pre-approve `git switch` and `git fetch` for it (user decision 2026-10-29).
- **Target:** without an argument, `gaps.py` takes as target the first whole token of the branch or worktree name that names a package, so a claim-shaped branch whose id part is no package (`ZZ99-c07-bob`) targets C07.

### Retiring a Worktree

- **By Hand:** a contributor removes their worktree and branch by hand once `/merge-pr` has landed the branch (user decision 2026-12-19): its rebase leaves the branch's tip outside `master`, so `worktree.py` reads it NOT DONE and `--remove` deletes nothing.
- **Printed Advice:** in a contributor's clone the report of such a worktree says that the maintainer lands it with `/merge-pr` and prints the removal commands (`git worktree remove '<path>' && git branch -D <branch>`), never a sync and fast-forward, which would put a second copy of the claim commit on the local `master`: `--sync` and `--finish` refuse a contributor's unmerged worktree with the same advice and change nothing, and remove a merged one as for the maintainer.
- **Maintainer's Advice:** a maintainer keeps the sync and fast-forward advice.
- **No Automatic Detection:** automatic detection of a rebased and landed branch was dropped because every form tried took some unlanded work for landed, which `--remove` would then force-delete (History, 2026-12-19).

### Tools of `/setup-check`

- **Entries:** one `Tool(name, need, exes, floor, ubuntu, arch)` per tool; `TOOLS` itself is the list of required and optional tools with their floors and packages (`CLAUDE.md`, Toolchain). `need` is None for a required tool, else the optional feature it serves; `exes` are alternatives, the first on `PATH` is used; `floor` is a minimum version, except that GCC 14 must be major 14 (`check`, below).
- **Python:** Python's floor is 3.11, the tooling floor, since `tomllib` needs it.
- **`mewt`:** mewt must be exactly the version `04-mutation.py` pins and its install line runs `04-mutation.py install` (added by SUP21, user decision 2026-11-04); on arm64 `install` builds it from source with cargo, since mewt publishes no arm64 Linux binary.
- **Optional Tools:** ccache is optional since SUP25 (builds run plain without it), and libclang, a clipboard and bash came with SUP22 (user decisions 2026-11-05 and 2026-11-06).
- **Packages:** Ubuntu 26.04 (`resolute`) and Arch, checked against the `resolute` package indexes and `Contents-amd64` and archlinux.org on 2026-10-30; the Ubuntu arm64 cross compiler is `g++-aarch64-linux-gnu` (GCC 15), the package that installs `aarch64-linux-gnu-g++`.

### Checks of `/setup-check`

- **`check`:** it returns `(False, 'not found')` when no executable is on `PATH`; a floor compares `-dumpfullversion` (compilers), `sys.version_info` (Pythons) or `git --version` (git 2.31, for `rev-parse --path-format` in `merge_pr.py`; `worktree.py`'s `merge --no-autostash` needs 2.27), and GCC 14 must be major 14; then `probe` adds problems:
  - `bubblewrap`: `bwrap` must run `touch` through an `--overlay` of a scratch directory under `/var/tmp` (where `/merge-pr` keeps its layers) with the file landing in the upper layer only (bubblewrap 0.10 and unprivileged overlayfs, which `/merge-pr` needs; added in SUP19).
  - Compilers: each compiler builds and runs a small program with `-fsanitize=address,undefined` and with `-static`, under a 256 MB memory cap when user scopes work.
  - `systemd`: `systemd-run` passes only when a `--user --scope --expand-environment=no -p MemoryMax=64M` child (the flags `_00_memory_cap` uses) reads `67108864` from its own `memory.max` (cgroup v2 with the memory controller delegated).
  - GitHub: `gh auth status` exits 0.
  - `ccache`: `ccache --print-stats` shows `cache_size_kibibyte` below 90% of a nonzero `max_cache_size_kibibyte` (0 is unlimited; stats it cannot read pass; user decision 2026-11-12).
  - LaTeX: every `\usepackage` of `01-notebook.py` resolves through `kpsewhich`.
  - Fonts: both notebook fonts are known to fontconfig (`01-notebook.py` `font_status`).
  - Site: a site engine has its modules (`06-site.py` `engine`).
  - arm64: an arm64 program built by the cross compiler runs directly with `QEMU_LD_PREFIX=/usr/aarch64-linux-gnu` (binfmt).
  - Chromium: Chromium, started with the flags, the fresh profile and the `TMPDIR` that `03-notebook_tester.py` gives it, exits 0 and dumps a title its page's script set (it refuses to start as root, and that tester then fails and stops `01-run.py`).
- **Platform:** not x86-64, or x86-64 without AVX2, FMA and BMI2, is a WARN (Core full packages need them).
- **Clone:** the clone row WARNs when the deepest mount point holding the clone in `/proc/self/mounts` (the last mounted on a tie, octal escapes decoded) has type 9p, drvfs or v9fs, a Windows drive under WSL (CONTRIBUTING), and SKIPs without a mount table.
- **User:** the user row WARNs when the effective user is root (Chromium refuses to start, and testers whose cases need a file or folder root may not read or write skip or fail) and SKIPs without user ids.
- **Role Row:** the role row is `plan.role`; an invalid value, or no git, is a FAIL.

### Grab Alias

The row and `--alias` came with SUP22 (user decision 2026-11-06).

- **Row:** a row after the role row, always WARN when not OK: the login shell's startup file (`$SHELL` basename `bash`: `~/.bashrc`; `zsh`: `$ZDOTDIR/.zshrc`, else `~/.zshrc`; any other or none: the row prints the line to add) must hold an `alias grab=` line whose last definition hands `python3` exactly this clone's `09-Contest Testing/10-grab.py`, after `$NAME`/`${NAME}` expansion (not in a value holding a single quote) and unquoted leading `~`; other forms read as differing, so the row warns where it cannot tell.
- **`--alias`:** `--alias` writes `alias grab='python3 "<path>"'` (shell-quoted when the path holds a quote, `$`, a backquote, a backslash or `!`): it replaces the last definition in place keeping its indentation, else appends with a newline when the file lacks one; a definition already running this clone is left untouched; an unknown shell or an unwritable file exits 1 with the line on stderr.

### Output and Install Lines

- **Lines:** one `OK`/`WARN`/`FAIL` line per row, then `Install:` lines for every failed tool on the distribution given as argument or read from `/etc/os-release` (`ID`, `ID_LIKE`, quoted or not; both when unknown): one `sudo apt install` or `sudo pacman -S` line for the plain packages in TOOLS order, each named once, then one line per compound, AUR or whole-command entry (`sudo snap install code --classic`); every line but an AUR hint is a command bash parses.
- **Which Tools Get a Line:** a failed tool gets an install line unless it is present and only its `gh`, `systemd-run`, `ccache` or Chromium probe failed (login, delegation, cache limit, root or snapd, where the row itself says what to do; `CONFIGURED`).
- **Exit Status:** the last line is PASS or FAIL; exit 1 when a required row fails, 2 for an unknown distribution.

### Lint of Undeclared Tools

- **What It Reads:** `undeclared(root)` reads `git ls-files` (failing when it fails), skips `OLD/` and `95-Resources/`, and returns `(file, executable)` for every literal command head (first argument or `args=`/`cmd=` of `run`, `Popen`, `call`, `check_call`, `check_output`; an `os.environ.get` or `os.getenv` head counts as its default) and `shutil.which` argument, through import aliases, whose basename no TOOLS entry declares.
- **What It Misses:** commands built from variables or passed through a local helper (`out([...])`, `checked_run([...])`) are not seen, so TOOLS declares the tools reached that way by hand (`zensical`, `mkdocs`, `oj-bundle` via `--bundler`, `g++-14` via `CXX`).
- **Cache:** `03-consistency.py` passes `undeclared(root, cache)` the git-ignored `96-Local Testing/.setup-lint-cache.json`, so a lint after an edit parses only scripts whose bytes changed (`cached_commands()`, user decision 2026-11-12): each script's commands are kept under the SHA-256 of its bytes, the whole cache under the SHA-256 of `setup_check.py` with the Python version, a damaged or foreign cache is rebuilt, a removed script's entry dropped, and an unwritable directory costs only the speed-up, leaving no temporary file.
- **Trust in the Cache:** an entry is trusted as written, since the file is local and ignored.
- **Timings:** [00-parallel.md](../../../96-Local%20Testing/Docs/00-parallel.md), Validator.
- **Validator:** `03-consistency.py` reports each pair, and any tracked text file outside `OLD` and `95-Resources` that names an absolute home directory (`/home/<name>`, bare or as a path prefix, unless a word character, `.`, `~` or `-` precedes it, as in a URL or `~/home/`).

### x86 Gate

- **Target:** `x86(compiler)` is true when the compiler (default `shlex.split($CXX or g++)`) prints an `x86_64` triple for `-dumpmachine` and exits 0, cached per compiler. `x86_only(flags, compiler)` returns the flags on such a target, else none. `cpu_runs(features, compiler)` also needs an x86-64 host whose `/proc/cpuinfo` lists every feature.
- **Runners:** every runner that passed `-march=x86-64`, `-m[no-]avx*`, `-mfma`, `-mbmi2`, `-mpclmul` or `-mpopcnt` wraps them, and its ISA variants SKIP with "target is not x86-64" elsewhere; the judge's `-march=native` and the subgraph benchmark's `native` variant are x86-only too.
- **Emulated Targets:** `native(compiler)` is true when the target's architecture is the host's (`platform.machine()`, with `AMD64` read as `x86_64` and `arm64` as `aarch64`); `scaled(seconds, compiler)` multiplies a runner timeout by 10 otherwise (qemu-user), and the judge tester's 8 MB RSS bound becomes 64 MB there, since the emulator's own RSS counts.
- **Core Headers:** the Core headers already include `<immintrin.h>` only under `__AVX2__`.
- **arm64 Check:** the arm64 check is the Arch cross compiler's quick suite under qemu-user with `ulimit -c 0` (qemu-user writes guest core dumps into the working directory).
- **Supported Systems:** CONTRIBUTING supports x86-64 Linux, WSL2 on x86-64 and an arm64 Ubuntu VM; other architectures are outside the domain.
- **arm64 Oracles:** six testers assumed x86-64 (user decision 2026-10-30: fix them here; each change is recorded in its owner's evidence): `02-debug` reads the `long double` format from `numeric_limits` and `11-rational` from the compiler's `__LDBL_*` macros (x87 64-bit or binary128 113-bit significand), its boundary cases included, `009-triangle` prints its excircle references to 40 digits, `022-convexhulltrick` uses `_Float128` for `__float128`, `001-random` builds with `-ffp-contract=off` through a per-tester flag of the `06-Miscellaneous` runner (aarch64 g++ fuses `randDouble`'s multiply-add), and `004-trie_tester.cpp` silences an aarch64 `-Warray-bounds` false positive inside `special()` only. x86-64 results are unchanged.

### Licence Files

- **`LICENSE`:** `03-consistency.py` pins `LICENSE` to the CC0-1.0 legal code by SHA-256.
- **Line Ends:** `.gitattributes` normalizes text to LF except `OLD/**` (`-text`, original bytes).
- **`THIRD-PARTY.md`:** `THIRD-PARTY.md` carries each derived file's licence text, including the Python-Markdown `fenced_code` notice that pymdown-extensions' `superfences` keeps.
- **Archive:** code derived from `OLD/algorithms.cpp` is the owner's own work and stays under CC0 (user decision 2026-10-30).

### Library Code in a Pull Request

- **`LIBRARY`:** `LIBRARY` fullmatches the algorithm folders `0[1-8]-*/…`, their testers `96-Local Testing/0[1-8]-*/…` and `96-Local Testing/00-index.md`, `97-Online Testing/src|Docs/…`, the notebook data `98-Team Notebook/02-selection.json` and `98-Team Notebook/Articles/…`, the records a package updates (`00-Guidelines/Ledgers/*`, `00-Guidelines/23-Sweep Ledgers/*`, `packages.json`, `finish-log.tsv`), and `01-prompts.md` when its text outside the plan block is unchanged (user decision 2026-11-01).
- **Outside:** everything else is outside: `.claude/`, guidelines, root files, the top-level `96-Local Testing` scripts (host-run, or shared by every suite), `00-Tools` and `Docs`, `09`, the rest of `98` (its scripts run on the host), `95-Resources` (third-party documents: licence and size are the user's call), `OLD` (user decisions 2026-11-01).
- **Hidden Paths:** outside also covers any path with a component matching `HIDDEN` (dot files and folders, `CLAUDE*.md`, `AGENTS.md`: git and agent files act in any folder, and a nested `CLAUDE.md` would reach the session as instructions; `__pycache__`, `*.pyc` and `*.so`: Python imports bytecode or an extension module in place of the reviewed source, and the diff shows only `Binary files differ`) and any path whose old or new mode is a symlink or a gitlink.
- **Renames:** `changes(base, head)` reads `git diff --raw -z --no-renames`, so a rename shows both paths.
- **Tags:** an outside path is tagged `runs on the host at checkout` (`HOST_RUN`: every `.py`, `.pyc` and `.so` file and every identifier-named package directly in `96-Local Testing/` or `00-Guidelines/13-Plan/`, the import-path folders of `03-consistency.py` and `plan.py`, so a module shadowing a standard one is caught; plus `98-Team Notebook/01-notebook.py` and `05-dependencies.py`, `setup_check.py` and `95-Resources/00-sources.py`, which `03-consistency.py` loads) or `loaded by Claude Code` (a `.claude` folder at any depth, `CLAUDE*.md`, `AGENTS.md`, the root `.mcp.json`), so the user's yes is informed.
- **`gh pr view`:** `files`, `narrowing` and `land` read it through `view`, which checks that it printed a JSON object holding every requested field with a value of its type (`PR_FIELDS`, on `plan.py`'s) and otherwise stops with one line, `gh pr view N printed no JSON` or `printed JSON of another shape`, as when `gh` fails: `files` has then written nothing, and `land` has not moved `master`, or prints its reminder when `master` already holds the gated head.

### `merge_pr.py files N`

- **Who Runs It:** maintainer only (`plan.role`).
- **Refusals:** refuses while the pull request's worktree exists (land or drop it first).
- **Pull Request:** `gh pr view` in `compprog.repo` or `REPO`; a closed or merged pull request, a base other than `master`, or a draft stops (`STOP:`; a draft's package is not done, per SUP17's draft rule).
- **Fetch:** it fetches `refs/pull/N/head` from `https://github.com/<repo>.git` into `refs/merge-pr/N` (a fetch runs nothing), refuses when the fetched head differs from `headRefOid`, and records the head, merge base, package (a claim branch `<id>-<user>` or `<id>-FU<yymmdd>-<user>` of a package in `master`'s plan, read by `plan.claim_of`, the follow-up form by user decision 2026-11-26; otherwise no package and branch `pr-N`) and reviewer model (`fable` when a Core full header, `01-Core/NN-*.hpp` without `mini`, changes, else the package's) in `.claude/merge-pr/N.json` (git-ignored).
- **Output:** it prints a `CORE FULL:` line for such headers (maintainer-only, so the user decides), every outside path, library counts per top folder, and `OUTSIDE LIBRARY: k of n paths` or `all paths are library code`.
- **DECISIONS:** its DECISIONS list (and `narrowing`'s added user-decision lines) leaves out a line whose only change is a trailing comma in place, as the last entry of a growing JSON list (`new_lines`, pairing removed and added lines by position within a hunk; SUP19 dry run).
- **Main Checkout:** every subcommand refuses to run from a linked worktree.
- **Access:** `files` and `land` need HTTPS access to `github.com`, through `gh`'s credential helper for a private repository.

### `merge_pr.py checkout N`

- **Worktree:** adds `.claude/worktrees/PR<N>` on a new branch of the recorded name at the recorded head (an existing branch of that name makes it fail and stays untouched), records that it created the branch, and runs `worktree.py --sync`; exits 0 and prints the sync lines only when worktree.py wrote nothing to stderr (where its stops go: conflicts, new validator errors) and the worktree is on its branch and based on `master`, else prints worktree.py's output and exits 1.
- **Ignored Folder:** the `.claude/worktrees/` folder is ignored by the tracked `.gitignore`, so a fresh clone's main checkout never lists the worktree as untracked (SUP19 dry run, when `gates` still required a clean main checkout: it had been ignored only by the `.git/info/exclude` entry Claude Code writes).
- **Before Checkout:** `run`, `gates` and `land` on a record whose worktree does not exist refuse with `#N is not checked out`.

### Merge of the JSON Files

- **Which Conflicts:** during `--sync`, a conflict confined to `packages.json`, `95-Resources/99-sources.json` and `01-prompts.md` is resolved from the index stages (1 base, 2 `master` side, 3 the replayed commit) by `merge3`:
  - Values compare as canonical JSON (so `1`, `1.0` and `true` differ); a change on one side wins over the unchanged other; objects merge per key and lists of objects with a string `id` (the `packages` list) or `file` (the `resources` list) per entry.
  - A package's `followups` merge as sets, keeping what either side added and dropping what either closed (user decision 2026-11-26).
  - A value both sides changed differently (a field, a deletion against a modification, an add/add or deleted file, a side that is not JSON) or such a list repeating an id is a clash that aborts the rebase naming its path (`packages.json.packages[SUP19].note`).
- **Other Failures:** any other failure inside the conflict loop (a failing `render`, a git error) also aborts the rebase before it propagates.
- **Order:** the merged order is `master`'s unless only the pull request reordered the shared ids, with each one-sided id after its nearest placed predecessor, and `plan.py render` then re-renders the plan block (no reordering since restructure R2: the order is stable).
- **`finish-log.tsv`:** `finish-log.tsv` stays a union merge (`.gitattributes`).

### Landing beside Live Sessions

These rules come from SUP19 follow-up 3 (user decisions 2026-12-19 and 2026-12-20).

- **Command:** `worktree.py --finish`, which `land` and maintainer worktree landings run, lands with `git merge --ff-only --no-autostash --no-overwrite-ignore`, which writes every changed path and the index and refuses to overwrite an edited, untracked or ignored file or to stash anything (git 2.27 or later, for `--no-autostash`; an older git refuses the merge with `master` unchanged).
- **One at a Time:** one landing runs at a time in a checkout: after waiting for `index.lock` it holds an exclusive lock on `worktree-finish-pending.lock` in the git directory until the fast-forward and its report of it are done, and another refuses, after waiting up to 5 s, as it does beside a running `land.py` or a `plan.py` save that takes longer; every `--finish` probes that lock before it reads a stopped landing's folder, so it never reads one a running landing is writing.
- **Refusals:** it refuses first, with `master` unchanged, while the landing run lacks a recorded pass for the files of the branch (`05-testing.md`, Landing Run; `07-checks.py --landed`, run from the worktree; for a pull request's worktree the record of its gates counts instead; user decision 2026-12-24), while a stopped landing's folder (below) stays, when `master` is no ancestor of the branch (another landing since the sync).
- **Edited Paths:** it also refuses when a path the branch changes has uncommitted edits at, under or above it in the main checkout (an untracked file, a nested repository or a git-ignored file included) other than `land.py`'s shared plan files (`packages.json`, `finish-log.tsv`, `01-prompts.md`, the root `00-index.md`).
- **Kept Copies:** copies of those with uncommitted edits are kept: leaving them older than `master` would let that session's next `land.py` re-file closed follow-ups or restore old statuses, so the landing is merged three ways into them, keeping the other session's edits (user decision 2026-12-20): `packages.json` by `merge3` in `master`'s order (as `--sync`), `finish-log.tsv` as a union of lines, the other two by `git merge-file` with their generated blocks left to `plan.py render`, which then runs; all as UTF-8.
- **Refusals with Kept Copies:** with such copies it also refuses on staged edits to them (as `land.py`), a copy deleted or not a regular file (a symlink), a field both sides changed differently, a shared file the landing deletes, a copy it cannot write, a merge, rebase, cherry-pick or revert in progress and unreadable session records (without them, unreadable records only add a `note` line).
- **Saving the Copies:** it then saves each copy and its merged text in a new folder `worktree-finish-pending/` of the git directory (`orig/`, `merged/`, `state.json` with the branch, both tips and the copies), sets each copy back to `master`'s text after checking that neither it nor its index entry changed since it was read, merges, writes the merged text (atomically, a temporary file renamed over it) into each copy that still holds the text git wrote, deleting that copy's saved texts, renders and deletes the folder.
- **Copy Written after the Merge:** a copy a session wrote after the merge keeps its text (but for the generated blocks the render rewrites) and waits for a hand merge: the folder stays, the error and the `notify` text say so, and `--finish` ends with status 1, so that the worktree and `land`'s record stay until a rerun after the hand merge.
- **Refused Merge:** a refused merge (an edit since, a held `index.lock`, `master` moved) gives each copy its edits back and deletes its saved texts, unless it was written meanwhile: that one stays, its earlier edits in `orig/`, and the error and a `notify` line to the other sessions say to merge them by hand.
- **Index:** the index follows `master` throughout, so no stop leaves a commit that would revert the landing.
- **After a Stop:** while the folder stays after a stop, every `--finish` refuses (a merged branch would otherwise be reported done) and prints the commands that finish it, to run at once: `cp` of each saved text over a copy that still holds the text it was set to, `plan.py render` once `master` moved, and the folder's removal; when a copy changed since, it is named for a hand merge, and the render and the removal come only after it.
- **Unreadable Folder:** an unreadable folder, or one whose tips `master` matches neither, is left to the user.
- **Failing Render:** a failing render is a `warning` line and part of the `notify` text.
- **Remaining Windows:** Windows stay, since no session takes a lock on these files: an edit to a copy between its last check and the write that follows it (its set-back, its merged text or its edits given back) is overwritten, and so is one to `01-prompts.md` or the root `00-index.md` while `plan.py render` reads and rewrites them.
- **Signals and Notices:** SIGTERM, SIGINT and SIGHUP wait from the first write until the report is printed (SIGKILL cannot be held): one `notify   <name> [<session id>]: <message>` line per other live session in the main checkout (`land.py`'s `sessions`, the caller's own session and process excluded), which the skill sends with SendMessage, followed after a failure past the move by the commands above.
- **Other Scripts Meanwhile:** while the folder stays, `land.py` and every saving `plan.py` command refuse too, and both hold the landing lock shared while they run, so that no `--finish` lands meanwhile ([00-landing.md](00-landing.md), Contracts, Stopped Landing).

### Sandbox

- **File System:** `sandbox` runs a command under bwrap:
  - `/` read-only.
  - `/run` (the user bus), `/mnt`, `/media`, `/srv` and the home directory hidden by tmpfs.
  - The home's `PATH` directories and the repository's git common directory bound back read-only, with the other worktrees' git directories hidden (only this worktree's stays).
  - The worktree through an overlay (`--overlay-src`, bwrap 0.10 or later) whose upper and work directories, like the private `/tmp` and `/var/tmp`, live in a fresh `/var/tmp/merge-pr-*` directory deleted afterwards (modes reset first).
  - The main checkout's `09-Contest Testing/.grab-cache` (made when missing) back at its own path through a second such overlay, since `10-grab.py` keeps every worktree's index there. grab thus finds the records of every header that neither changed nor includes a changed one, and stores new ones for the rest of that command.
  - A pull request that changes grab's analysis, which makes every record invalid, builds its index once per command.
  - A read-only index would stop grab at the first record it stores.
- **Nothing Reaches the Worktree:** nothing a command writes reaches that index, and nothing it writes reaches the real worktree, so no bytecode cache, rewritten `.git` file or nested repository planted there can later run in host code such as the next `--sync` (user decision 2026-11-01: overlay rather than cleaning up after the run).
- **Processes:** no network, IPC, PID or UTS sharing, `--die-with-parent --new-session`.
- **Memory and Tasks:** `sandboxed` wraps it in `_00_memory_cap.capped` (systemd user scope, `MemoryMax`, no swap, `OOMPolicy=continue`) plus `TasksMax=4096`, once the memory gate ([00-harness-review.md](00-harness-review.md), Memory Admission Gate) admits its cap, so a gate or a `run` waits for another session's timed run instead of disturbing it. It reserves the whole cap and not the recorded peak, which leaves out the compiles a tester runs in scopes of their own and which in the sandbox run inside the cap; the seconds a gate prints include that wait, its time limit does not.
- **Environment:** the environment is only `PATH HOME USER LANG LC_ALL TERM` (systemd-run also gets `XDG_RUNTIME_DIR` and `DBUS_SESSION_BUS_ADDRESS`, which bwrap unsets) plus `TMPDIR=/tmp`, `CCACHE_DISABLE=1` (no shared cache to poison) and `CP_MEMORY_CAPPED=<cap>`, so a tester's `ensure()` reports its peak without re-capping.
- **Time Limit:** a gate times out after 7200 s (exit 124).
- **Missing Tools:** without bwrap or capped scopes it refuses.
- **Not a Virtual Machine:** isolation is bwrap plus the memory and task caps, not a VM: a kernel or bwrap escape is out of scope, and the sandbox can still read the system outside the home directory and the hidden mounts, and the repository's objects, refs and stashes.
- **What Leaves It:** nothing leaves it but the gate logs, which reach the session as text, like the diff, and which the skill treats as data.
- **Disk:** disk use is not capped: the overlay's upper layer and the private `/tmp` live on disk under `/var/tmp`, since a size-limited tmpfs would count against the memory cap (user decision 2026-11-01).

### `merge_pr.py narrowing N`

This command came with restructure R1 (user decision 2026-12-11).

- **Sections:** what the pull request narrows against `master`, in six titled sections: operations removed or renamed in inventory rows, row statuses lowered, omissions added to `omissions.md`, Contracts or Limits sections changed in evidence documents, test lines deleted, and added lines that say `user decision` (a contributor writes `contributor decision <date> (<login>)`); the pull request body follows, fenced as untrusted text.
- **Use:** `/merge-pr` step 1 asks the maintainer about each item.

### `merge_pr.py gates N`

- **State of the Checkouts:** the worktree must be clean and based on `master`, and the main checkout on `master` without uncommitted edits to the code `gates` and `land` run from it (`TOOLS`: `merge_pr.py`, `plan.py`, `worktree.py`, `land.py`, `_00_memory_cap.py`, `_00_memory_gate.py`, `_00_inputs.py`, `_00_records.py`, `_00_leftovers.py`).
- **Other Edits:** other sessions' uncommitted edits elsewhere do not matter: `master`'s plan and its `plan.py doctor` baseline come from a throwaway detached checkout of `master` under `/var/tmp`, removed before the first gate runs (a kill in those seconds leaves it registered; `git worktree remove` cleans it).
- **Gates in Order:** in order:
  - `03-consistency.py` (which runs `plan.py check`), `plan.py doctor`.
  - For each suite (through `plan.tests_for`, the testers of the package's targets in `master`'s plan, which the pull request cannot edit away, and of every inventory target it changes, plus every tester it changes and every tool tester whose docstring names a tool script it changes, a script none names being a FAIL; user decision 2026-12-24) a quick pre-flight at 2048 MB, and only if it passes `--mode full --seed 1` with `CXX=g++` and `CXX=g++-14` (`--mode quick` there for a Core full header's tester, `05-testing.md`, Package Checks) at the entry's `ensure(mb=…)` cap (at most 16384 MB) or 4096 MB.
  - Two runs of `07-checks.py --headers <changed library headers> --all --jobs 1` (`--all`: the landing stages too, `05-testing.md`, Landing Run), `checks` (the coverage run, the printing comparison, one stress round and the quick runs of the headers' includers) and `extraction` (`05-extraction.py ops` and `lite --check`), with no mutation sample (user decision 2026-12-21, replacing the sample of restructure R1; `05-testing.md`, Package Checks).
  - `02-integration.py` (its declared 8192 MB), with `--sanitizers` when the pull request changes a `01-Core` header, a Core test or what builds them (`CORE`; user decision 2026-12-22).
  - `03-workspace.py --check`.
- **Overview Gate:** `09-overview.py check` runs on every changed document that has an Overview.
- **Migration:** the `migration` stage (`08-migration.py --check --changed`, user decision 2026-12-20) runs after `plan.py doctor` in a third `07-checks.py` run.
- **Missing Tester:** a tester `master` has for the package's targets, or any tester among the changed paths (read with `--no-renames`, so a deletion beside an identical new file still shows), that the worktree lacks is a FAIL; a deliberate deletion is landed by hand.
- **Logs:** logs go to `.claude/merge-pr/N/`.
- **One at a Time:** gates run serially, so a large package's full suites take as long as their sum (the DS01/DS02 run took about 17 minutes; user decision 2026-11-01).
- **Encoding:** a non-UTF-8 entry point reads with replacement characters.
- **Record:** the record stores the tested head, the `master` it ran over, whether all passed, and one entry per slow gate that passed.
- **Fixed Numbers:** 7200 s per gate, a 16384 MB ceiling on declared caps and `run --mb`, 4096 tasks, a 2048 MB quick pre-flight, `--seed 1` (user decision 2026-11-01).

### Slow Gates

- **Short Gates:** the short gates (consistency, doctor, migration, overview, workspace) run every time.
- **Carried Results:** each other gate, once it passes, records the head, its command with `CXX`, the tool versions (`versions`: compilers, linker, libc, interpreters, `wine`, and the blobs of `merge_pr.py` and `_00_inputs.py`) and the files it builds or reads. A later `gates` prints `CARRY` and does not run it while none of these changed, whatever moved (a fix, a rebase onto a newer `master`, nothing after a stopped run), else `RERUN` with the first reason (user decision 2026-12-22, replacing the documents-only re-gate of 2026-11-09).
- **Record:** the record is written after each gate, replaced whole, so a stopped or failed run resumes at the gate it had reached; `--fresh` ignores every entry.
- **Edits during a Gate:** a gate during which the worktree's head moved or a file in it changed fails and records nothing; an edit undone before the gate ends goes unseen, so nobody edits the worktree meanwhile.
- **`REVIEW` Lines:** `REVIEW` lines name the library files that `master` changed since the gates last ran and that a suite or `checks` reads: the review repeats for them (`/merge-pr`, step 6), and the record keeps the list for a resumed run.

### What a Slow Gate Reads

- **Lists:** the lists come from this checkout's [`_00_inputs.py`](<../../../96-Local Testing/_00_inputs.py>), which reads the worktree as text and runs nothing of it (`slow_gates`).
- **Suites and `checks`:** a suite and `checks` read their testers, the files of the same number, the modules they import, every header these name (its file name in the text, its folder the tester's or in the text too, else every header of that name) and the include closure; and of each test folder concerned the files that belong to no row (`00-…`, `_…`).
- **Suite of a Tool:** the suite of a tool (`96-Local Testing/00-Tools`), whose subjects are loaded by path, reruns after any change.
- **More for `checks`:** `checks` adds the testers that use a changed header, `06-compare.py`, `07-checks.py`, `plan.py` and the headers' `Coverage run` and `Machine code` lines, which can skip a coverage run (`covered`).
- **`extraction`:** `extraction` reads every header, since grab indexes them all, grab's own files, `05-extraction.py` and, of the inventories, notes, evidence, plan and notebook selection, only what concerns the changed headers (`facts`: their rows, Core's mini rows, `no Lite form` and `full-only until` lines, statuses of their packages and of open ones whose support targets they are, selection).
- **`integration`:** `integration` reads every header, the Core tests and the workspace template.
- **Shared Files:** all read `96-Local Testing/_*` and `00-*.hpp`.
- **Python Modules:** a changed Python module concerns every gate that runs one.
- **Kinds of Paths:** a path is library code, a test or a tool (`CODE`), which concerns the gates that read it, or a file no slow gate reads (`UNREAD`); a path that is neither, a symlink or a nested repository reruns every slow gate, and so does a recorded head that git no longer has.

### `merge_pr.py run N -- CMD`

- **Command:** one command sandboxed and capped the same way (default 4096 MB, `--mb` up to 16384), output to the terminal; the command is taken only after `--`.
- **Reviewer:** `@reviewer` runs the worktree's code only this way, by the skill's instruction, which nothing enforces; after landing, the library code runs unsandboxed in later sessions, so the review is the guard (user decision 2026-11-01).

### `merge_pr.py land N` and `drop N`

- **Passed Record:** refuses unless the record says passed on the worktree's current head.
- **Moved `master`:** when `master` moved since, it rebases with `worktree.py --sync` and, when every slow gate carries over, runs the short gates and goes on; else it stops with `master` unchanged, after a `NEEDED` line per slow gate with its reason, a failed short gate or a conflict. The same follows, up to twice, when another session lands between that and the fast-forward, which `worktree.py` refuses then (user decision 2026-12-22).
- **Open Pull Request:** it also refuses unless `gh pr view` still shows the pull request open with the gated head (a push since `files` would otherwise be dropped by the close).
- **Steps:** then it runs `worktree.py --finish` (fast-forward beside live sessions, above; remove worktree and branch; its `notify` lines, which `/merge-pr` step 6 sends), prints `CP_USER=1 git push origin master` and `gh pr close N --repo <repo> --comment …` for the user, and only then deletes `refs/merge-pr/N` and the record, so that a stop before the print leaves a rerun the resume path below.
- **Never:** it never pushes, closes or comments.
- **Signals:** it refuses like `gates` on the main checkout, and holds SIGINT, SIGTERM and SIGHUP from `worktree.py`'s start, which decides when a stop may end that, until the commands are printed.
- **Stopped after the Move:** when `master` already holds the worktree's head (a `land` stopped after the move), the record must still show the gates passed on that head, and `gh` must not show a newer head (if it cannot be asked, the close command comes with a reminder to check the head first); `--finish` then refuses while that landing's folder stays (above), else only removes the worktree, and `land` prints the same commands and cleans up.
- **Worktree Already Gone:** with the worktree already gone (`--finish` ended, the print not reached), a passed record whose tested head `master` holds takes the same path without `--finish`, deleting the branch if it stayed; any other record without a worktree refuses as before checkout.
- **`drop N`:** removes the worktree, the branch only when `checkout` created it and it still exists (`files` rerun after the worktree is gone keeps `created`), and the fetched ref, checking each step; on any failure it lists them and keeps the record, else deletes the record.

## Results

### Provenance Audit (2026-10-30)

- **Search:** a read-only agent searched every evidence document and ledger outside `OLD` and `95-Resources` for adapted, ported, transliterated, copied, derived, verbatim and licence words and catalog names, and all code, the notebook, site, workspace and judge sources for attribution notices, copyright, SPDX and source URLs, then fetched each source's licence.
- **Third-Party Code:** Third-party-derived code exists only in `98-Team Notebook/06-site.py` and `_06_markdown.py` (since 2026-12-23, when the ported Python-Markdown rules left them and their tester) and `96-Local Testing/04-Graphs/035-subgraph_enumeration_tester.cpp` ([THIRD-PARTY](../../../THIRD-PARTY.md)); no PyRival code is in the repository.
- **Public Domain:** the SplitMix64 finalizer is Vigna's public-domain dedication.
- **Original Code:** cases where a document names a source without a copy statement (`01-template` `indexed_map`, the `11-rational` hash, ACL lazysegtree, the ecnerwala fold, the sortedcontainers policy, `04-Graphs` 21 and 24, `03-Geometry/005-closestpair` from the owner's `OLD` notebook) are original by user decision 2026-10-30.
- **Archive:** `OLD`, which holds the co-authored team notebook, is excluded from CC0 with no licence granted (user decision 2026-10-30, after the review).
- **Licence Texts:** licence texts were fetched from each project's repository on 2026-10-30; `LICENSE` is the CC0-1.0 legal code, identical (SHA-256 `a2010f34…0499`) from creativecommons.org and SPDX.

### End-to-End Run of a Claim (2026-12-19)

- **Script:** a script, git-ignored and kept for SUP19's dry run at `.claude/finish/SUP19-proto/e2e-git-side.sh` (the package id its argument), made a shallow bare clone of `master` as `origin` with the working-tree `plan.py`, `worktree.py` and `gaps.py` committed on it, then a contributor clone (`compprog.role` unset) with a worktree.
- **Claim:** there `plan.py show SUP17` read the live pull requests of the canonical repository through `--repo` from a clone whose `origin` is a local path, the fork case, and printed `Unclaimed` with `SUP17-FU261219-Ausp3x`; its commands ran as printed but for `gh pr create`, which writes to GitHub, and the claim branch reached `origin`.
- **Role Line:** `gaps.py` on that branch printed the contributor role line naming it.
- **Landing:** a commit and push on the branch stood in for `/finish` step 7; a maintainer clone moved `master`, rebased the branch onto it, fast-forwarded and pushed `master`; after `git pull`, `worktree.py --remove` deleted nothing and printed the hand removal, which then removed the worktree and branch.
- **User's Run:** the user's run on the final code of `/finish SUP17` with the kept script passed.
- **Pull Request Side:** the pull request and `merge_pr.py` side of the flow ran end to end in SUP19's dry run of 2026-12-20, which extended the script (Dry Run of a Pull Request, below).

### Dry Run of a Pull Request (2026-12-20)

It is SUP19's follow-up 2; that `/finish` step 7 is simulated is a user decision (2026-12-20).

- **Script:** the script, git-ignored at `.claude/finish/SUP19-proto/e2e-git-side.sh` with its stand-in `fake_gh.py` (pull requests in a JSON file, `refs/pull/N/head` kept on the bare `origin` as GitHub keeps it; no GitHub read or write), cloned `master` shallowly as a bare `origin` with the working-tree `plan.py`, `worktree.py`, `gaps.py`, `land.py`, `merge_pr.py` and `.gitignore` committed on it, then a maintainer clone (`url.<origin>.insteadOf` for the fetch of `files`) and a contributor clone.
- **Claim:** in the contributor's worktree `plan.py show MI17` printed `Unclaimed` with `MI17-FU261220-bob-contrib`, and its claim commands ran as printed, `gh pr create --draft` included; `show` then printed `Claimed by you: pull request #1`.
- **Draft:** `merge_pr.py files 1` stopped on the draft.
- **Simulated `/finish`:** the contributor's `/finish` step 7 was simulated: `gaps.py` named the claim branch; a History line with a planted `user decision`, a filed follow-up and a finish-log line were committed and pushed, the report went into the body (`gh pr edit --body-file`), and `gh pr ready` followed.
- **Review Lists:** after `master` moved (another filing), `files` named MI17, found every path library code and listed the planted line alone under DECISIONS; `narrowing` listed it under the user-decision lines and printed the body fenced.
- **Checkout and Gates:** `checkout` rebased onto `master` with both filings kept; `gates` passed consistency, plan doctor, the MI17 suite quick and full on `g++` and `g++-14`, integration with sanitizers (1706 s, cold without ccache beside another session's build) and the workspace check.
- **Landing:** with a live session's uncommitted filing in the maintainer's `packages.json`, `land` fast-forwarded `master`, merged the landing into that copy (all three filings present, the live one not on `master`, index entries at `master`, `plan.py check` ok) and printed the push and close commands, which then ran against the bare `origin` and the stand-in.
- **Removal:** the contributor's `worktree.py --remove` deleted nothing and printed the hand removal, which removed the worktree and branch.
- **Defects Found:** earlier runs that day found two defects, fixed before this one: DECISIONS counted MI17's older follow-up line, which had only gained a comma (`new_lines`), and `gates` refused a fresh clone, whose `.claude/worktrees/` only Claude Code's `.git/info/exclude` had ignored (now in `.gitignore`).

### First Real Pull Request (2026-12-22)

In pull request #5 (GR02, before SUP50), `files`, `narrowing`, `checkout`, `gates` and `land` ran against GitHub, and the last full gate run took about 80 minutes, 3,253 s of it integration with sanitizers (peak 7,228 MB). It landed as `1e11f67`.

## Feature-to-Test Map

### Roles and Claims

Tester: [08-plan_tester.py](<../../../96-Local Testing/00-Tools/08-plan_tester.py>). A fake `gh` alone on `PATH` answers from fixtures, can fail, sleep or print non-JSON, and logs its arguments. Roles come from `GIT_CONFIG_COUNT` overrides with the global and system configs at `/dev/null`. Synthetic repositories in `/tmp` carry their own plan, finish log and live files, and the real repository is only read. The oracles are re-derived in the tester.

| Feature | Test |
|---|---|
| role | `test_role_unset_and_values`, `test_role_reads_root`, `test_role_invalid` |
| gh (10 s timeout, exec errors) | `test_gh_success_and_failure`, `test_gh_missing`, `test_gh_timeout`, `test_gh_not_executable`, `test_syn_gh_not_executable` |
| live (worktree directory name and branch, whole tokens only; a claim reduced to its id) | `test_syn_live_worktrees`, `test_syn_ready_text_reservations` |
| config, claims repository (default and override) | `test_config_and_claims_repo` |
| login (gh only when asked; no gh after a SKIP; the user.name note in the claims line, only while claims are open, and the default note without a user.name slug) | `test_login`, `test_login_ask_false`, `test_login_fallbacks`, `test_login_random`, `test_gate_maintainer`, `test_gate_contributor`, `test_gate_random` |
| claim_of and claims | `test_claim_of`, `test_claim_of_random`, `test_claim_of_ascii_id` (both branch forms, id and follow-up part in any case, malformed follow-up parts, junk, ASCII ids only), `test_claims_fixture` (exact arguments, follow-up claims, malformed branches, lowest number, SKIP, non-JSON and JSON nested past the parser's recursion, JSON of another shape alone and beside a good entry, a full page of 1000), `test_claims_random` |
| gate | `test_gate_maintainer`, `test_gate_contributor`, `test_gate_random` |
| claim_branch | `test_claim_branch`, `test_claim_branch_random` |
| ready skip; next, status, show next (one claim lookup; `gaps.py next` one beside its brief's) | `test_ready_skip`, `test_ready_random`, `test_syn_show_next_and_status_text`, `test_syn_next_cli`, `test_real_next_status_show_next`, `test_real_all_claimed`, `test_real_next_random` |
| show (STOP, Claimed by you, Unclaimed, Claims unknown, `--repo`, a login note holding SKIP read as Unclaimed) | `test_syn_show_gate_line_and_stop`, `test_syn_show_unclaimed`, `test_syn_no_json_skip`, `test_real_show_stop_and_claims`, `test_real_show_unclaimed` |
| ready_text (reservations by waiting packages too) | `test_syn_ready_text_reservations`, `test_syn_ready_text_waiting_reserve`, `test_real_ready_text`, `test_real_ready_text_random` |
| gaps.py role line (claim branch, repository, own pull request number, draft) and its no-argument key on a claim branch | `test_gaps_role_line`, `test_real_gaps_role_line` |
| contributor advice: a rebased and landed branch stays NOT DONE, `--remove` deletes nothing, the report prints the hand removal and no sync, `--sync` and `--finish` refuse an unmerged worktree and change nothing and `--finish` removes a merged one; a maintainer keeps the sync and fast-forward advice | [10-merge_tester.py](<../../../96-Local Testing/00-Tools/10-merge_tester.py>) `test_contributor_advice` |

### Setup, Portability, and Licensing

Tester: [09-setup_tester.py](<../../../96-Local Testing/00-Tools/09-setup_tester.py>). Fake executables in a temporary `PATH`, synthetic git repositories in `/tmp`, roles through `GIT_CONFIG_COUNT`, patched `out`, `platform.machine` and `/proc/cpuinfo` reads; oracles re-derived in the tester (an independent os-release parser, install-line builder, `\usepackage` scanner and PATH scan).

| Feature | Test |
|---|---|
| TOOLS | `test_tools_entries`, `test_tools_required_set`, `test_tools_optional_features`, `test_tools_floors` |
| check: versions and floors | `test_version_commands`, `test_version_parse`, `test_check_gcc16`, `test_check_gcc14`, `test_check_git`, `test_check_python`, `test_check_pypy`, `test_check_unknown_version`, `test_check_missing`, `test_check_alternatives`, `test_check_probe_problems` |
| probes | `test_probe_compiler_build_fails`, `test_probe_compiler_run_fails`, `test_probe_compiler_passes_and_capped`, `test_probe_real_compilers`, `test_probe_systemd`, `test_probe_gh`, `test_probe_lualatex`, `test_probe_fonts`, `test_probe_site`, `test_probe_qemu_missing_cross`, `test_probe_qemu_cross`, `test_probe_bwrap_out`, `test_probe_bwrap_fake`, `test_probe_bwrap_real`, `test_probe_other_tools_none`, `test_probe_python_modules` (PyYAML and libclang), `test_probe_chromium`, `test_probe_chromium_real` (oracle: a blank page dumped in its own profile) |
| platform, clone, user, role | `test_user_ids`, `test_user_no_ids`, `test_user_real` (oracle: the `Uid` line of `/proc/self/status`), `test_clone_linux`, `test_clone_windows_drive`, `test_clone_last_and_escaped`, `test_clone_no_table`, `test_clone_real` (oracle: the mount point by `os.path.ismount`, its type from `/proc/self/mountinfo`), `test_platform_aarch64`, `test_platform_x86_all`, `test_platform_x86_lacks_bmi2`, `test_platform_x86_lacks_several`, `test_platform_real`, `test_role_unset`, `test_role_overrides`, `test_role_invalid`, `test_role_without_git`, `test_role_read_in_root` |
| distro, install | `test_distro_explicit`, `test_distro_os_release`, `test_distro_unreadable`, `test_install_exact`, `test_install_mewt`, `test_install_shell` (`bash -n` on every line but an AUR hint, each package once, only package names), `test_install_empty`, `test_install_random` |
| lint | `test_commands_forms`, `test_commands_random`, `test_undeclared_synthetic`, `test_undeclared_not_a_repo`, `test_undeclared_real`, `test_undeclared_cache`, `test_lint_cli_real` |
| grab alias | `test_alias_rc_file`, `test_alias_line_runs`, `test_alias_check_cases`, `test_alias_check_shells`, `test_alias_write`, `test_alias_write_shells`, `test_alias_cli` (oracle: bash runs the file's alias lines with a fake `python3`); the CLI rows below with a temporary `HOME`, and read-only on the real `HOME` in `test_cli_real` |
| CLI | `test_cli_fake_path`, `test_cli_fake_required_pass`, `test_cli_main_labels`, `test_cli_bad_distro`, `test_cli_without_git`, `test_cli_random`, `test_cli_real`, `test_cli_real_ubuntu` |
| x86 gate | `test_isa_x86_triples`, `test_isa_cache`, `test_isa_default_cxx`, `test_isa_x86_only`, `test_isa_cpu_runs_fake`, `test_isa_cpu_runs_real`, `test_isa_native`, `test_isa_scaled`; runners: the quick suite on x86 (unchanged variants) and with a fake `aarch64` compiler (`05-montgomery`, `21-bitset`: no x86 flag reached the compiler, AVX2 variants SKIP) and under qemu-user with the arm64 cross compiler (Commands) |
| consistency checks | `03-consistency.py` on the repository (no errors) and with a scratch file holding a `/home/<name>/` path added intent-to-add (reported, then removed); the `LICENSE` pin caught a corrupted copy (two altered lines), restored from the fetched legal code |

### Merging Pull Requests

Tester: [10-merge_tester.py](<../../../96-Local Testing/00-Tools/10-merge_tester.py>); its docstring lists the fixtures, mode coverage and oracles. Synthetic repositories in temporary directories, a fake `gh` alone on `PATH`, roles and a `https://github.com/` rewrite to a local bare repository through `GIT_CONFIG_COUNT`; the real repository is only read.

| Feature | Test |
|---|---|
| merge3 | `test_merge3_exact`, `test_merge3_strict` (canonical JSON, repeated ids), `test_merge3_random` (schema-driven brute-force merge), `test_merge3_disjoint_random`, `test_merge3_same_field_random` |
| order | `test_order_exact`, `test_order_random` |
| sync loop, merge_json and render | `test_sync_packages_conflict`, `test_sync_same_field_clash`, `test_sync_followups`, `test_sync_sources`, `test_sync_other_file_conflict`, `test_sync_prompts_only`, `test_sync_prompts_outside_block`, `test_sync_plan_deleted`, `test_sync_plan_not_json`, `test_sync_two_commits`, `test_sync_random`, `test_sync_resolver_fails` (each scenario proven conflicting by `git merge-tree`) |
| a changed tool script without its tester changed, or a changed C++ file of a tester: that tester a suite; an unnamed script a FAIL, and named when `land` stops | `test_suites`, `test_gates_unnamed_tool` |
| a changed list of the lines a document excuses reruns `checks` | `test_stale` |
| the recorded passes of a removed worktree kept, the newer of two, none of a pull request | `test_finish_unproved` |
| library code, HIDDEN, HOST_RUN, AGENT, changes | `test_classify_exact`, `test_classify_random`, `test_classify_old_mode`, `test_files_claim`, `test_host_run_coverage` (every repository file `03-consistency.py` and `plan.py render` execute, traced by a `sitecustomize`), `test_host_run_shadow` |
| `gh pr view` output that is not JSON or of another shape | `test_files_gh_junk` (`files`: empty, text, cut short and deeply nested output, a lone surrogate, non-objects, each field missing and of another type), `test_narrowing`, `test_checkout_land`, `test_land_resume` (`master` already holding the gated head) and `test_land_follow_gh_junk` (after `land` rebased onto a moved `master`) |
| files | `test_files_requires_maintainer`, `test_files_refuses_linked_worktree`, `test_files_stops`, `test_files_moved`, `test_files_claim`, `test_files_not_claim`, `test_files_core_full`, `test_files_decisions` (with JSON lists that grow, shrink, move a line and repeat one: only the move and the repeat count) |
| checkout, land, drop | `test_checkout_land`, `test_land_resume` (a land stopped after the move: refused without a passed record or when `gh` shows a newer head, finished with a reminder when `gh` cannot be asked; with the worktree gone, refused without a passed record and finished again with one), `test_checkout_exit_status`, `test_checkout_refusals`, `test_checkout_failures`, `test_drop`, `test_drop_keeps_branch`, `test_drop_branch_gone`, `test_drop_failure`, `test_run_cli` (refusals before checkout) |
| sandbox, sandboxed, run | `test_sandbox_probe` (no TCP or DNS, read-only `/` and git directory, hidden home and repository, PATH directories kept, no `/run/user`, systemd-run fails, private `/tmp`, PID namespace, environment, `memory.max`, `pids.max`), `test_sandbox_memory_kill`, `test_sandbox_exit_status`, `test_sandbox_timeout`, `test_sandbox_unavailable`, `test_sandbox_worktree_under_tmp`, `test_sandbox_gitfile` (`.git` not writable, replaceable or deletable; the fsmonitor git-directory attack runs on an unsandboxed control and fails in the sandbox), `test_sandbox_overlay` (writes land in the upper layer only), `test_sandbox_grab_cache` (the grab index readable, written, replaced and deleted inside, unchanged outside and for the next command; a missing one made, empty), `test_sandbox_memory_gate` (starts after a running timed run ends and holds a reservation of its cap), `test_sandbox_hidden` (`/mnt`, `/media`, `/srv`, other worktrees' git directories), `test_sandbox_scratch_symlink`, `test_run_cli`, `test_run_cli_mb_after_n`, `test_run_overlay` |
| narrowing | `test_narrowing` |
| landing beside live sessions | `test_finish_beside_sessions` (refused with `master` unchanged: an untracked file at and under paths the branch adds, a clashing note, staged plan edits; landed: both notes in the merged `packages.json`, its index entry at `master`, changed files written, a deleted one removed, a second render changing nothing, one `notify` line for the other session and none for the caller's; a branch changing only plan files), `test_finish_lock_held` (an `index.lock` held past the 30 s wait, during which a `plan.py` save goes on), `test_finish_lock_released` (the landing lock free while the worktree is removed; refused where `flock` fails), `test_finish_two_copies` (`packages.json` and `01-prompts.md` kept: a refused merge gives back the copy nothing wrote and deletes its saved texts, so a rerun names only the one written meanwhile; a `packages.json` written after the merge waits for a hand merge with status 1 while the merged and rendered `01-prompts.md` is not named), `test_log_union` (the `finish-log.tsv` union for every mix of trailing newlines, no blank line), `test_finish_race_and_signal` (`master` moving before the merge, the copy given back; a SIGTERM or SIGHUP in the update window, the report still printed through a pipe), `test_finish_merge_cases` (refused: `master` off the branch's ancestry, an untracked nested repository, a merge in progress, edits staged during the merge, a deleted `finish-log.tsv`; landed: both sessions' log lines, a deleted symlink and its emptied folders removed; a merge failing on a held `index.lock` refused with the copy given back), `test_finish_late_and_failures` (refused: edits at the merge with `merge.autostash` set, a copy written meanwhile keeping its new text with its earlier edits in `orig/`, named in the `notify` line and alone (not the copies given back) by a rerun for a hand merge before the folder's removal; a git-ignored file written at a path only the branch adds; a corrupt `state.json`; a copy not JSON or not writable; git-ignored files at and above force-added paths; text outside the generated block of `01-prompts.md` changed on both sides; landed: a copy written after the merge keeping its text, with status 1, the error, the `notify` text, the landing lock still held, the folder kept and a rerun naming it for a hand merge before the render and the removal; a failing render warned in the line and the `notify` text, an ignored file away from the changes kept; an exception while the merged copies are written leaves the index at `master` and prints the `notify` line and the commands, a rerun of `--finish` refuses and prints them, and running them finishes the landing and removes the folder), `test_finish_marker_and_lock` (refused: the landing lock held by another, probed by `--finish` before it reads a folder that landing is writing, a folder whose tips `master` matches neither, a deleted `packages.json`; landed: a directory replaced by a file beside a kept copy, the index at `master`), `test_finish_after_rebase`; the dry run below. The kept root `00-index.md` takes the `01-prompts.md` path with its own block markers, run by hand in the 2026-12-20 `/finish` review |
| `worktree.py inspect`: the package a linked worktree works on, from its branch or directory name | `test_inspect_package` |
| owner: the library file a suite tests (`plan.tests_for`, a header before its Lite form; without one, the header the tester's name gives), whose Core full status sets the suite's `g++-14` mode | `test_suite_owner`, `test_gates_all_pass` (no library file beside the tester) |
| gates, suites, mb_of | `test_gates_all_pass`, `test_gates_failing_gate`, `test_gates_quick_preflight`, `test_gates_full_cxx`, `test_gates_overlay`, `test_gates_deleted_tester`, `test_gates_refusals`, `test_gates_beside_live_edits` (master's plan from a throwaway checkout, removed afterwards; refused: an uncommitted edit to `merge_pr.py`, a main checkout off `master`), `test_gates_checks`, `test_gates_checks_failing`, `test_gates_checks_master_only`, `test_suites` (`master`'s plan against an emptied pull-request batch, changed targets), `test_mb_of`; the end-to-end run below |
| slow gates carried, rerun and resumed; which change concerns which gate | `test_gates_carry`, `test_gates_rerun`, `test_gates_resume`, `test_gates_worktree_changed`, `test_stale`; `_00_inputs.py` also in [21-checks_tester.py](<../../../96-Local Testing/00-Tools/21-checks_tester.py>) `test_stages`, `test_hash` |
| land after `master` moved, also during `land`; its stops; a conflict resolved by hand, gated and landed | `test_land_follows_master`, `test_land_stops` |

## Commands and Results

### Roles and Claims

Each row names its date. The testers cap themselves (`_00_memory_cap.ensure()`).

| Run | Result |
|---|---|
| `python3 '96-Local Testing/00-Tools/08-plan_tester.py' --mode full --seed 1` (2026-12-19) | PASS, 99 tests, 456 s after the quick pre-flight, peak 1137 MB (beside other sessions' runs) |
| `... 08-plan_tester.py --mode stress --seed 1` (2026-12-19) | PASS, 99 tests, 317 s, peak 304 MB |
| `python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full --seed 1` (2026-12-19) | PASS, 87 tests, 125 s, peak 158 MB |
| `... 10-merge_tester.py --mode stress --seed 1` (2026-12-19) | PASS, 87 tests, 85 s, peak 158 MB |
| `python3 '96-Local Testing/00-Tools/12-hooks_tester.py' --mode quick` (2026-12-19, for `gaps.py`) | PASS, peak 168 MB |
| `CP_USER=1 bash '.claude/finish/SUP19-proto/e2e-git-side.sh' SUP17` (2026-12-19, run by the user, since it pushes) | PASS (below) |
| `python3 '00-Guidelines/13-Plan/plan.py' check`; `doctor` (2026-12-19) | ok; no inconsistencies |
| `python3 '96-Local Testing/03-consistency.py'` (2026-12-19) | no errors |

### Setup, Portability, and Licensing

Run from `/tmp`; the tester caps itself. Rows without a date ran on 2026-10-30.

| Run | Result |
|---|---|
| `python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode quick --seed 1` (2026-12-22) | PASS, 99 tests, 37 s beside other runs, peak 83 MB; also as root (`unshare -r`), PASS, 99 tests |
| `09-setup_tester.py --mode full --seed 1`, and with `CXX=g++-14` `--mode stress --seed 2` (2026-12-22) | PASS, 106 tests each, peak 361 and 477 MB; after the review's fixes again PASS, 106 tests each, run as three parallel parts by test class |
| `python3.11 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full --seed 1` (uv CPython 3.11.17, 2026-12-22) | PASS, 106 tests, peak 347 MB; after the review's fixes again PASS, 106 tests, in the same three parts |
| `python3 '96-Local Testing/00-Tools/20-consistency_tester.py' --mode full` (2026-12-22, SUP22 follow-up 2: `test_run` no longer compares the row count of the full-only check, which another session can change between its two runs) | PASS, 28 tests, 113 s, peak 153 MB |
| `python3 '96-Local Testing/01-run.py' --mode quick` | PASS, 171 suites, integration, consistency no errors |
| `ulimit -c 0; CXX=aarch64-linux-gnu-g++ QEMU_LD_PREFIX=/usr/aarch64-linux-gnu python3 '96-Local Testing/01-run.py' --mode quick` (Arch `aarch64-linux-gnu-gcc` 16.2, qemu-user binfmt) | PASS, 171 suites, arm64 integration (183 headers, AVX2 SKIP), consistency no errors |
| The six fixed testers, `--mode quick` on x86-64 and on aarch64 under qemu-user, and `--mode full` on g++ and g++-14 (x86-64); `11-rational` also `--mode stress --seed 7` | PASS (rational full peak 676 MB) |
| `python3.11 '96-Local Testing/01-run.py' --mode quick` | PASS for every suite except the tester then being written (its `test_cli_without_git` exposed the no-git crash, since fixed; the tester passes on 3.11 above) |
| `python3.11 -c compile(...)` over every tracked script outside `OLD` and `95-Resources` (2026-12-20) | 337 scripts, no syntax error, after two testers' f-strings with a backslash inside were rewritten (History) |
| `CXX=<wrapper: prints aarch64-linux-gnu for -dumpmachine, else logs its arguments and runs g++> python3 '96-Local Testing/01-run.py' --mode quick --filter 01-Core --no-integration` | PASS, 12 suites; 78 compiler calls, none with an x86 flag; 10 `target is not x86-64` SKIP lines |
| `python3 '96-Local Testing/02-integration.py'` | PASS, 183 headers, scalar and AVX2 multi-TU, workspace |
| `python3 '.claude/skills/setup-check/setup_check.py'` (2026-12-22) | PASS; Chromium and user rows OK, the one WARN the grab alias, which runs another checkout |
| `unshare -r python3 '.claude/skills/setup-check/setup_check.py' arch` (2026-12-22: root in a user namespace) | exit 0; the Chromium row WARNs with `Running as root without --no-sandbox is not supported`, the user row WARNs, no install line for Chromium |
| Ubuntu 26.04.1 Docker image, `outer.sh` (2026-12-20; this and the other container scripts are git-ignored, kept in `.claude/finish/SUP18-proto/`): every `Install:` line `setup_check.py ubuntu` printed on the bare image, run as printed by a sudo user | each exits 0 but `sudo snap install code --classic` (no snapd in a container); the Snap Store API lists `code` by the verified publisher Visual Studio Code, classic, stable |
| `setup_check.py ubuntu` after them (before the Chromium probe and the user row of 2026-12-22, which would WARN on the snap stub) | `g++` 16.0.1 (the 16-20260322 snapshot), `g++-14` 14.3.0, bubblewrap 0.11.1; every row OK but the container's limits: bubblewrap's overlay, the systemd user scope and the `gh` login FAIL, qemu-user WARN (the host's binfmt entry, flag F, runs Arch's qemu), VS Code CLI WARN |
| The quick suite there, Chromium's snap stub and wine removed: each `00-Tools` tester alone (`quick3.sh`, since `06-site` stops a whole run), each folder, `02-integration.py`, `03-consistency.py`; 01-Core with the memory gate's reserve at 12 GB (`quick5.sh`; the gate reads the host's `MemAvailable`, so 8 compiles outran the 14 GB cap) | 02–07: 161 suites PASS; 01-Core: 13 suites PASS, the AVX2 kernels included (one build killed beside other suites passed alone); `02-integration.py` PASS, 192 headers, scalar and AVX2 multi-TU, workspace (Windows SKIP); `00-Tools`: 20 of 23 PASS, `13-grab` on the clang 21 bindings included; `08-plan` fails as here (the `finish` skill's re-attach room), `17-reap` on its fixture premise (fixed by SUP34, 2026-12-23: 12 tests PASS and 1 SKIP there), `20-consistency` and `03-consistency.py` on grab's `IndexError` (follow-up on SUP22); `06-site` fails as here (follow-up on SUP08) |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

### Merging Pull Requests

Run from `/tmp`; the tester caps itself. Rows without a date ran on 2026-11-01.

| Run | Result |
|---|---|
| `python3 '96-Local Testing/_00_memory_cap.py' --mb 1024 --need 300 -- python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full --seed 1 -k <class>.<test>`, one part for each test (a name that begins others runs them too), at most eight parts of this row and the next at once (2026-12-23) | PASS, 99 tests, the longest part 123 s, peak 208 MB |
| The same with `--mode stress` (2026-12-23) | PASS, 99 tests, the longest part 76 s, peak 209 MB |
| `--mode full` as root (`unshare -r` before the second `python3`) (2026-12-23, before the `gh pr view` check) | PASS, 96 tests, the longest part (all of `Gates`) 422 s, peak 200 MB |
| `13-grab_tester.py --mode full --seed 1` in the sandbox (`sandboxed` on this branch's worktree, cap 4,096 MB; 2026-12-26), with `CXX=g++` and with `CXX=g++-14`, both and the next row at once | PASS, 100 tests each, 411 s and 316 s, peak 696 and 683 MB; without the index it was stopped after 29 minutes |
| `13-grab_tester.py --mode quick -k repo` there with `VERSION` of `10-grab.py` changed inside, so that every record is invalid (cap 2,048 MB, as a quick pre-flight; 2026-12-26) | PASS, 372 s, nearly all of it the index of the whole library, peak 1,556 MB |
| `21-checks_tester.py --mode full --seed 1` and `12-hooks_tester.py --mode quick` (2026-12-22; the shared input lists and the skill changed) | PASS, 16 and 53 tests |
| Replay of the 60 `master` commits up to `1caaa30` against pull request 5's gates (2026-12-22, `slow_gates` and `stale` called on each) | 42 rerun nothing; of the last seven, SUP22's two rerun extraction alone |
| `10-merge_tester.py --mode full`, split into three parallel parts (2026-12-26, SUP47; `worktree.py`'s landing lock and `unfinished` changed) | PASS, 101 tests |
| `12-hooks_tester.py`, `23-land_tester.py` and `08-plan_tester.py`, each `--mode quick --seed 1` (2026-12-20; `worktree.py` and the `/finish` skill changed) | PASS, 47, 3 and 90 tests; the `/finish` skill's re-attach room 2501 (at least 2500) |
| `CP_USER=1 bash '.claude/finish/SUP19-proto/e2e-git-side.sh' MI17` (2026-12-20, run by the user, since it pushes; below) | PASS, 19:08:45 to 19:38:56 |
| `docker run --rm --security-opt seccomp=unconfined --security-opt apparmor=unconfined --memory 2g -v /var/tmp/sup19-bwrap:/var/tmp -v <proto folder>:/work:ro ubuntu:26.04 bash /work/bwrap-ubuntu.sh` (2026-12-20) | Ubuntu 26.04.1 LTS, bubblewrap 0.11.1, kernel 7.3.6-arch1-2: the overlay probe exits 0 and the file lands in the upper layer only (`/var/tmp` on btrfs) |
| `python3 '.claude/skills/setup-check/setup_check.py'` | `OK bubblewrap` (the overlay probe under `/var/tmp`) |
| End to end on a throwaway clone of this branch under `/var/tmp` (role maintainer; a fake pull request on `P030-DS01-alice` (the claim form before restructure R2) changing DS01's note and appending a finish-log line, while `master` changed GE01's note and appended its own line; state written in place of `files`, and a stand-in `gh` on `PATH` answering `pr view` with the gated head): `merge_pr.py checkout 7`, `gates 7`, `land 7`, on the overlay sandbox | checkout rebased it (both notes and both log lines kept); 30 gates PASS: consistency, plan check, doctor, 8 DS01 suites quick and full on g++ and g++-14 (peak 731 MB), integration with sanitizers (183 headers, 234 s, peak 4738 MB under its 8192 MB cap), workspace check; afterwards the worktree held only the ignored bytecode caches the host-side sync wrote before the gates, and no `/var/tmp/merge-pr-*` directory remained; land fast-forwarded `master`, removed the worktree, branch, ref and record, and printed the push and close commands. Clone deleted afterwards |
| `python3 '96-Local Testing/03-consistency.py'` | no errors |

## Limits and Handoffs

- arm64 is checked only by the quick suite of Arch's cross compiler and sysroot under qemu-user, with the Python tooling on the x86-64 host: no native arm64 hardware, no full-mode sanitizer run (Arch packages no aarch64 libasan or libubsan) and no Ubuntu arm64 packages (user decision 2026-12-20).
- The WSL2 and macOS routes of CONTRIBUTING are documented, not run. On WSL2 `/setup-check` probes the systemd memory delegation, the bubblewrap overlay, a clone on a Windows drive, a root user and whether Chromium starts; the macOS route's VM setup is not run (user decision 2026-12-20).
- `checkout`'s `--sync` runs the pull request's own `03-consistency.py` (and what it loads) and `plan.py render` unsandboxed, as `worktree.py` always has; each is outside library code and tagged `runs on the host at checkout`, so a change to them needs the user's informed yes first (user decision 2026-11-01).
- The bubblewrap overlay is not probed on a real Ubuntu host. Ubuntu 26.04.1 ships bubblewrap 0.11.1 (0.10 or later is needed for `--overlay-src`), and in an Ubuntu 26.04.1 container on this machine's Arch kernel (Docker with `seccomp=unconfined` and `apparmor=unconfined`), its `bwrap` passed `/setup-check`'s overlay probe unprivileged with `/var/tmp` on disk (2026-12-20, `.claude/finish/SUP19-proto/bwrap-ubuntu.sh`, git-ignored; SUP18's container had `/var/tmp` on Docker's overlay root, where the overlay fails). Ubuntu's own kernel, whose AppArmor restricts unprivileged user namespaces by default, is not run: a contributor's `/setup-check` probes it and fails with its message (user decision 2026-12-20).

## History

- 2026-10-29: SUP17 implemented (role, claims, gate, `show`/`ready`/`next`/`status`, `gaps.py` role line, rules) with its tester; a review (10 findings), a `/finish` audit (7) and a diff review (6) fixed; user decisions: claims in the session's checkout without rebasing, the pinned repository, claims for `/prune` and `/restyle`, a draft until the last batch, only verified support lines counted; quick, full and stress passed.
- 2026-10-30: SUP18 implemented (setup_check.py and /setup-check, the x86 target gate, lint and home-path checks, README, CONTRIBUTING, LICENSE, THIRD-PARTY, LF attributes) with its tester and the provenance audit; arm64 verified under qemu-user, six tester oracles made format-portable; a review (5 findings) and a diff review (7) fixed; user decisions: `OLD` excluded from CC0, the oracles fixed here, emulated timeouts scaled, landed as verified; the x86-64 and arm64 quick suites, the changed testers' full runs on g++ and g++-14 and the tester in every mode, Python 3.11 included, passed.
- 2026-11-01: SUP19 implemented (`/merge-pr`, `merge_pr.py`, the `packages.json` merge of `worktree.py --sync`) with its tester; a review (6 findings), a `/finish` audit (7) and a diff review (6) fixed; user decisions: the overlay sandbox, the four hardening steps, the library set with notebook data, the limits and fixed numbers; quick, full, stress, g++-14 and the end-to-end checkout, gates and land on the overlay passed.
- 2026-11-04: SUP21 (user decision 2026-11-04): mewt required and cargo optional in TOOLS, and the mutation-record gate of `gates N`, which restructure R1 later replaced.
- 2026-11-06: SUP22 (user decisions 2026-11-05 and 2026-11-06): libclang, a clipboard and bash optional in TOOLS, the grab alias row and `--alias`; the setup tester quick, full, stress and g++-14 full passed.
- 2026-11-09: `HOST_RUN` names `09-Contest Testing/10-grab.py` and `_11_search.py`, which `03-consistency.py` loads through `05-extraction.py`; and the docs-only re-gate of `gates N` (user decision 2026-11-09); `10-merge_tester.py` full passed (80 tests).
- 2026-11-12: SUP30 fixed `merge_pr.py` `decisions()` (user decision 2026-11-11) to read the diff by hunk counts, so an added `++ ` line and a quoted path are read; `test_files_decisions` added; full passed.
- 2026-11-12: the lint's content-keyed cache and the ccache probe's 90% warning without an install line (user decisions 2026-11-12), with `test_undeclared_cache` and `test_probe_ccache`; a review's findings fixed; `09-setup_tester.py` full on python3 and with `CXX=g++-14` and stress seeds 1 and 2 passed (74 tests).
- 2026-11-23: SUP32 updated Commands and `land N` to the push lines with the session override prefix of the push guard (user decision 2026-11-23).
- 2026-11-27: `HOST_RUN` names `95-Resources/00-sources.py`, which `03-consistency.py` loads (user decision 2026-11-27); and hand-offs (user decision 2026-11-27): a limit citing `follow-up on <id>` counts as decided only while that package has an open follow-up, enforced by `check`, `set`, `gaps.py` and `follow-up --done`, with `test_syn_hand_off`; full and stress seed 1 passed (73 tests).
- 2026-12-14: restructure R2 (SUP37): claim branches became `<id>-<user>` and `<id>-FU<yymmdd>-<user>` (before, `Pxxx-<batch>-<user>`), batches and their landed checks went, and the plan and merge testers were rewritten; plan tester full and stress passed (95 tests), merge tester full and stress passed (83 tests).
- 2026-12-19: SUP17 follow-up 1 (Limits recheck): the `claims` shape and full-page SKIPs, reservations by waiting packages, the user.name login note, the contributor flow run end to end by the user; the pull request and `merge_pr.py` side handed to SUP19's dry run and the shape check of `waiting` and `impact` filed on SUP37. Automatic retirement of a contributor's landed worktree went through five reviews, each finding a way it could delete unlanded work (7 wrong answers in all), and was dropped by user decision 2026-12-19 for removal by hand. Plan and merge testers full and stress passed.
- 2026-12-19: /finish SUP17: an audit (11 findings) and a diff review (9) fixed, among them `worktree.py --sync` and `--finish` refusing a contributor's unmerged worktree, and 1 filed on SUP37; full and stress passed, and the user's end-to-end rerun passed.
- 2026-12-20: SUP18 follow-up 1 (Limits recheck; user decisions 2026-12-20): the Ubuntu install lines and the quick suite ran in an Ubuntu 26.04 container, which found the VS Code note breaking the combined `apt` line (now `sudo snap install code --classic`; a whole `sudo` command prints as written, packages are named once, `test_install_shell`) and grab's crash on clang 21 bindings (fixed in `10-grab.py`, user decision: fix it here; `00-extraction.md`); the home-path check catches a bare `/home/<name>` and flag forms (`--home`, `test_home`); a clone row WARNs on a Windows drive under WSL (`test_clone_*`); `11-mutation_tester.py` and `21-checks_tester.py` lost f-strings that Python 3.11 rejects; the lint and arm64 items moved to Contracts and the arm64, WSL2 and macOS items stay by user decision; the 2026-10-30 note that `96-Local Testing/01-Core/03-reduction_candidates.jsonl`'s recorded commands ran with absolute paths before their repo-relative rewrite moved here from Limits; `@reviewer`: 6 findings fixed; follow-ups filed on SUP19, SUP22 and SUP34.
- 2026-12-20: SUP19 follow-ups 1 to 4 (user decisions 2026-12-20): the Limits recheck moved six items to Contracts and kept three by user decision (the host-run sync, GitHub only through stand-ins, and the bubblewrap overlay probe, which passed in an Ubuntu 26.04.1 container while a real Ubuntu host is not run); `worktree.py --finish` lands beside live sessions, merging the landing three ways into their uncommitted plan files; the contributor flow ran end to end through `merge_pr.py land`, which found and fixed the comma-only DECISIONS line and the unignored `.claude/worktrees/`; `@reviewer`: 14 findings, the first decided by the user (merge three ways) and all fixed, its probe of a stop signal mid-landing turned into a test that found unflushed output, also fixed; a review of the fix found 5 more (a landing since the sync erased by the ref move, a nested repository overwritten, a lost recovery text, a staging after the check, a deleted log), all fixed with tests; full and stress passed.
- 2026-12-20: /finish SUP19: an audit (9 findings) and five reviews of the fixes (12, 11, 12, 10 and 9 findings; four found a wrong answer or data loss) fixed: the landing beside live sessions now runs `git merge --ff-only` under a lock, with the kept copies saved in `worktree-finish-pending/` until merged, `gates` reads `master` from a throwaway checkout, and `land` resumes after a stop; 2 filed (SUP18, SUP47); merge tester full and stress passed (96 tests).
- 2026-12-20: SUP18 follow-up 1 (asked by the user after /finish SUP19): git gets the floor 2.31 in `TOOLS`, read from `git --version`, with `test_check_git`; setup tester quick, full, `CXX=g++-14` stress and CPython 3.11 full passed (101 tests).
- 2026-12-22: SUP50 (user decisions 2026-12-22): `gates` reuses a slow gate's result while nothing it reads changed, `land` follows a moved `master`, integration builds its sanitizer tests for Core changes only, and `_00_inputs.py` holds the input lists shared with `07-checks.py`; an independent check found 10 gaps, all fixed with tests (a tool's suite carried although the tool changed, header paths with spaces or joined from parts, a review rule that saw only the first reason, plan and coverage records unread, edits during a gate, a quadratic pattern, a record not replaced whole, a wrong message, two missing tests); merge tester full and stress passed (96 tests).
- 2026-12-22: SUP18 follow-ups 1 and 2 (filed at the user's request after a WSL contributor's setup report): CONTRIBUTING has Claude Code run inside WSL, from the WSL terminal, on a clone a normal user owns; `setup_check.py` starts Chromium headless instead of only finding it and warns as root, both reproduced as root in a user namespace; `@reviewer`: 7 findings, no wrong answer, fixed (two documents said a WARN never fails a tester, the setup tester itself failed as root), and the root failures of two other testers filed on SUP30 and SUP19; setup tester quick, full, `CXX=g++-14` stress and CPython 3.11 full passed (106 tests).
- 2026-12-23: SUP19 follow-up (filed by the review of SUP18's follow-ups): `test_finish_late_and_failures` skips its not-writable cases as root, who writes there all the same; reproduced as root in a user namespace before the fix, where it was the only failing test. `test_gates_beside_live_edits` looks for its own throwaway checkout alone, recorded by a `post-checkout` hook of its synthetic repository: it counted every `/var/tmp/merge-pr-master-*` on the machine, so another gate run could fail it. The tester takes `-k TEXT` as `15-harness_tester.py` does. `@reviewer`: 4 low findings, no wrong answer, fixed (as root the later cases ran on a broken `packages.json`; a stale plan note; superseded command rows; no test for a read-only plan folder or for the checkout being gone before the first gate). Merge tester full, full as root and stress passed (96 tests).
- 2026-12-23: SUP19 follow-up (filed by SUP37's follow-ups; user decision 2026-12-23 to change `merge_pr.py` during the rule freeze): `view` checks the shape of `gh pr view`'s output, where text that is not JSON or `{"message":"rate limited"}` ended `files` and `land` with a traceback. `@reviewer`: 4 low findings, no wrong answer; three fixed (a lone surrogate reached `print`; the docstring's claim about `land`'s record, with no test for junk after its rebase; the `PR_FIELDS` comment), and the short check stays beside `plan.py`'s own instead of in a shared function there. Merge tester full and stress passed (99 tests).
- 2026-12-26: SUP47: `--finish` waits for `index.lock` before it takes the landing lock and releases it after the fast-forward, journals the entries it landed, and prints its finishing commands also after later commits that leave the plan files alone; `land.py` and `plan.py` saves share that lock ([00-landing.md](00-landing.md)). `10-merge_tester.py` full passed.
- 2026-12-26: SUP48: `worktree.py --finish` refuses without the landing run and keeps a removed worktree's recorded passes; `merge_pr.py` runs the testers of every changed tool and of every changed C++ test file, fails on a tool script no tester names, and reruns `checks` when the lines a document excuses changed (user decisions 2026-12-24). Since a changed tool now starts its testers there, all 25 were tried in the sandbox, where 24 pass and `13-grab` rebuilds its whole index (open follow-up): the sandbox now gives a command a private `/var/tmp`, which also hides worktrees kept under the real one, and tests that need a memory scope or the main checkout say so in a SKIP.
- 2026-12-26: SUP19 follow-up (filed by SUP48): the sandbox sees the main checkout's grab index through an overlay of its own, so `13-grab_tester.py` finishes there in 411 s instead of indexing the whole library anew, and builds an invalid index with parallel workers. A sandboxed run now reserves its cap in the memory gate, after a trial of this work ran beside another session's timed run. `@reviewer`: 7 findings, no wrong answer; all fixed (the merge tester's own runs had queued in the machine's gate, for one), except that a gate keeps reserving its whole cap (Contracts, Sandbox). All sandbox, `run` and gate tests passed in full mode.
- 2026-12-26: written in the shape of Other Documents (SUP53).
