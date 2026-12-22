---
name: setup-check
description: Check this machine for every tool the repository runs, with floors, functional probes and install commands.
disable-model-invocation: true
argument-hint: "[ubuntu | arch] (default: from /etc/os-release) | --alias (writes the grab alias)"
effort: low
---

!`python3 "${CLAUDE_PROJECT_DIR}/.claude/skills/setup-check/setup_check.py" "$ARGUMENTS" || true`

Report in at most six lines: PASS or FAIL, each FAIL with its install command from the output, then the WARN features that are off and what each would enable. A FAIL blocks packages; a WARN disables only its feature, but a root user, or a Chromium that is installed and does not start, also makes testers fail, which stops `01-run.py`; a SKIP is a check this machine or terminal cannot run. Install nothing yourself, including the terminal-focus extension whose command the `terminal focus` row prints. With `--alias`, report instead what the script wrote, or the line it asks the user to add. End last the two lists `01-principles.md` (Scope Discipline) ends every report with, which the cap does not count.
