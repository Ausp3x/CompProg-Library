# Contributing

## Platforms

- **Linux x86-64** is the reference: every suite, ISA path and benchmark runs there.
- **Windows** works through Ubuntu 26.04 on WSL2. Turn systemd on (`[boot]` `systemd=true` in `/etc/wsl.conf`, then `wsl --shutdown`), since the test memory cap runs in systemd user scopes. Keep the clone on the Linux filesystem (ext4, for example `~/src`), not under `/mnt/c`, owned by a normal WSL user, not root: Chromium does not start as root. Claude Code runs inside WSL too: install it there and start `claude` from the WSL terminal in the clone. Never open the clone in Claude Code on Windows through `\\wsl.localhost`: its commands reach WSL through `wsl.exe`, which passes on none of the session variables that the push and submission guards and `harness.py --selftest` read.
- **macOS** works only through an arm64 Ubuntu 26.04 VM. GCC builds no sanitizer runtimes for Apple Silicon, and the tooling needs systemd, `bwrap` and `-static`. On arm64 the runners pass no x86 flags and report the AVX2 paths as SKIP.

## Setup

Clone, then run `python3 '.claude/skills/setup-check/setup_check.py'` (or `/setup-check` in Claude Code) until it prints PASS. It declares every tool the scripts run, with its floor and its Ubuntu and Arch packages, probes the compilers' sanitizers and static linking, the memory-capped systemd scope, `gh auth status` and the commit hook ([CLAUDE.md](CLAUDE.md), Start Here), and prints the install commands for what is missing. A WARN disables only the feature named in its row, but a root user, or a Chromium that is installed and does not start, also makes testers fail, which stops `01-run.py`. Open a new login shell after installing, so `~/.local/bin` (the GCC 16 link, `pipx ensurepath`) is on `PATH`.

Then run `python3 '95-Resources/00-sources.py' fetch`: it downloads each source that `95-Resources/99-sources.json` gives a download URL and git does not hold, checks its SHA-256 and lists any it could not fetch. The papers and saved pages are the maintainer's local copies without one; it names them, and each manifest entry gives the page to read instead.

Each tool's floor and packages are in its `TOOLS` entry, including Ubuntu's pre-release `g++-16` snapshot and Arch's AUR `gcc14`. `08-Python` modules keep their own baseline ([`04-python.md`](00-Guidelines/04-python.md)).

## Roles and Claims

Work is planned as packages ([`01-prompts.md`](01-prompts.md)). The claim and landing rules are in [CLAUDE.md](CLAUDE.md) (Git): a contributor claims a package with a draft pull request on a `<id>-<user>` branch, using the commands `python3 '00-Guidelines/13-Plan/plan.py' show <id>` prints, and the maintainer lands it with `/merge-pr`, which rebases it onto `master`, so never rebase a pushed claim branch yourself. Changes outside library code ([contract](<00-Guidelines/13-Plan/Docs/00-contribution.md#merging-pull-requests-sup19>)) need the maintainer's explicit yes. Leave `git config compprog.role` unset (contributor).

- **Decisions** (user decision 2026-12-11): in your sessions you choose only options that keep as much or more (operations, domains, tests, checks); anything that keeps less stays open for the maintainer. Your answers are recorded as `contributor decision <date> (<login>)`, never `user decision`, and your `/finish` report goes into the pull request body. `/merge-pr` lists everything the pull request narrows against `master` for the maintainer's yes.
- **After Landing**: once `/merge-pr` has landed your branch, remove your worktree and claim branch by hand, `git worktree remove '<path>' && git branch -D <branch>` ([`00-contribution.md`](<00-Guidelines/13-Plan/Docs/00-contribution.md>), Retiring a Worktree).
- **Collaborators** with write access push claim branches to the canonical repository.
- **Forks**: push the claim branch to your fork; the printed `gh pr create --draft --repo …` opens the pull request against the canonical repository, where claims are read (`git config compprog.repo` overrides it only when the project's canonical home moves).

## Licence

Contributions are dedicated under [CC0-1.0](LICENSE). Code adapted from elsewhere follows [`09-sources.md`](00-Guidelines/09-sources.md) (Provenance) and goes into [THIRD-PARTY.md](THIRD-PARTY.md).
