---
name: pause
description: Before stepping away from an open session. Writes a handoff of the work in progress and keeps the prompt cache warm with one-shot keep-alive pings for a few hours (default 2).
disable-model-invocation: true
argument-hint: "[hours] (default 2; 0 writes the handoff only)"
allowed-tools: Bash(git add *) Bash(git commit *)
---

Interrupt a running turn first (Esc): pings fire only while the session is idle.

1. **Handoff.** If `/finish` or `/package` keeps a ledger, first ask its `ask` rows in one round (the user is leaving; `01-principles.md`, Scope Discipline, Away). Write the handoff file the facts name, replacing an older one, in at most 40 lines: what `CLAUDE.md` (Compact Instructions) says a summary keeps, plus what no file holds yet: hypotheses under test, decisions asked but not recorded, and half-done edits with their files. If `/finish` is running, bring its ledger up to date first. Then make the interim commit, or list the files a session on `master` leaves uncommitted (`CLAUDE.md`, Git). After the break, rerun `/finish <key>`, which resumes from the ledger with its git grant renewed.
2. **Keep Warm.** Call CronCreate once per ping the facts list, with that cron expression, `recurring: false`, `durable: false` and the prompt `Keep-alive ping from /pause: reply with exactly "ok"; call no tools and do not resume work.`
3. **Report** in at most three lines: the handoff path, the ping times and when the cache goes cold, and that pings need the computer awake and plan usage within its limit (beyond it the cache lasts five minutes and only the handoff helps); then Handed Over (the command that resumes the handoff) and last the two lists `01-principles.md` (Scope Discipline) ends every report with, which the cap does not count.

When a message other than a keep-alive ping arrives, first call CronList, CronDelete every keep-alive job still pending and delete the handoff, then continue. If the session ended instead, the next one loads the handoff (`CLAUDE.md`, Compact Instructions).

## Facts

!`python3 "${CLAUDE_PROJECT_DIR}/.claude/skills/pause/pause.py" "$ARGUMENTS" "${CLAUDE_SESSION_ID}"`
