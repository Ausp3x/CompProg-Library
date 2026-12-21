# Process Ideas

Ideas for the guidelines, skills, agents, hooks and `CLAUDE.md` found between process batches (`01-principles.md`, Scope Discipline, Rule freeze; user decision 2026-11-26). A session that finds one adds a line under Open instead of changing a rule. The next process batch's `/reflect` proposes each line to the user and moves or deletes it once decided (`/reflect`, steps 3 to 5); a rejected idea stays under Recorded Decisions so that nobody proposes it again.

Line format: `- YYYY-MM-DD | package | idea | the rule text it replaces, or why none can go | evidence (a file, run or finding)`.

## Open

- 2026-12-20 | SUP44 | Enforce the four Not Done reasons mechanically: each Not Done item of a final report starts with a reason tag (`asked:` with the decision date, `waits:` with the job or limit and its resume command, `follow-up on <id>:` naming an open follow-up, `blocked:` with the hook or rule), and a Stop hook (`.claude/hooks/`) reads the session's last reply, finds its **Not Done** list and refuses the stop while an item lacks a tag or cites a follow-up `plan.py` does not show as open | none can go: it enforces `01-principles.md` (Scope Discipline, "each with one of four reasons") and the rule that a subagent's not-done item is never relayed as it is, which stay as written | SUP44's `/tidy` report of 2026-12-20 listed five open items of its editing agents under Not Done with no valid reason, saying so itself; done after the user objected (commit aa18475)
- 2026-12-21 | SUP35 | A direct commit to master from a checkout holding another package's uncommitted work runs `plan.py check` and the validator in a clean worktree at the new commit before it stands, as `land.py` already does for plan entries: the pre-commit hook reads the working tree, so it passes whole shared files that carry the other package's pieces. | none can go: no rule covers direct commits of shared files | 44c387d (SUP35) committed DS11's `CONVERTED` entry and package DS67 without their files, so the validator raised FileNotFoundError and `plan.py check` failed on a clean master and blocked DS23's landing; fixed by c13f183 and a9a0f87
- 2026-12-22 | none | A manifest `download_url` names content that cannot change: a GitHub raw file at a commit SHA or tag, never a branch, and no `download_url` for a live page or API response (the entry keeps `source_page` and is local-only); `00-sources.py file --download-url` refuses a branch raw URL. | None replaced: `95-Resources/00-index.md` (Storage) says what `fetch` does with the URL but not what URL to record. | A contributor's `fetch` failed the SHA-256 of `031-oi_wiki-prefix_sum.html` and `053-qoj-judging_environment.html`; 10 branch URLs pinned and 4 live-page URLs dropped in `99-sources.json` (user decision 2026-12-22).

## Recorded Decisions

(none)
