# Contributing

## Platforms

### Linux

Linux on x86-64 is the main platform. Every test and benchmark runs there.

### Windows

Use Ubuntu 26.04 on WSL2:

1. Turn on systemd, which the tests need. Put these lines in `/etc/wsl.conf`, then run `wsl --shutdown` in Windows:

   ```ini
   [boot]
   systemd=true
   ```

2. Work as a normal user, not as root. Some tests fail as root.
3. Clone into the Linux file system, for example into `~/src`, and not under `/mnt/c`.
4. Install Claude Code inside WSL and start `claude` from the WSL terminal, in the clone. Never open the clone from Claude Code on Windows through `\\wsl.localhost`.

### macOS

Use an arm64 virtual machine with Ubuntu 26.04, because the tools do not run on macOS itself. The tests of AVX2 code are skipped there.

The maintainer has not run the Windows and macOS setups, so please report anything that does not work.

## Setup

1. Clone the repository.
2. Run the setup check, or `/setup-check` in Claude Code:

   ```bash
   python3 '.claude/skills/setup-check/setup_check.py'
   ```

3. Run the install commands it prints, then open a new login shell so that the new tools are found.
4. Repeat until the last line says `PASS`.

A `WARN` row usually turns off only the feature it names. Fix two of them in any case, because they make tests fail: running as root, and a Chromium that is installed but does not start. Also run the command that a warning about the commit hook prints. The hook checks every commit before it is made.

## Roles and Claims

The work is split into packages, listed in [`01-prompts.md`](01-prompts.md). You claim a package, work on it, and the maintainer merges it. The full rules are in [CLAUDE.md](CLAUDE.md) (Git).

1. **Choose a package.** Packages marked `fable` are for the maintainer only.
2. **Claim it before you start.** This prints the commands that create your branch and a draft pull request:

   ```bash
   python3 '00-Guidelines/13-Plan/plan.py' show <id>
   ```

   With write access, push the branch to this repository. Otherwise, push it to your fork. The pull request goes to this repository either way.
3. **Do all the work on that branch.** Put the report of `/finish` in the text of the pull request.
4. **Wait for the maintainer to merge it** with `/merge-pr`. That step rebases your branch, so never rebase it yourself once it is pushed.
5. **Clean up after the merge.** Remove your worktree and your branch:

   ```bash
   git worktree remove '<path>' && git branch -D <branch>
   ```

Three rules apply to every contribution:

- **Never decide to deliver less.** You may choose any option that keeps as many operations, inputs, tests, and checks, or adds more. Leave every other choice to the maintainer, who is asked about everything your pull request removes or narrows.
- **Record your decisions as yours.** Write `contributor decision <date> (<login>)`, never `user decision`. Leave `git config compprog.role` unset, which makes you a contributor.
- **Ask before you change anything but library code.** Such changes need the maintainer's explicit yes. The [merge contract](<00-Guidelines/13-Plan/Docs/00-contribution.md#merging-pull-requests-sup19>) lists what counts as library code.

## Licence

You dedicate your contribution to the public domain under [CC0-1.0](LICENSE). If you adapt code from elsewhere, follow [`09-sources.md`](00-Guidelines/09-sources.md) (Provenance) and add the code to [THIRD-PARTY.md](THIRD-PARTY.md).
