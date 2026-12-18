# Process Ideas

Ideas for the guidelines, skills, agents, hooks and `CLAUDE.md` found between process batches (`01-principles.md`, Scope Discipline, Rule freeze; user decision 2026-11-26). A session that finds one adds a line under Open instead of changing a rule. The next process batch's `/reflect` proposes each line to the user: an adopted idea becomes a rule with its entry in `10-decisions.md` and leaves this file, and a rejected one moves to Recorded Decisions so that nobody proposes it again.

Line format: `- YYYY-MM-DD | package | idea | the rule text it replaces, or why none can go | evidence (a file, run or finding)`.

## Open

- 2026-12-14 | SUP37 | `03-consistency.py` also checks the `#fragment` of each local Markdown link against the target's headings | none: the link check covers files only | R2's id rewrite broke 294 heading fragments the validator did not see (SUP37 review); eight `#mutation-testing` fragments (seven in `96-Local Testing/Docs/00-mutation.md`, one in `00-parallel.md`) were broken by R1, which dropped those sections (SUP46 dropped the fragments)
- 2026-12-19 | SUP17 | A contributor's `/finish` report (step 7, contributor item) and `CONTRIBUTING.md` (Roles and Claims) tell them to remove their worktree and claim branch by hand once `/merge-pr` has landed the branch, with the two commands `worktree.py` prints (`git worktree remove '<path>' && git branch -D <branch>`) | none: neither says anything about the worktree after landing | the hand removal (user decision 2026-12-19, `00-Guidelines/13-Plan/Docs/00-contribution.md`, Retiring a worktree) appears only when the contributor runs `worktree.py` by hand, so a `claude -w` worktree is left behind (SUP17 `/finish` audit, finding 2)

## Recorded Decisions

(none)
