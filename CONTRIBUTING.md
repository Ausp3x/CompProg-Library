# Contributing

This page is for people who want to add to the library or correct it. It shows how to set up your computer, how to choose a part of the work, and how your work gets into the library. If you only want to use the library, read the [README](README.md).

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

2. Work as a normal user, not as root.
3. Clone into the Linux file system, for example into `~/src`, and not under `/mnt/c`.
4. Install Claude Code inside WSL and start `claude` from the WSL terminal, in the clone. Never open the clone from Claude Code on Windows through `\\wsl.localhost`.

### macOS

Use an arm64 virtual machine with Ubuntu 26.04, because the tools do not run on macOS itself. The tests of AVX2 code are skipped there.

The maintainer has not run the Windows and macOS setups, so please open a GitHub issue if something does not work.

## Setup

1. Clone the repository. If you have no write access to it, fork it first and clone your fork.
2. Run the setup check in the main folder of the clone:

   ```bash
   python3 '.claude/skills/setup-check/setup_check.py'
   ```

3. Run the install commands it prints, then open a new login shell so that the new tools are found.
4. Repeat until the last line says `PASS`.
5. Download the few papers and web pages that anyone may download:

   ```bash
   python3 '95-Resources/00-sources.py' fetch
   ```

   The library's documents cite them. The command also names the files that it cannot download. For those, the list `95-Resources/99-sources.json` gives the web page to read instead.

A `WARN` row usually turns off only the feature it names, so you can ignore most of them. Three need a fix:

- **You run as root.** Some tests fail as root, so work as a normal user.
- **Chromium is installed but does not start.** The tests of the website fail in this case. Follow the advice in the row, or uninstall Chromium.
- **The commit hook is off.** Run the command that the row prints. The hook checks every commit before it is made.

Do not set the git option `compprog.role`. Without it, the tools treat you as a contributor.

## Roles and Claims

The work is split into parts called packages. You claim a package, work on it in Claude Code, and the maintainer merges it.

1. **Choose a package** from the lists in [`01-prompts.md`](01-prompts.md). Those marked `fable` are for the maintainer only.
2. **Claim it.** The following command describes the package and prints one long command that starts with `git switch`:

   ```bash
   python3 '00-Guidelines/13-Plan/plan.py' show <id>
   ```

   Run that long command. It creates your branch, pushes it, and opens a draft pull request, which tells others that the package is taken. It works from a fork too.
3. **Do the work.** Start Claude Code with the `launch` command from the same output and type `/package <id>`. Stay on your branch.
4. **Hand it in.** Some packages need a last check in a fresh session. If `/package` asks for it, type `/clear` and then `/finish <id>`. At the end, Claude Code prints a few commands. They push your work, put a report into the pull request, and mark it as ready for the maintainer. Run them.
5. **Wait for the merge.** Never rebase your branch. The maintainer does that before merging it.
6. **Clean up after the merge.** If you worked in a separate git worktree, first remove it with `git worktree remove '<path>'`. Then switch to `master` and delete your branch with `git branch -D <branch>`.

Three rules apply to every contribution:

- **Never deliver less than the package asks for.** You may choose between options that are equally complete, or do more. If you want to leave out an operation, support fewer inputs, or drop a test, ask the maintainer first.
- **Mark your decisions as yours.** The project's files record who decided what. Claude Code writes yours as `contributor decision <date> (<login>)`. Check that it never writes `user decision` for them, because that means the maintainer decided.
- **Ask before you change anything but library code.** Tools, rules, and pages like this one need the maintainer's yes. [Merging Pull Requests](<00-Guidelines/13-Plan/Docs/00-contribution.md#library-code-in-a-pull-request>) lists what counts as library code.

You can ask the maintainer in a GitHub issue or in your pull request. The full rules for claiming and merging are in the Git section of [CLAUDE.md](CLAUDE.md).

## Licence

You dedicate your contribution to the public domain under [CC0-1.0](LICENSE). Code that you adapt from another project keeps the licence of that project. Use it only if the licence allows you to change and share the code. Name its source in the file and add it to [THIRD-PARTY.md](THIRD-PARTY.md). The Provenance section of [`09-sources.md`](00-Guidelines/09-sources.md) has the details.
