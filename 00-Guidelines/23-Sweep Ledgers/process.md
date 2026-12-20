# Process Ideas

Ideas for the guidelines, skills, agents, hooks and `CLAUDE.md` found between process batches (`01-principles.md`, Scope Discipline, Rule freeze; user decision 2026-11-26). A session that finds one adds a line under Open instead of changing a rule. The next process batch's `/reflect` proposes each line to the user and moves or deletes it once decided (`/reflect`, steps 3 to 5); a rejected idea stays under Recorded Decisions so that nobody proposes it again.

Line format: `- YYYY-MM-DD | package | idea | the rule text it replaces, or why none can go | evidence (a file, run or finding)`.

## Open

- 2026-12-20 | SUP44 | Enforce the four Not Done reasons mechanically: each Not Done item of a final report starts with a reason tag (`asked:` with the decision date, `waits:` with the job or limit and its resume command, `follow-up on <id>:` naming an open follow-up, `blocked:` with the hook or rule), and a Stop hook (`.claude/hooks/`) reads the session's last reply, finds its **Not Done** list and refuses the stop while an item lacks a tag or cites a follow-up `plan.py` does not show as open | none can go: it enforces `01-principles.md` (Scope Discipline, "each with one of four reasons") and the rule that a subagent's not-done item is never relayed as it is, which stay as written | SUP44's `/tidy` report of 2026-12-20 listed five open items of its editing agents under Not Done with no valid reason, saying so itself; done after the user objected (commit aa18475)

## Recorded Decisions

(none)
