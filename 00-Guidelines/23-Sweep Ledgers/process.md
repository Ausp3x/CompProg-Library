# Process Ideas

Ideas for the guidelines, skills, agents, hooks and `CLAUDE.md` found between process batches (`01-principles.md`, Scope Discipline, Rule freeze; user decision 2026-11-26). A session that finds one adds a line under Open instead of changing a rule. The next process batch's `/reflect` proposes each line to the user and moves or deletes it once decided (`/reflect`, steps 3 to 5); a rejected idea stays under Recorded Decisions so that nobody proposes it again.

Line format: `- YYYY-MM-DD | package | idea | the rule text it replaces, or why none can go | evidence (a file, run or finding)`.

## Open

- 2026-12-22 | SUP32 | Give another reason for `/exit` in `/finish` step 7: client 2.1.355 does run SessionEnd in a removed directory. | `.claude/skills/finish/SKILL.md`, step 7: "(SessionEnd does not run in a removed directory)" | live run, `00-Guidelines/13-Plan/Docs/00-harness-review.md`, Commands and Results
- 2026-12-23 | C29 | `/speed-sweep` Scout: say what a header without a judge problem does. Twice the sweep measured against rulers with a scratch driver instead (`23-fastio.hpp` on 2026-12-18, `11-rational.hpp` against GMP `mpq` on 2026-12-23), and both times the user chose to file the targets as follow-ups, which Scout's "writes only the evidence and sources documents" leaves open. | `.claude/skills/speed-sweep/SKILL.md`, Scout steps 2, 5 and 8: none can go; a branch for "no problem in scope" and the follow-up question join them | `01-Core/Docs/11-rational.md`, Optimality Gap; `01-Core/Docs/23-fastio.md`, Optimality Gap
- 2026-12-24 | C03 | A message that asks other sessions to hold, pause or land in an order says whether a one-line reply is expected and what it holds (`holding`, or what still runs). Of nine sessions sent the overnight plan of 2026-12-24, the three asked to reply did, two of the six not asked replied anyway and four stayed silent, so the sender could not tell a message read from one held for the user's approval, and checked the memory gate instead. | none can go: no rule covers the wording of messages between sessions (the `/finish` step 7 `notify` lines only name the files) | C03's messages of 2026-12-24 02:27 and the replies of C01, SUP08, SUP48, CBitset and C26 (the session's transcript)
- 2026-12-24 | C03 | `06-compare.py run --gate --since` prints its `Comparison:` line also when no symbol differs (0 rows), or `gaps.py` reads the `since <ref>: 0 symbols differ` line. A Core header the rig includes changed on master in code no row runs (the template's `operator<<` for 128-bit integers, SUP35, 2026-12-23); the gate on the changed rows found nothing to time and printed no summary line, so `gaps.py C03` kept reporting the record of 2026-12-14 as stale until a line was written by hand from the tool's output. | none can go: `05-testing.md` (Gate loop) and `96-Local Testing/Docs/00-compare.md` (Record) describe the line of a gate that timed rows only | `01-Core/Docs/07-modint.md`, Benchmarks, State on 2026-12-14

## Recorded Decisions

(none)
