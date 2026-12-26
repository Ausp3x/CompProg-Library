# Process Ideas

This list collects ideas for better rules. The rules are the guidelines, `CLAUDE.md`, and what steers the AI assistant Claude Code: its skills, agents, and hooks. They change in a batch, about every ten packages, which are units of planned work. Otherwise they change only when the maintainer decides it (`01-principles.md`, Scope Discipline, Rule Freeze). A session that finds an idea in between adds a line under Open instead of changing a rule.

The next batch runs `/reflect`, a command of Claude Code. It proposes each line to the maintainer. Then it moves the line to its place or deletes it (steps 3 to 5 of the command). A rejected idea stays under Recorded Decisions, so that nobody proposes it again.

A line has five parts:

`- YYYY-MM-DD | package | idea | the rule text it replaces, or why none can go | evidence (a file, run or finding)`

## Open

- 2026-12-26 | SUP53 | Say in which order several changes stand in a `Range<changes>…` name; most names of today are alphabetical (`RangeAddAssign…`, `RangeAssignFlip…`), but not `RangeAddChminChmax…`, `RangeChminAdd…`, `RangeChminChmaxAdd…`, or `RangeGcdAssign…` | adds to `02-structure.md`, Operation Names, Range Changes; none can go, since no rule gives an order | blind test of the rewritten guides, 2026-12-26 (SUP53)
- 2026-12-26 | SUP53 | Say whether the Summary and Good to Know are always there, as How to Use It, Functions, and Copying by Hand are | adds a word to each in `02-structure.md`, Header Documents, Overview; none can go | blind test of the rewritten guides, 2026-12-26 (SUP53)
- 2026-12-26 | SUP53 | Say which rows of the catalog table a family is compared with: `All`, the judges, both library rows, and the row of its subject, or every row | adds to the sentence above the table of `09-sources.md`; none can go | blind test of the rewritten guides, 2026-12-26 (SUP53)
- 2026-12-26 | SUP53 | Say whether a Lite constructor parameter may be `n` as well as `N` for the field `n` | clarifies "takes the field's name (`N` for `n`)" of `03-cpp.md`, Lite Forms, Names | blind test of the rewritten guides, 2026-12-26 (SUP53)

## Recorded Decisions

(none)
