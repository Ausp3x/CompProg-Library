#!/usr/bin/env python3
"""Checks for 00-Guidelines/13-Plan/plan.py (the one manifest packages.json: claims, roles, the queue, add, move, status,
waiting, impact, follow-ups and the limits gate), .claude/skills/finish/gaps.py (target, role line, ledger rows and
facts output) and 00-Guidelines/13-Plan/context_usage.py (the report on session transcripts).

No test touches the network or the real git configuration. A fake `gh` (a shell wrapper around a Python script) sits
alone with a `git` symlink on PATH (and an `rg` one where impact runs) and answers `api user`, `pr list` and `pr diff <n>`
from fixture files, logs its arguments, and can fail with a given stderr or sleep; PATH without it models a missing gh,
and a gh with `#!/nonexistent/interp` or a malformed ELF one that cannot be executed. The role comes from
GIT_CONFIG_COUNT/KEY_0/VALUE_0 (the real repository's local config sets compprog.role=maintainer, so every
real-repository run overrides it), with GIT_CONFIG_GLOBAL and GIT_CONFIG_SYSTEM at /dev/null; the unset case uses a
temporary `git init` repository. Synthetic plans are dicts (claims, gate, ready, render_text) or a temporary repository
with its own packages.json (twelve entries over the four tracks, one a step with a `command`), finish log, an untracked
evidence file (a live package), linked worktrees where a test adds them, and a copy of plan.py (show, ready_text, status,
the CLI with add and move, live, waiting, impact, gaps.py). gaps.py's row, ledger_rows, section, emit and limits and
plan.py's room arithmetic are also called on the imported module, emit with SECTIONS set and its __file__ patched beside
a SKILL.md of chosen length. The real repository is only read (show, ready_text, status, next, show next, gaps.py with
role and gh overridden), except that gaps.py writes its facts file there: each such run holds a lock against concurrent
testers and then removes the `.claude/finish/*.facts.txt` files it created and restores those it changed.
quick: every fixed case, 200 seeded random line lists for plan.fit and need lists for plan.share, 3 real sections of
duplicates.md and the real rooms of 16 packages. full: quick plus the real rooms of every package with work left, every
real section of duplicates.md, one
real validator run, and seeded random rounds: 300 claim_of strings, 200 claim_branch cases, 40 PR lists for claims and
gate, 40 synthetic plans for ready(skip), 40 login strings, 40 random ledgers of up to 30 lines, 4 random PR lists
through the real `plan.py next`/`status`, and 3 through the real ready_text. stress: full with --rounds random rounds
(default 300) for claims, gate, ready, login and ledgers, 10 x --rounds fit lists, claim_of strings and claim_branch
cases, and --rounds // 20 real-repository rounds. Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED.
Oracles (written here, independent of plan.py): a character scanner for claim branches (`<id>-<user>`,
`<id>-FU<6 digits>-<user>`) and for the login slug, a lowest-number-per-package claim table, the block table and claims
line rebuilt from the role, login and claims, the track of a folder, a first-ready scan over each package's
prerequisites, the queue block of 01-prompts.md and its entry lines rebuilt from the LEGEND's rules, the status table
counted per track, the held text and a greedy folder-disjoint set in which live and claimed packages reserve; the plan
orders after add and move, the ids add assigns, the Core full types without a mini, the judge-unverified candidates and
the impact table's areas written out by hand; for gaps.py (SUP33) hand-written rows and outputs, random ledger lines
whose class (open, closed, stray, blank) is known by construction, the order of need written here, and the printed
length against o_room: 5,000 tokens less the skill's text at 2.5 characters a token, at 2.0 characters a token of
output, shared by its '!`' lines (SUP34). Failing random rounds print the seed, mode, round and a greedily shrunk PR list.

Removed with batches.json (restructure R2, SUP37): the batch owner of a claim, the batch part of claim branches, the
'Batches:' hint of show, landed and batch_done from finish-log.tsv, gaps.py's first-open-batch key and its 'last open
batch'/'more batches follow' role-line endings, the batch progress of waiting's pull-request lines.

Feature map:
role (unset, contributor, maintainer, invalid -> SystemExit, read in root) -> test_role_*;
gh (missing, non-zero exit first stderr line or 'gh <cmd> failed', success, 10 s timeout, not executable ->
'gh <cmd> failed: <strerror>' for ENOENT and ENOEXEC) -> test_gh_*, test_syn_gh_not_executable;
config and the claims repository (REPO default, compprog.repo override) -> test_config_and_claims_repo;
login (gh api user only when ask, git user.name fallback also for empty or whitespace-only gh output, slug, 'user') ->
test_login, test_login_ask_false, test_login_fallbacks, test_login_random;
ID and PREFIX (folder prefix and number, old P-numbers rejected), track (core, contest, support, research) ->
test_track_and_ids;
claim_of and CLAIM (`<id>-<user>`, `<id>-FU<yymmdd>-<user>`, id and FU in any case, the FU part upper-cased; a
malformed FU part (FU and other digit counts, no user part, a user part itself FU and digits) is no claim, a bare FU a user part; junk: no user, a longer id, an
unknown id, a prefix or slash before the id, a newline; a non-ASCII letter in the id) -> test_claim_of,
test_claim_of_random, test_claim_of_ascii_id;
claims (arguments, a claim of any known package, follow-up claims, lowest number, value, SKIP reason, non-JSON output ->
'gh pr list printed no JSON', JSON nested past the parser's recursion -> the same, valid JSON of another shape ->
'gh pr list printed JSON of another shape', a full page of 1000 -> SKIP) -> test_claims_fixture, test_claims_random, test_syn_no_json_skip;
gate (role, login only when needed and without gh after a SKIP, block texts, case-insensitive self, 'maintainer-only
(Fable)', claims line, its user.name note, or default note without a user.name slug, when gh gives no login while claims are open) -> test_gate_*, test_gate_random;
claim_branch (own claim, the current branch when it is a claim branch of the package in either form, else
'<id>-<me>' or '<id>-FU<yymmdd>-<me>') -> test_claim_branch, test_claim_branch_random;
render_text and rendered_file (the Next line with its command and launch preset or 'nothing ready', the LEGEND, per
track the verified count, the entries with work left and the first QUEUE of them, '- none'; entry lines with the
markers `[ ]`, `[-]`, `[x]`, `[!]`, a step's command, the follow-up count and the open prerequisites; the block
replaced in place, or put first) -> test_render_text;
live (linked worktree directory name and branch only, whole tokens only (agent-a1c07e2f names nothing), a claim name
reduced to its id, untracked evidence, a changed support target, the main checkout's changes whichever checkout asks, a
rename under its old name) -> test_syn_live_worktrees, test_syn_support_targets, test_syn_live_from_worktree,
test_syn_ready_text_reservations;
show (first line with track, size, status, model and launch; gate line; STOP; 'Claimed by you ... on <b>' ending '.'
on branch b, else with the fetch-and-switch hint; for a contributor on any other package, verified included, 'Unclaimed:
claim' or after a SKIP 'Claims unknown: ...' with claim_branch and --repo, ' it on this branch: `git commit ...' when
the current branch is that claim branch, else from an up-to-date master with `git switch -c`; a step's 'Step:' line,
prerequisites with their WARNING, Tests, Docs and Evidence; support targets marked; old ids unknown; no crash when gh
cannot run) -> test_syn_show_*, test_syn_support_targets, test_syn_no_json_skip, test_syn_gh_not_executable,
test_real_show_*;
show's commit-hook WARNING as its last line (none without setup_check.py in the checkout; not enabled, relative path,
enabled) -> test_syn_show_hook_warning;
status (the table of tracks by status with totals, the gate line and Next; `status <track>` lists every entry with
work left of that track, '<track>: nothing left', an unknown track refused) -> test_syn_status_track,
test_syn_show_next_and_status_text;
ready(skip) (prerequisites per package, unknown ones never verified, plan order, a verified package with follow-ups where it sits) ->
test_ready_skip, test_ready_random; next/status/show next use the block set, show next looking the claims up once and
gaps.py next twice with its brief -> test_syn_next_cli,
test_syn_show_next_and_status_text, test_real_next_status_show_next, test_real_next_random, test_real_all_claimed;
ready_text (gate line, held texts including 'maintainer-only (Fable); claimed by you in pull request #n', folders,
disjoint set, live and claimed packages reserve, maintainer-only alone does not, a step run by hand marked and never chosen) -> test_syn_ready_text_*,
test_syn_no_json_skip, test_real_ready_text*;
add (the next id of the folder's prefix past the highest live or retired number, tiers from the inventory, include-derived
prerequisites, placement after the last entry of its track, after --after, after its prerequisites in any case, at the
end for an empty track; a step with --command and --model; refusals: unknown folder, size, model or --after, a target
owned, not in an inventory or outside the package's folder, a step with targets, an unknown prerequisite, a label or command
that is no line, a target twice, a support target that is no '<folder>/<NN-name>', the manifest unchanged; re-rendered) ->
test_syn_add; such targets in check, the names in use accepted, a support target missing, held or given twice ->
test_syn_bad_targets; render, check, doctor and every
command that saves on a file whose markers are not one ordered pair -> test_syn_markers;
move (--before and --after, every other entry in its order, refused with the manifest unchanged when an open package
would come before an open prerequisite, on a manifest check stops at too, never for one that was there before, allowed once the prerequisite is verified; unknown ids, self, both or neither
flag refused) -> test_syn_move;
waiting (process batch due after 10 packages with an `<id>: ... — verified` commit since /reflect, maintainer only ->
test_syn_process_batch; push: commits ahead of the upstream, a claim branch without one; pull requests from one gh list
call: maintainer `/merge-pr N`, drafts and requested changes under others, a follow-up claim named with its FU part;
contributor: own pull requests only, case-insensitive, `gh pr ready N` once a commit says `<id>: ... — verified`,
`/package <id>`, changes requested, a ready one under others; a full page noted; gh SKIP, JSON of another shape included; /finish `ask` and `unseen`
rows; /merge-pr records with an existing worktree; nothing; the CLI -> test_syn_waiting; ledgers and records of every
checkout -> test_syn_waiting_worktrees; Core full types without a
mini (a row or a Core entry whose label names it) and no `No mini (user decision <date>)` line, judge-unverified candidate rows of Core full evidence, maintainer
only -> test_syn_minis_and_unconfirmed, test_syn_sweeps);
sweeps (verified Core full headers without a candidates table are pending; minis, unverified rows, the template and
debug are not; a table's shape, verdict words, empty evidence and undecided wording are faults; the Operation column's
names, an escaped pipe read as the pipe; the maintainer's waiting line) -> test_syn_sweeps;
impact (rg over files git does not ignore, one row per area in order, matches of any term, work in flight: /finish
ledgers and /pause handoffs, a linked worktree's own ledgers and changes since its fork point, untracked included, open
pull requests whose diff adds or removes a match, terms in ripgrep syntax throughout, a gh
SKIP; rg missing refused; the CLI) -> test_syn_impact; regressions: 01-prompts.md a root document, not under folders
01–07; no in-flight search without .claude/finish and .claude/pause; gh output that is not JSON or of another shape a SKIP ->
test_syn_impact_root_prompts, test_syn_impact_no_flight_dirs, test_syn_impact_gh_junk; a bad expression refused, what was
not searched named (a pull request, a full page, a deleted worktree, no fork point), anchored terms in diffs, names outside
ASCII, another checkout's index unchanged, the main checkout from a worktree -> test_syn_impact_misses; what git or ripgrep
cannot read named, commits only master has, names and diffs outside UTF-8 -> test_syn_impact_unread;
gaps.py Core full sections (plan.core_full; undecided wording, a missing candidates table, `Rounds: <n>` line and, with a
Library Checker judge source or evidence heading, `### Optimality Gap` section; the newest Comparison line of
06-compare.py against the current rig, header blobs and the deciding compiler's version, the first listed; a chain of
--since lines whose base holds the previous line's header blobs resting on a full gate, any other --since or --filter
line reported as not the full gate; neither section for a contest package) -> test_gaps_core_full;
gaps.py review record (--reviewed stores the blobs of targets, tests and evidence in git's object database with the
report, --wrong the full-audit flag; Facts: none, covers with the report, changed, added and removed files with their
diff since the review in <key>.since-review.diff, a recorded wrong answer; no id fails) -> test_gaps_review_record; a
package without targets covering its evidence and the branch's and uncommitted changes, not 01-prompts.md,
packages.json, finish-log.tsv or .claude/finish, an edit and a new file reopening it (user decision 2026-11-23), its
facts reading the package's evidence headings -> test_gaps_review_record_support;
gaps.py role line (claim_branch with the gate's login and claims, a follow-up claim of a verified package with open
follow-ups, the branch itself without a package; '; repository <compprog.repo or REPO>; ', 'pull request #n; ' for the
user's own claim on the package, then 'mark the pull request ready once verified'; no gh login after a SKIP; no crash
when gh cannot run) -> test_gaps_role_line, test_syn_gh_not_executable, test_real_gaps_role_line;
gaps.py target (the id in the argument, else in the branch or worktree name, either claim form; a WARNING for an
argument naming none; the branch as key without a package, 'detached') -> test_gaps_role_line;
gaps.py row and ledger_rows (exactly six non-empty fields; 5, 7 and table-piped lines, an empty field or state, kind not
exactly defect or decision (Defect, bug), an id not matching [A-Za-z0-9][\\w.-]*; state by its leading letters in any
case: open, ask, waiting, away, unseen, `open:` and `ask,later` shown, fixed, answered, alone, back, declined, filed,
blocked, `fixed.` and `answered 2026-11-22 (was: open ...)` closed, done, closed, dropped, opened, fixes and `: open`
stray; blank lines neither; 1-based stray numbers) -> test_gaps_row, test_gaps_ledger_random;
gaps.py not_done (no ledger refused; an open or asked row refused with every such row listed; then an away or unseen row
(01-principles.md, Scope Discipline, Away), passed when the latest away row's gap ends '; may land'
and only then; then a filed
row naming no package id whose open follow-up it quotes or repeats (or that
repeats its gap, quotes of 8 characters or more, case and spacing ignored), a waiting row without a reset time or a
backticked command, a declined row without a date and a blocked row naming no hook or rule; otherwise 'Not Done' then each
row in a Not Done state as '- tag: gap (source; what its state adds) [id]', which passes report.py's rule, in ledger
order, fixed and answered rows and stray lines left out, 'none' without any) -> test_gaps_not_done; decided (alone and
unseen rows, the unseen marked, 'none') -> test_gaps_decided; both through the CLI with the plan's follow-ups ->
test_gaps_ledger_cli;
gaps.py ledger section (none: start at step 1; no open rows; the WARNING for open rows over 600 characters; the stray
WARNING with the first 10 line numbers then ' ...' and the <key>.lab.tsv path, 'N closed rows not shown', then shown
rows) and the head's brief lines (its first line and every WARNING or STOP line, printed before the facts pointer; a
contributor's STOP line on a maintainer-only package) -> test_gaps_facts, test_gaps_head_brief;
gaps.py Coverage records (each changed library header or module, committed or uncommitted, needs a `Coverage run` line
naming its current blob, no `Mutation sample` line (user decision 2026-12-21), a Lite form the `lite blob` line
of its header's document; aggregates left out; missing and stale lines with the 07-checks.py command) -> test_gaps_coverage; Rule changes (guidelines 0*.md,
CLAUDE.md, .claude/ but finish/ and pause/, each needing a 10-decisions.md entry dated in the work's span (from the earlier of the package's start record and
its first branch commit) that names it beside a user decision: basename, /skill, skill/SKILL.md, @agent; none after /reflect in the span) ->
test_gaps_rule_changes; Name collisions (the validator's entries naming a target, its report cached by the
inventories' and scripts' hash, rerun after an index change, a message for a missing report, no section without the
validator) -> test_gaps_collisions;
sweep_rows (an own section whole, a shared one's rows of the package's targets or naming it, lines naming it elsewhere,
no settled section) -> test_gaps_sweep_rows;
section (empty -> (none), the 400-line cap and its own cap) -> test_gaps_section;
emit (the facts file .claude/finish/<key>.facts.txt in full in the order sections were added, never .facts.md; the
'Full facts:' line with its length; printed sections by ORDER, ledger first, brief last, unknown titles after it; at
most LINES=12 lines per other section then '... k more in the facts file'; the ledger's open rows as many as fit;
sections that do not fit named under '### Not printed (in the facts file)' in order; printed length within
plan.room_of(SKILL.md), floored at 1500, 10,000 without SKILL.md; 'not written (<strerror>)' when the facts folder is a
file or the facts file a folder) -> test_gaps_emit, test_gaps_emit_room, test_gaps_emit_unwritable, test_gaps_facts,
test_real_gaps_role_line (the real repository's facts file name);
plan.py's room arithmetic (SUP34): its constants in one place, gaps.py holding none; room() shared by the '!`' lines and
room_of() with its floor and without a SKILL.md; reattach(), 03-consistency.py's skill_reattach rule (a skill whose '!`'
lines get under 2,500 characters each, any other over 11,250, a '!`' line running more than one script or an unpiped
`plan.py show`; both edges of each; the real skills flag none) -> test_gaps_facts_room; the validator printing
reattach(ROOT) (full mode) -> test_validator_reattach; fit() and spans() (everything when it fits, the first and kept
lines first, WHOLE ones uncut before them, whole lines in order, the numbered pointer; seeded random lists against o_fit) -> test_fit; share() (needs
met whole up to an equal part of the rest, by its defining properties on seeded lists) -> test_share; spill() (the
session's scratchpad, else claude-<uid>, None when unwritable) -> test_fit_spill; /package's brief.py
(.claude/skills/package/brief.py; plan.py's brief, the duplicates.md section and the migration lines sharing the room by
need, the first, claim, step and commit-hook lines whole, the start record, a failing part named, an unknown or malformed
id) -> test_brief, its section of duplicates.md (whole, of a
shared one the package's rows) -> test_brief_items, within the real room -> test_real_rooms; omission-sweep's scope.py (an
OUTDIR in the repository outside .claude/ refused with nothing deleted, a scratch OUTDIR's chunk files replaced alone)
-> test_scope_outdir; gaps.py's Recorded limits (each
limit heading's section in full, nested headings, the facts file past 400 lines and 160 characters, the printed cap) ->
test_gaps_limits, test_gaps_limits_facts; gaps.py's start() (once per key, an unknown id, a package without targets
leaving out unchanged files uncommitted at the start, covering a new file and one changed since, other work changed
later reopening it, an unreadable record) -> test_gaps_review_start;
every open package's gaps.py facts and fitted briefs within their rooms on the real plan (quick: the first 12 and 4 verified) ->
test_real_rooms; gaps.py --reviewed after the change -> test_gaps_review_record; every package's brief printing its
preset's launch line -> test_real_launch_one_effort_per_preset;
follow-ups (user decision 2026-11-26): the `[!]` marker and follow-up count of the rendered line -> test_render_text,
test_syn_follow_up_cli; `plan.py follow-up` (one-line text, refusals, --done by number, the field dropped with the last,
saved and re-rendered) -> test_syn_follow_up_cli; a landing's PENDING folder and lock (saves refuse before the plan is
read or wait, and hold the lock until they have written; render and reading run, a linked worktree unaffected) -> test_syn_pending_landing; saves at
once, also released together by a landing and in a linked worktree, each kept, a blocked one refused, no flock -> test_syn_saves_at_once;
a save and render replace their files whole, and refuse or render again after another session's edit made meanwhile -> test_syn_save_beside_edit; a verified package with follow-ups as ready work in its place in ready/next,
its show block with the follow-up claim, waiting's follow-up claims -> test_syn_follow_up_ready_and_show,
test_syn_waiting; check's format rule, doctor's partial row and check's undecided limits in a verified package, both
allowed while follow-ups are open -> test_syn_follow_up_check_and_doctor;
undecided limits: plan.undecided (items under level-2 and level-3 Limits or Handoff headings without `user decision
<date>` or a `follow-up on <id>` whose packages all have open follow-ups; paragraphs, list items with continuations and
nested items, table body rows; none skipped), limit_line's `[no open follow-up on <id>]` marks, open_ids ->
test_undecided; `plan.py set <id> verified` refusing a package with a target row missing, not verified, or partial
without a `missing:` item that an open follow-up of the verified package names -> test_syn_set_verified_rows; doctor's
97-Legacy excerpt of a verified row (by stem or `row N`) and the skip of folders without an index ->
test_syn_doctor_legacy; its other cross-checks of rows, files, packages, testers and notes -> test_syn_doctor_cross_checks; `plan.py set <id> verified` refusing a package whose evidence (with the new --evidence paths)
holds one, unless open follow-ups of a verified package cover it, and `--done` keeping its last follow-up meanwhile ->
test_syn_set_verified_gate; a hand-off whose package has no open follow-up (user decision 2026-11-27) in check's message
and set's refusal, `--done` listing the limits citing the package it closes and keeping its last follow-up while one
lacks a user decision -> test_syn_hand_off; gaps.py's Undecided limits (a closed hand-off marked) and Follow-ups
sections after the review record -> test_gaps_undecided_and_follow_ups;
gaps.py's Sources section, the checkout's 00-sources.py check for the key and package, after the follow-ups and absent
without the script (user decision 2026-11-27) -> test_gaps_sources;
context_usage.py on transcripts with hand-counted usage: a resumed copy's repeated entries, a streamed message's growing
output, compactions, subagents, --skill, --since, --split and the replay at a window -> test_context_usage.
"""
import concurrent.futures
import contextlib
import datetime
import errno
import fcntl
import importlib.util
import io
import json
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import string
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap

_00_memory_cap.ensure()
import _00_tool_tests  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PLAN_PY = ROOT / '00-Guidelines/13-Plan/plan.py'
GAPS_PY = ROOT / '.claude/skills/finish/gaps.py'
BRIEF_PY = ROOT / '.claude/skills/package/brief.py'
USAGE_PY = ROOT / '00-Guidelines/13-Plan/context_usage.py'
MODE, SEED, ROUNDS = 'full', 42, 300
REPO = 'Ausp3x/CompProg-Library'
PR_LIST = ['pr', 'list', '--repo', REPO, '--state', 'open', '--limit', '1000', '--json', 'number,headRefName,isDraft,author']
RANDOM = {'test_gaps_ledger_random', 'test_claim_of_random', 'test_claim_branch_random', 'test_claims_random', 'test_gate_random',
          'test_ready_random', 'test_login_random', 'test_real_next_random', 'test_real_ready_text_random'}
LETTERS, DIGITS = set(string.ascii_letters), set(string.digits)
SLUG = LETTERS | DIGITS | {'-'}
QUEUE = 8  # entries with work left per track in 01-prompts.md
BEGIN, END = '<!-- plan:begin -->', '<!-- plan:end -->'
FAKE_GH = r'''import json, os, sys, time
d, args = os.environ['FAKE_GH_DIR'], sys.argv[1:]
with open(os.path.join(d, 'calls.jsonl'), 'a') as f:
    f.write(json.dumps(args) + '\n')
key = {('api', 'user'): 'user', ('pr', 'list'): 'prs'}.get(tuple(args[:2]), 'diff' + args[2] if args[:2] == ['pr', 'diff'] else 'other')
p = lambda ext: os.path.join(d, key + ext)
if os.path.exists(p('.sleep')):
    time.sleep(float(open(p('.sleep')).read()))
if os.path.exists(p('.fail')):
    sys.stderr.write(open(p('.fail'), encoding='utf-8').read())
    sys.exit(1)
if not os.path.exists(p('.out')):
    sys.stderr.write('fake gh: no fixture for ' + key + '\n')
    sys.exit(4)
sys.stdout.buffer.write(open(p('.out'), 'rb').read())
'''


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PLAN = load(PLAN_PY, 'plan_under_test')
GAPS = load(GAPS_PY, 'gaps_under_test')
BRIEF = load(BRIEF_PY, 'brief_under_test')
REAL_SUBPROCESS_RUN = subprocess.run


# Independent oracles

def o_slug(s):
    """Runs of [A-Za-z0-9-] joined by '-', stripped of '-', 'user' if empty (character scan)."""
    runs, cur = [], ''
    for c in s:
        if c in SLUG:
            cur += c
        elif cur:
            runs.append(cur)
            cur = ''
    runs.append(cur)
    out = '-'.join(r for r in runs if r)
    while out.startswith('-') or out.endswith('-'):
        out = out.strip('-')
    return out or 'user'


def o_parse(branch):
    """(id in upper case, 'FU<6 decimal digits>' upper-cased or None) of a claim branch: ASCII letters, decimal digits,
    '-', then the rest, at least one character and no newline. A rest starting 'FU' in any case and at least one decimal
    digit that end it or are followed by '-' is a follow-up part: well formed (six digits, then '-' and a user part that is not
    itself such a part) it names the follow-up claim, else the branch is no claim. Else None."""
    if not isinstance(branch, str):
        return None
    i = 0
    while i < len(branch) and branch[i] in LETTERS:
        i += 1
    j = i
    while j < len(branch) and branch[j].isdecimal():
        j += 1
    if i == 0 or j == i or j == len(branch) or branch[j] != '-':
        return None
    rest = branch[j + 1:]
    if not rest or '\n' in rest:
        return None

    def fu_part(s):  # the number of digits of a follow-up part at the start of s, else None
        if s[:2].upper() != 'FU':
            return None
        k = 2
        while k < len(s) and s[k].isdecimal():
            k += 1
        return k - 2 if k > 2 and (k == len(s) or s[k] == '-') else None
    k = fu_part(rest)
    if k is None:
        return branch[:j].upper(), None
    user = rest[9:]
    return (branch[:j].upper(), rest[:8].upper()) if k == 6 and user and fu_part(user) is None else None


def o_claim_of(branch, ids):
    r = o_parse(branch)
    return r if r and r[0] in ids else None


def o_claims(prs, data):
    """{id: (author, branch, number, draft)} of the lowest-numbered pull request whose branch claims a known package."""
    ids, best = {p['id'] for p in data['packages']}, {}
    for pr in prs:
        r = o_claim_of(pr['headRefName'], ids)
        if r and (r[0] not in best or pr['number'] < best[r[0]][2]):
            best[r[0]] = (pr['author']['login'], pr['headRefName'], pr['number'], pr['isDraft'])
    return best


def o_block(role, me, claims, data):
    """Claims by others; for a contributor every fable package not claimed by someone else is maintainer-only (a
    contributor's own claim of a fable package is still maintainer-only, as plan.gate does)."""
    out = {}
    for pid, (a, b, n, d) in claims.items():
        if a.lower() != me.lower():
            out[pid] = 'claimed by @' + a + ' in ' + ('draft ' if d else '') + 'pull request #' + str(n) + ' (' + b + ')'
    if role == 'contributor':
        for p in data['packages']:
            if p['model'] == 'fable' and p['id'] not in out:
                out[p['id']] = 'maintainer-only (Fable)'
    return out


def o_line(role, claims, why, me='', lost='', named=True):
    """The claims line; while claims are open and gh gave no login (`lost`, its reason), it names the user.name slug `me`,
    or the default `user` when user.name gives no slug (`named` false)."""
    tail = 'SKIP (' + why + ')' if why else (str(len(claims)) + ' open' if claims else 'none open')
    src = ' from git user.name' if named else ' by default, git user.name giving no slug'
    return 'Role: ' + role + '; claims: ' + tail + ('; login ' + me + src + ' (' + lost + ')' if claims and lost else '')


def o_claim_branch(pid, fu, branch, claims, me):
    """The user's own claim's branch, else the current branch if it is a claim branch of pid in either form, else
    '<pid>-<me>' or, for a follow-up run, '<pid>-<fu>-<me>'."""
    if pid in claims and claims[pid][0].lower() == me.lower():
        return claims[pid][1]
    if o_claim_of(branch, {pid}):
        return branch
    return pid + '-' + (fu + '-' if fu else '') + me


def o_claim_line(skip, pid, fu, b, repo, here=False):
    """show's claim line; `here` when the current branch is already the claim branch b."""
    head = 'Claims unknown: check the open pull requests, then claim' if skip else 'Unclaimed: claim'
    where = ' it on this branch: `' if here else ' it in the checkout the session will work in, from an up-to-date master: `git switch -c ' + b + ' && '
    return (head + where + 'git commit --allow-empty -m \'' + pid + ': claim' + (' ' + fu if fu else '') + '\' && CP_USER=1 git push -u origin ' + b
            + ' && gh pr create --draft --fill --repo ' + repo + '`.')


def o_gaps_line(b, repo, n=None):
    """gaps.py's contributor role line; n is the number of the user's own open claim on the package."""
    return ('role contributor: step 7 commits on branch ' + b + ' and stops before landing; repository ' + repo + '; '
            + ('pull request #' + str(n) + '; ' if n else '') + 'mark the pull request ready once verified')


def o_track(folder):
    return 'core' if folder == '01-Core' else folder if folder in ('support', 'research') else 'contest'


def o_pending(p):
    return p['status'] != 'verified' or bool(p.get('followups'))


def o_entry(p, status):
    """A queue line: box, bold id, (model, size), label, a step's command, the follow-up count, the open prerequisites."""
    box = {'planned': '[ ]', 'in-progress': '[-]'}.get(p['status']) or ('[!]' if p.get('followups') else '[x]')
    line = '- ' + box + ' **' + p['id'] + '** (' + p['model'] + ', ' + p['size'] + '): ' + p['label']
    if p.get('command'):
        line += ': `' + p['command'] + '`'
    if p.get('followups'):
        line += '; ' + str(len(p['followups'])) + ' follow-up(s)'
    left = [d for d in p['prerequisites'] if status.get(d) != 'verified']
    if left:
        line += '; waits for ' + ', '.join(left)
    return line + '.'


def o_render(data, launch):
    """The plan block of 01-prompts.md; launch maps a model id to its launch text."""
    status = {p['id']: p['status'] for p in data['packages']}
    nxt = o_ready(data, ())
    p = next((q for q in data['packages'] if q['id'] == nxt), None)
    head = ('**Next:** `' + (p.get('command') or '/package ' + p['id']) + '` in `' + launch(data['models'][p['model']]) + '`: '
            + p['label'] + '.') if p else '**Next:** nothing ready.'
    out = [BEGIN, '', head, '', PLAN.LEGEND]
    for t in ('core', 'contest', 'support', 'research'):
        mine = [q for q in data['packages'] if o_track(q['folder']) == t]
        left = [q for q in mine if o_pending(q)]
        out += ['', '### ' + t.capitalize(), '', f'{sum(q["status"] == "verified" for q in mine)} of {len(mine)} verified, {len(left)} with work left'
                + (f'; the first {QUEUE} in order (`plan.py status {t}` lists all):' if len(left) > QUEUE else ':'), '']
        out += [o_entry(q, status) for q in left[:QUEUE]] or ['- none']
    return '\n'.join(out + ['', END])


FACTS_ORDER = ('Ledger', 'Review record', 'Undecided limits', 'Follow-ups', 'Sources', 'Optimization records', 'Coverage records', 'Rule changes',
               'Name collisions', 'Agent-made', 'Open sweep', 'Recorded limits', 'Comparison record', 'Packages filed', 'TODO markers', 'Branch and',
               'Other worktrees', 'Brief')  # most needed first (SUP33; limits and follow-ups 2026-11-26; R1's records 2026-12-14)
MIN_ROOM, FLOOR, CAP_LINES = 2500, 1500, 12  # validator minimum; printed floor; lines per section (SUP33)
NO_SKILL = 10000  # o_room(''): 5,000 tokens x 2.0 characters of output
ROW_POOLS = {'id': (['A1', 'x', '9z', 'D-3', 'a.b_c', 'SUP17-alice', 'AÄ'], ['', '-a', '_a', '.a', 'a b', 'a/b', 'Ä1', '#1']),
             'kind': (['defect', 'decision'], ['Defect', 'DECISION', 'bug', 'decisions', '']),
             'text': (['f.hpp:3', 'gap text', 'review', 'x', '01-Core/10-x.hpp:12'], ['', '  ']),
             'open': ['open', 'OPEN', 'Open since step 3', 'ask', 'ASK the user', 'ask\tnow', 'open:', 'ask,later', 'waiting', 'Waiting for gate17',
                      'away', 'Away since 14:00', 'unseen', 'UNSEEN'],
             'closed': ['fixed', 'Fixed in abc1234', 'answered', 'answered 2026-11-22 (was: open, asked)', 'FIXED', 'fixed.', 'answered:yes',
                        'declined', 'Declined 2026-12-11', 'filed C03 #3', 'blocked: hook refusal', 'BLOCKED', 'alone', 'Alone: seen', 'back'],
             'bad': ['', ' ', 'done', 'closed', 'dropped', 'opened', 'asked', 'fixes', 'reopen', '(open)', ': open']}


def o_rank(title):
    return next((i for i, p in enumerate(FACTS_ORDER) if title.startswith(p)), len(FACTS_ORDER))


def o_room(text):
    """Characters each '!`' line of a skill may print (user decision 2026-11-24): 5,000 tokens less the text at 2.5
    characters a token, at 2.0 characters a token of output, shared equally by its '!`' lines (SUP34)."""
    bangs = sum(line.startswith('!`') for line in text.split('\n'))
    return int(((5000 - len(text) / 2.5) * 2.0) // max(1, bangs))


def o_skill(room, bangs=1):
    """A skill text of '!`' lines and padding whose o_room is exactly `room` (room * bangs even)."""
    n = round(2.5 * (5000 - room * bangs / 2.0))
    head = ''.join(f'!`x{i}`\n' for i in range(bangs))
    return head + 's' * (n - len(head))


def o_reattach(text):
    """03-consistency.py's skill_reattach rule (plan.reattach): a skill with a line starting '!`' gives each such line
    at least 2,500 characters; any other fits in nine tenths of 12,500 (5,000 tokens at 2.5); a '!`' line runs one
    script, and `plan.py show` only piped."""
    lines = [line for line in text.split('\n') if line.startswith('!`')]
    flagged = o_room(text) < MIN_ROOM if lines else len(text) > 11250
    return flagged or any(l.count('python3 ') + l.count('python ') > 1 or 'plan.py" show ' in l and '|' not in l for l in lines)


def o_spans(numbers):
    """'a-b' runs of consecutive numbers joined by ', ', the first six runs, then ' ...' (grouped by number minus index)."""
    groups = {}
    for k, n in enumerate(numbers):
        groups.setdefault(n - k, []).append(n)
    runs = [f'{g[0]}-{g[-1]}' if len(g) > 1 else str(g[0]) for g in groups.values()]
    return ', '.join(runs[:6]) + (' ...' if len(runs) > 6 else '')


def o_fit(lines, size, rest, keep):
    """plan.fit's contract: everything when it fits; else, in size less len(rest) less 140, a line counting its characters
    and newline, at least 8: a line `keep` gives 2 is taken whole, in order, where the min(cost, 160) of a first line not
    yet taken stays free; the first line, then the other kept ones from the shortest, hold their plan.share (test_share) of
    it, each needing min(cost, 160), as many as get at least 60 or their whole cost; the holders in order, then the others, are taken whole when they fit beside what the holders not yet taken hold; the
    holders left share what remains (plan.share, test_share), cut to their share less one (the last two characters ' …');
    printed in order, then '... k of n lines cut or not printed (lines <spans>): rest'."""
    c = lambda i: max(len(lines[i]) + 1, 8)  # a very short line still takes its tokens
    n = len(lines)
    if sum(map(c, range(n))) <= size:
        return list(lines)
    left, holders, first = size - len(rest) - 140, [], {}
    for i in range(n):
        if keep(lines[i]) == 2 and left - c(i) >= (min(c(0), 160) if i and 0 not in first else 0):
            first[i], left = lines[i], left - c(i)
    for i in [0] * (0 not in first) + sorted((i for i in range(1, n) if keep(lines[i]) and i not in first), key=c):
        more = [*holders, i]
        if all(part >= min(c(k), 60) for k, part in zip(more, PLAN.share([min(c(k), 160) for k in more], left))):
            holders.append(i)
    hold = dict(zip(holders, PLAN.share([min(c(i), 160) for i in holders], left)))
    take, wait = first, set(holders)
    for i in [*sorted(holders), *(i for i in range(n) if i not in holders and i not in first)]:
        if c(i) + sum(hold[k] for k in wait - {i}) <= left:
            take[i], left, wait = lines[i], left - c(i), wait - {i}
    for i, part in zip(sorted(wait), PLAN.share([c(i) for i in sorted(wait)], left)):
        take[i] = lines[i][:part - 3] + ' …'
    cut = [i + 1 for i in range(n) if take.get(i) != lines[i]]
    return [take[i] for i in sorted(take)] + [f'... {len(cut)} of {n} lines cut or not printed (lines {o_spans(cut)}): {rest}']


def rand_ledger_line(rng):
    """(line, class) of a random ledger line, its class 'open', 'closed', 'stray' or 'blank' known by construction:
    a row is exactly six non-empty fields, a valid id, kind defect or decision, a state whose leading letters are a state."""
    r = rng.random()
    if r < 0.1:
        return rng.choice(['', '  ', '\t']), 'blank'
    if r < 0.2:
        return rng.choice(['note: tried X, 3% slower', 'see 01-Core/x.hpp', '- [ ] todo', 'open']), 'stray'
    good, fields = True, []
    for pool in ('id', 'kind', 'text', 'text', 'text'):
        ok = rng.random() < (0.85 if pool != 'text' else 0.92)
        fields.append(rng.choice(ROW_POOLS[pool][0 if ok else 1]))
        good &= ok
    cls = rng.choices(['open', 'closed', 'bad'], [4, 4, 2])[0]
    fields.append(rng.choice(ROW_POOLS[cls]))
    n = rng.choices([6, 5, 7], [8, 1, 1])[0]
    if n == 5:
        del fields[rng.randrange(6)]
    elif n == 7:
        fields.insert(rng.randrange(7), 'extra')
    line = rng.choice(['', ' ', '  ']) + rng.choice(['|', ' | ', ' |', '|  ']).join(fields) + rng.choice(['', ' ', '\t'])
    return line, cls if good and n == 6 and cls != 'bad' else 'stray'


@contextlib.contextmanager
def real_facts():
    """Around a gaps.py run on the real repository: one such run at a time across concurrent testers (stress mode), and
    afterwards the facts files it wrote there removed, those that existed before restored (SUP33)."""
    finish = ROOT / '.claude/finish'
    with open(Path(tempfile.gettempdir()) / 'plan-tester-real-gaps.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        had = finish.is_dir()
        before = {f: f.read_bytes() for f in finish.glob('*.facts.txt')}
        try:
            yield
        finally:
            for f in finish.glob('*.facts.txt'):
                if f not in before:
                    f.unlink(missing_ok=True)
            for f, data in before.items():
                if not f.is_file() or f.read_bytes() != data:
                    f.write_bytes(data)
            if not had and finish.is_dir() and not any(finish.iterdir()):
                finish.rmdir()


def sections_of(text):
    """[(title, lines)] of the '### ' sections after the head of gaps.py's printed output or facts file."""
    return [(c.split('\n')[0], c.rstrip('\n').split('\n')[1:]) for c in text.split('\n\n### ')[1:]]


def o_ready(data, skip):
    """The first package in plan order that is open or verified with follow-ups, not skipped, no step the user runs by hand
    (a command not starting with `/`), whose prerequisites are verified; an unknown prerequisite is never verified."""
    status = {p['id']: p['status'] for p in data['packages']}
    for p in data['packages']:
        if ((p['status'] != 'verified' or p.get('followups')) and p['id'] not in skip and p.get('command', '/')[:1] == '/'
                and all(status.get(d) == 'verified' for d in p['prerequisites'])):
            return p['id']
    return None


def o_ready_rows(data):
    """[(id, folders)] of the open packages and the verified ones with follow-ups whose prerequisites are verified, in plan
    order; the folders are the package's folder and those of its targets."""
    status = {p['id']: p['status'] for p in data['packages']}
    rows = []
    for p in data['packages']:
        if (p['status'] == 'verified' and not p.get('followups')) or any(status.get(d) != 'verified' for d in p['prerequisites']):
            continue
        rows.append((p['id'], {p['folder']} | {t.split('/')[0] for t in p['targets']}))
    return rows


def o_held(pid, block, claims):
    """The gate's block text; a package the user claimed adds 'claimed by you in pull request #n' unless the block
    text is already a claim by someone else."""
    held = block.get(pid, '')
    if pid in claims and not held.startswith('claimed'):
        mine = 'claimed by you in pull request #' + str(claims[pid][2])
        held = held + '; ' + mine if held else mine
    return held


def o_disjoint(rows, held, busy, claims, limit, data):
    """Live packages and packages claimed by anyone, ready or waiting on a prerequisite, reserve their folders; held ones
    are never chosen, nor is a step the user runs by hand (a command not starting with `/`)."""
    by_hand = {p['id'] for p in data['packages'] if p.get('command', '/')[:1] != '/'}
    used = set()
    for p in data['packages']:
        if p['id'] in busy or p['id'] in claims:
            used |= {p['folder']} | {t.split('/')[0] for t in p['targets']}
    chosen = []
    for pid, fs in rows:
        if len(chosen) < limit and pid not in busy | by_hand and not held[pid] and not fs & used:
            chosen.append(pid)
            used |= fs
    return chosen


def parse_ready_text(text):
    lines = text.split('\n')
    i = lines.index('Ready packages (prerequisites satisfied), in order:')
    listing = []
    for l in lines[i + 1:]:
        if not l:
            break
        listing.append(l)
    j = next(k for k, l in enumerate(lines) if l.startswith('Disjoint set for '))
    chosen, busy = [], set()
    for l in lines[j + 1:]:
        if l.startswith('- '):
            chosen.append(l.split('`')[1])
        elif l.startswith('Live here (worktree or uncommitted files), folders reserved: '):
            busy = set(l.split(': ', 1)[1].rstrip('.').split(', '))
        else:
            break
    return lines[0], listing, chosen, busy


def shrink(prs, fails):
    """Greedily drop pull requests while the failure persists."""
    prs, i = list(prs), 0
    while i < len(prs):
        trial = prs[:i] + prs[i + 1:]
        if fails(trial):
            prs = trial
        else:
            i += 1
    return prs


# Paths that are no '<folder>/<NN-name>': two slashes, none, no number in the name or the folder, another number form.
BAD_TARGETS = ('.claude/hooks/shell.py', 'README.md', '96-Local Testing/00-Tools/08-plan_tester.py', '07-Strings/s.hpp', 'tools/01-a.py',
               '07-Strings/1-s.hpp', '07-Strings/0001-s.hpp', '07-Strings/01_s.hpp', '07-Strings/_01-s.py', '07-Strings/_01_s.hpp')


DIFF_HEAD = 'diff --git a/x b/x\nindex 1..2 100644\n--- a/x\n+++ b/x\n@@ -1,2 +1,2 @@ zork graue\n'


def pr(n, branch, author, draft=False):
    return {'number': n, 'headRefName': branch, 'isDraft': draft, 'author': {'login': author}}


def rand_branch(rng, pid, ids, user):
    """A claim branch of pid in either form, well formed or not."""
    kind = rng.random()
    if kind < 0.15:  # a follow-up claim (user decision 2026-11-26), well formed or not
        return f'{pid}-{rng.choice(["FU", "fu", "Fu", "FUX", "F"])}{rng.choice(["261126", "1", "", "2611260", "26112"])}-{user}'
    if kind < 0.6:
        return f'{pid}-{user}'
    if kind < 0.7:
        return f'{pid.lower()}-{user}'
    if kind < 0.75:
        return f'{rng.choice(sorted(ids))}-{user}'
    return rng.choice([f'{pid}-', pid, f'x{pid}-{user}', f'feature/{pid}-{user}', f'{pid}0-{user}', f'{pid}x-{user}', f'{pid}--{user}',
                       f'{pid}-a\nb', f'{pid}-{user}\n', f'{pid}_{user}', f'P030-{pid}-{user}', 'main'])


def rand_prs(rng, data, authors, k):
    pl = data['packages']
    ids = {p['id'] for p in pl}
    prs, numbers = [], rng.sample(range(1, 5000), k)
    for n in numbers:
        p = rng.choice(pl)
        branch = rand_branch(rng, p['id'], ids, rng.choice(['x', 'bob', 'a-b', 'feat/1', 'ü', 'FU261126-x', '-']))
        prs.append(pr(n, branch, rng.choice(authors), rng.random() < 0.5))
    return prs


def syn_plan(rng, n):
    """Random packages in order: ids of several prefixes, prerequisites on any package (some unknown), random status,
    model and follow-ups; no targets."""
    kinds = [('01-Core', 'C'), ('02-Data Structures', 'DS'), ('04-Graphs', 'GR'), ('support', 'SUP'), ('research', 'RE')]
    pkgs = []
    for i in range(n):
        folder, prefix = rng.choice(kinds)
        pkgs.append({'id': f'{prefix}{i + 1:02d}', 'folder': folder, 'targets': [], 'status': rng.choice(['planned', 'in-progress', 'verified']),
                     'model': rng.choice(['opus', 'opus', 'fable'])} | ({'followups': ['f']} if rng.random() < 0.3 else {}))
    ids = [p['id'] for p in pkgs]
    for p in pkgs:
        p['prerequisites'] = rng.sample(ids, rng.randint(0, min(2, len(ids)))) + (['ZZ99'] if rng.random() < 0.1 else [])
    rng.shuffle(pkgs)
    return {'packages': pkgs}


def git(cwd, *args, env=None):
    r = REAL_SUBPROCESS_RUN(['git', *args], cwd=cwd, capture_output=True, text=True, env=env or ISOLATED)
    if r.returncode:
        raise RuntimeError(f'git {" ".join(args)} failed in {cwd}: {r.stderr}')
    return r.stdout


ISOLATED = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'CLAUDE_CODE_AGENT', 'CLAUDE_EFFORT'))} | {
    'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_SYSTEM': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}


def entry(pid, folder, status='planned', model='opus', size='M', targets=(), prerequisites=(), evidence=(), **extra):
    """A packages.json entry with every required field."""
    return {'id': pid, 'label': 'L' + pid, 'folder': folder, 'targets': list(targets), 'support_targets': [], 'size': size, 'model': model,
            'status': status, 'tiers': (['Core'] if folder == '01-Core' else ['Basic']) if targets else [], 'prerequisites': list(prerequisites),
            'focus': 'f', 'evidence': list(evidence), 'note': ''} | extra


SYN_DATA = {'statuses': ['planned', 'in-progress', 'verified'], 'models': {'fable': 'claude-fable-5-1', 'opus': 'claude-opus-5-5'}, 'retired': [],
            'packages': [entry('ST01', '07-Strings', 'verified', targets=['07-Strings/01-s.hpp']),
                         entry('SUP17', 'support', 'verified', size='S'),
                         entry('SUP18', 'support', size='S', prerequisites=['SUP17'], evidence=['notes/sup18.md']),
                         entry('SUP19', 'support', size='S', prerequisites=['SUP17', 'SUP18']),
                         entry('C07', '01-Core', model='fable', targets=['01-Core/13-matrix.hpp']),
                         entry('C08', '01-Core', targets=['01-Core/14-matrixmini.hpp']),
                         entry('DS01', '02-Data Structures', 'in-progress', targets=['02-Data Structures/001-dsu.hpp']),
                         entry('DS02', '02-Data Structures', targets=['02-Data Structures/02-x.hpp']),
                         entry('GR01', '04-Graphs', targets=['04-Graphs/01-g.hpp'], prerequisites=['DS01']),
                         entry('MA01', '05-Mathematics', targets=['05-Mathematics/01-m.hpp']),
                         entry('SUP20', 'support', 'in-progress', size='S'),
                         entry('SUP21', 'support', size='S', prerequisites=['C07'], command='/speed-sweep C07 verify')]}
SYN_ORDER = [p['id'] for p in SYN_DATA['packages']]
SYN_PRS = [pr(5, 'ma01-bob', 'bob', True), pr(3, 'DS01-alice', 'Alice'), pr(8, 'GR01-carol', 'carol'), pr(2, 'C99-bob', 'bob'),
           pr(11, 'MA01-alice', 'alice')]  # claims: MA01 by bob (#5, draft), DS01 by Alice, GR01 by carol; C99 is no package
FINISH_LOG = 'date\tkey\tmodel\teffort\treview_findings\tdefects_fixed\tdecisions\tresult\n2026-10-06\tST01\tm\th\t0\t0\t0\tverified\n'
NO_PRESET = 'no session preset uses claude-opus-5-5'


def make_root(path, live=True):
    """A synthetic repository: packages.json, finish log, a copy of plan.py, one commit on master, and an untracked
    evidence file of SUP18 (a live package) when `live`."""
    plan = path / '00-Guidelines/13-Plan'
    plan.mkdir(parents=True)
    (plan / 'packages.json').write_text(json.dumps(SYN_DATA))
    (plan / 'finish-log.tsv').write_text(FINISH_LOG)
    shutil.copy(PLAN_PY, plan / 'plan.py')
    git(path, 'init', '-q', '-b', 'master')
    git(path, 'config', 'user.name', 'Repo User')
    git(path, 'config', 'user.email', 'repo@example.invalid')
    git(path, 'add', '-A')
    git(path, 'commit', '-q', '-m', 'init')
    if live:
        (path / 'notes').mkdir()
        (path / 'notes/sup18.md').write_text('live\n')
    return path


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='plan-tester-'))
        # a failed test keeps its fixture directory, which its failure message names
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True) if self._outcome.success else None)
        self.fake, self.bin, self.nogh = self.tmp / 'gh-fixtures', self.tmp / 'bin', self.tmp / 'nogh'
        self.bad = {'interp': self.tmp / 'bad-interp', 'format': self.tmp / 'bad-format'}  # gh that cannot be executed
        for d in (self.fake, self.bin, self.nogh, *self.bad.values()):
            d.mkdir()
        (self.bad['interp'] / 'gh').write_text('#!/nonexistent/interp\n')
        (self.bad['format'] / 'gh').write_bytes(b'\x7fELF\x00garbage\n')
        for d in self.bad.values():
            (d / 'gh').chmod(0o755)
        (self.tmp / 'fake_gh.py').write_text(FAKE_GH)
        wrapper = self.bin / 'gh'
        wrapper.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(self.tmp / "fake_gh.py"))} "$@"\n')
        wrapper.chmod(0o755)
        for d in (self.bin, self.nogh, *self.bad.values()):
            (d / 'git').symlink_to(shutil.which('git', path=ISOLATED.get('PATH')) or '/usr/bin/git')
        self.repo = self.tmp / 'repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-q', '-b', 'master')
        git(self.repo, 'config', 'user.name', 'Repo User')

    def fail_info(self, **kw):
        return f'seed={SEED} mode={MODE} fixture={self.tmp} ' + ' '.join(f'{k}={v}' for k, v in kw.items())

    def env(self, role=None, gh=True, cfg=None):
        """Isolated environment: fake gh (or none) on PATH, role and other `cfg` keys through GIT_CONFIG_COUNT."""
        path = self.bad[gh] if isinstance(gh, str) else self.bin if gh else self.nogh  # gh: True, False, 'interp', 'format'
        e = dict(ISOLATED, PATH=str(path), FAKE_GH_DIR=str(self.fake))
        items = ([('compprog.role', role)] if role is not None else []) + list((cfg or {}).items())
        if items:
            e['GIT_CONFIG_COUNT'] = str(len(items))
            for i, (k, v) in enumerate(items):
                e[f'GIT_CONFIG_KEY_{i}'], e[f'GIT_CONFIG_VALUE_{i}'] = k, v
        return e

    def environ(self, role=None, gh=True, cfg=None):
        return patch.dict(os.environ, self.env(role, gh, cfg), clear=True)

    def gh_set(self, key, out=None, fail=None, sleep=None):
        for ext in ('.out', '.fail', '.sleep'):
            (self.fake / (key + ext)).unlink(missing_ok=True)
        for ext, v in (('.out', out), ('.fail', fail), ('.sleep', sleep)):
            if v is not None:
                (self.fake / (key + ext)).write_bytes(v.encode() if isinstance(v, str) else v)

    def prs(self, prs):
        self.gh_set('prs', json.dumps(prs))

    def calls(self):
        f = self.fake / 'calls.jsonl'
        calls = [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
        f.unlink(missing_ok=True)
        return calls

    def check_ready_text(self, root, role, limit, data, prs, me='alice', live=None):
        with self.environ(role):
            text = PLAN.ready_text(root, limit)
        first, listing, chosen, busy = parse_ready_text(text)
        cl = o_claims(prs, data)
        block = o_block(role, me, cl, data)
        rows = o_ready_rows(data)
        held = {pid: o_held(pid, block, cl) for pid, _ in rows}
        info = self.fail_info(role=role, limit=limit, prs=json.dumps(prs))
        self.assertEqual(first, o_line(role, cl, ''), info)
        self.assertEqual([l[2:].split(' ')[0] for l in listing], [pid for pid, _ in rows], info)
        for l, (pid, fs) in zip(listing, rows):
            self.assertIn('] ' + ', '.join(sorted(fs)) + ' — ', l, f'{info} line={l!r}')
        self.assertTrue(busy <= {p['id'] for p in data['packages']}, info)
        if live is not None:
            self.assertEqual(busy, live, info)
        for l, (pid, _) in zip(listing, rows):
            if held[pid]:
                self.assertTrue(l.endswith(' — ' + held[pid]), f'{info} line={l!r}')
            else:
                self.assertFalse(' — claimed by ' in l or 'maintainer-only' in l, f'{info} line={l!r}')
        cmd = {p['id']: p.get('command') or '/package ' + p['id'] for p in data['packages']}
        want = o_disjoint(rows, held, busy, cl, limit, data)
        self.assertEqual(chosen, [cmd[pid] for pid in want], info)
        return want

    def run_py(self, script, *args, cwd, role=None, gh=True, cfg=None):
        return REAL_SUBPROCESS_RUN([sys.executable, str(script), *args], cwd=cwd, capture_output=True, text=True,
                                   env=self.env(role, gh, cfg), timeout=300)

    def api_calls(self):
        return [c for c in self.calls() if c[:2] == ['api', 'user']]


class Units(Base):
    """role, gh, login, ids and tracks, claims, gate, ready and render_text on a temporary repository and synthetic plans."""
    PKGS = {'packages': [{'id': 'SUP17', 'model': 'opus', 'status': 'planned'}, {'id': 'C07', 'model': 'fable', 'status': 'planned'},
                         {'id': 'C04', 'model': 'fable', 'status': 'in-progress'}, {'id': 'DS02', 'model': 'opus', 'status': 'planned'}]}

    def test_role_unset_and_values(self):
        with self.environ():
            self.assertEqual(PLAN.role(self.repo), 'contributor')
        for r in ('contributor', 'maintainer'):
            with self.environ(r):
                self.assertEqual(PLAN.role(self.repo), r)
        git(self.repo, 'config', 'compprog.role', 'maintainer')
        with self.environ():
            self.assertEqual(PLAN.role(self.repo), 'maintainer', 'local config of root')
        with self.environ('contributor'):
            self.assertEqual(PLAN.role(ROOT), 'contributor', 'env override of the real repository')

    def test_role_reads_root(self):
        other = self.tmp / 'other'
        other.mkdir()
        git(other, 'init', '-q')
        git(other, 'config', 'compprog.role', 'maintainer')
        with self.environ():
            self.assertEqual((PLAN.role(self.repo), PLAN.role(other)), ('contributor', 'maintainer'))

    def test_role_invalid(self):
        for bad in ('admin', 'Maintainer', 'contributors', 'x y'):
            with self.environ(bad), self.assertRaises(SystemExit) as c:
                PLAN.role(self.repo)
            self.assertIn(repr(bad), str(c.exception.code))
        with self.environ('owner'), self.assertRaises(SystemExit) as c:
            PLAN.gate(self.repo, self.PKGS)
        self.assertIn("'owner'", str(c.exception.code))

    def test_gh_success_and_failure(self):
        self.gh_set('user', out='octo\nsecond\n')
        with self.environ():
            self.assertEqual(PLAN.gh(self.repo, 'api', 'user'), ('octo\nsecond\n', ''))
            self.gh_set('user', fail='first error line\nsecond line\n')
            self.assertEqual(PLAN.gh(self.repo, 'api', 'user'), (None, 'first error line'))
            self.gh_set('prs', fail='')
            self.assertEqual(PLAN.gh(self.repo, 'pr', 'list'), (None, 'gh pr failed'))
            self.gh_set('other', out='')
            self.assertEqual(PLAN.gh(self.repo, 'repo', 'view'), ('', ''))
        self.assertEqual(self.calls(), [['api', 'user'], ['api', 'user'], ['pr', 'list'], ['repo', 'view']])

    def test_gh_not_executable(self):
        for kind, err in (('interp', errno.ENOENT), ('format', errno.ENOEXEC)):
            why = 'gh {} failed: ' + os.strerror(err)
            with self.environ('contributor', gh=kind):
                self.assertEqual(PLAN.gh(self.repo, 'api', 'user'), (None, why.format('api')), kind)
                self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, why.format('pr')), kind)
                self.assertEqual(PLAN.login(self.repo), 'Repo-User', kind)
                self.assertEqual(PLAN.gate(self.repo, self.PKGS)[1:4],
                                 ('Repo-User', {}, f'Role: contributor; claims: SKIP ({why.format("pr")})'), kind)

    def test_gh_missing(self):
        self.gh_set('user', out='octo')
        self.prs([pr(1, 'SUP17-x', 'x')])
        with self.environ(gh=False):
            self.assertEqual(PLAN.gh(self.repo, 'api', 'user'), (None, 'gh not installed'))
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'gh not installed'))
            self.assertEqual(PLAN.login(self.repo), 'Repo-User')
        self.assertEqual(self.calls(), [])

    def test_gh_timeout(self):
        seen = []

        def short(cmd, **kw):
            seen.append((cmd, kw.get('timeout'), kw.get('cwd')))
            return REAL_SUBPROCESS_RUN(cmd, **dict(kw, timeout=0.5))
        self.gh_set('user', out='octo', sleep='5')
        self.gh_set('prs', out='[]', sleep='5')
        with self.environ(), patch.object(PLAN.subprocess, 'run', short):
            self.assertEqual(PLAN.gh(self.repo, 'api', 'user', '--jq', '.login'), (None, 'gh api timed out'))
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'gh pr timed out'))
        self.assertEqual([(cmd[0], t, cwd) for cmd, t, cwd in seen if cmd[0] == 'gh'], [('gh', 10, self.repo)] * 2,
                         'gh runs in root with a 10 s timeout')

    def test_login(self):
        self.gh_set('user', out='Octo-Cat\n')
        with self.environ():
            self.assertEqual(PLAN.login(self.repo), 'Octo-Cat')
        self.assertEqual(self.calls(), [['api', 'user', '--jq', '.login']])
        cases = [('José  Pérez', 'Jos-P-rez'), ('--a__b--', 'a-b'), ('***', 'user'), (' a.b\tc ', 'a-b-c'), ('a--b', 'a--b'),
                 ('-', 'user'), ('x/y\n', 'x-y')]
        for raw, want in cases:
            self.assertEqual(o_slug(raw), want, f'oracle self-check {raw!r}')
            self.gh_set('user', out=raw)
            with self.environ():
                self.assertEqual(PLAN.login(self.repo), want, f'gh login {raw!r}')
            self.gh_set('user', fail='HTTP 401\n')
            git(self.repo, 'config', 'user.name', raw)
            with self.environ():
                self.assertEqual(PLAN.login(self.repo), want, f'git user.name {raw!r}')

    def test_login_ask_false(self):
        self.gh_set('user', out='octo\n')
        with self.environ():
            self.assertEqual((PLAN.login(self.repo, False), PLAN.login(self.repo, ask=True)), ('Repo-User', 'octo'))
        self.assertEqual(self.calls(), [['api', 'user', '--jq', '.login']], 'ask=False never calls gh')
        git(self.repo, 'config', '--unset', 'user.name')
        with self.environ():
            self.assertEqual(PLAN.login(self.repo, False), 'user')

    def test_login_fallbacks(self):
        self.gh_set('user', out='')
        with self.environ():
            self.assertEqual(PLAN.login(self.repo), 'Repo-User', 'empty gh output falls back')
        for blank in (' ', '\n', ' \t\n  \n'):
            self.gh_set('user', out=blank)
            with self.environ():
                self.assertEqual(PLAN.login(self.repo), 'Repo-User', f'whitespace-only gh output {blank!r} falls back')
        self.gh_set('user', fail='not logged in\n')
        with self.environ():
            self.assertEqual(PLAN.login(self.repo), 'Repo-User')
        git(self.repo, 'config', '--unset', 'user.name')
        with self.environ():
            self.assertEqual(PLAN.login(self.repo), 'user')
        with self.environ(gh=False):
            self.assertEqual(PLAN.login(self.repo), 'user')

    def test_login_random(self):
        rng = random.Random(SEED)
        alphabet = string.ascii_letters + string.digits + '-_. /\t@éü!' + '١'
        for r in range(40 if MODE != 'stress' else ROUNDS):
            raw = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
            raw = rng.choice(['', ' ', ' \t ', '\n\n']) if rng.random() < 0.2 else raw
            self.gh_set('user', out=raw + rng.choice(['', '\n']))
            with self.environ():
                got = PLAN.login(self.repo)
            # empty or whitespace-only gh output falls back to git user.name 'Repo User'
            self.assertEqual(got, o_slug(raw) if raw.strip() else 'Repo-User', self.fail_info(round=r, raw=repr(raw)))

    def test_config_and_claims_repo(self):
        self.assertEqual(PLAN.REPO, REPO)
        with self.environ():
            self.assertEqual(PLAN.config(self.repo, 'compprog.repo'), '')
        with self.environ(cfg={'compprog.repo': 'fork/CompProg-Library'}):
            self.assertEqual(PLAN.config(self.repo, 'compprog.repo'), 'fork/CompProg-Library')
        self.prs([pr(1, 'SUP17-x', 'x')])
        want = ({'SUP17': ('x', 'SUP17-x', 1, False)}, '')
        with self.environ():
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), want)
        self.assertEqual(self.calls(), [PR_LIST], 'default repository')
        with self.environ('contributor', cfg={'compprog.repo': 'someone/fork'}):
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), want)
        self.assertEqual(self.calls(), [PR_LIST[:3] + ['someone/fork'] + PR_LIST[4:]], 'compprog.repo override')

    def test_track_and_ids(self):
        """Ids are a folder's prefix and a number of two digits or more (02-structure.md, Names); the track of an entry
        follows its folder (core, contest, support, research)."""
        want = {'01-Core': ('C', 'core'), '02-Data Structures': ('DS', 'contest'), '03-Geometry': ('GE', 'contest'),
                '04-Graphs': ('GR', 'contest'), '05-Mathematics': ('MA', 'contest'), '06-Miscellaneous': ('MI', 'contest'),
                '07-Strings': ('ST', 'contest'), '08-Python': ('PY', 'contest'), 'support': ('SUP', 'support'), 'research': ('RE', 'research')}
        self.assertEqual(PLAN.PREFIX, {f: p for f, (p, _) in want.items()})
        self.assertEqual(PLAN.TRACKS, ('core', 'contest', 'support', 'research'))
        for folder, (_, t) in want.items():
            self.assertEqual((PLAN.track({'folder': folder}), o_track(folder)), (t, t), folder)
        for good in ('C03', 'SUP37', 'DS100', 'RE01', 'PY49', 'GE05', 'MI17', 'GR01', 'MA02', 'ST26'):
            self.assertTrue(PLAN.ID.fullmatch(good), good)
        for bad in ('P001', 'P352', 'C3', 'X01', 'sup37', 'SUP', 'DS-01', 'SUPP01', 'CC01'):
            self.assertFalse(PLAN.ID.fullmatch(bad), bad)
        self.assertEqual(PLAN.ID.findall('see GE05/GE27/GE44, C03 and xC04 or C05x; P030 is old'), ['GE05', 'GE27', 'GE44', 'C03'])
        self.assertEqual([PLAN.command(p) for p in ({'id': 'C07'}, {'id': 'SUP21', 'command': '/speed-sweep C07 verify'})],
                         ['/package C07', '/speed-sweep C07 verify'])

    CLAIM_CASES = (('SUP17-alice', ('SUP17', None)), ('sup17-alice', ('SUP17', None)), ('SUP17-FU261126-alice', ('SUP17', 'FU261126')),
                   ('SUP17-fu261126-alice', ('SUP17', 'FU261126')), ('SUP17-Fu261126-x', ('SUP17', 'FU261126')),
                   ('SUP17-FU261126-fux', ('SUP17', 'FU261126')), ('SUP17-FU261126-FU1-x', None), ('SUP17-FU261126-fu', ('SUP17', 'FU261126')), ('SUP17-FU261126-fu7', None),
                   ('SUP17-FU26112-alice', None), ('SUP17-FU2611260-x', None), ('SUP17-FU-bob', ('SUP17', None)), ('SUP17-fu12', None),
                   ('SUP17-FU261126-', None), ('SUP17-FU261126', None), ('SUP17-FU1-x', None), ('SUP17-fuzzy', ('SUP17', None)),
                   ('SUP17-xFU1-a', ('SUP17', None)), ('SUP17--x', ('SUP17', None)),
                   ('SUP17-a/b', ('SUP17', None)), ('C07-bob', ('C07', None)), ('c07-Bob', ('C07', None)), ('DS02-DS01-alice', ('DS02', None)),
                   ('SUP17-', None), ('SUP17', None), ('SUP170-x', None), ('SUP1-x', None), ('xSUP17-a', None), ('feature/SUP17-a', None),
                   ('SUP17x-a', None), ('17-a', None), ('SUP-a', None), ('SUP17-a\nb', None), ('SUP17-FU261126-a\n', None), ('', None),
                   (None, None), ('C7-bob', None), ('P030-DS01-alice', None), ('SUP17_alice', None), (' SUP17-a', None))

    def test_claim_of(self):
        """claim_of: `<id>-<user>` or `<id>-FU<yymmdd>-<user>` (CLAUDE.md, Git) of a known package, its id in any case."""
        ids = {p['id'] for p in self.PKGS['packages']}
        for branch, want in self.CLAIM_CASES:
            self.assertEqual(o_claim_of(branch, ids), want, f'oracle self-check {branch!r}')
            self.assertEqual(PLAN.claim_of(branch, ids), want, repr(branch))
        self.assertIsNone(PLAN.claim_of('SUP17-alice', {'C07'}), 'an unknown package')

    def test_claim_of_random(self):
        rng = random.Random(SEED + 8)
        ids = {p['id'] for p in self.PKGS['packages']}
        pieces = ['SUP17', 'sup17', 'C07', 'C7', 'DS02', 'C04', '-', '-', 'FU', 'Fu', '261126', '26112', 'fu', 'x', '/', '\n', '١', '0', 'a', ' ', '_']
        for r in range(300 if MODE != 'stress' else 10 * ROUNDS):
            branch = ''.join(rng.choice(pieces) for _ in range(rng.randint(0, 6)))
            self.assertEqual(PLAN.claim_of(branch, ids), o_claim_of(branch, ids), self.fail_info(round=r, branch=repr(branch)))

    def test_claim_of_ascii_id(self):
        """Regression (SUP37): a global re.I let `[A-Za-z]` match letters whose case folds into ASCII (U+017F long s), so
        'ſup17-x' claimed SUP17; ids are ASCII (02-structure.md, Names)."""
        self.assertIsNone(PLAN.claim_of('\u017fup17-x', {'SUP17'}))

    def test_claim_branch(self):
        p = {'id': 'SUP17'}
        mine, other = {'SUP17': ('Alice', 'sup17-old', 3, True)}, {'SUP17': ('bob', 'SUP17-bob', 3, False)}
        for fu, branch, cl, me, want in ((None, 'master', {}, 'alice', 'SUP17-alice'), (None, 'SUP17-x', mine, 'alice', 'sup17-old'),
                                         (None, '', mine, 'ALICE', 'sup17-old'), (None, 'SUP17-x', other, 'alice', 'SUP17-x'),
                                         (None, 'master', other, 'alice', 'SUP17-alice'), (None, 'sup17-a/b', {}, 'alice', 'sup17-a/b'),
                                         (None, 'C07-x', {}, 'alice', 'SUP17-alice'), (None, 'SUP170-x', {}, 'alice', 'SUP17-alice'),
                                         (None, 'SUP17-', {}, 'alice', 'SUP17-alice'), (None, None, {}, 'alice', 'SUP17-alice'),
                                         (None, 'x/SUP17-x', {}, 'alice', 'SUP17-alice'),
                                         ('FU261126', 'SUP17-FU261125-x', {}, 'alice', 'SUP17-FU261125-x'),  # follow-up claims (2026-11-26)
                                         ('FU261126', 'SUP17-x', {}, 'alice', 'SUP17-x'),
                                         ('FU261126', 'master', {}, 'alice', 'SUP17-FU261126-alice'),
                                         ('FU261126', 'C07-FU261126-x', {}, 'alice', 'SUP17-FU261126-alice'),
                                         (None, 'SUP17-FU1-x', {}, 'alice', 'SUP17-alice'), (None, 'sup17-fu261126-x', {}, 'alice', 'sup17-fu261126-x')):
            self.assertEqual(o_claim_branch(p['id'], fu, branch, cl, me), want, f'oracle self-check {branch!r}')
            self.assertEqual(PLAN.claim_branch(p, fu, branch, cl, me), want, f'{fu} {branch!r} {cl} {me}')

    def test_claim_branch_random(self):
        rng = random.Random(SEED + 6)
        for r in range(200 if MODE != 'stress' else 10 * ROUNDS):
            data = syn_plan(rng, rng.randint(1, 4))
            p = rng.choice(data['packages'])
            prs = rand_prs(rng, data, ['bob', 'alice', 'ALICE'], rng.randint(0, 6))
            cl, me = o_claims(prs, data), rng.choice(['alice', 'Alice', 'bob'])
            branch = rng.choice([x['headRefName'] for x in prs] + ['master', '', None])
            fu = rng.choice([None, 'FU261126'])
            got = PLAN.claim_branch(p, fu, branch, cl, me)
            self.assertEqual(got, o_claim_branch(p['id'], fu, branch, cl, me), self.fail_info(round=r, p=p, fu=fu, branch=repr(branch), claims=cl, me=me))

    def test_claims_fixture(self):
        prs = [pr(9, 'SUP17-bob', 'bob'), pr(4, 'sup17-carol', 'carol', True), pr(2, 'SUP18-x', 'x'), pr(1, 'P250-SUP17-x', 'x'),
               pr(3, 'feature/DS02-x', 'x'), pr(5, 'DS02-', 'x'), pr(6, 'DS020-x', 'x'), pr(7, 'DS02', 'x'), pr(10, 'ds02-a-b/c', 'Dave'),
               pr(12, 'DS02-eve', 'eve'), pr(13, 'C04x-y', 'y'), pr(14, 'C-y', 'y'), pr(15, '4-y', 'y'), pr(16, 'C99-y', 'y'),
               pr(17, 'C04-FU261126-zed', 'zed'), pr(18, 'C07-a\nb', 'y'), pr(19, 'C07-FU261126-', 'y'), pr(20, 'C07-fu1-y', 'y'), pr(21, 'C07-FUX2-y', 'y'),
               pr(22, 'C07-fu261126-z', 'z')]
        self.prs(prs)
        want = {'SUP17': ('carol', 'sup17-carol', 4, True), 'DS02': ('Dave', 'ds02-a-b/c', 10, False),
                'C04': ('zed', 'C04-FU261126-zed', 17, False), 'C07': ('y', 'C07-FUX2-y', 21, False)}
        self.assertEqual(o_claims(prs, self.PKGS), want, 'oracle self-check')
        with self.environ():
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), (want, ''))
        self.assertEqual(self.calls(), [PR_LIST])
        self.prs([])
        with self.environ():
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, ''))
        self.gh_set('prs', fail='no git remotes found\nmore\n')
        with self.environ():
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'no git remotes found'))
        for junk in ('', '\n', 'Notice: update available\n', '[{"number": 1,', '<html>'):
            self.gh_set('prs', out=junk)
            with self.environ():
                self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'gh pr list printed no JSON'), repr(junk))
        # JSON nested past the parser's recursion (how deep depends on the stack limit, so the parser is made to fail)
        self.gh_set('prs', out='[[]]')
        with self.environ(), patch.object(PLAN.json, 'loads', side_effect=RecursionError):
            self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'gh pr list printed no JSON'))
        # Valid JSON of another shape, one bad entry among good ones included, is a SKIP, never a crash or no claims.
        good = pr(1, 'C07-y', 'y')
        for bad in ({}, {'number': 1}, 1, None, 'C07-y', {**good, 'number': '2'}, {**good, 'number': 2.0}, {**good, 'headRefName': 7},
                    {**good, 'author': None}, {**good, 'author': {'login': 5}}, {**good, 'author': {}}, {k: v for k, v in good.items() if k != 'isDraft'},
                    {k: v for k, v in pr(3, 'feature-x', 'y').items() if k != 'isDraft'}, {**pr(3, 'feature-x', 'y'), 'isDraft': 'yes'}):
            for out in (json.dumps(bad), json.dumps([good, bad])):
                self.gh_set('prs', out=out)
                with self.environ():
                    self.assertEqual(PLAN.claims(self.repo, self.PKGS), ({}, 'gh pr list printed JSON of another shape'), out)
        # gh lists the newest first, so a full page may have cut the oldest claims, which win: SKIP.
        for k, want in ((999, ({'C07': ('y', 'C07-y', 1, False)}, '')), (1000, ({}, 'gh pr list reached its limit of 1000 open pull requests'))):
            self.prs([pr(n, 'C07-y' if n == 1 else f'feature-{n}', 'y') for n in range(k, 0, -1)])
            with self.environ():
                self.assertEqual(PLAN.claims(self.repo, self.PKGS), want, k)

    def test_claims_random(self):
        rng = random.Random(SEED + 1)
        for r in range(40 if MODE != 'stress' else ROUNDS):
            data = syn_plan(rng, rng.randint(1, 8))
            prs = rand_prs(rng, data, ['bob', 'Bob', 'alice'], rng.randint(0, 12))

            def fails(ps):
                self.prs(ps)
                with self.environ():
                    return PLAN.claims(self.repo, data) != (o_claims(ps, data), '')
            if fails(prs):
                self.fail(self.fail_info(round=r, packages=json.dumps(data), prs=json.dumps(shrink(prs, fails))))

    def test_gate_maintainer(self):
        self.gh_set('user', out='alice')
        self.prs([])
        with self.environ('maintainer'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS), ('maintainer', '', {}, 'Role: maintainer; claims: none open', {}))
        self.assertEqual([c[:2] for c in self.calls()], [['pr', 'list']], 'no login without claims for a maintainer')
        self.prs([pr(4, 'SUP17-bob', 'bob', True), pr(6, 'DS02-alice', 'ALICE'), pr(7, 'C07-carol', 'carol'), pr(8, 'SUP17-alice', 'alice')])
        cl = {'SUP17': ('bob', 'SUP17-bob', 4, True), 'DS02': ('ALICE', 'DS02-alice', 6, False), 'C07': ('carol', 'C07-carol', 7, False)}
        block = {'SUP17': 'claimed by @bob in draft pull request #4 (SUP17-bob)', 'C07': 'claimed by @carol in pull request #7 (C07-carol)'}
        with self.environ('maintainer'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS), ('maintainer', 'alice', cl, 'Role: maintainer; claims: 3 open', block))
        # gh gives no login while claims are open: the user.name fallback is named, since the own claim now reads as blocked.
        for user, why in ((dict(fail='HTTP 401\n'), 'HTTP 401'), (dict(out=' \n'), 'gh api user printed no login')):
            self.gh_set('user', **user)
            with self.environ('maintainer'):
                self.assertEqual(PLAN.gate(self.repo, self.PKGS),
                                 ('maintainer', 'Repo-User', cl, f'Role: maintainer; claims: 3 open; login Repo-User from git user.name ({why})',
                                  {**block, 'DS02': 'claimed by @ALICE in pull request #6 (DS02-alice)'}))
            for name in ('', '!!'):  # no user.name slug: the login is the default `user`, and the line says so
                with self.environ('maintainer', cfg={'user.name': name}):
                    self.assertEqual(PLAN.gate(self.repo, self.PKGS)[1:4],
                                     ('user', cl, o_line('maintainer', cl, '', 'user', why, named=False)), repr(name))
        self.gh_set('prs', fail='HTTP 502\n')
        with self.environ('maintainer'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS), ('maintainer', '', {}, 'Role: maintainer; claims: SKIP (HTTP 502)', {}))

    def test_gate_contributor(self):
        self.gh_set('user', out='alice')
        self.prs([])
        mo = 'maintainer-only (Fable)'
        with self.environ('contributor'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS),
                             ('contributor', 'alice', {}, 'Role: contributor; claims: none open', {'C07': mo, 'C04': mo}))
        self.assertEqual([c[:2] for c in self.calls()], [['pr', 'list'], ['api', 'user']], 'a contributor always resolves its login')
        self.gh_set('user', fail='HTTP 401\n')
        with self.environ('contributor'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS)[3], 'Role: contributor; claims: none open', 'no login note without claims')
        self.gh_set('user', out='alice')
        self.prs([pr(3, 'C07-bob', 'bob'), pr(5, 'C04-alice', 'Alice'), pr(6, 'DS02-alice', 'alice', True)])
        with self.environ('contributor'):
            r, me, cl, line, block = PLAN.gate(self.repo, self.PKGS)
        self.assertEqual((r, me, line), ('contributor', 'alice', 'Role: contributor; claims: 3 open'))
        self.assertEqual(block, {'C07': 'claimed by @bob in pull request #3 (C07-bob)', 'C04': mo})
        self.calls()
        self.gh_set('prs', fail='')
        with self.environ():
            self.assertEqual(PLAN.gate(self.repo, self.PKGS),
                             ('contributor', 'Repo-User', {}, 'Role: contributor; claims: SKIP (gh pr failed)', {'C07': mo, 'C04': mo}))
        self.assertEqual(self.calls(), [PR_LIST], 'after a SKIP the login does not call gh')
        self.gh_set('prs', out='not json')
        with self.environ('contributor'):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS)[1:4], ('Repo-User', {}, 'Role: contributor; claims: SKIP (gh pr list printed no JSON)'))
        self.assertEqual(self.calls(), [PR_LIST], 'after a no-JSON SKIP the login does not call gh')
        with self.environ('contributor', gh=False):
            self.assertEqual(PLAN.gate(self.repo, self.PKGS)[1:4], ('Repo-User', {}, 'Role: contributor; claims: SKIP (gh not installed)'))

    def test_gate_random(self):
        rng = random.Random(SEED + 2)
        for r in range(40 if MODE != 'stress' else ROUNDS):
            data = syn_plan(rng, rng.randint(1, 8))
            prs = rand_prs(rng, data, ['bob', 'alice', 'ALICE', 'Repo-User', 'repo-user'], rng.randint(0, 10))
            role, user, why = rng.choice(['contributor', 'maintainer']), rng.choice(['alice', 'Al.ice', None, ' \n']), rng.choice(['', '', 'HTTP 500'])
            self.gh_set('user', out=user) if user else self.gh_set('user', fail='no auth\n')
            self.calls()

            def fails(ps):
                self.prs(ps) if not why else self.gh_set('prs', fail=why + '\n')
                with self.environ(role):
                    got = PLAN.gate(self.repo, data)
                cl = o_claims(ps, data) if not why else {}
                me = o_slug(user if user and user.strip() and not why else 'Repo User') if cl or role == 'contributor' else ''
                asked = self.api_calls()
                if asked != ([['api', 'user', '--jq', '.login']] if (cl or role == 'contributor') and not why else []):
                    return True
                lost = '' if why or (user and user.strip()) else 'no auth' if user is None else 'gh api user printed no login'
                return got != (role, me, cl, o_line(role, cl, why, me, lost), o_block(role, me, cl, data))
            if fails(prs):
                self.fail(self.fail_info(round=r, role=role, user=user, why=why, packages=json.dumps(data),
                                         prs=json.dumps(shrink(prs, fails))))

    def test_ready_skip(self):
        p = {'packages': [{'id': i, 'prerequisites': pre, 'status': s} for i, pre, s in
                          (('A01', [], 'verified'), ('B01', ['A01'], 'planned'), ('C01', ['B01'], 'planned'), ('D01', ['ZZ99'], 'in-progress'),
                           ('E01', [], 'in-progress'))]}
        skips = ((), {'B01'}, {'B01', 'E01'}, ['E01'])
        self.assertEqual([(PLAN.ready(p, s) or {}).get('id') for s in skips], ['B01', 'E01', None, 'B01'])
        self.assertEqual([o_ready(p, s) for s in skips], ['B01', 'E01', None, 'B01'], 'oracle self-check')
        p['packages'][1]['status'] = 'verified'
        self.assertEqual((PLAN.ready(p, {'C01'}) or {}).get('id'), 'E01', 'an unknown prerequisite is never verified')
        self.assertEqual((PLAN.ready(p) or {}).get('id'), 'C01', 'in plan order')
        p['packages'][0]['followups'] = ['x']
        self.assertEqual([(PLAN.ready(p, s) or {}).get('id') for s in ((), {'A01'})], ['A01', 'C01'], 'a verified package with follow-ups first in order')
        p['packages'].append(p['packages'].pop(0))  # moved last: it waits its turn (user decision 2026-12-14)
        self.assertEqual([(PLAN.ready(p, s) or {}).get('id') for s in ((), {'C01'})], ['C01', 'E01'], 'follow-ups where their package sits')

    def test_ready_random(self):
        rng = random.Random(SEED + 3)
        for r in range(40 if MODE != 'stress' else ROUNDS):
            data = syn_plan(rng, rng.randint(1, 10))
            skip = {p['id'] for p in data['packages'] if rng.random() < 0.3}
            got = (PLAN.ready(data, skip) or {}).get('id')
            self.assertEqual(got, o_ready(data, skip), self.fail_info(round=r, skip=sorted(skip), packages=json.dumps(data)))

    def test_render_text(self):
        """The plan block of 01-prompts.md (user decisions 2026-11-26, 2026-12-11): the Next line with the ready entry's
        command and its model's session preset, the legend, and per track its verified count, the number with work left and
        the first QUEUE of them as entry lines (`[ ]`, `[-]`, `[x]`, `[!]`, a step's command, open follow-ups, the open
        prerequisites); rendered_file replaces the block in place or puts it first."""
        self.assertEqual(PLAN.QUEUE, QUEUE)
        for marker in ('`[ ]` planned', '`[-]` in progress', '`[x]` verified', '`[!]` verified with open follow-ups'):
            self.assertIn(marker, PLAN.LEGEND)
        agents = self.repo / '.claude/agents'
        agents.mkdir(parents=True)
        (agents / 'contest-session.md').write_text('---\nname: contest-session\nmodel: claude-opus-5-5\neffort: high\n---\n')
        launch = lambda m: 'claude --agent contest-session --effort high' if m == 'claude-opus-5-5' else f'no session preset uses {m}'
        e = lambda pid, folder, s='planned', **kw: {'id': pid, 'label': 'L' + pid, 'folder': folder, 'model': 'opus', 'size': 'S',
                                                   'status': s, 'prerequisites': [], 'note': '', 'evidence': []} | kw
        models = {'fable': 'claude-fable-5-1', 'opus': 'claude-opus-5-5'}
        cases = [
            [e('C01', '01-Core', 'verified'), e('C02', '01-Core', 'in-progress', followups=['x']), e('C03', '01-Core', 'verified', followups=['a', 'b; c']),
             e('C04', '01-Core', model='fable', prerequisites=['C02', 'C01', 'ZZ9']), e('SUP01', 'support', command='/speed-sweep C03 verify', prerequisites=['C03']),
             *(e(f'DS{i:02d}', '02-Data Structures', size='M') for i in range(1, 10)), e('GE01', '03-Geometry', 'verified')],
            [e('C01', '01-Core', 'verified'), e('SUP01', 'support', command='/speed-sweep C01 verify', prerequisites=['C01']), e('RE01', 'research', 'verified')],
            [e('C01', '01-Core', 'planned', model='fable'), e('PY01', '08-Python', 'planned', prerequisites=['C01'])],
            [e('C01', '01-Core', 'verified')], []]
        heads = ['**Next:** `/package C02` in `claude --agent contest-session --effort high`: LC02.',
                 '**Next:** `/speed-sweep C01 verify` in `claude --agent contest-session --effort high`: LSUP01.',
                 '**Next:** `/package C01` in `no session preset uses claude-fable-5-1`: LC01.', '**Next:** nothing ready.', '**Next:** nothing ready.']
        for pk, head in zip(cases, heads):
            data = {'statuses': ['planned', 'in-progress', 'verified'], 'models': models, 'packages': pk}
            with self.environ():
                text = PLAN.render_text(self.repo, data)
            self.assertEqual(text, o_render(data, launch), [p['id'] for p in pk])
            self.assertEqual(text.split('\n')[2], head, 'oracle self-check')
        data = {'models': models, 'packages': cases[0]}
        lines = o_render(data, launch).split('\n')
        self.assertEqual(lines[lines.index('### Contest') + 2], '1 of 10 verified, 9 with work left; the first 8 in order (`plan.py status contest` lists all):')
        self.assertEqual([l for l in lines if l.startswith('- ')][:5], [
            '- [-] **C02** (opus, S): LC02; 1 follow-up(s).', '- [!] **C03** (opus, S): LC03; 2 follow-up(s).',
            '- [ ] **C04** (fable, S): LC04; waits for C02, ZZ9.', '- [ ] **DS01** (opus, M): LDS01.', '- [ ] **DS02** (opus, M): LDS02.'], 'oracle self-check')
        self.assertIn('- [ ] **SUP01** (opus, S): LSUP01: `/speed-sweep C03 verify`.', lines)
        self.assertEqual(lines[lines.index('### Research') + 2:lines.index('### Research') + 5], ['0 of 0 verified, 0 with work left:', '', '- none'])
        with self.environ():
            block = PLAN.render_text(self.repo, data)
            self.assertEqual(PLAN.rendered_file(self.repo, data), block + '\n', 'no 01-prompts.md')
            for text, want in (('intro\n', block + '\n\nintro\n'), ('  \n', block + '\n'),
                               (f'a\n{BEGIN}\nold\n{END}\nb\n', f'a\n{block}\nb\n'), (f'{BEGIN}{END}', block)):
                (self.repo / '01-prompts.md').write_text(text)
                self.assertEqual(PLAN.rendered_file(self.repo, data), want, repr(text))

    def test_undecided(self):
        """plan.undecided (user decision 2026-11-26): the items of the level-2 and level-3 headings naming Limits or a
        Handoff, each a list item or a paragraph with its continuation lines, or a table body row, that name no
        `user decision <date>`; `none` items and table headers are skipped; a section ends at the next heading of its level
        or above, while a deeper heading only ends the item before it; an indented item continues its parent, and an item naming
        the follow-ups it filed (`follow-up on <id>`) is decided too (review of 2026-11-26) while each of those packages has an
        open follow-up (user decision 2026-11-27), limit_line marking each that has none; a missing file gives none."""
        doc = self.tmp / 'Docs/01-x.md'
        doc.parent.mkdir()
        text = ('# Doc\n## Contracts\n- c\n## Limits and Handoffs\n- open one\n  continued here\n- decided (user decision 2026-11-26)\n'
                '- also decided, user decisions 2026-11-17 and 2026-11-18\n* star item\n1. numbered\n   more\n\nA paragraph\nsecond line of it\n\n'
                '### Sub detail\n- nested\n| A | B |\n|---|---|\n| row | x |\n| row2 user decision 2026-01-02 | y |\n- None.\n'
                '- user decision (no date)\n## History\n- h\n### Dependent-Owner Handoff\n- handoff item\n#### deep\n- deep item\n'
                '## Limits\n- none\n2) n\n- handed on (follow-up on DS02)\n- parent (user decision 2026-11-26):\n  - child a;\n  - child b.\n'
                '- open two\n    - its child\n- two hands (follow-up on DS02, follow-up on GR01)\n'
                '- decided anyway (follow-up on GR01; user decision 2026-11-27)\n- a follow-up on ds02 is no hand-off\n'
                '## Open questions\n- not a limits heading\n# Top Limits\n- level 1 is not\n')
        doc.write_text(text)
        lines = text.split('\n')
        at = lambda t: lines.index(t) + 1
        base = [(at('- open one'), '- open one continued here'), (at('* star item'), '* star item'), (at('1. numbered'), '1. numbered more'),
                (at('A paragraph'), 'A paragraph second line of it'), (at('- nested'), '- nested'), (at('| row | x |'), '| row | x |'),
                (at('- user decision (no date)'), '- user decision (no date)'), (at('- handoff item'), '- handoff item'),
                (at('- deep item'), '- deep item'), (at('2) n'), '2) n'), (at('- open two'), '- open two - its child')]
        nohand = (at('- a follow-up on ds02 is no hand-off'), '- a follow-up on ds02 is no hand-off')
        one, two = [(at(t), t) for t in ('- handed on (follow-up on DS02)', '- two hands (follow-up on DS02, follow-up on GR01)')]
        key = lambda item: item[0]
        for handed, want in (({'DS02', 'GR01'}, base + [nohand]), ({'DS02'}, base + [two, nohand]), ({'GR01', 'ST01'}, base + [one, two, nohand]),
                             (set(), base + [one, two, nohand])):
            self.assertEqual(PLAN.undecided(doc, handed), sorted(want, key=key), handed)
        self.assertEqual(PLAN.undecided(self.tmp / 'none.md', set()), [])
        self.assertEqual(PLAN.limit_line('d.md', 7, two[1], {'GR01'}), f'd.md:7: [no open follow-up on DS02] {two[1]}')
        self.assertEqual(PLAN.limit_line('d.md', 7, two[1], set()), f'd.md:7: [no open follow-up on DS02] [no open follow-up on GR01] {two[1]}')
        self.assertEqual(PLAN.limit_line('d.md', 7, 'x' * 200, set()), 'd.md:7: ' + 'x' * 140)
        self.assertEqual(PLAN.open_ids([{'id': 'C01'}, {'id': 'C02', 'followups': ['a']}, {'id': 'C03', 'followups': []}]), {'C02'})


class Facts(Base):
    """gaps.py's ledger rows, section, emit and limits as functions of the imported module (SUP33), and plan.py's room
    arithmetic, fit and the validator's skill_reattach rule (SUP34); expected values written here."""
    def test_gaps_row(self):
        for line, want in (('A1 | defect | f.hpp:3 | gap | review | open', 'open'), ('A1|decision|f:1|g|s|ASK the user', 'ask'),
                           ('  x.y-z_2 | defect | a:1 | g | s | Fixed in abc1234  ', 'fixed'), ('9 | defect | a:1 | g | s | OPEN', 'open'),
                           ('D3 | decision | a:1 | g | s | answered 2026-11-22 (was: open, asked)', 'answered'),
                           ('AÄ | defect | a:1 | g | s | open\tsince step 3', 'open'), ('a-.b | decision | a | g | s | Answered', 'answered'),
                           ('A1 | defect | f:3 | gap | open', None), ('A1 | defect | f:3 | gap | s | open | x', None),
                           ('| A1 | defect | f:3 | gap | s | open |', None), ('A1 | defect |  | gap | s | open', None),
                           ('A1 | defect | f | g | s |   ', None), (' | defect | f | g | s | open', None), ('A1 | defect | f | g |  | open', None),
                           ('A1 | Defect | f | g | s | open', None), ('A1 | bug | f | g | s | open', None), ('A1 | decisions | f | g | s | open', None),
                           ('-A1 | defect | f | g | s | open', None), ('_A1 | defect | f | g | s | open', None), ('.a | defect | f | g | s | open', None),
                           ('A 1 | defect | f | g | s | open', None), ('A/1 | defect | f | g | s | open', None), ('Ä1 | defect | f | g | s | open', None),
                           ('A1 | defect | f | g | s | done', None), ('A1 | defect | f | g | s | closed', None), ('A1 | defect | f | g | s | dropped', None),
                           ('A1 | defect | f | g | s | opened', None), ('A1 | defect | f | g | s | open: now', 'open'), ('A1 | defect | f | g | s | fixed.', 'fixed'),
                           ('A1 | defect | f | g | s | ask,later', 'ask'), ('A1 | defect | f | g | s | fixes', None), ('A1 | defect | f | g | s | : open', None), ('A1 | defect | f | g | s | reopen', None),
                           ('A1 | defect | f | g | s | (open)', None), ('', None), ('   ', None), ('plain note', None), ('open', None),
                           ('A1 | defect | f | g | s | waiting for gate17', 'waiting'), ('A1 | decision | f | g | s | declined 2026-12-11', 'declined'),
                           ('A1 | defect | f | g | s | filed: SUP05 #3', 'filed'), ('A1 | defect | f | g | s | Blocked', 'blocked'),
                           ('A1 | defect | f | g | s | follow-up', None), ('A1 | defect | f | g | s | waits', None),
                           ('A1 | decision | f | g | s | alone', 'alone'), ('A1 | decision | f | g | s | Unseen', 'unseen'),
                           ('away | decision | - | left 2026-12-14 15:00 | user | away', 'away'), ('A1 | decision | - | g | user | back', 'back'),
                           ('A1 | decision | f | g | s | alones', None), ('A1 | decision | f | g | s | seen', None)):
            self.assertEqual(GAPS.row(line), want, repr(line))
        text = ('A1 | defect | f:1 | g | s | open\n\nnote: tried X, 3% slower\n   \n'
                '  A2 | decision | f:2 | g | s | answered 2026-11-22 (was: open)  \nA3 | defect | f:3 | g | s | done\n'
                'A4 | decision | f:4 | g | s | Ask the user\r\nA5 | defect | f:5 | g | s | fixed\n')
        self.assertEqual(GAPS.ledger_rows(text), (['A1 | defect | f:1 | g | s | open', 'A4 | decision | f:4 | g | s | Ask the user'],
                                                  ['A2 | decision | f:2 | g | s | answered 2026-11-22 (was: open)', 'A5 | defect | f:5 | g | s | fixed'],
                                                  [3, 6]), 'blank lines are neither rows nor stray; a done row is stray')
        self.assertEqual(GAPS.ledger_rows(''), ([], [], []))
        self.assertEqual(GAPS.ledger_rows('\n \n\t\n'), ([], [], []))

    def test_gaps_not_done(self):
        pk = [{'id': 'SUP05', 'followups': ['Time the window size of pow on the rig (filed by /finish C03)']},
              {'id': 'DS20', 'followups': ['other work']}, {'id': 'GR30'}]
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / 'K.txt'
            self.assertEqual(GAPS.not_done(ledger, pk), (1, ['REFUSED: no ledger K.txt: step 2 writes it']))
            rows = ['A1 | defect | f:1 | gap one | review | fixed', 'A2 | decision | f:2 | gap two | user | declined 2026-12-11',
                    'note: tried X', 'A3 | defect | f:3 | gap three | review | waiting for gate17, ends about 18:30: `07-checks.py C03 --only gate`',
                    'A4 | defect | f:4 | gap four | review | filed SUP05: `time the window size of pow`',
                    'A5 | decision | f:5 | gap five | user | answered', 'A6 | defect | f:6 | gap six | hook | blocked',
                    'A7 | decision | f:7 | kept the table: or none | alone | alone']
            ledger.write_text('\n'.join(rows) + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk), (0, ['Not Done', '- asked: gap two (user; 2026-12-11) [A2]',
                                                             '- waits: gap three (review; for gate17, ends about 18:30: `07-checks.py C03 --only gate`) [A3]',
                                                             '- follow-up on SUP05: gap four (review; "time the window size of pow") [A4]',
                                                             '- blocked: gap six (hook) [A6]']), 'ledger order, tags')
            ledger.write_text(rows[0] + '\n' + rows[4] + '\nA7 | defect | f:7 | g | s | ask the user\n  A8 | defect | f:8 | g | s | open  \n')
            self.assertEqual(GAPS.not_done(ledger, pk), (1, ['REFUSED: 2 row(s) still open or asked: fix or ask each (steps 3 to 5) before the report',
                                                             'A7 | defect | f:7 | g | s | ask the user', 'A8 | defect | f:8 | g | s | open']))
            ledger.write_text(rows[0] + '\n\nnote\n' + rows[5] + '\n' + rows[7] + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk), (0, ['Not Done', 'none']), 'only fixed, answered and alone rows')
            away = 'W1 | decision | - | left 2026-12-14 15:00 | user | away'
            unseen = 'A9 | decision | f:9 | kept the slower form: or dropped it | alone | unseen'
            for extra, listed in (([away], [away]), ([unseen], [unseen]), ([away, unseen, rows[3]], [away, unseen])):
                ledger.write_text('\n'.join([rows[0], *extra]) + '\n')
                status, lines = GAPS.not_done(ledger, pk)
                self.assertEqual((status, lines[0].split(':')[0], lines[1:]), (1, 'REFUSED', listed), extra)
                self.assertIn('away', lines[0])
            allowed = away.replace('15:00 |', '15:00; may land |')
            ledger.write_text('\n'.join([rows[0], allowed, unseen]) + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk), (0, ['Not Done', 'none']), 'landing allowed while away')
            ledger.write_text('\n'.join([rows[0], away.replace('15:00 |', '15:00; may land later |'), unseen]) + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk)[0], 1, 'only a gap ending `; may land` allows it')
            later = 'W2 | decision | - | left 2026-12-15 09:00 | user | away'
            ledger.write_text('\n'.join([rows[0], allowed, later, unseen]) + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk)[0], 1, 'a later absence without it refuses')
            ledger.write_text(rows[0] + '\nW1 | decision | - | left 2026-12-14 15:00; back 2026-12-14 18:00 | user | back\n' + unseen.replace('unseen', 'alone') + '\n')
            self.assertEqual(GAPS.not_done(ledger, pk), (0, ['Not Done', 'none']), 'back, and the decision seen')
            proof = {'B1 | defect | f | gap | review | filed SUP05 #3': 'names no package',  # no quote, no repeat
                     'B2 | defect | f | gap | review | filed GR30: `time the window size of pow`': 'names no package',  # GR30 has none open
                     'B3 | defect | f | gap | review | filed: `time the window size of pow`': 'names no package',  # no package
                     'B4 | defect | f | gap | review | filed DS20: `time the window size of pow`': 'names no package',  # another follow-up
                     'B5 | defect | f | time the window size of pow on the rig | review | filed SUP05': '',  # the gap repeats it
                     'B6 | defect | f | gap | review | filed SUP05: Time the window size of pow on the rig (filed by /finish C03)': '',  # the row repeats it
                     'B7 | defect | f | gap | review | filed SUP05: "TIME the  window size"': '',  # a quote, case and spaces aside
                     'B8 | defect | f | gap | review | filed SUP05: `pow`': 'names no package',  # a quote under 8 characters
                     'C1 | defect | f | gap | review | waiting for gate17': 'no reset time',
                     'C2 | defect | f | gap | review | waiting, resets 2026-12-15': 'no command',
                     'D1 | decision | f | gap | user | declined': 'no date',
                     'D2 | decision | f | gap | user decision 2026-12-11 | declined': '',
                     'E1 | defect | f | gap | review | blocked': 'no hook or rule',
                     'E2 | defect | f | gap | review | blocked: OLD/': '',
                     'E3 | defect | OLD/x.cpp | gap | review | blocked': 'no hook or rule in its gap, source or state',
                     'E4 | defect | f | half landed. Not done: the push | review | blocked': '',
                     'E5 | defect | f | half landed. **Not Done:** the push | review | blocked': 'holds a Not Done label',
                     'C3 | defect | f | gap | `plan.py next` | waiting for the usage limit: resets in 3 h': '',
                     'C4 | defect | f | gap | review | waiting until 21:05 then `gaps.py --not-done C03`': '',
                     'C5 | defect | f | gap | review | waiting: `x` soon': 'no reset time'}
            for line, why in proof.items():
                ledger.write_text(rows[0] + '\n' + line + '\n')
                status, lines = GAPS.not_done(ledger, pk)
                if why:
                    self.assertEqual((status, lines[0].split(' row(s)')[0], len(lines)), (1, 'REFUSED: 1 Not Done', 2), line)
                    self.assertTrue(lines[1].startswith(line + '  <- ') and why in lines[1], (line, lines))
                else:
                    self.assertEqual((status, lines[0]), (0, 'Not Done'), (line, lines))
                    self.assertEqual([GAPS.report.untagged(i, pk) for i in GAPS.report.items('\n'.join(lines))], [''], ('passes the Stop hook as printed', lines))

    def test_gaps_decided(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / 'K.txt'
            self.assertEqual(GAPS.decided(ledger), ['Decided Alone', 'none'])
            ledger.write_text('A1 | defect | f:1 | gap | review | fixed\nW1 | decision | - | left 2026-12-14 15:00 | user | away\n'
                              'A2 | decision | f:2 | kept the table; alternatives: drop it | alone | alone\nnote\n'
                              'A3 | decision | f:3 | chose g++-15 or g++-16 | alone | unseen\n')
            self.assertEqual(GAPS.decided(ledger), ['Decided Alone', '- kept the table; alternatives: drop it (alone) [A2]',
                                                    '- chose g++-15 or g++-16 (alone) [A3] (decided while the user was away, not yet seen)'])

    def test_gaps_ledger_random(self):
        rng = random.Random(SEED + 7)
        for r in range(40 if MODE != 'stress' else ROUNDS):
            lines = [rand_ledger_line(rng) for _ in range(rng.randint(0, 30))]
            want = ([l.strip() for l, c in lines if c == 'open'], [l.strip() for l, c in lines if c == 'closed'],
                    [i for i, (_, c) in enumerate(lines, 1) if c == 'stray'])
            self.assertEqual(GAPS.ledger_rows('\n'.join(l for l, _ in lines)), want, self.fail_info(round=r, lines=json.dumps(lines)))

    def test_gaps_facts_room(self):
        """plan.py's room arithmetic and rule (SUP34): the constants, room() and room_of() against o_room at their edges,
        reattach() on synthetic skills at both edges of both branches and of the shared room, a line of several scripts and
        a bare `plan.py show`, and the real skills flagging none."""
        self.assertEqual((PLAN.REATTACH_TOKENS, PLAN.SKILL_CHARS_PER_TOKEN, PLAN.OUTPUT_CHARS_PER_TOKEN, PLAN.MIN_FACTS, PLAN.FLOOR, GAPS.LINES),
                         (5000, 2.5, 2.0, MIN_ROOM, FLOOR, CAP_LINES))
        self.assertFalse(any(hasattr(GAPS, n) for n in ('REATTACH_CHARS', 'CHARS_PER_TOKEN', 'MIN_FACTS', 'facts_room')), 'one place: plan.py')
        for n in (0, 1, 9283, 9375, 9376, 12500, 20000):
            for bangs in (0, 1, 2, 3):
                text = '!`x`\n' * bangs + 'x' * n
                self.assertEqual(PLAN.room(text), o_room(text), (n, bangs))
        self.assertEqual((o_room(''), o_room('x' * 9375), o_room('x' * 9376), o_room('!`a`\n!`b`\n' + 'x' * 6240)), (NO_SKILL, 2500, 2499, 2500))
        md = self.tmp / 'SKILL.md'
        self.assertEqual(PLAN.room_of(md), NO_SKILL, 'no SKILL.md: an empty one')
        for text in ('x' * 7500, 'x' * 10625, 'x' * 10626, 'x' * 30000):
            md.write_text(text)
            self.assertEqual(PLAN.room_of(md), max(o_room(text), FLOOR), len(text))
        skills = self.tmp / 'r/.claude/skills'
        pipe = '!`python3 "${CLAUDE_PROJECT_DIR}/00-Guidelines/13-Plan/plan.py" show $ARGUMENTS | head -1`\n'
        run = '!`python3 "${CLAUDE_PROJECT_DIR}/x.py" $ARGUMENTS || true`\n'
        cases = {'one-ok': o_skill(2500), 'one-low': o_skill(2499), 'two-ok': o_skill(2500, 2), 'two-low': o_skill(2499, 2),
                 'plain-ok': 'a' * 11250, 'plain-big': 'a' * 11251, 'inline': 'see !`x`\n' + 'a' * 11242,
                 'late': 'x\n' + o_skill(2499)[:-2], 'script': run + 'x', 'script-each': run + run, 'brief-pipe': pipe,
                 'brief-bare': pipe.replace(' | head -1', ''), 'scripts': run.replace(' || true', '; python3 y.py') + 'x',
                 'scripts-old': run.replace('python3 ', 'python ').replace(' || true', ' && python y.py') + 'x'}
        for name, text in cases.items():
            (skills / name).mkdir(parents=True, exist_ok=True)
            (skills / name / 'SKILL.md').write_text(text)
        got = PLAN.reattach(self.tmp / 'r')
        want = sorted(n for n, t in cases.items() if o_reattach(t))
        self.assertEqual(sorted({w.split('/')[2] for w in got}), want, got)
        self.assertEqual(want, ['brief-bare', 'inline', 'late', 'one-low', 'plain-big', 'scripts', 'scripts-old', 'two-low'], 'oracle self-check')
        self.assertIn('.claude/skills/two-low/SKILL.md: leaves 2499 characters for the output of each of its 2 `!` line(s) (at least 2500)', got)
        self.assertIn('.claude/skills/plain-big/SKILL.md: 11251 characters, near the 12500 re-attached after a compaction', got)
        self.assertIn('.claude/skills/brief-bare/SKILL.md: `plan.py show` prints the whole brief: run a script that fits it (fit())', got)
        self.assertEqual(sum('runs several scripts' in w for w in got), 2, got)
        flagged = [str(f.relative_to(ROOT)) for f in sorted((ROOT / '.claude/skills').glob('*/SKILL.md')) if o_reattach(f.read_text())]
        self.assertEqual((flagged, PLAN.reattach(ROOT)), ([], []), "the real skills leave 03-consistency.py's skill_reattach empty")

    def test_validator_reattach(self):
        """03-consistency.py reports plan.reattach(ROOT) as skill_reattach (run on the real repository; full mode): as it is,
        and with the plan module it loads answering a probe list, so an empty list is no accident."""
        if MODE == 'quick':
            self.skipTest('full mode only')
        probe = ('import importlib.machinery as m, runpy, sys\norig = m.SourceFileLoader.exec_module\n'
                 'def run(self, mod):\n    orig(self, mod)\n    if mod.__name__ == "library_plan": mod.reattach = lambda root: ["probe " + root.name]\n'
                 'm.SourceFileLoader.exec_module = run\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name="__main__")\n')
        validator = str(ROOT / '96-Local Testing/03-consistency.py')
        for cmd, want in (([validator], PLAN.reattach(ROOT)), (['-c', probe, validator], ['probe ' + ROOT.name])):
            r = REAL_SUBPROCESS_RUN([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True, timeout=600)
            out = json.JSONDecoder().raw_decode(r.stdout[r.stdout.index('{'):])[0]  # failures follow the JSON
            self.assertEqual(out['skill_reattach'], want, r.stderr[-2000:])
        with patch.object(PLAN, 'BANG', re.compile('^#', re.M)):  # premise: reattach() can flag the real skills
            self.assertNotEqual(PLAN.reattach(ROOT), [])

    def test_fit(self):
        """plan.fit and spans against o_fit and o_spans: fixed cases and seeded random line lists (SUP34)."""
        self.assertEqual(PLAN.fit([], 0, 'r'), [])
        self.assertEqual(PLAN.fit(['ab' * 4, 'c'], 17, 'r'), ['ab' * 4, 'c'], 'exactly the room: 9 + 8, a short line counting 8')
        self.assertEqual(PLAN.fit(['ab' * 4, 'c'], 16, 'r')[-1], '... 2 of 2 lines cut or not printed (lines 1-2): r', 'one short of it')
        lines = ['head'] + [f'line {i} ' + 'x' * 60 for i in range(40)] + ['WARNING keep me' + 'k' * 60, 'tail']
        out = PLAN.fit(lines, 1500, 'see X')
        self.assertEqual(out, o_fit(lines, 1500, 'see X', lambda l: False))
        self.assertEqual(out[-2:], ['tail', '... 22 of 43 lines cut or not printed (lines 21-42): see X'])
        out = PLAN.fit(lines, 1500, 'see X', lambda l: l.startswith('WARNING'))
        self.assertEqual(out[-3:], [lines[-2], 'tail', '... 22 of 43 lines cut or not printed (lines 20-41): see X'], 'the kept line before others')
        self.assertEqual(PLAN.fit(['h' * 2000, 'a', 'b'], 1500, 'r'), ['h' * 1340 + ' …', 'a', 'b', '... 1 of 3 lines cut or not printed (lines 1): r'],
                         'a long first line is cut to the room the others leave')
        self.assertEqual(PLAN.fit(['h' * 2000, 'K' * 900, 'a'], 1219, 'r', lambda l: l[0] == 'K'), ['h' * 166 + ' …', 'K' * 900, 'a',
                         '... 1 of 3 lines cut or not printed (lines 1): r'], '1219 - 1 - 140 - 901 - 8 = 169 left: cut to 168 with the newline')
        self.assertEqual(PLAN.fit(['h' * 2000, 'K' * 900, 'a'], 1200, 'r', lambda l: l[0] == 'K'), ['h' * 523 + ' …', 'K' * 522 + ' …', 'a',
                         '... 2 of 3 lines cut or not printed (lines 1-2): r'], '1200 - 141 - 8 = 1051 left: the kept line whole would leave the first under 160')
        self.assertEqual(PLAN.fit(['h' * 2000, 'a'], 300, 'r'), ['h' * 156 + ' …', '... 2 of 2 lines cut or not printed (lines 1-2): r'], '159 left')
        self.assertEqual(PLAN.fit(['h' * 2000, 'a'], 200, 'r'), ['a', '... 1 of 2 lines cut or not printed (lines 1): r'], '59 left: not printed')
        many = ['h'] + [f'K{i:02} ' + 'k' * 300 for i in range(12)] + ['n']
        out = PLAN.fit(many, 1349, 'r', lambda l: l[0] == 'K')
        self.assertEqual(out, ['h'] + [l[:97] + ' …' for l in many[1:-1]] + ['... 13 of 14 lines cut or not printed (lines 2-14): r'],
                         'twelve kept lines share 1349 - 141 - 8 = 1200: none is left out')
        self.assertEqual(PLAN.fit(['h', 'K' * 900, 'n' * 700], 1000, 'r', lambda l: l[0] == 'K'), ['h', 'K' * 848 + ' …',
                         '... 2 of 3 lines cut or not printed (lines 2-3): r'], 'another line never takes the room of a kept one')
        whole = lambda l: PLAN.WHOLE if l[0] == 'W' else l[0] == 'K'
        self.assertEqual(PLAN.fit(['h' * 2000, *many[1:-1], 'W' * 500], 1500, 'r', whole)[-2:], ['W' * 500, '... 13 of 14 lines cut or not printed (lines 1-13): r'],
                         'a line of commands stays whole beside twelve kept lines and a long first one')
        self.assertEqual(PLAN.fit(['h' * 2000, 'W' * 500], 802, 'r', whole), ['h' * 157 + ' …', 'W' * 500, '... 1 of 2 lines cut or not printed (lines 1): r'],
                         '802 - 141 - 501 = 160 left')
        self.assertEqual(PLAN.fit(['h' * 2000, 'W' * 500], 801, 'r', whole)[-1], '... 2 of 2 lines cut or not printed (lines 1-2): r', 'one short of it')
        self.assertEqual(PLAN.fit(['W' * 700, *many[1:-1], 'W' * 500], 2200, 'r', whole)[::13], ['W' * 700, 'W' * 500], 'the first line too')
        self.assertEqual(PLAN.spans([1, 2, 3, 5, 7, 8]), '1-3, 5, 7-8')
        self.assertEqual(PLAN.spans([1, 3, 5, 7, 9, 11, 13]), '1, 3, 5, 7, 9, 11 ...')
        rng = random.Random(SEED + 11)
        for r in range(200 if MODE != 'stress' else 10 * ROUNDS):
            lines = [rng.choice(['WARNING ', 'STOP ', 'Unclaimed ', '', '- ']) + 'y' * rng.choice([0, 1, 5, 40, 157, 158, 200, 900, 3000]) for _ in range(rng.randint(0, 60))]
            lines += [''] * rng.choice([0, 0, 300])  # many blank lines: each counts 8
            size, rest = rng.choice([1500, 1501, 2000, 3187, 9229, 10 ** 5, sum(max(len(x) + 1, 8) for x in lines)]), 'z' * rng.randint(0, 150)  # the last: exactly all
            keep = lambda l: 2 if l.startswith('Unclaimed') else l.startswith(('WARNING', 'STOP'))
            got = PLAN.fit(lines, size, rest, keep)
            self.assertEqual(got, o_fit(lines, size, rest, keep), self.fail_info(round=r, size=size, lines=json.dumps(lines)))
            self.assertLessEqual(sum(max(len(x) + 1, 8) for x in got), size, self.fail_info(round=r, size=size))

    def test_share(self):
        """plan.share by what defines it, on fixed cases and seeded random needs: no part gets more than its need, the size
        is never passed, everything is met when it fits, and otherwise a part cut short has at least every other's share
        less one, with less left over than there are parts cut."""
        self.assertEqual(PLAN.share([], 100), [])
        self.assertEqual(PLAN.share([5000, 60, 300], 2500), [2140, 60, 300], 'the short parts whole, the long one the rest')
        self.assertEqual(PLAN.share([5000, 60, 3000], 2500), [1220, 60, 1220], 'two long parts split it equally')
        self.assertEqual(PLAN.share([10, 20, 30], 60), [10, 20, 30], 'exactly the size')
        rng = random.Random(SEED + 12)
        for r in range(200 if MODE != 'stress' else 10 * ROUNDS):
            needs = [rng.choice([0, 8, rng.randint(0, 400), rng.randint(0, 12000)]) for _ in range(rng.randint(1, 6))]
            size = rng.choice([1500, 2500, rng.randint(0, 9000), sum(needs), max(sum(needs) - 1, 0)])
            got, info = PLAN.share(needs, size), self.fail_info(round=r, size=size, needs=needs)
            self.assertTrue(len(got) == len(needs) and all(0 <= g <= n for g, n in zip(got, needs)) and sum(got) <= size, info)
            cut = [g for g, n in zip(got, needs) if g < n]
            if sum(needs) <= size:
                self.assertEqual(cut, [], info)
            else:
                self.assertTrue(cut and min(cut) >= max(got) - 1 and size - sum(got) < len(cut), info)

    def test_fit_spill(self):
        """plan.spill: <name>.txt in the session's scratchpad under the temp directory's claude-<uid>, else in claude-<uid>
        itself; None when unwritable."""
        base = self.tmp / f'claude-{os.getuid()}'
        pad = base / '-proj' / 'S-1'
        pad.mkdir(parents=True)
        with patch.object(tempfile, 'tempdir', str(self.tmp)):
            for sid, where in (('S-1', pad), ('', base), ('other', base), ('../x', base)):
                with patch.dict(os.environ, {'CLAUDE_CODE_SESSION_ID': sid}):
                    self.assertEqual(PLAN.spill('n', 'text\n'), where / 'n.txt', sid)
                    self.assertEqual((where / 'n.txt').read_text(), 'text\n')
            (pad / 'n.txt').unlink()
            (pad / 'n.txt').mkdir()
            with patch.dict(os.environ, {'CLAUDE_CODE_SESSION_ID': 'S-1'}):
                self.assertIsNone(PLAN.spill('n', 'x'))

    def test_gaps_limits(self):
        """gaps.limits: each heading LIMIT_HEADING matches with its path and line, then every non-blank line of its section
        in full up to the next heading of its level or above; deeper headings stay inside; a missing file gives none."""
        doc = self.tmp / 'Docs/01-x.md'
        doc.parent.mkdir()
        long = '- first ' + 'L' * 500
        doc.write_text(f'# Doc\n## Contracts\n- c\n## Limits\n{long}\n  continued\n- second\n\n### Sub detail\n- nested\n## History\n'
                       f'- h\n## Known gaps\n- g1\n### Open questions\n- q\n# Top\n- t\n## {"Limit " * 40}\n')
        self.assertEqual(GAPS.limits(doc, self.tmp), ['Docs/01-x.md:4: ## Limits', long, '  continued', '- second', '### Sub detail', '- nested',
                                                      'Docs/01-x.md:13: ## Known gaps', '- g1', '### Open questions', '- q',
                                                      'Docs/01-x.md:19: ' + ('## ' + 'Limit ' * 40).strip()[:160]])
        self.assertEqual(GAPS.limits(self.tmp / 'none.md', self.tmp), [])

    def test_gaps_omissions(self):
        """gaps.omissions: under `## Left Out` the items below **Left Out:** of a heading or an item that names the package, those with a
        user decision in the item or above the first list aside; elsewhere, and in notes without that section, the lines DEFERRAL matches."""
        doc = self.tmp / 'Docs/00-notes.md'
        doc.parent.mkdir()
        ours = lambda line: 'DS23' in line
        doc.write_text('# N\n\nDS23: `a` is left out.\nDS23: `b` is left out (user decision 2026-12-01).\nDS24: `c` is left out.\nDS23: `d` is in.\n')
        self.assertEqual(GAPS.omissions(doc, self.tmp, ours), ['Docs/00-notes.md:3: DS23: `a` is left out.'])
        doc.write_text('# N\n\n## Testing\n\n- **A:** DS23 defers it.\n\n## Left Out\n\n### DS23 (2026-12-01)\n\nFrom a sweep.\n\n**Added:**\n\n- **b:** later.\n\n'
                       '**Left Out:**\n\n- **c:** slower.\n  - a part\n- **d:** slower (user decision 2026-12-01).\n\n**Kept:**\n\n- **e:** left out elsewhere.\n\n'
                       '### DS23, DS24 (2026-12-02)\n\nEvery item is a user decision of 2026-12-02.\n\n**Left Out:**\n\n- **f:** slower.\n\n'
                       '### Sweep (2026-12-03)\n\n**Left Out:**\n\n- **g:** DS23 has it.\n- **h:** DS24 has it.\n\n## Backlog\n\nDS23: `i` was filed.\n')
        self.assertEqual(GAPS.omissions(doc, self.tmp, ours), ['Docs/00-notes.md:5: - **A:** DS23 defers it.', 'Docs/00-notes.md:19: - **c:** slower.',
                                                               'Docs/00-notes.md:39: - **g:** DS23 has it.', 'Docs/00-notes.md:44: DS23: `i` was filed.'])
        shape = '# N\n\n## Left Out\n\n### Omission Sweep (2026-12-01)\n\n%s\n\n**Left Out:**%s\n\n- **f:** slower.\n  - %s\n'
        found = lambda *parts: [l.split(': ', 1)[1] for l in GAPS.omissions(doc, self.tmp, ours)] if doc.write_text(shape % parts) else None
        self.assertEqual(found('Rows 012 and 013 (DS23).', '', 'a part'), ['- **f:** slower.'])  # the package in the first line alone
        self.assertEqual(found('Rows 012 and 013 (DS23).', ' (from ACL)', 'a part'), ['- **f:** slower.'])
        self.assertEqual(found('Rows 012 and 013 (DS23).', ' (user decision 2026-12-01)', 'a part'), [])
        self.assertEqual(found('Rows of DS24.', '', 'DS23 lacks it'), ['- DS23 lacks it'])  # in a sub-item alone
        self.assertEqual(found('Rows of DS24. All is a user decision of 2026-12-01.', '', 'DS23 lacks it'), [])
        self.assertEqual(found('DS23: `g` is left out and deferred.', '', 'a part'), ['DS23: `g` is left out and deferred.', '- **f:** slower.'])
        self.assertEqual(GAPS.omissions(self.tmp / 'none.md', self.tmp, ours), [])

    def emit(self, sections, skill=None, key='K', root=None):
        """gaps.emit's printed text for the given sections, with SKILL.md of the given text beside a stand-in gaps.py
        (None: no SKILL.md); the facts file goes under root (default tmp/root)."""
        d = self.tmp / 'skill'
        d.mkdir(exist_ok=True)
        (d / 'SKILL.md').unlink(missing_ok=True)
        if skill is not None:
            (d / 'SKILL.md').write_text(skill)
        GAPS.SECTIONS[:] = sections
        self.addCleanup(GAPS.SECTIONS.clear)
        buf = io.StringIO()
        with patch.object(GAPS, '__file__', str(d / 'gaps.py')), contextlib.redirect_stdout(buf):
            GAPS.emit(['### Target\nkey K'], key, root or self.tmp / 'root')
        return buf.getvalue()

    def test_gaps_section(self):
        GAPS.SECTIONS.clear()
        self.addCleanup(GAPS.SECTIONS.clear)
        GAPS.section('Empty', [])
        GAPS.section('Many', [str(i) for i in range(401)])
        GAPS.section('Capped', [str(i) for i in range(5)], 3)
        self.assertEqual(GAPS.SECTIONS, [('Empty', ['(none)']), ('Many', [str(i) for i in range(400)] + ['... 1 more']),
                                         ('Capped', ['0', '1', '2', '... 2 more'])])

    def test_gaps_emit(self):
        led = 'Ledger .claude/finish/K.txt (open rows)'
        out = self.emit([('Brief', ['b1', 'b2']), (led, ['r1', '0 closed rows not shown'])])
        facts = self.tmp / 'root/.claude/finish/K.facts.txt'
        full = f'### Target\nkey K\n\n### Brief\nb1\nb2\n\n### {led}\nr1\n0 closed rows not shown\n'
        self.assertEqual(facts.read_text(), full, 'the facts file in the order the sections were added')
        self.assertFalse((self.tmp / 'root/.claude/finish/K.facts.md').exists())
        self.assertEqual(out, f'### Target\nkey K\nFull facts: .claude/finish/K.facts.txt ({len(full)} characters); read it at step 1 when '
                              f'sections below are cut or not printed.\n\n### {led}\nr1\n0 closed rows not shown\n\n### Brief\nb1\nb2\n',
                         'printed: the ledger first, the brief last')
        # LINES per section, the ledger whole while it fits
        lim = 'Recorded limits (evidence headings)'
        out = self.emit([(lim, [f'l{i}' for i in range(20)]), ('Open sweep ledger rows', [f's{i}' for i in range(12)]),
                         ('TODO markers in changed files', [f't{i}' for i in range(13)]), (led, [f'r{i}' for i in range(30)])])
        got = dict(sections_of(out))
        self.assertEqual(got[led], [f'r{i}' for i in range(30)])
        self.assertEqual(got[lim], [f'l{i}' for i in range(12)] + ['... 8 more in the facts file'])
        self.assertEqual(got['Open sweep ledger rows'], [f's{i}' for i in range(12)])
        self.assertEqual(got['TODO markers in changed files'], [f't{i}' for i in range(12)] + ['... 1 more in the facts file'])
        self.assertEqual(dict(sections_of(facts.read_text()))[lim], [f'l{i}' for i in range(20)], 'the facts file keeps every line')
        # ORDER: titles by prefix, unknown ones after the brief, ties in the order added
        titles = ['Zeta unknown', *(p + ' t' for p in reversed(FACTS_ORDER)), 'Alpha unknown']
        out = self.emit([(t, ['x']) for t in titles])
        self.assertEqual([t for t, _ in sections_of(out)], [p + ' t' for p in FACTS_ORDER] + ['Zeta unknown', 'Alpha unknown'])
        self.assertEqual([t for t, _ in sections_of(facts.read_text())], titles)

    def test_gaps_emit_room(self):
        """Printed text within plan.room_of(SKILL.md) (floor 1500; a line counted at least 8, a section of short lines included), the ledger's open rows as many as fit, sections that do
        not fit named under 'Not printed'; the facts file whole."""
        led = 'Ledger .claude/finish/K.txt (open rows)'
        rows = [f'D{i:03} | defect | 01-Core/10-x.hpp:{i:03} | gap {"g" * 10} | review | open' for i in range(100)]
        others = ['Brief', 'Recorded limits (evidence headings)', 'Agent-made omissions and deferrals (notes lines without a user decision)',
                  'Undecided limits (no `user decision <date>`)', 'Follow-ups of DS23',
                  'Review record (/package step 10)', 'Optimization records (Core full evidence: candidates, Rounds, Optimality Gap)',
                  'Comparison record (05-testing.md, Stale evidence)', 'Packages filed by DS23', 'Open sweep ledger rows',
                  'Branch and uncommitted changes', 'Coverage records of changed headers (05-testing.md, Coverage and Mutation Testing)',
                  'Rule changes without a user decision (01-principles.md, Rule freeze; none in a process batch)',
                  'Name collisions naming a target row (02-structure.md, Operation Names: settle each in /package step 10)',
                  'TODO markers in changed files', 'Other worktrees touching the same files (committed work; worktree.py --finish adds their uncommitted edits)']
        sections = [(led, rows + ['3 closed rows not shown'])] + [(t, ['t'] * 20 if t.startswith('TODO') else ['x' * 50]) for t in others]
        facts = self.tmp / 'root/.claude/finish/K.facts.txt'
        for skill, room in ((None, NO_SKILL), (o_skill(4000), 4000), (o_skill(2000), 2000), (o_skill(FLOOR), FLOOR), ('s' * 20000, FLOOR)):
            out = self.emit(sections, skill)
            info = f'SKILL.md {len(skill or "")} characters, room {room}'
            self.assertLessEqual(sum(max(len(x) + 1, 8) for x in out.split('\n')), room, info + ' (a short line counts 8)')
            self.assertEqual([t for t, _ in sections_of(facts.read_text())], [led, *others], info)
            self.assertEqual(dict(sections_of(facts.read_text()))[led], rows + ['3 closed rows not shown'], info)
            got = sections_of(out)
            self.assertEqual(got[0][0], led, info)
            shown = got[0][1]
            k = len(shown) - 1 if shown[-1].endswith(' more in the facts file') else len(shown)
            self.assertGreater(k, 0, info)
            self.assertEqual(shown[:k], (rows + ['3 closed rows not shown'])[:k], info)
            if k < 101:
                self.assertEqual(shown[k:], [f'... {101 - k} more in the facts file'], info)
            printed = [t for t, _ in got[1:] if t != 'Not printed (in the facts file)']
            skipped = [t for t in sorted(others, key=o_rank) if t not in printed]
            self.assertEqual(printed, [t for t in sorted(others, key=o_rank) if t in printed], info)
            if skipped:
                self.assertEqual(got[-1], ('Not printed (in the facts file)', skipped), info)
            else:
                self.assertNotIn('### Not printed', out, info)
            if room == NO_SKILL:
                self.assertEqual((k, skipped), (101, []), 'without SKILL.md the whole 10,000 characters: everything fits')
            if room == 4000:
                self.assertLess(k, 101, 'a room of 4,000 cuts the ledger')
        short = [(led, rows[:3])] + [(t, ['y' * 16] * 11) for t in others]  # many blank separators: each line pays the floor
        for skill, room in ((o_skill(2600), 2600), (o_skill(2000), 2000), (o_skill(FLOOR), FLOOR)):
            out = self.emit(short, skill)
            self.assertLessEqual(sum(max(len(x) + 1, 8) for x in out.split('\n')), room, f'short sections, room {room}')

    def test_gaps_emit_unwritable(self):
        root = self.tmp / 'ro'
        (root / '.claude').mkdir(parents=True)
        (root / '.claude/finish').write_text('a file in the way\n')
        out = self.emit([('Brief', ['b'])], root=root)
        self.assertEqual(out.split('\n')[2], 'Full facts: not written (File exists) (30 characters); read it at step 1 when sections '
                                             'below are cut or not printed.')
        self.assertEqual(sections_of(out), [('Brief', ['b'])], 'printed anyway')
        (root / '.claude/finish').unlink()
        (root / '.claude/finish/K.facts.txt').mkdir(parents=True)
        out = self.emit([('Brief', ['b'])], root=root)
        self.assertTrue(out.split('\n')[2].startswith('Full facts: not written (Is a directory) (30 characters);'), out)


class Synthetic(Base):
    """show, status_text, ready_text, the CLI (add, move, impact included) and gaps.py on a synthetic repository with a copy
    of plan.py."""
    def setUp(self):
        super().setUp()
        self.root = make_root(self.tmp / 'synroot')
        self.cli = self.root / '00-Guidelines/13-Plan/plan.py'
        self.manifest = self.root / '00-Guidelines/13-Plan/packages.json'
        self.gh_set('user', out='alice\n')
        self.prs(SYN_PRS)

    def show(self, ident, role='contributor'):
        with self.environ(role):
            return PLAN.show(self.root, ident).split('\n')

    def tools(self):
        """The scripts check, doctor, add and move read."""
        for rel in ('98-Team Notebook/05-dependencies.py', '96-Local Testing/01-run.py'):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, self.root / rel)

    def edit(self, pid, **fields):
        """Set fields of one entry of the synthetic packages.json (None drops the field)."""
        data = json.loads(self.manifest.read_text())
        p = next(p for p in data['packages'] if p['id'] == pid)
        for k, v in fields.items():
            p.pop(k, None)
            if v is not None:
                p[k] = v
        self.manifest.write_text(json.dumps(data))

    def order(self):
        return [p['id'] for p in json.loads(self.manifest.read_text())['packages']]

    def test_syn_show_hook_warning(self):
        last = lambda cfg=None: self.show_cfg('DS01', cfg)[-1]
        self.assertFalse(last().startswith('WARNING: commit hook'), 'no setup_check.py in the checkout')
        script = self.root / '.claude/skills/setup-check/setup_check.py'
        script.parent.mkdir(parents=True)
        shutil.copy(ROOT / '.claude/skills/setup-check/setup_check.py', script)
        want = str(self.root / '.claude/githooks')
        tail = f'; run: git config core.hooksPath {shlex.quote(want)})'
        self.assertEqual(last(), 'WARNING: commit hook off (not enabled' + tail)
        self.assertEqual(last({'core.hooksPath': '.claude/githooks'}), "WARNING: commit hook off (core.hooksPath is '.claude/githooks'" + tail)
        self.assertFalse(last({'core.hooksPath': want}).startswith('WARNING'), 'enabled')

    def test_brief(self):
        """/package's brief.py on the synthetic repository, its migration part a list chosen here: plan.py's brief, the section
        of duplicates.md and the migration lines, each through o_fit in the share test_share holds, so the printed text
        stays within the room of SKILL.md with every short part whole; the first, WARNING, STOP, Focus and follow-up lines of
        the brief kept and `plan.py show <id>` named; the start record written in the current folder's checkout; whatever
        fails (each part, the record, a bad role, an unknown or malformed id) named in its place, the others printed, never an exit;
        `next` resolved once; a claim line and a step's command whole beside nine long follow-ups."""
        self.edit('C07', note='long note ' + 'n' * 3000, focus='long focus ' + 'f' * 2500, followups=['first ' + 'a' * 300, 'second ' + 'b' * 300])
        script = self.root / '.claude/skills/setup-check/setup_check.py'  # the commit-hook WARNING comes last
        script.parent.mkdir(parents=True)
        shutil.copy(ROOT / '.claude/skills/setup-check/setup_check.py', script)
        skill, ledger = self.root / '.claude/skills/package/SKILL.md', self.root / '00-Guidelines/23-Sweep Ledgers/duplicates.md'
        skill.parent.mkdir(parents=True)
        ledger.parent.mkdir(parents=True)
        rows = [f'| {i} | `f{i}` | ' + 'r' * 60 + ' |' for i in range(60)]
        whole = self.run_py(self.cli, 'show', 'C07', cwd=self.root, role='contributor').stdout.rstrip('\n').split('\n')
        self.assertTrue(whole[2].startswith('STOP') and whole[-1].startswith('WARNING') and len('\n'.join(whole)) > 3000, whole[:3])
        cost = lambda lines: sum(max(len(x) + 1, 8) for x in lines)
        moved = ['Migration work of C07', *(f'- file {i}' for i in range(5)), '- Lite forms: run it']
        record = self.root / '.claude/finish/C07.start.json'

        def run(arg, migration=lambda pid: (moved, 'the migration tool', lambda l: 'Lite forms' in l), role='contributor', at=self.root):
            out, here = io.StringIO(), os.getcwd()
            self.addCleanup(os.chdir, here)
            os.chdir(at)
            with self.environ(role), patch.object(BRIEF, 'ROOT', self.root), patch.object(BRIEF, 'FILE', ledger), \
                    patch.object(BRIEF, '__file__', str(skill.with_name('brief.py'))), patch.object(BRIEF, 'migration', migration), \
                    patch.object(sys, 'argv', ['brief.py', *arg]), contextlib.redirect_stdout(out):
                BRIEF.main()
            os.chdir(here)
            return out.getvalue()
        rests = ("run `python3 '00-Guidelines/13-Plan/plan.py' show C07` for the whole brief before acting on it",
                 'the `## ` section naming C07 and `## Recorded Decisions` in 00-Guidelines/23-Sweep Ledgers/duplicates.md hold them', 'the migration tool')
        keeps = (lambda l: 2 if l.startswith(('C07 — ', 'WARNING: commit hook')) else l.startswith(('WARNING', 'STOP', 'Focus: ', '1. ', '2. ')), lambda l: l.startswith(('## ', 'Recorded Decisions naming')),
                 lambda l: 'Lite forms' in l)
        for section in ([], ['## C07 Label', '', *rows]):
            ledger.write_text('\n'.join(['# Duplicates', '', *section, '', '## Recorded Decisions', '', '- C08 keeps x', '']))
            items = (section or ['No package section for C07.']) + ['', 'Recorded Decisions naming C07:', 'none']
            for text, size in (('x' * 20000, FLOOR), (o_skill(2510), 2510), ('short\n', NO_SKILL)):
                skill.write_text(text)
                parts = (whole, items, moved)
                out = run(['C07'])
                sizes = PLAN.share([cost(p) for p in parts], size)
                least = 140 + len(rests[0]) + sum(cost([l]) if keeps[0](l) == 2 else min(cost([l]), 60) for l in whole if keeps[0](l))
                if (least := min(least, size - 2 * (140 + len(rests[1])))) > sizes[0]:  # the kept lines of plan.py's brief come first
                    sizes = [least, *PLAN.share([cost(p) for p in parts[1:]], size - least)]
                want = [o_fit(p, s, rest, keep) for p, s, rest, keep in zip(parts, sizes, rests, keeps)]
                self.assertEqual(out.rstrip('\n').split('\n'), sum(want, []), (size, bool(section)))
                self.assertLessEqual(cost(out.rstrip('\n').split('\n')), size)
                self.assertTrue(out.endswith('\n'.join(moved) + '\n'), 'the migration lines whole, whatever the others hold')
                self.assertTrue(all(l[:50] in out if size == FLOOR else l in out for l in (whole[0], whole[2], whole[-1])), out)
                self.assertTrue(all(x in out for x in ('\nFocus: long focus', '\n1. first', '\n2. second')), 'each long kept line is cut, not dropped')
        self.assertEqual(json.loads(record.read_text())['files']['notes/sup18.md'], git(self.root, 'hash-object', 'notes/sup18.md').strip())

        other = make_root(self.tmp / 'other')
        run(['C08'], at=other)
        self.assertEqual([(d / '.claude/finish/C08.start.json').is_file() for d in (other, self.root)], [True, False],
                         "the record goes to the current folder's checkout, where gaps.py --reviewed reads it")

        def broken(*_):
            raise ValueError('no table')
        out = run(['C07'], broken)
        self.assertTrue(out.startswith(whole[0]) and out.endswith('\nWARNING: the migration work failed (ValueError: no table)\n'), out[-300:])
        for owner, name, what in ((BRIEF.gaps, 'start', 'the start record'), (BRIEF.plan, 'show', 'the brief'), (BRIEF, 'items', 'the duplicates.md section')):
            with patch.object(owner, name, broken):
                out = run(['C07'])
            self.assertIn(f'WARNING: {what} failed (ValueError: no table)\n', out)
            self.assertTrue(out.endswith('\n'.join(moved) + '\n') and (name == 'show' or out.startswith(whole[0])), out)
        for arg, role, want in ((['C99'], 'contributor', 'Unknown package: C99\n'), ([], 'contributor', None), (['c07'], 'contributor', None),
                                (['C07'], 'boss', None), (['next'], 'boss', None)):
            out = run(arg, role=role)
            self.assertTrue(out.startswith(want) if want else 'boss' in out if role == 'boss' else out == f'Unknown package: {"".join(arg)}\n', (arg, out))
        self.edit('C08', note='n' * 3000, focus='f' * 2500, followups=[f'{i} ' + 'a' * 300 for i in range(9)])
        skill.write_text(o_skill(2510))
        for start, prs, fail in (('Unclaimed: claim', [], None), ('Claimed by you: ', [pr(3, 'C08-alice', 'alice')], None), ('Claims unknown: ', None, 'no net')):
            self.gh_set('prs', None if prs is None else json.dumps(prs), fail)
            claim = self.run_py(self.cli, 'show', 'C08', cwd=self.root, role='contributor').stdout.split('\n')[2]
            self.assertTrue(claim.startswith(start) and 'git switch ' in claim, claim)
            whole, out = self.run_py(self.cli, 'show', 'C08', cwd=self.root, role='contributor').stdout.rstrip('\n').split('\n'), run(['C08'])
            self.assertTrue(whole[-1].startswith('WARNING: commit hook off (') and 'launch: ' in whole[0], whole[-1])
            self.assertTrue(out.startswith(whole[0] + '\n') and all(f'\n{x}\n' in out for x in (claim, whole[-1])), 'what step 1 reads is never cut')
        self.edit('SUP21', note='n' * 3000, focus='f' * 2500, followups=[f'{i} ' + 'a' * 300 for i in range(9)], command='/speed-sweep C07 ' + 'v' * 200)
        self.assertRegex(run(['SUP21']), r'(?m)^Step: run `/speed-sweep C07 v{200}` .* verified`\.$')
        skill.write_text('x' * 20000)
        self.assertLessEqual(cost(run(['SUP21']).rstrip('\n').split('\n')), FLOOR, 'kept lines needing more than the floor leaves never pass it')
        with patch.object(BRIEF, 'items', lambda pid: (_ for _ in ()).throw(ValueError('\n'.join('x' * 900)))):
            self.assertLessEqual(cost(run(['SUP21']).rstrip('\n').split('\n')), FLOOR, 'an error message of many lines counts each')
        self.prs([])
        asked, resolve = [], BRIEF.plan.resolve
        with patch.object(BRIEF.plan, 'resolve', lambda root, ident, *a: asked.append(ident) or resolve(root, ident, *a)):
            self.assertTrue(run(['next']).startswith(self.run_py(self.cli, 'next', cwd=self.root, role='contributor').stdout.strip() + ' — '))
        self.assertEqual(asked.count('next'), 1, 'a second look at the claims may name another package')
        self.prs([pr(i + 1, f'{p["id"]}-bob', 'bob') for i, p in enumerate(SYN_DATA['packages'])])
        self.assertEqual(run(['next']), 'No package is ready\n')

    def test_brief_items(self):
        """brief.py's section of duplicates.md naming a package (of a shared one only the table rows locating an item in the
        package's targets or naming it) and the Recorded Decisions naming it, on a synthetic file; every section of the real
        file is found (quick: three)."""
        tree = self.tmp / 'it'
        (tree / '00-Guidelines/13-Plan').mkdir(parents=True)
        ledger = tree / '00-Guidelines/23-Sweep Ledgers/duplicates.md'
        ledger.parent.mkdir()
        rows = [f'| {i} | `f{i}` | remove |' for i in range(3)]
        ledger.write_text(
            '# Duplicates\n\n## DS23 Label\n\n' + '\n'.join(rows) + '\n\n## GE05/DS24/GE44 Other\n\n- x\n\n| Item | Location |\n|---|---|\n'
            '| `a` | `005-x.hpp:3` |\n| `b` | `007-y.hpp:9` |\n| `c` | row 7, for DS24 |\n\n## Recorded Decisions\n\n'
            '- DS23 keeps `a`\n  because b\n- DS99 keeps c\n| DS23 | row |\n')
        (tree / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps({'packages': [
            {'id': 'DS24', 'targets': ['02-Data Structures/005-x.hpp']}, {'id': 'GE05', 'targets': ['03-Geometry/007-y.hpp']}]}))
        with patch.object(BRIEF, 'ROOT', tree), patch.object(BRIEF, 'FILE', ledger):
            lines, rest, keep = BRIEF.items('DS23')
            self.assertEqual(lines, ['## DS23 Label', '', *rows, '', 'Recorded Decisions naming DS23:', '- DS23 keeps `a`', '  because b', '| DS23 | row |'])
            self.assertEqual(rest, 'the `## ` section naming DS23 and `## Recorded Decisions` in 00-Guidelines/23-Sweep Ledgers/duplicates.md hold them')
            self.assertEqual([l for l in lines if keep(l)], ['## DS23 Label', 'Recorded Decisions naming DS23:'])
            self.assertEqual(BRIEF.items('DS24')[0], ['## GE05/DS24/GE44 Other', '', '- x', '', '| Item | Location |', '|---|---|', '| `a` | `005-x.hpp:3` |',
                             '| `c` | row 7, for DS24 |', '', 'Recorded Decisions naming DS24:', 'none'],
                             "a section shared before R2: only the rows of the package's targets or naming it")
            self.assertEqual(BRIEF.items('DS25')[0], ['No package section for DS25.', '', 'Recorded Decisions naming DS25:', 'none'])
        heads = re.findall(r'^## ([A-Z]+\d+)[/ ]', BRIEF.FILE.read_text(), re.M)
        self.assertTrue(heads)
        for pid in heads[:3] if MODE == 'quick' else heads:
            self.assertRegex(BRIEF.items(pid)[0][0], rf'^## .*\b{pid}\b')

    def test_scope_outdir(self):
        """.claude/skills/omission-sweep/scope.py on a copy beside a synthetic inventory: an OUTDIR in the repository outside
        .claude/ (a folder given first by mistake) is refused and nothing is deleted; a scratch OUTDIR gets its chunks,
        families.md and manifest.json, and a rerun replaces only those, keeping any other file there."""
        tree = self.tmp / 'sc'
        scope = tree / '.claude/skills/omission-sweep/scope.py'
        for src, dst in ((ROOT / '.claude/skills/omission-sweep/scope.py', scope), (PLAN_PY, tree / '00-Guidelines/13-Plan/plan.py')):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
        (tree / '00-Guidelines/13-Plan/packages.json').write_text(json.dumps({'packages': [
            {'id': 'GE01', 'label': 'g', 'status': 'planned', 'targets': ['03-Geometry/001-a.hpp']}]}))
        index = '## Points\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n' + ''.join(
            f'| `00{i}-{c}.hpp` | Basic | {c} | planned |\n' for i, c in enumerate('abcde', 1))
        (tree / '03-Geometry').mkdir()
        (tree / '03-Geometry/00-index.md').write_text(index)
        (tree / '03-Geometry/Docs').mkdir()
        (tree / '03-Geometry/Docs/00-notes.md').write_text('notes\n')
        run = lambda *a: REAL_SUBPROCESS_RUN([sys.executable, str(scope), *map(str, a)], capture_output=True, text=True, timeout=60, cwd=tree)
        for bad in ('03-Geometry', tree / '03-Geometry/Docs', tree):
            r = run(bad, '03')
            self.assertEqual(r.returncode, 1, (bad, r.stdout, r.stderr))
            self.assertIn('lies in the repository outside .claude/', r.stderr, bad)
        self.assertEqual(((tree / '03-Geometry/00-index.md').read_text(), (tree / '03-Geometry/Docs/00-notes.md').read_text()), (index, 'notes\n'))
        out = self.tmp / 'scratch/omission-sweep'
        r = run(out, '03')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(f.name for f in out.iterdir()), ['chunk-000.md', 'chunk-001.md', 'families.md', 'manifest.json'])
        (out / 'keep.md').write_text('mine\n')
        (out / 'chunk-009.md').write_text('stale\n')
        self.assertEqual(run(out, '03-Geometry/001-a.hpp').returncode, 0)
        self.assertEqual(sorted(f.name for f in out.iterdir()), ['chunk-000.md', 'families.md', 'keep.md', 'manifest.json'])
        self.assertEqual(run(tree / '.claude/finish/sweep', '03').returncode, 0, 'under .claude/: allowed')

    def show_cfg(self, ident, cfg):
        with self.environ('contributor', cfg=cfg):
            return PLAN.show(self.root, ident).split('\n')

    def test_syn_show_gate_line_and_stop(self):
        line = 'Role: contributor; claims: 3 open'
        for ident, third in (('C07', 'STOP: C07 is maintainer-only (Fable); pick another package (`plan.py ready`).'),
                             ('MA01', 'STOP: MA01 is claimed by @bob in draft pull request #5 (ma01-bob); pick another package '
                                      '(`plan.py ready`).'),
                             ('GR01', 'STOP: GR01 is claimed by @carol in pull request #8 (GR01-carol); pick another package '
                                      '(`plan.py ready`).'),
                             ('DS01', 'Claimed by you: pull request #3 on DS01-alice; work on it after '
                                      '`git fetch origin DS01-alice && git switch DS01-alice`.')):
            out = self.show(ident)
            self.assertEqual(out[0].split(' — ')[0], ident)
            self.assertEqual(out[1:3], [line, third], ident)
        self.assertEqual(self.show('DS01')[0], f'DS01 — LDS01 | contest | M | in-progress | model: opus (claude-opus-5-5) | launch: {NO_PRESET}')
        self.assertEqual(self.show('C07')[0], 'C07 — LC07 | core | M | planned | model: fable (claude-fable-5-1) | launch: no session preset uses claude-fable-5-1')
        out = self.show('DS01', 'maintainer')
        self.assertEqual(out[1:3], ['Role: maintainer; claims: 3 open', 'Claimed by you: pull request #3 on DS01-alice; work on '
                                    'it after `git fetch origin DS01-alice && git switch DS01-alice`.'])
        git(self.root, 'checkout', '-q', '-b', 'DS01-alice')
        for role in ('contributor', 'maintainer'):
            self.assertEqual(self.show('DS01', role)[2], 'Claimed by you: pull request #3 on DS01-alice.', 'on the claim branch')
        git(self.root, 'checkout', '-q', '-b', 'ds01-alice')
        self.assertEqual(self.show('DS01')[2], 'Claimed by you: pull request #3 on DS01-alice; work on it after '
                                               '`git fetch origin DS01-alice && git switch DS01-alice`.', 'branch names are exact')
        git(self.root, 'checkout', '-q', 'master')
        self.assertEqual(self.show('C07', 'maintainer')[1:3], ['Role: maintainer; claims: 3 open', ''])
        self.assertEqual(self.show('MA01', 'maintainer')[2][:15], 'STOP: MA01 is c')

    def test_syn_show_unclaimed(self):
        self.assertEqual(self.show('SUP18')[2], o_claim_line(False, 'SUP18', None, 'SUP18-alice', REPO))
        for ident in ('SUP19', 'DS02', 'C08', 'SUP20', 'SUP21'):
            self.assertEqual(self.show(ident)[2], o_claim_line(False, ident, None, f'{ident}-alice', REPO), ident)
        with self.environ('contributor', cfg={'compprog.repo': 'fork/Lib'}):
            self.assertEqual(PLAN.show(self.root, 'DS02').split('\n')[2], o_claim_line(False, 'DS02', None, 'DS02-alice', 'fork/Lib'))
        # the current branch of root is kept when it is a claim branch of the package in either form, else the default
        # (on that branch the claim commands drop `git switch -c`)
        for branch, ident, b in (('sup18-zed', 'SUP18', 'sup18-zed'), ('SUP18-FU261126-zed', 'SUP18', 'SUP18-FU261126-zed'),
                                 ('SUP19-zed', 'SUP18', 'SUP18-alice'), ('SUP18', 'SUP18', 'SUP18-alice'), ('SUP180-x', 'SUP18', 'SUP18-alice'),
                                 ('SUP18-alice', 'SUP18', 'SUP18-alice'), ('DS02-alice', 'DS02', 'DS02-alice')):
            git(self.root, 'checkout', '-q', '-B', branch, 'master')
            self.assertEqual(self.show(ident)[2], o_claim_line(False, ident, None, b, REPO, here=branch == b), f'{ident} on {branch}')
        self.gh_set('prs', fail='HTTP 503\n')
        self.assertEqual(self.show('DS02')[2], o_claim_line(True, 'DS02', None, 'DS02-alice', REPO, here=True))
        git(self.root, 'checkout', '-q', '-B', 'DS02-Repo-User', 'master')
        self.assertEqual(self.show('DS02')[2], o_claim_line(True, 'DS02', None, 'DS02-Repo-User', REPO, here=True))
        git(self.root, 'checkout', '-q', 'master')
        self.calls()
        out = self.show('DS02')
        self.assertEqual(out[1:3], ['Role: contributor; claims: SKIP (HTTP 503)', o_claim_line(True, 'DS02', None, 'DS02-Repo-User', REPO)])
        self.assertEqual(self.api_calls(), [], 'after a SKIP show does not ask gh for the login')
        # The login note never reads as a SKIP, even when the user.name slug and gh's reason hold the word.
        self.prs([pr(9, 'MA01-bob', 'bob')])
        self.gh_set('user', fail='SKIP me\n')
        with self.environ('contributor', cfg={'user.name': 'SKIPPY'}):
            out = PLAN.show(self.root, 'DS02').split('\n')
        self.assertEqual(out[1], 'Role: contributor; claims: 1 open; login SKIPPY from git user.name (SKIP me)')
        self.assertTrue(out[2].startswith('Unclaimed: claim'), out[2])
        self.gh_set('user', out='alice\n')
        self.prs(SYN_PRS)
        self.assertEqual(self.show('ST01')[2], o_claim_line(False, 'ST01', None, 'ST01-alice', REPO), 'a verified package gets the claim line too')
        self.assertEqual(self.show('ST01', 'maintainer')[2], '')
        self.assertEqual(self.show('DS02', 'maintainer')[2], '', 'a maintainer gets no claim line')
        for old in ('P777', 'P030', 'ds02'):
            with self.environ('contributor'), self.assertRaises(SystemExit) as c:
                PLAN.show(self.root, old)
            self.assertEqual(c.exception.code, f'Unknown package: {old}')

    def test_syn_show_brief(self):
        """The body of a brief: prerequisites with their status and a WARNING for each open one, the focus, a step's Step
        line, each target with its inventory row, tests, docs and evidence links; a step the user runs by hand: no launch
        preset, its own Step line, no Next slot, a `waiting` line for the maintainer once its prerequisites are verified."""
        self.assertEqual(self.show('SUP21', 'maintainer'), [
            f'SUP21 — LSUP21 | support | S | planned | model: opus (claude-opus-5-5) | launch: {NO_PRESET}', 'Role: maintainer; claims: 3 open', '',
            'Prerequisites:', '- C07 (planned) — LC07', 'WARNING: prerequisite C07 is planned; its APIs may be missing or unstable.', '',
            'Focus: f', 'Step: run `/speed-sweep C07 verify` in a fresh session of the launch preset, then `plan.py set SUP21 verified`.',
            'Tests: none', 'Docs: none', '', 'Evidence: none'])  # a step gets no hint to create docs
        self.edit('SUP21', command='submit by hand')
        self.assertEqual(self.show('SUP21', 'maintainer')[0], 'SUP21 — LSUP21 | support | S | planned | model: opus (claude-opus-5-5) | launch: none (the user runs this step by hand)')
        self.assertIn('Step: the user runs `submit by hand` by hand, never Claude, then `plan.py set SUP21 verified`.', self.show('SUP21', 'maintainer'))
        self.edit('C07', status='verified')
        self.prs([])
        data = json.loads(self.manifest.read_text())
        self.assertNotEqual(PLAN.ready(data), next(p for p in data['packages'] if p['id'] == 'SUP21'), 'a hand step takes no Next slot')
        self.assertIn('- run by hand: SUP21 (LSUP21): `submit by hand`, then `plan.py set SUP21 verified`', self.waiting_lines('maintainer'))
        self.assertNotIn('run by hand', ' '.join(self.waiting_lines('contributor')))
        self.edit('C07', status='planned')
        self.edit('SUP21', command='/speed-sweep C07 verify')
        self.prs(SYN_PRS)
        self.assertEqual(self.show('SUP18', 'maintainer'), [
            f'SUP18 — LSUP18 | support | S | planned | model: opus (claude-opus-5-5) | launch: {NO_PRESET}', 'Role: maintainer; claims: 3 open', '',
            'Prerequisites:', '- SUP17 (verified) — LSUP17', '', 'Focus: f', 'Tests: none', 'Docs: none (create Docs/<NN-name>.md)', '',
            'Evidence: [evidence](notes/sup18.md)'])
        self.edit('DS02', note='handoff', evidence=['02-Data Structures/Docs/02-x.md'])
        for f in ('02-Data Structures/02-x.hpp', '02-Data Structures/Docs/02-x.md', '96-Local Testing/02-Data Structures/02-x_tester.py'):
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text('x\n')
        (self.root / '02-Data Structures/00-index.md').write_text('# 02\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                                                  '| `02-x.hpp` | Basic | X: a | partial; missing: a |\n')
        self.assertEqual(self.show('DS02', 'maintainer')[3:], [
            'Prerequisites: none', '', 'Focus: f', '- `02-Data Structures/02-x.hpp` [exists]', '  X: a — partial; missing: a',
            'Tests:', '- `96-Local Testing/02-Data Structures/02-x_tester.py`', 'Docs:', '- `02-Data Structures/Docs/02-x.md`', '',
            'Evidence: [evidence](<02-Data Structures/Docs/02-x.md>)', 'Note: handoff'])

    def test_syn_show_next_and_status_text(self):
        for role, prs, want in (('contributor', SYN_PRS, 'SUP18'), ('maintainer', SYN_PRS, 'SUP18'),
                                ('contributor', SYN_PRS + [pr(1, 'SUP18-bob', 'bob')], 'C08'),
                                ('maintainer', SYN_PRS + [pr(1, 'SUP18-bob', 'bob')], 'C07')):
            self.prs(prs)
            cl = o_claims(prs, SYN_DATA)
            self.assertEqual(o_ready(SYN_DATA, o_block(role, 'alice', cl, SYN_DATA)), want, 'oracle self-check')
            self.calls()
            self.assertEqual(self.show('next', role)[0].split(' — ')[0], want, role)
            self.assertEqual(sum(c[:2] == ['pr', 'list'] for c in self.calls()), 1, f'{role}: show next looks the claims up once')
            with self.environ(role):
                tail = PLAN.status_text(self.root).split('\n')[-2:]
            self.assertEqual(tail, [o_line(role, cl, ''), f'Next: {want} — L{want}'])

    def test_syn_status_track(self):
        """`plan.py status`: a table of tracks by status with totals, then the claims line and Next; `status <track>` lists
        every entry of that track with work left, in plan order."""
        def table(data):
            pl, sts = data['packages'], data['statuses']
            out = ['| Track | ' + ' | '.join(sts) + ' | total |', '|---|---|---|---|---|']
            for t in ('core', 'contest', 'support', 'research', 'total'):
                n = [sum(p['status'] == s and t in ('total', o_track(p['folder'])) for p in pl) for s in sts]
                out.append(f'| {t} | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
            return out
        self.assertEqual(table(SYN_DATA)[2:], ['| core | 2 | 0 | 0 | 2 |', '| contest | 3 | 1 | 1 | 5 |', '| support | 3 | 1 | 1 | 5 |',
                                               '| research | 0 | 0 | 0 | 0 |', '| total | 8 | 2 | 2 | 12 |'], 'oracle self-check')
        with self.environ('maintainer'):
            self.assertEqual(PLAN.status_text(self.root).split('\n'), table(SYN_DATA) + ['', 'Role: maintainer; claims: 3 open', 'Next: SUP18 — LSUP18'])
        status = {p['id']: p['status'] for p in SYN_DATA['packages']}
        entries = lambda t: [o_entry(p, status) for p in SYN_DATA['packages'] if o_track(p['folder']) == t and o_pending(p)]
        self.assertEqual(entries('support'), ['- [ ] **SUP18** (opus, S): LSUP18.', '- [ ] **SUP19** (opus, S): LSUP19; waits for SUP18.',
                                              '- [-] **SUP20** (opus, S): LSUP20.', '- [ ] **SUP21** (opus, S): LSUP21: `/speed-sweep C07 verify`; waits for C07.'],
                         'oracle self-check')
        for t in ('core', 'contest', 'support', 'research'):
            r = self.run_py(self.cli, 'status', t, cwd=self.root, role='maintainer')
            self.assertEqual((r.returncode, r.stdout.rstrip('\n').split('\n')), (0, entries(t) or [f'{t}: nothing left']), r.stderr)
            self.assertNotIn('gh', ' '.join(' '.join(c) for c in self.calls()), 'a track listing asks gh nothing')
        self.edit('ST01', followups=['recheck'])
        r = self.run_py(self.cli, 'status', 'contest', cwd=self.root, role='maintainer')
        self.assertEqual(r.stdout.split('\n')[0], '- [!] **ST01** (opus, M): LST01; 1 follow-up(s).')
        r = self.run_py(self.cli, 'status', 'nosuch', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, 'invalid choice' in r.stderr), (2, True), r.stderr)

    def test_syn_next_cli(self):
        everyone = [pr(i + 1, f'{p["id"]}-bob', 'bob') for i, p in enumerate(SYN_DATA['packages'])]
        for role, prs, out, code in (('contributor', SYN_PRS + [pr(1, 'SUP18-bob', 'bob')], 'C08\n', 0),
                                     ('maintainer', SYN_PRS + [pr(1, 'SUP18-bob', 'bob')], 'C07\n', 0),
                                     ('contributor', everyone, '', 1), ('maintainer', everyone, '', 1)):
            self.prs(prs)
            r = self.run_py(self.cli, 'next', cwd=self.tmp, role=role)
            self.assertEqual((r.returncode, r.stdout), (code, out), r.stderr)
            with self.environ(role):
                key, pkg, _ = GAPS.target(self.root, 'next')
                self.assertEqual((PLAN.resolve(self.root, 'next'), pkg and key), (out.strip(), out.strip() or None),
                                 '`next` resolves as plan.py next prints, in gaps.py (and so in brief.py, resume.py and pause.py) too')
            if not code:  # gaps.py next looks the claims up once, its brief once more: at most four gh timeouts
                self.calls()
                r = self.run_py(GAPS_PY, 'next', cwd=self.root, role=role)
                self.assertIn(f'key {out.strip()} |', r.stdout, r.stderr)
                self.assertEqual(sum(c[:2] == ['pr', 'list'] for c in self.calls()), 2, f'{role}: gaps.py next')
            if code:
                r = self.run_py(self.cli, 'show', 'next', cwd=self.tmp, role=role)
                self.assertEqual((r.returncode, r.stdout, r.stderr.strip()), (1, '', 'No package is ready'))
                r = self.run_py(self.cli, 'status', cwd=self.tmp, role=role)
                self.assertEqual(r.stdout.rstrip('\n').split('\n')[-1], 'Next: none ready (all verified, blocked or claimed).')
        self.gh_set('prs', fail='boom\n')
        r = self.run_py(self.cli, 'status', cwd=self.tmp, role='maintainer')
        self.assertEqual(r.stdout.rstrip('\n').split('\n')[-2:], ['Role: maintainer; claims: SKIP (boom)', 'Next: SUP18 — LSUP18'])

    def test_syn_ready_text_reservations(self):
        args = (self.root, 'contributor', 10, SYN_DATA, SYN_PRS)
        # SUP18 live (untracked evidence: support reserved), C07 maintainer-only (01-Core not reserved), DS01 claimed by you
        # and MA01 by bob (their folders reserved): only C08 is free.
        self.assertEqual(self.check_ready_text(*args, live={'SUP18'}), ['C08'])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, *args[3:], live={'SUP18'}), ['C07'])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 0, *args[3:]), [])
        self.prs([])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, SYN_DATA, [], live={'SUP18'}), ['C07', 'DS01', 'MA01'])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 2, SYN_DATA, []), ['C07', 'DS01'])
        # A contributor's own claim of the fable C07 stays maintainer-only, adds the claim and reserves 01-Core, so C08 is
        # no longer free; bob's claim of DS02 reserves 02-Data Structures, so DS01 is not free either.
        own = [pr(4, 'C07-alice', 'ALICE', True), pr(6, 'DS02-bob', 'bob')]
        self.prs(own)
        with self.environ('contributor'):
            listing = parse_ready_text(PLAN.ready_text(self.root, 10))[1]
        self.assertEqual(listing[1], '- C07 [planned, fable, M] 01-Core — LC07 — maintainer-only (Fable); claimed by you in pull request #4')
        self.assertEqual(listing[0], '- SUP18 [planned, opus, S] support — LSUP18 — live here')
        self.assertEqual(self.check_ready_text(self.root, 'contributor', 10, SYN_DATA, own, live={'SUP18'}), ['MA01'])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, SYN_DATA, own, live={'SUP18'}), ['MA01'])

    def test_syn_ready_text_waiting_reserve(self):
        """A claimed or live package still waiting on a prerequisite reserves its folders: SUP19 (waiting on SUP18) keeps
        the free SUP18 out of the disjoint set, and the live one is named in the Live here line."""
        (self.root / 'notes/sup18.md').unlink()  # SUP18 is no longer live
        self.prs([])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, SYN_DATA, [], live=set()), ['SUP18', 'C07', 'DS01', 'MA01'])
        self.prs([pr(4, 'SUP19-bob', 'bob')])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, SYN_DATA, [pr(4, 'SUP19-bob', 'bob')], live=set()),
                         ['C07', 'DS01', 'MA01'])
        git(self.root, 'worktree', 'add', '-q', '-b', 'SUP19-alice', str(self.tmp / 'wts' / 'w'), 'master')
        self.prs([])
        self.assertEqual(self.check_ready_text(self.root, 'maintainer', 10, SYN_DATA, [], live={'SUP19'}), ['C07', 'DS01', 'MA01'])

    def test_syn_ready_text_hand(self):
        """Regression (SUP37): a step the user runs by hand (a judge submission) took a slot of the parallel set and
        reserved its folder; it is listed, marked, and neither."""
        self.edit('C07', command='submit by hand', targets=[], model='opus')
        data = json.loads(self.manifest.read_text())
        self.prs([])
        for role in ('maintainer', 'contributor'):
            for limit in (1, 10):
                want = self.check_ready_text(self.root, role, limit, data, [], live={'SUP18'})
                self.assertEqual(want, ['C08', 'DS01', 'MA01'][:limit])
        with self.environ('maintainer'):
            listing = parse_ready_text(PLAN.ready_text(self.root, 3))[1]
        self.assertEqual(listing[1:3], ['- C07 [planned, opus, M] 01-Core — LC07 — run by hand', '- C08 [planned, opus, M] 01-Core — LC08'])

    def test_syn_no_json_skip(self):
        self.gh_set('prs', out='Notice: update available\n')
        line = 'Role: {}; claims: SKIP (gh pr list printed no JSON)'
        for role, nxt in (('contributor', 'SUP18'), ('maintainer', 'SUP18')):
            out = self.show('DS02', role)
            self.assertEqual(out[1:3], [line.format(role), o_claim_line(True, 'DS02', None, 'DS02-Repo-User', REPO)
                                        if role == 'contributor' else ''])
            with self.environ(role):
                self.assertEqual(PLAN.status_text(self.root).split('\n')[-2:], [line.format(role), f'Next: {nxt} — L{nxt}'])
                self.assertEqual(PLAN.ready_text(self.root, 3).split('\n')[0], line.format(role))
            r = self.run_py(self.cli, 'next', cwd=self.tmp, role=role)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, nxt + '\n', ''))
            for args in (('status',), ('ready',), ('show', 'C08')):
                r = self.run_py(self.cli, *args, cwd=self.tmp, role=role)
                self.assertEqual((r.returncode, r.stderr), (0, ''), args)
                self.assertIn(line.format(role), r.stdout.split('\n'), args)

    def test_syn_gh_not_executable(self):
        line = 'Role: {}; claims: SKIP (gh pr failed: ' + os.strerror(errno.ENOENT) + ')'
        for role in ('contributor', 'maintainer'):
            for args in (('show', 'DS02'), ('show', 'next'), ('status',), ('ready',), ('next',)):
                r = self.run_py(self.cli, *args, cwd=self.tmp, role=role, gh='interp')
                self.assertEqual((r.returncode, r.stderr), (0, ''), f'{role} {args}')
                if args != ('next',):
                    self.assertIn(line.format(role), r.stdout.split('\n'), f'{role} {args}')
                else:
                    self.assertEqual(r.stdout, 'SUP18\n')
            r = self.run_py(GAPS_PY, 'DS02', cwd=self.root, role=role, gh='interp')
            self.assertEqual((r.returncode, r.stderr), (0, ''), f'gaps.py {role}')
            self.assertIn(line.format(role), r.stdout.split('\n'), 'the brief in gaps.py')
            if role == 'contributor':
                self.assertIn(o_gaps_line('DS02-Repo-User', REPO), r.stdout.split('\n'))

    def test_syn_live_worktrees(self):
        with self.environ():
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'SUP18'}, 'untracked evidence only')
        # The directory's parent names nothing, a claim branch's user part names nothing ('ds01' would be DS01).
        for path, branch in (('gr01-home/wt', 'DS01-alice'), ('wt2', 'DS02-ds01'), ('GR01-ma01', None),
                             ('ma01', 'topic'), ('detached-c08', ''), ('agent-a1c07e2f', ''), ('xds02y', '')):
            args = ['worktree', 'add', '-q'] + (['-b', branch] if branch else ['--detach'] if branch == '' else [])
            git(self.root, *args, str(self.tmp / 'wts' / path), *([] if branch is None else ['master']))
        # GR01-ma01 (directory, and the branch git names after it) -> GR01; ma01 -> MA01; detached-c08 -> C08; only whole
        # tokens count, so agent-a1c07e2f (c07 inside a1c07e2f) and xds02y name nothing.
        with self.environ():
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'SUP18', 'DS01', 'DS02', 'GR01', 'MA01', 'C08'})
        for path in ('ma01', 'detached-c08', 'GR01-ma01'):
            git(self.root, 'worktree', 'remove', '--force', str(self.tmp / 'wts' / path))
        with self.environ():
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'SUP18', 'DS01', 'DS02'})
            text = PLAN.ready_text(self.root, 10)
        self.assertEqual(parse_ready_text(text)[3], {'SUP18', 'DS01', 'DS02'})
        git(self.root, 'worktree', 'add', '-q', '-b', 'DS01-x', str(self.tmp / 'wts' / 'gr01-ds02-home' / 'MA01-ds02'), 'master')
        with self.environ():
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'SUP18', 'DS01', 'DS02', 'MA01'},
                             'directory MA01-ds02 names MA01 only; its parent and user part name nothing')

    def test_syn_live_from_worktree(self):
        """Regression (SUP37): in a linked worktree live and ready read that worktree's changes instead of the main
        checkout's, so ready offered a package the main checkout was editing."""
        wt = self.tmp / 'wts/topic'
        git(self.root, 'worktree', 'add', '-q', '-b', 'topic', str(wt), 'master')
        (self.root / '02-Data Structures').mkdir()
        (self.root / '02-Data Structures/001-dsu.hpp').write_text('edited\n')
        (wt / '01-Core').mkdir()
        (wt / '01-Core/14-matrixmini.hpp').write_text('edited here only\n')
        with self.environ():
            self.assertEqual([PLAN.live(t, SYN_DATA) for t in (self.root, wt)], [{'SUP18', 'DS01'}] * 2)
        self.prs([])
        self.assertEqual(self.check_ready_text(wt, 'maintainer', 10, SYN_DATA, [], live={'SUP18', 'DS01'}), ['C07', 'MA01'])
        # A renamed target counts under its old name, a name outside ASCII as it is.
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'x')
        git(self.root, 'mv', '02-Data Structures/001-dsu.hpp', '02-Data Structures/nämé.hpp')
        with self.environ():
            self.assertEqual(PLAN.uncommitted(self.root), {'02-Data Structures/001-dsu.hpp', '02-Data Structures/nämé.hpp'})
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'DS01'})
            self.assertEqual(PLAN.checkouts(wt), [self.root.resolve(), wt.resolve()])
            self.assertEqual(PLAN.checkouts(self.tmp), [self.tmp], 'outside git')
            self.assertIsNone(PLAN.uncommitted(self.tmp), 'outside git')
        # The main checkout's record of the last /reflect, asked from the worktree.
        (self.root / '.claude/reflect').mkdir(parents=True)
        (self.root / '.claude/reflect/last.json').write_text('{"time": 7}')
        with self.environ():
            self.assertEqual([PLAN.reflect_time(t) for t in (self.root, wt)], [7.0, 7.0])
        # Changes git cannot list are said to be unknown, not read as none.
        unknown = f'Uncommitted changes of {self.root.resolve()} unknown (git status failed): a package edited there may be listed as free.'
        with self.environ():
            self.assertNotIn(unknown, PLAN.ready_text(wt, 3).split('\n'))
            if os.geteuid():  # root opens every folder; git status passes over one it cannot open with a warning
                (self.root / 'shut').mkdir()
                (self.root / 'shut/x').write_text('x\n')
                (self.root / 'shut').chmod(0)
                self.assertEqual(PLAN.ready_text(wt, 3).split('\n')[1], unknown)
                (self.root / 'shut').chmod(0o755)
                self.assertNotIn(unknown, PLAN.ready_text(wt, 3).split('\n'))
            (self.root / '.git/index').write_bytes(b'junk')
            self.assertEqual([PLAN.ready_text(t, 3).split('\n')[1] for t in (self.root, wt)], [unknown] * 2)

    def test_syn_support_targets(self):
        """A package's support targets: in its brief, marked support, and in live's file set."""
        self.edit('SUP19', support_targets=['07-Strings/01-s.hpp'])
        out = self.show('SUP19', 'maintainer')
        i = out.index('- `07-Strings/01-s.hpp` [missing, support]')
        self.assertEqual(out[i + 1], '  (no inventory row)')
        (self.root / '07-Strings').mkdir()
        (self.root / '07-Strings/00-index.md').write_text('# 07\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n| `01-s.hpp` | Basic | op | verified |\n')
        self.assertIn('- `07-Strings/01-s.hpp` [missing, support]\n  op — verified', '\n'.join(self.show('SUP19', 'maintainer')))
        data = json.loads(self.manifest.read_text())
        with self.environ():
            self.assertEqual(PLAN.live(self.root, data), {'SUP18'})
            (self.root / '07-Strings/01-s.hpp').write_text('x\n')
            self.assertEqual(PLAN.live(self.root, SYN_DATA), {'SUP18'}, 'the target of verified ST01, a support target of none')
            self.assertEqual(PLAN.live(self.root, data), {'SUP18', 'SUP19'}, 'a changed support target is live')
        self.assertIn('- `07-Strings/01-s.hpp` [exists, support]', self.show('SUP19', 'maintainer'))
        # An importable helper `_00_name.py` shares prefix 00 with folder-level files, so only those of its stem are its own.
        docs = self.root / '96-Local Testing/Docs'
        docs.mkdir(parents=True)
        for f in ('00-search.md', '00-run_helper.md', '01-x.md'):
            (docs / f).write_text('x\n')
        self.assertEqual(PLAN.docs_for(self.root, '96-Local Testing/_00_run_helper.py'), ['96-Local Testing/Docs/00-run_helper.md'])
        self.assertEqual(PLAN.docs_for(self.root, '96-Local Testing/_01_y.py'), ['96-Local Testing/Docs/01-x.md'])

    def test_syn_bad_targets(self):
        """Regression (SUP37, found by the /reflect of 2026-12-22): add and check accepted a support target that is not
        '<folder>/<NN-name>', on which ready crashed; check now reports each, and add takes the names in use."""
        self.tools()
        bad = lambda: [l for l in self.run_py(self.cli, 'check', cwd=self.root, role='maintainer').stdout.splitlines() if l.startswith('Bad target')]
        for field in ('targets', 'support_targets'):
            for t in (*BAD_TARGETS, 7, None):
                self.edit('SUP19', **{field: ['07-Strings/01-s.hpp', t]})
                self.assertEqual(bad(), [f"Bad target: SUP19 -> {t} (a target or support target is '<folder>/<NN-name>'; name any other file in the focus)"])
            self.edit('SUP19', **{field: []})
        good = ['96-Local Testing/_00_cpp_test_runner.py', '00-Guidelines/05-testing.md', '02-Data Structures/001-dsu_lite.hpp']
        for t in good:
            (self.root / t).parent.mkdir(exist_ok=True)
            (self.root / t).write_text('x\n')
        r = self.run_py(self.cli, 'add', 'support', 'x', '--size', 'S', '--support-targets', *good, cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, bad()), (0, []), r.stderr)
        self.assertEqual(json.loads(self.manifest.read_text())['packages'][-1]['support_targets'], good)
        # Regression (SUP37): add saved support targets the validator then refused.
        before = self.manifest.read_text()
        for args, bad_ in ((good[:1], good[:1]), (['07-Strings/09-none.hpp'], ['07-Strings/09-none.hpp']), (['96-Local Testing/01-run.py'] * 2, ['96-Local Testing/01-run.py'] * 2)):
            r = self.run_py(self.cli, 'add', 'support', 'x', '--size', 'S', '--support-targets', *args, cwd=self.root, role='maintainer')
            self.assertEqual((r.returncode, r.stderr), (1, f'Support targets must be existing files no package holds as one, each once: {bad_}\n'))
        self.assertEqual(self.manifest.read_text(), before)
        r = self.run_py(self.cli, 'ready', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, r.stderr), (0, ''))

    def test_syn_markers(self):
        """Regression (SUP37): render with one marker, a repeated one or the pair reversed left an orphan that check passed,
        or never converged; render and check now name the file and its markers, and render changes neither file's text."""
        self.tools()
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        self.assertEqual(cli('render').returncode, 0)
        blocks = {'01-prompts.md': (BEGIN, END), '00-index.md': PLAN.TOPICS}
        for name, (a, b) in blocks.items():
            good = (self.root / name).read_text()
            for text in (f'x\n{a}\ny\n', f'x\n{b}\ny\n', f'{b}\n{a}\n', f'{a}\n{a}\n{b}\n', f'{a}\n{b}\n{b}\n'):
                (self.root / name).write_text(text)
                r, why = cli('render'), f'{name}: {a} and {b} must each stand once, in this order; fix them, then run plan.py render'
                self.assertEqual((r.returncode, r.stderr), (1, why + '\n'), text)
                self.assertEqual((self.root / name).read_text(), text)
                self.assertIn(why, cli('check').stdout.splitlines(), text)
                # Regression (SUP37): the commands that save did so before the render refused, and doctor --fix lost its report.
                before, other = self.manifest.read_bytes(), ({'01-prompts.md', '00-index.md'} - {name}).pop()
                kept = (self.root / other).read_bytes()
                (self.root / other).write_bytes(kept.replace(blocks[other][0].encode(), blocks[other][0].encode() + b'\nstale', 1))
                stale = (self.root / other).read_bytes()
                for args in (('add', 'support', 'x', '--size', 'S'), ('move', 'SUP20', '--before', 'ST01'), ('set', 'DS01', 'planned'), ('follow-up', 'DS01', 'x'), ('render',)):
                    r = cli(*args)
                    self.assertEqual((r.returncode, r.stdout, r.stderr), (1, '', why + '\n'), args)
                    self.assertEqual((self.manifest.read_bytes(), (self.root / other).read_bytes()), (before, stale), args)
                r = cli('doctor', '--fix')
                self.assertEqual((r.returncode, '- ' + why in r.stdout.split('\n'), 'Fixed' in r.stdout, r.stderr), (1, True, False, ''))
                self.assertEqual((self.manifest.read_bytes(), (self.root / other).read_bytes()), (before, stale))
                (self.root / other).write_bytes(kept)
            (self.root / name).write_text(good)
        self.assertEqual([l for l in cli('check').stdout.splitlines() if 'sync' in l or 'must each' in l], [])
        # An unknown model, which render cannot launch, is refused before saving too.
        self.edit('C07', model='gpt')
        before = self.manifest.read_bytes()
        (self.root / '00-index.md').write_text((self.root / '00-index.md').read_text().replace(PLAN.TOPICS[0], PLAN.TOPICS[0] + '\nstale'))
        for args in (('add', 'support', 'x', '--size', 'S'), ('move', 'SUP20', '--before', 'ST01'), ('set', 'DS01', 'planned'), ('follow-up', 'DS01', 'x'), ('render',)):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (1, '', 'Bad model: C07 (packages.json models: fable, opus)\n'), args)
        r = cli('doctor', '--fix')
        self.assertEqual((r.returncode, '- Bad model: C07 gpt' in r.stdout.split('\n'), 'Fixed' in r.stdout, r.stderr), (1, True, False, ''))
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_syn_follow_up_cli(self):
        """plan.py follow-up (user decision 2026-11-26): adds a one-line text (whitespace runs joined), refuses an empty or
        repeated one, an unknown package, both or neither of text and --done, and numbers outside 1..n; --done closes by
        number and drops the field with the last; each change saves packages.json and re-renders the checklist."""
        cli = lambda *a: self.run_py(self.cli, 'follow-up', *a, cwd=self.root, role='maintainer')
        pkg = lambda pid: next(p for p in json.loads(self.manifest.read_text())['packages'] if p['id'] == pid)
        line = lambda pid: next((l for l in (self.root / '01-prompts.md').read_text().splitlines() if f'**{pid}**' in l), None)
        r = cli('ST01', '  limits   recheck\n of 01-s ')
        self.assertEqual((r.returncode, r.stdout), (0, 'ST01: 1 open follow-up(s)\n1. limits recheck of 01-s\nRendered 01-prompts.md (12 entries) and the topic index of 00-index.md\n'), r.stderr)
        self.assertEqual((pkg('ST01')['followups'], pkg('ST01')['status']), (['limits recheck of 01-s'], 'verified'))
        self.assertEqual(line('ST01'), '- [!] **ST01** (opus, M): LST01; 1 follow-up(s).')
        for args, err in ((('ST01', 'limits recheck of 01-s'), 'already has this follow-up'), (('ST01', '  '), 'Empty follow-up'),
                          (('P777', 'x'), 'Unknown package P777'), (('ST01',), 'not both'), (('ST01', 'x', '--done', '1'), 'not both'),
                          (('ST01', '--done', '2'), 'has follow-ups 1 to 1'), (('DS02', '--done', '1'), 'has no open follow-up')):
            r = cli(*args)
            self.assertEqual((r.returncode != 0, err in r.stderr), (True, True), (args, r.stderr))
        cli('ST01', 'second')
        cli('ST01', 'third')
        self.assertEqual(cli('ST01', '--done', '1', '3').stdout.split('\n')[:2], ['ST01: 1 open follow-up(s)', '1. second'])
        cli('ST01', '--done', '1')
        self.assertNotIn('followups', pkg('ST01'))
        self.assertIsNone(line('ST01'), 'a verified package without follow-ups has no work left to list')
        cli('DS01', 'on an open package')
        self.assertEqual(line('DS01'), '- [-] **DS01** (opus, M): LDS01; 1 follow-up(s).')

    def test_syn_pending_landing(self):
        """While worktree.py --finish lands (its lock) or a stopped one keeps plan copies in its folder of the git directory,
        every saving command refuses, naming the folder, before it reads the plan; one that waited for a landing keeps its
        change, and none lands between a save's read and write. render, which finishes a stopped landing, and the reading
        commands run, and so does every command in a linked worktree, whose .git is a file."""
        folder = self.root / '.git' / PLAN.PENDING
        folder.mkdir(parents=True)
        before = self.manifest.read_bytes()
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        saving = [('add', 'support', 'x', '--size', 'S'), ('move', 'SUP20', '--before', 'ST01'), ('set', 'DS01', 'planned'),
                  ('follow-up', 'DS01', 'x'), ('doctor', '--fix')]

        def refused(args):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stdout, self.manifest.read_text()), (1, '', '{'), args)
            self.assertIn(f'The plan is not changed: {folder} may hold uncommitted edits', r.stderr, args)
        self.manifest.write_text('{')  # not read: the refusal comes first
        for args in saving:
            refused(args)
        folder.rmdir()
        with open(f'{folder}.lock', 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            refused(saving[2])
            self.manifest.write_bytes(before)
            self.assertEqual([cli(*a).returncode for a in (('render',), ('show', 'DS01'))], [0, 0])
            self.manifest.write_text('{')
            with concurrent.futures.ThreadPoolExecutor(1) as pool:
                run = pool.submit(cli, 'follow-up', 'DS01', 'filed beside a landing')
                time.sleep(1)  # the command waits for the landing, which then changes another package
                data = json.loads(before)
                next(p for p in data['packages'] if p['id'] == 'ST01')['note'] = 'landed'
                self.manifest.write_text(json.dumps(data))
                fcntl.flock(f, fcntl.LOCK_UN)
                self.assertEqual(run.result().returncode, 0, run.result().stderr)
        got = {p['id']: p for p in json.loads(self.manifest.read_text())['packages']}
        self.assertEqual((got['ST01']['note'], got['DS01']['followups']), ('landed', ['filed beside a landing']))
        probe = ("import fcntl, sys\nsys.path.insert(0, sys.argv.pop(1))\nimport plan\nsave = plan.save\n"
                 "def spy(root, data):\n    with open(root / '.git' / (plan.PENDING + '.lock'), 'a') as f:\n        try:\n"
                 "            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)\n            print('free')\n        except OSError:\n"
                 "            print('held')\n    save(root, data)\nplan.save = spy\nplan.main()\n")
        r = subprocess.run([sys.executable, '-c', probe, str(self.cli.parent), 'follow-up', 'DS01', 'y'], cwd=self.root, capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.split('\n')[0]), (0, 'held'), r.stderr)
        shutil.rmtree(self.root / '.git')
        (self.root / '.git').write_text('gitdir: elsewhere\n')
        r = cli('follow-up', 'DS01', 'x')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_syn_saves_at_once(self):
        """Saving commands started together, also while they all wait for a landing, each keep their change; one that another
        save blocks past SAVE_WAIT refuses with the plan unchanged; where flock is unsupported saves go on. The fifth round
        runs in a linked worktree (.git a file), which has no landing lock."""
        ids = [p['id'] for p in json.loads(self.manifest.read_text())['packages']][:6]
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        lines = {i: [] for i in ids}
        with concurrent.futures.ThreadPoolExecutor(len(ids)) as pool, open(self.root / '.git' / f'{PLAN.PENDING}.lock', 'a') as f:
            for r in range(5):
                if r == 4:
                    shutil.move(self.root / '.git', self.tmp / 'git')
                    (self.root / '.git').write_text('gitdir: elsewhere\n')
                if r % 2:
                    fcntl.flock(f, fcntl.LOCK_EX)
                runs = [pool.submit(cli, 'follow-up', i, f'line {r} of {i}') for i in ids]
                time.sleep(1 if r % 2 else 0)
                fcntl.flock(f, fcntl.LOCK_UN)
                self.assertEqual([x.result().returncode for x in runs], [0] * len(ids), [x.result().stderr for x in runs])
                for i in ids:
                    lines[i].append(f'line {r} of {i}')
        (self.root / '.git').unlink()
        shutil.move(self.tmp / 'git', self.root / '.git')
        got = {p['id']: p.get('followups', []) for p in json.loads(self.manifest.read_text())['packages']}
        self.assertEqual({i: got[i][-5:] for i in ids}, lines)
        before = self.manifest.read_bytes()
        probe = ("import errno, fcntl, sys\nsys.path.insert(0, sys.argv.pop(1))\nimport plan\nplan.SAVE_WAIT = 0.2\n"
                 "if sys.argv.pop(1) == 'nolock':\n    def flock(*a):\n        raise OSError(errno.ENOLCK, 'no locks')\n    fcntl.flock = flock\nplan.main()\n")
        run = lambda case: subprocess.run([sys.executable, '-c', probe, str(self.cli.parent), case, 'follow-up', ids[0], case], cwd=self.root,
                                          capture_output=True, text=True)
        with open(self.root / f'{PLAN.SAVING}.lock', 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            r = run('blocked')
            self.assertEqual((r.returncode, self.manifest.read_bytes()), (1, before))
            self.assertIn('another plan.py command has been saving it', r.stderr)
            self.assertEqual(run('nolock').returncode, 0)

    def test_syn_save_beside_edit(self):
        """A save writes a new file in the old one's place, its mode kept, so that a reader holding the old one still sees all
        of it. An edit of packages.json made after the command read it stops the save and stays; one of 01-prompts.md made
        while render runs stays beside the new block."""
        prompts, index = self.root / '01-prompts.md', self.root / '00-index.md'
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        self.assertEqual(cli('render').returncode, 0)
        files = self.manifest, prompts, index
        self.manifest.chmod(0o640)
        olds = [(f, f.read_bytes(), f.open('rb')) for f in files]
        self.assertEqual(cli('follow-up', 'DS01', 'first').returncode, 0)
        for f, text, old in olds:
            with old:
                self.assertEqual(old.read(), text, f)
        self.assertEqual(self.manifest.stat().st_mode & 0o777, 0o640)
        probe = ("import sys\nsys.path.insert(0, sys.argv.pop(1))\nimport plan\nname, rel, old, new = sys.argv[1:5]\ndel sys.argv[1:5]\n"
                 "real = getattr(plan, name)\ndef edit(root, *a):\n    out = real(root, *a)\n    f = root / rel\n"
                 "    f.write_text(f.read_text().replace(old, new, 1))\n    return out\nsetattr(plan, name, edit)\nplan.main()\n")
        run = lambda *a: subprocess.run([sys.executable, '-c', probe, str(self.cli.parent), *a], cwd=self.root, capture_output=True, text=True)
        edited = self.manifest.read_text().replace('"first"', '"first, reworded"')
        r = run('renderable', '00-Guidelines/13-Plan/packages.json', '"first"', '"first, reworded"', 'follow-up', 'DS01', 'second')
        self.assertEqual((r.returncode, self.manifest.read_text()), (1, edited), r.stderr)
        self.assertIn('The plan is not changed: another session edited packages.json', r.stderr)
        prompts.write_text('MARK 0\n' + prompts.read_text())
        r = run('rendered_file', '01-prompts.md', 'MARK 0', 'MARK 1', 'follow-up', 'DS01', 'second')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(prompts.read_text().split('\n')[0], 'MARK 1')
        self.assertIn('2 follow-up(s)', prompts.read_text())
        self.assertNotIn('out of sync', cli('check').stdout)
        for f in files:
            was, text = [g.read_bytes() for g in files], f.read_bytes()
            for protect in (lambda: f.chmod(0o444), lambda: (f.chmod(0o644), f.rename(self.tmp / 'target'), f.symlink_to(self.tmp / 'target'))):
                protect()
                if not f.is_symlink() and os.geteuid() == 0:  # root writes there all the same
                    continue
                self.assertEqual(cli('render').returncode, int(f != self.manifest), 'render only reads the plan')
                r = cli('follow-up', 'DS01', 'third')
                self.assertEqual((r.returncode, [g.read_bytes() for g in files]), (1, was), f)
                self.assertIn(f'{f.relative_to(self.root)} is write-protected or a symlink', r.stderr)
            f.unlink()
            f.write_bytes(text)
        prompts.write_text('naïve – 数\n' + prompts.read_text(), encoding='utf-8')
        latin = ("import io, pathlib, sys\nsys.path.insert(0, sys.argv.pop(1))\nreal = io.text_encoding\n"
                 "io.text_encoding = lambda e, *a: 'latin-1' if e is None else real(e, *a)\nimport plan\nplan.main()\n")
        for text in ('zwölf', 'dreizehn'):  # the second save also reads non-ASCII text from the plan
            r = subprocess.run([sys.executable, '-c', latin, str(self.cli.parent), 'follow-up', 'DS01', text], cwd=self.root, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(prompts.read_text(encoding='utf-8').split('\n')[0], 'naïve – 数')
        self.assertIn('zwölf', self.manifest.read_text(encoding='utf-8'))
        r = subprocess.run([sys.executable, str(self.cli), 'follow-up', 'DS01', '数'], cwd=self.root, capture_output=True, encoding='latin-1',
                           env=dict(os.environ, PYTHONIOENCODING='latin-1'))
        self.assertEqual((r.returncode, '\\u6570' in r.stdout), (0, True), r.stderr)
        self.assertNotIn('out of sync', cli('check').stdout)
        self.assertEqual([p for f in files for p in f.parent.glob(f'.{f.name}.*')], [], 'no temporary file left')

    def test_syn_follow_up_check_and_doctor(self):
        """check's followups rule (a non-empty list of distinct one-line texts, absent when none), and doctor's partial row and
        check's undecided limit in a verified package, each allowed while it has open follow-ups (user decision 2026-11-26)."""
        self.tools()
        bad = lambda: [l for l in self.run_py(self.cli, 'check', cwd=self.root, role='maintainer').stdout.splitlines() if 'Bad followups' in l]
        for value, want in ((None, False), (['a'], False), (['a', 'b'], False), ([], True), (['a', 'a'], True), (['a\nb'], True), ([' '], True),
                            ('a', True), ([1], True), ([{'a': 1}], True)):
            self.edit('ST01', followups=value)
            self.assertEqual(bool(bad()), want, value)
        self.edit('ST01', followups=None)
        (self.root / '07-Strings/Docs').mkdir(parents=True, exist_ok=True)
        (self.root / '07-Strings/01-s.hpp').write_text('#pragma once\n')
        (self.root / '07-Strings/00-index.md').write_text('# 07 Strings — Inventory\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                                          '| `01-s.hpp` | Basic | s; t | partial missing: t; [evidence](Docs/01-s.md) |\n')
        doctor = lambda: self.run_py(self.cli, 'doctor', cwd=self.root, role='maintainer')
        partial = lambda: [l for l in doctor().stdout.splitlines() if 'partial row inside' in l]
        self.assertEqual(len(partial()), 1, f'a partial row in a verified package without follow-ups: {doctor()}')
        self.assertEqual(self.run_py(self.cli, 'follow-up', 'ST01', 'implement t', cwd=self.root, role='maintainer').returncode, 0)
        self.assertEqual(partial(), [], 'allowed while a follow-up is open')
        doc = self.root / '07-Strings/Docs/01-s.md'
        limits = lambda: [l for l in self.run_py(self.cli, 'check', cwd=self.root, role='maintainer').stdout.splitlines() if 'Undecided limits' in l]
        doc.write_text('# s\n\n## Contracts\n\n- inherent, no decision.\n\n## Limits and Handoffs\n\n- t not tested.\n')
        self.assertEqual(limits(), [], 'an undecided limit is allowed while a follow-up is open')
        doc.write_text('# s\n')
        self.assertEqual(self.run_py(self.cli, 'follow-up', 'ST01', '--done', '1', cwd=self.root, role='maintainer').returncode, 0)
        doc.write_text('# s\n\n## Contracts\n\n- inherent, no decision.\n\n## Limits and Handoffs\n\n- t not tested.\n')  # e.g. a later edit
        self.assertEqual(limits(), ['Undecided limits in verified ST01: 1, the first at 07-Strings/Docs/01-s.md:9; file a follow-up '
                                    '(plan.py follow-up ST01 ...) or decide them (02-structure.md, Names)'], 'verified without follow-ups')
        doc.write_text(doc.read_text().replace('tested.', 'tested (user decision 2026-11-26).'))
        self.assertEqual(limits(), [], 'a decided limit')

    def test_syn_follow_up_ready_and_show(self):
        """A verified package with open follow-ups is ready work where it sits in the order (next, ready, status), keeps its
        status, lists its follow-ups in its brief, and a contributor claims it on `<id>-FU<yymmdd>-<login>`."""
        self.edit('ST01', followups=['recheck limits', 'second'])
        r = self.run_py(self.cli, 'next', cwd=self.root, role='maintainer')
        self.assertEqual(r.stdout, 'ST01\n', r.stderr)
        with self.environ('maintainer'):
            first = parse_ready_text(PLAN.ready_text(self.root, 3))[1][0]
        self.assertEqual(first, '- ST01 [verified, 2 follow-up(s), opus, M] 07-Strings — LST01')
        out = self.show('ST01', 'maintainer')
        self.assertIn('| verified with 2 open follow-up(s) |', out[0])
        i = out.index('Follow-ups: the package stays verified; /package runs only these, with step 3 for each row they add to or '
                      'change, and closes each one done with `plan.py follow-up ST01 --done <n>`:')
        self.assertEqual(out[i + 1:i + 4], ['1. recheck limits', '2. second', ''])
        today = f'FU{datetime.date.today():%y%m%d}'
        self.assertEqual(self.show('ST01')[2], o_claim_line(False, 'ST01', today, f'ST01-{today}-alice', REPO))
        self.edit('DS02', followups=['part of the work'])
        self.assertIn("Follow-ups (part of this package's work):", self.show('DS02', 'maintainer'))
        self.assertEqual(self.show('DS02')[2], o_claim_line(False, 'DS02', None, 'DS02-alice', REPO), 'an open package claims without FU')

    def test_syn_set_verified_gate(self):
        """plan.py set <id> verified (user decision 2026-11-26) refuses while an evidence document of the package (a
        target's or an --evidence path) has a limit without a `user decision <date>`, naming each, and changes nothing;
        once each is decided it sets the status. Open follow-ups of a verified package cover its limits, as in check, and its
        last follow-up stays open until they are decided."""
        doc = self.root / '02-Data Structures/Docs/001-dsu.md'
        doc.parent.mkdir(parents=True)
        self.dsu_row('verified; [e](Docs/001-dsu.md)')
        doc.write_text('# DSU\n## Limits and Handoffs\n- open limit\n- decided (user decision 2026-11-26)\n')
        before = self.manifest.read_text()
        r = self.run_py(self.cli, 'set', 'DS01', 'verified', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, r.stderr.split('\n')[1:]), (1, ['  02-Data Structures/Docs/001-dsu.md:3: - open limit', '']), r.stderr)
        self.assertIn('DS01 not set verified: 1 limit(s) without a `user decision <date>`', r.stderr)
        self.assertEqual(self.manifest.read_text(), before)
        (self.root / 'notes').mkdir(exist_ok=True)
        (self.root / 'notes/extra.md').write_text('## Handoff\n- to another package\n')
        doc.write_text('# DSU\n## Limits and Handoffs\n- decided (user decision 2026-11-26)\n')
        r = self.run_py(self.cli, 'set', 'DS01', 'verified', '--evidence', 'notes/extra.md', cwd=self.root, role='maintainer')
        self.assertIn('notes/extra.md:2: - to another package', r.stderr, 'an --evidence path counts too')
        r = self.run_py(self.cli, 'set', 'DS01', 'in-progress', '--evidence', 'notes/extra.md', cwd=self.root, role='maintainer')
        self.assertEqual(r.returncode, 0, 'other statuses pass')
        (self.root / 'notes/extra.md').write_text('## Handoff\n- to another package (user decision 2026-11-26)\n')
        r = self.run_py(self.cli, 'set', 'DS01', 'verified', cwd=self.root, role='maintainer')
        self.assertEqual(r.returncode, 0, r.stderr)
        doc.write_text('# DSU\n## Limits and Handoffs\n- open again\n')
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        self.assertEqual(cli('follow-up', 'DS01', 'recheck the limits').returncode, 0)
        r = cli('set', 'DS01', 'verified', '--note', 'state')
        self.assertEqual(r.returncode, 0, 'a verified package with open follow-ups updates its note: they cover its limits')
        r = cli('follow-up', 'DS01', '--done', '1')
        self.assertEqual((r.returncode, r.stderr), (1, 'DS01 keeps its last follow-up while 1 limit(s) lack a `user decision <date>` '
                                                       '(02-structure.md, Names):\n  02-Data Structures/Docs/001-dsu.md:3: - open again\n'))
        doc.write_text('# DSU\n## Limits and Handoffs\n- open again (user decision 2026-11-26)\n')
        self.assertEqual(cli('follow-up', 'DS01', '--done', '1').returncode, 0, 'closed once its limits are decided')
        r = cli('set', 'DS01', 'done')
        self.assertEqual((r.returncode, r.stderr), (1, "Status must be one of ['planned', 'in-progress', 'verified']\n"))
        r = cli('set', 'DS01', 'verified', '--evidence', 'notes/none.md')
        self.assertEqual((r.returncode, r.stderr), (1, "Missing evidence paths (repo-relative): ['notes/none.md']\n"))
        # Regression (SUP37): an absolute path and one leaving the repository were stored, and a path given twice twice.
        for bad in (str(self.root / 'notes/extra.md'), '../' + self.root.name + '/notes/extra.md', '.'):
            r = cli('set', 'DS01', 'verified', '--evidence', bad)
            self.assertEqual((r.returncode, r.stderr), (1, f"Missing evidence paths (repo-relative): ['{bad}']\n"))
        self.assertEqual(cli('set', 'DS01', 'verified', '--evidence', 'notes/sup18.md', './notes/sup18.md', 'notes/extra.md').returncode, 0)
        entry_ = next(p for p in json.loads(self.manifest.read_text())['packages'] if p['id'] == 'DS01')
        self.assertEqual(entry_['evidence'], ['notes/extra.md', 'notes/sup18.md'])

    def test_syn_hand_off(self):
        """A limit handed to another package (`follow-up on <id>`, user decision 2026-11-27) counts only while that package
        has an open follow-up: check names the first such item with `[no open follow-up on <id>]` and set verified refuses
        it; `follow-up --done` lists every limit citing the package it closes, and keeps its last follow-up open, changing
        nothing, while one of them lacks a `user decision <date>`."""
        self.tools()
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        (self.root / '07-Strings/Docs').mkdir(parents=True)
        (self.root / '07-Strings/01-s.hpp').write_text('#pragma once\n')
        (self.root / '07-Strings/00-index.md').write_text('# 07 Strings — Inventory\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                                          '| `01-s.hpp` | Basic | s | verified; [evidence](Docs/01-s.md) |\n')
        s = self.root / '07-Strings/Docs/01-s.md'
        s.write_text('# s\n\n## Limits and Handoffs\n\n- t belongs to DS02 (follow-up on DS02).\n')
        dsu = self.root / '02-Data Structures/Docs/001-dsu.md'
        dsu.parent.mkdir(parents=True)
        dsu.write_text('# DSU\n## Limits and Handoffs\n- u handed on (follow-up on DS02)\n')
        (self.root / '02-Data Structures/00-index.md').write_text('# 02 Data Structures — Inventory\n\n## Basic\n\n| Header | Tier | Operations | Status |\n'
                                                                  '|---|---|---|---|\n| `001-dsu.hpp` | Basic | DSU | verified; [evidence](Docs/001-dsu.md) |\n')
        limits = lambda: [l for l in cli('check').stdout.splitlines() if 'Undecided limits' in l]
        self.assertEqual(limits(), ['Undecided limits in verified ST01: 1, the first at 07-Strings/Docs/01-s.md:5 [no open follow-up on DS02]; '
                                    'file a follow-up (plan.py follow-up ST01 ...) or decide them (02-structure.md, Names)'])
        r = cli('set', 'DS01', 'verified')
        self.assertEqual((r.returncode, r.stderr.split('\n')[1:]),
                         (1, ['  02-Data Structures/Docs/001-dsu.md:3: [no open follow-up on DS02] - u handed on (follow-up on DS02)', '']), r.stderr)
        self.assertEqual((cli('follow-up', 'DS02', 'do t and u').returncode, cli('follow-up', 'DS02', 'second').returncode), (0, 0))
        self.assertEqual(limits(), [], 'covered while DS02 has an open follow-up')
        self.assertEqual(cli('set', 'DS01', 'verified').returncode, 0)
        named = ['Limits citing `follow-up on DS02`: delete or update each the closed follow-up(s) settled:',
                 '  02-Data Structures/Docs/001-dsu.md:3: - u handed on (follow-up on DS02)',
                 '  07-Strings/Docs/01-s.md:5: - t belongs to DS02 (follow-up on DS02).']
        r = cli('follow-up', 'DS02', '--done', '1')
        self.assertEqual((r.returncode, r.stdout.split('\n')[:5]), (0, ['DS02: 1 open follow-up(s)', '1. second', *named]), r.stderr)
        before = self.manifest.read_text()
        r = cli('follow-up', 'DS02', '--done', '1')
        self.assertEqual((r.returncode, r.stderr.split('\n')[1:]), (1, named[1:] + ['']), r.stderr)
        self.assertIn('DS02 keeps its last follow-up while 2 limit(s) hand work to it (`follow-up on DS02`) without a `user decision <date>`', r.stderr)
        self.assertEqual(self.manifest.read_text(), before, 'a refusal changes nothing')
        dsu.write_text('# DSU\n## Limits and Handoffs\n- u handed on (follow-up on DS02; user decision 2026-11-27)\n')
        s.write_text('# s\n\n## Limits and Handoffs\n\n- none\n')
        r = cli('follow-up', 'DS02', '--done', '1')
        self.assertEqual((r.returncode, r.stdout.split('\n')[:3]),
                         (0, ['DS02: 0 open follow-up(s)', named[0], '  02-Data Structures/Docs/001-dsu.md:3: - u handed on (follow-up on DS02; user decision 2026-11-27)']),
                         r.stderr)
        self.assertEqual(limits(), [], 'decided by the user once DS02 has none open')

    def dsu_row(self, status):
        """DS01's one target row (02-Data Structures/001-dsu.hpp) with this status cell, or no row for an empty status."""
        (self.root / '02-Data Structures').mkdir(exist_ok=True)
        (self.root / '02-Data Structures/00-index.md').write_text('# DS\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                                                  + (f'| `001-dsu.hpp` | Basic | DSU: unite, find | {status} |\n' if status else ''))

    def test_syn_set_verified_rows(self):
        """`plan.py set <id> verified` (01-principles.md, Evidence) refuses while a target row is not verified, naming each,
        and changes nothing; a partial row passes only for a package already verified whose open follow-up names each
        operation of its `missing:` item, as a whole word (`unite` not in `uniteAll`, `KmpMatcher::popBack` whole)."""
        cli = lambda *a: self.run_py(self.cli, *a, cwd=self.root, role='maintainer')
        t = '02-Data Structures/001-dsu.hpp'
        for status, why in (('planned', 'row planned'), ('existing-unverified; [e](x)', 'row existing-unverified'),
                            ('partial; [e](x)', 'row partial without a `missing:` item'),
                            ('partial; [e](x); missing: unite, KmpMatcher::popBack', 'row partial, missing unite, KmpMatcher::popBack: no open follow-up of a verified DS01 names it'),
                            ('', 'no inventory row')):
            self.dsu_row(status)
            before = self.manifest.read_text()
            r = cli('set', 'DS01', 'verified')
            self.assertEqual((r.returncode, r.stderr.split('\n')[1:]), (1, [f'  {t}: {why}', '']), r.stderr)
            self.assertTrue(r.stderr.startswith('DS01 not set verified: 1 target row(s) not verified (01-principles.md, Evidence).'), r.stderr)
            self.assertEqual(self.manifest.read_text(), before, status)
        self.dsu_row('partial; [e](x); missing: unite')
        self.assertEqual(cli('follow-up', 'DS01', 'implement unite').returncode, 0)
        self.assertEqual(cli('set', 'DS01', 'verified').returncode, 1, 'a package not yet verified: its follow-ups do not cover a missing operation')
        self.dsu_row('verified; [e](x)')
        self.assertEqual(cli('set', 'DS01', 'verified').returncode, 0)
        self.dsu_row('partial; [e](x); missing: unite')
        r = cli('set', 'DS01', 'verified', '--note', 'n')
        self.assertEqual(r.returncode, 0, 'verified, with an open follow-up naming the operation that joined the row: ' + r.stderr)
        for fu, missing, ok in (('add uniteAll', 'unite', False), ('add unite.', 'unite', True), ('pop: KmpMatcher::popBack', 'KmpMatcher::popBack', True),
                                ('popBack', 'KmpMatcher::popBack', False), ('X::unite', 'unite', False)):
            self.edit('DS01', followups=[fu])
            self.dsu_row(f'partial; [e](x); missing: {missing}')
            self.assertEqual(cli('set', 'DS01', 'verified').returncode, 0 if ok else 1, (fu, missing))

    def test_syn_doctor_legacy(self):
        """doctor flags a 97-Legacy excerpt that still exists while the row it informs (by `Informs row N` or by its stem) is
        verified (01-principles.md, Scope Discipline); a partial row, a deleted excerpt and another row's excerpt are not."""
        self.tools()
        g = self.root / '04-Graphs'
        (g / '97-Legacy').mkdir(parents=True)
        (g / '01-g.hpp').write_text('#pragma once\n')
        (g / '97-Legacy/00-index.md').write_text('| File | Symbols | Why |\n|---|---|---|\n| [01-old.cpp](01-old.cpp) | f | Informs row 1. |\n'
                                                 '| [02-other.cpp](02-other.cpp) | k | Informs rows 7 and 9. |\n| [03-gone.cpp](03-gone.cpp) | h | Informs row 1. |\n')
        for f in ('01-old.cpp', '02-other.cpp'):
            (g / '97-Legacy' / f).write_text('x\n')
        index = lambda status: (g / '00-index.md').write_text('# 04\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                                               f'| `01-g.hpp` | Basic | g | {status}; [e](Docs/01-g.md) |\n')
        flagged = lambda: [l for l in self.run_py(self.cli, 'doctor', cwd=self.root, role='maintainer').stdout.splitlines() if '97-Legacy' in l]
        index('partial')
        self.assertEqual(flagged(), [])
        index('verified')
        self.assertEqual(flagged(), ['- 01-g.hpp: row verified, so delete its excerpt 04-Graphs/97-Legacy/01-old.cpp (02-structure.md, Archive)'])
        self.assertEqual(PLAN.legacy_for(self.root, '04-Graphs/01-g.hpp'), ['`04-Graphs/97-Legacy/01-old.cpp` — f — Informs row 1.',
                                                                           '`04-Graphs/97-Legacy/03-gone.cpp` — h — Informs row 1.'])
        self.assertEqual([r[1] for r in PLAN.legacy_rows(self.root, '04-Graphs/09-x.hpp')], ['k'], 'rows 7 and 9')
        self.assertEqual([r[1] for r in PLAN.legacy_rows(self.root, '04-Graphs/011-x.hpp')], [], 'row 11 is not row 1')
        with (g / '97-Legacy/00-index.md').open('a') as f:
            f.write('| [04-named.cpp](04-named.cpp) | m | Informs row 12 (`012-all_pairs_path.hpp`). |\n')
        self.assertEqual([r[1] for r in PLAN.legacy_rows(self.root, '04-Graphs/13-all_pairs_path.hpp')], ['m'], 'a whole stem')
        self.assertEqual([r[1] for r in PLAN.legacy_rows(self.root, '04-Graphs/05-pairs_path.hpp')], [], 'a part of a stem is another header')

    def test_syn_doctor_cross_checks(self):
        """Each message of doctor's cross-check of rows, files, packages, testers and notes, on DS01's row and SUP20, from a
        state that raises none of them."""
        self.tools()
        ds, tester = self.root / '02-Data Structures', self.root / '96-Local Testing/02-Data Structures/001-dsu_tester.py'
        header, name = ds / '001-dsu.hpp', '001-dsu.hpp'
        tester.parent.mkdir(parents=True)

        def said(status, package='in-progress', file=True, test=True, core=False):
            self.dsu_row(status)
            header.write_text('#pragma once\n') if file else header.unlink(missing_ok=True)
            tester.write_text('x\n') if test else tester.unlink(missing_ok=True)
            self.edit('DS01', status=package, note='n')
            out = self.run_py(self.cli, 'doctor', cwd=self.root, role='maintainer').stdout.split('\n## ')
            return [l[2:] for part in out if part.startswith('DS01 (02-Data Structures)\n') for l in part.split('\n')[1:] if l.startswith('- ')]
        run = self.root / '96-Local Testing/01-run.py'
        listed = run.read_text()
        self.assertIn("'02-Data Structures'", listed, 'its testers run in quick mode by folder')
        self.assertEqual(said('verified; [e](x)'), [])
        self.assertEqual(said('planned', 'planned', file=False, test=False), [])
        for args, want in (((('planned',), {}), f'{name}: file exists but row is planned; set existing-unverified or partial'),
                           ((('partial; [e](x)',), {'file': False}), f'{name}: row is partial but the file is missing'),
                           ((('verified; [e](x)', 'planned'), {}), f'{name}: row verified but package DS01 is planned; finish the package or downgrade the row'),
                           ((('existing-unverified', 'verified'), {}), f'{name}: package verified but row is existing-unverified'),
                           ((('partial; [e](x)', 'verified'), {}), f'{name}: partial row inside a verified package; operations still missing (see missing:)'),
                           ((('verified; [e](x)',), {'test': False}), f'{name}: verified without a tester under 96-Local Testing/02-Data Structures/'),
                           ((('verified',), {}), f'{name}: verified row has no evidence link')):
            self.assertEqual(said(*args[0], **args[1]), [want], args)
        run.write_text(listed.replace("'02-Data Structures'", "'02-Elsewhere'"))
        self.assertEqual(said('verified; [e](x)'), ['001-dsu_tester.py: tester not registered for quick mode in 96-Local Testing/01-run.py'])
        run.write_text(listed.replace("'02-Data Structures'", "'02-Elsewhere'").replace('QUICK = {', "QUICK = {'001-dsu_tester.py', ", 1))
        self.assertEqual(said('verified; [e](x)'), [], 'registered by name')
        run.write_text(listed)
        note = lambda: 'in-progress without a handoff note; add one with plan.py set --note' in self.run_py(
            self.cli, 'doctor', cwd=self.root, role='maintainer').stdout.split('## SUP20\n')[-1].split('\n\n')[0]
        self.assertTrue(note())
        self.edit('SUP20', note='state')
        self.assertFalse(note())
        self.edit('SUP20', evidence=['notes/none.md'])
        self.assertIn('- evidence path missing: notes/none.md', self.run_py(self.cli, 'doctor', cwd=self.root, role='maintainer').stdout.split('\n'))
        self.edit('SUP20', evidence=7)
        r = self.run_py(self.cli, 'doctor', '--fix', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, r.stderr, r.stdout.split('\n')[1:3]), (2, '', ['## plan', '- Bad fields: SUP20: evidence (texts, label and command one '
                         'non-empty line; evidence, prerequisites, support_targets, targets, tiers lists of distinct texts)']))

    def test_syn_process_batch(self):
        """waiting's `process batch due` line (01-principles.md, Rule freeze) for the maintainer once ten packages have an
        `<id>: ... — verified` commit on master since .claude/reflect/last.json; packages count once, other subjects and
        commits before the record not; nothing without the record or for a contributor."""
        self.prs([])
        due = lambda role='maintainer': [l for l in self.waiting_lines(role) if 'process batch due' in l]
        commit = lambda subject: git(self.root, 'commit', '-q', '--allow-empty', '-m', subject)
        t = datetime.datetime.now().timestamp() - 5
        for subject in ('DS91: before — verified', 'DS92: old — verified'):
            git(self.root, 'commit', '-q', '--allow-empty', '-m', subject, env=ISOLATED | {'GIT_COMMITTER_DATE': f'@{int(t) - 3600}'})
        self.assertEqual(due(), [], 'no /reflect record')
        reflect = self.root / '.claude/reflect/last.json'
        reflect.parent.mkdir(parents=True)
        reflect.write_text(json.dumps({'time': t}))
        for k in range(8):
            commit(f'GR{10 + k}: label — verified')
        commit('SUP31: a support package — verified')
        for subject in ('GR10: again — verified', 'GR18: x — partial', 'GR19: x — verified again', 'gr20: lower case — verified', 'GR21 — verified'):
            commit(subject)
        self.assertEqual(due(), [], 'nine packages')
        commit('MA05: L — verified')
        day = datetime.date.fromtimestamp(t).isoformat()
        self.assertEqual(due(), [f'- process batch due: 10 packages verified on master since /reflect last ran ({day}): /reflect, then /tidy '
                                 '(01-principles.md, Rule freeze)'])
        self.assertEqual(due('contributor'), [])

    def waiting_lines(self, role):
        with self.environ(role):
            return PLAN.waiting(self.root).split('\n')

    def test_syn_waiting(self):
        def wpr(n, branch, author, draft=False, heads=None, review=''):
            return pr(n, branch, author, draft) | {'title': 'T' + str(n), 'reviewDecision': review,
                                                   'commits': [{'messageHeadline': h} for h in heads or []]}
        waiting = self.waiting_lines
        self.prs([])
        self.assertEqual(waiting('maintainer'), ['Role: maintainer', 'Waiting on you: nothing'])
        bare = self.tmp / 'remote.git'
        git(self.tmp, 'init', '-q', '--bare', str(bare))
        git(self.root, 'remote', 'add', 'origin', str(bare))
        git(self.root, 'push', '-q', '-u', 'origin', 'master')
        git(self.root, 'commit', '-q', '--allow-empty', '-m', 'local')
        (self.root / '.claude/finish').mkdir(parents=True)
        (self.root / '.claude/finish/SUP18.txt').write_text('a | d | f:1 | g | s | ask\nb | d | f:2 | g | s | fixed\nc | d | f:3 | g | s | Ask the user\n'
                                                            'd | d | f:4 | g | s | unseen\ne | d | f:5 | g | s | alone\n')
        (self.root / '.claude/finish/ST01.txt').write_text('a | d | f:1 | g | s | answered\n')
        (self.root / '.claude/merge-pr').mkdir()
        (self.tmp / 'wt5').mkdir()
        (self.root / '.claude/merge-pr/5.json').write_text(json.dumps({'worktree': str(self.tmp / 'wt5')}))
        (self.root / '.claude/merge-pr/9.json').write_text(json.dumps({'worktree': str(self.tmp / 'gone')}))
        (self.root / '.claude/merge-pr/10.json').write_text('[1]')
        self.prs([wpr(4, 'SUP18-matt', 'matt', True, ['SUP18: claim', 'SUP18: b — verified']), wpr(5, 'DS01-matt', 'matt', heads=[]),
                  wpr(6, 'GR01-carol', 'carol', review='CHANGES_REQUESTED'), wpr(7, 'feature/x', 'dan'), wpr(3, 'MA01-erin', 'erin', True),
                  wpr(2, 'C07-FU261126-zed', 'zed')])
        self.assertEqual(waiting('maintainer'), [
            'Role: maintainer', 'Waiting on you:', '- push: master is 1 commit(s) ahead of origin/master', '- `/merge-pr 2`: #2 C07 (FU261126) by @zed',
            '- `/merge-pr 5`: #5 DS01 by @matt', '- `/merge-pr 7`: #7 "T7" by @dan', '- answer: `/finish SUP18` has 2 open question(s)',
            '- review: `/finish SUP18` has 1 decision(s) made while you were away (`gaps.py --decided SUP18`)',
            f'- `/merge-pr 5`: checked out at {self.tmp / "wt5"}; land or drop it', 'Waiting on others:', '- #3 MA01 by @erin: draft',
            '- #4 SUP18 by @matt: draft', '- #6 GR01 by @carol: changes requested'])
        self.calls()
        git(self.root, 'checkout', '-q', '-b', 'SUP19-alice')
        shutil.rmtree(self.root / '.claude')
        self.prs([wpr(8, 'SUP19-alice', 'alice', True, ['SUP19: claim', 'SUP19: c — verified']), wpr(9, 'DS02-alice', 'alice', True, []),
                  wpr(12, 'DS02-alice', 'alice', True, ['DS02: label — verified']), wpr(10, 'MA01-Alice', 'Alice', review='CHANGES_REQUESTED'),
                  wpr(11, 'C08-alice', 'alice'), wpr(5, 'DS01-bob', 'bob'), wpr(13, 'feature/y', 'alice', True),
                  wpr(14, 'ST01-FU261126-alice', 'alice', True, ['ST01: claim FU261126']),
                  wpr(15, 'gr01-FU261126-alice', 'alice', True, ['GR01: LGR01 — verified']),
                  wpr(16, 'DS02-alice', 'alice', True, ['DS02: x — verified again', 'ds02: y — verified', 'DS02 — verified']),
                  wpr(17, 'SUP19-alice', 'alice', True, ['SUP18: x — verified'])])
        self.assertEqual(waiting('contributor'), [
            'Role: contributor', 'Waiting on you:', '- push: SUP19-alice has no upstream yet', '- `gh pr ready 8`: #8 SUP19, verified',
            '- `/package DS02`: #9 DS02', '- #10 MA01: changes requested; address the review', '- `gh pr ready 12`: #12 DS02, verified',
            '- #13 "T13": draft', '- `/package ST01`: #14 ST01 (FU261126)', '- `gh pr ready 15`: #15 GR01 (FU261126), verified',
            '- `/package DS02`: #16 DS02', '- `/package SUP19`: #17 SUP19', 'Waiting on others:', "- #11 C08: waiting for the maintainer's /merge-pr"])
        self.assertEqual(self.calls(), [['pr', 'list', '--repo', REPO, '--state', 'open', '--limit', '30', '--json',
                                         'number,title,headRefName,isDraft,author,reviewDecision,commits'], ['api', 'user', '--jq', '.login']])
        self.prs([wpr(n, f'feature/{n}', 'zed') for n in range(PLAN.PR_PAGE)])
        self.assertEqual(waiting('contributor')[-2:], ['Waiting on others:', '- only the newest 30 open pull requests are listed'])
        self.gh_set('prs', out='not json')
        self.assertEqual(waiting('maintainer')[2:], ['- push: SUP19-alice has no upstream yet', '- pull requests: SKIP (gh pr list printed no JSON)'])
        # Valid JSON of another shape, a bad pull request among good ones included, is a SKIP (regression: a TypeError).
        good = wpr(1, 'SUP19-alice', 'alice', heads=['x'])
        for bad in ([{'message': 'rate limited'}], {'message': 'rate limited'}, 1, None, [good, {**good, 'title': None}], [good, {**good, 'author': {}}],
                    [good, {**good, 'commits': {}}], [good, {**good, 'commits': ['x']}], [good, {**good, 'commits': [{'messageHeadline': 1}]}],
                    [good, {**good, 'reviewDecision': 0}], *([good, {k: v for k, v in good.items() if k != f}] for f in good)):
            self.gh_set('prs', out=json.dumps(bad))
            for role in ('maintainer', 'contributor'):
                self.assertEqual(waiting(role)[-1], '- pull requests: SKIP (gh pr list printed JSON of another shape)', bad)
        with self.environ('maintainer', gh=False):
            self.assertEqual(PLAN.waiting(self.root).split('\n')[3:], ['- pull requests: SKIP (gh not installed)'])
        git(self.root, 'checkout', '-q', '-b', 'topic')
        self.prs([])
        self.assertEqual(waiting('maintainer'), ['Role: maintainer', 'Waiting on you: nothing'], 'no upstream on a branch that claims nothing')
        git(self.root, 'checkout', '-q', 'SUP19-alice')
        r = self.run_py(self.cli, 'waiting', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, r.stdout), (0, 'Role: maintainer\nWaiting on you:\n- push: SUP19-alice has no upstream yet\n'), r.stderr)

    def test_syn_waiting_worktrees(self):
        """Regression (SUP37): waiting read only its own checkout's ledgers, so an open question of a /finish in a linked
        worktree was `nothing` in the main checkout; every checkout of the clone counts, whichever asks, a deleted one's
        listing harmless."""
        wt, gone = self.tmp / 'wts/w', self.tmp / 'wts/gone'
        for t in (wt, gone):
            git(self.root, 'worktree', 'add', '-q', '--detach', str(t), 'master')
        shutil.rmtree(gone)
        git(self.root, 'checkout', '-q', '-b', 'topic')
        self.prs([])
        for t, key, state in ((self.root, 'SUP18', 'ask'), (wt, 'DS01', 'ask'), (wt, 'DS02', 'unseen'), (wt, 'C07', 'fixed')):
            (t / '.claude/finish').mkdir(parents=True, exist_ok=True)
            (t / f'.claude/finish/{key}.txt').write_text(f'a | d | f:1 | g | s | {state}\n')
        (self.root / '.claude/merge-pr').mkdir()
        (self.root / '.claude/merge-pr/5.json').write_text(json.dumps({'worktree': str(wt)}))
        for here in (self.root, wt):
            at = lambda t: '' if t == here else f' in {t}'
            with self.environ('maintainer'):
                self.assertEqual(PLAN.waiting(here).split('\n')[2:], [
                    f'- answer: `/finish SUP18` has 1 open question(s){at(self.root)}', f'- answer: `/finish DS01` has 1 open question(s){at(wt)}',
                    f'- review: `/finish DS02` has 1 decision(s) made while you were away (`gaps.py --decided DS02`){at(wt)}',
                    f'- `/merge-pr 5`: checked out at {wt}; land or drop it'], here)

    def test_syn_sweeps(self):
        core = self.root / '01-Core'
        (core / 'Docs').mkdir(parents=True)
        row = lambda n, ops, status: f'| `{n}.hpp` | yes | {ops} | {status}; [{n}.md](Docs/{n}.md) |\n'
        (core / '00-index.md').write_text('# 01 Core — inventory\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n' + row('03-a', 'A: f, g', 'verified')
                                          + row('04-b', 'B: h', 'verified') + row('05-c', 'C: k', 'verified') + row('06-cmini', 'CMini: k', 'verified')
                                          + row('07-d', 'D: m', 'partial') + row('08-e', 'E: q', 'verified') + row('01-template', 'aliases', 'verified'))
        head = '## Benchmarks\n\n### Optimization Candidates\n\nText.\n\n| Operation | Candidate | Verdict | Evidence |\n|---|---|---|---|\n'
        (core / 'Docs/03-a.md').write_text(head + '| `f`, `g` | select | adopted | GCC 15: 0.91 |\n| `g` | simd | rejected | argument: outside the ISA set |\n| `f` | — | none found: one add | read the code |\n| `g` | lazy table | follow-up | plan.py follow-up C01: a lazy table |\n\n## Next\n\n| x | y |\n')
        (core / 'Docs/04-b.md').write_text('## Benchmarks\n')
        (core / 'Docs/05-c.md').write_text(head + '| `k` | table | maybe | 1.0 |\n| `k` | chain | rejected | |\n| `k` | asm | rejected: Deferred | x |\n| `k`, `operator\\|=` | fold | rejected | 1.2 |\n')
        (core / 'Docs/06-cmini.md').write_text('mini\n')
        (core / 'Docs/08-e.md').write_text('### Optimization Candidates\n\nNo table.\n')
        pending, faults, named = PLAN.sweeps(self.root)
        self.assertEqual(pending, ['01-Core/04-b.hpp'], 'a mini, a partial row and the template are not pending')
        self.assertEqual(named, {'01-Core/03-a.hpp': {'f', 'g'}, '01-Core/05-c.hpp': {'k', 'operator|='}}, 'a pipe a cell escapes is the pipe')
        where = 'Optimization Candidates (05-testing.md, Benchmarks): 01-Core/'
        self.assertEqual([f[len(where):].split(':')[0] + ':' + f[len(where):].split(': ')[1].split(' ')[0] for f in faults],
                         ['05-c.hpp:row', '05-c.hpp:row', '05-c.hpp:undecided', '05-c.hpp:verdict', '08-e.hpp:no'], faults)
        self.assertTrue(all(f.startswith(where) for f in faults))
        self.prs([])
        with self.environ('maintainer'):
            self.assertEqual(PLAN.waiting(self.root).split('\n'), [
                'Role: maintainer', 'Waiting on you:', '- optimization sweep pending (05-testing.md, Benchmarks): 01-Core/04-b.hpp',
                '- decide whether each gets a mini, recording `No mini (user decision <date>)` in its evidence otherwise (03-cpp.md, Headers): '
                '01-Core/03-a.hpp, 01-Core/04-b.hpp, 01-Core/07-d.hpp, 01-Core/08-e.hpp'])
        with self.environ('contributor'):
            self.assertEqual(PLAN.waiting(self.root).split('\n'), ['Role: contributor', 'Waiting on you: nothing'])

    def test_syn_minis_and_unconfirmed(self):
        """waiting's maintainer lists (03-cpp.md, Headers; 05-testing.md, Benchmarks): the Core full types without a mini
        whose evidence has no `No mini (user decision <date>)` line (template, debug, Debug Lite and minis are not full
        types), and the Optimization Candidates rows of Core full evidence that say judge-unverified (outside the table,
        after its section or in a mini's evidence they do not count)."""
        core = self.root / '01-Core'
        (core / 'Docs').mkdir(parents=True)
        names = ('01-template', '02-debug', '02-debug_lite', '03-barrett', '07-modint', '08-modintmini', '09-infint', '11-rational',
                 '13-matrix', '14-matrixmini', '23-fastio')
        (core / '00-index.md').write_text('# 01 Core — inventory\n\n| Header | Basic | Operations | Status |\n|---|---|---|---|\n'
                                          + ''.join(f'| `{n}.hpp` | yes | x | planned |\n' for n in names))
        table = '## Benchmarks\n\n### Optimization Candidates\n\n| Operation | Candidate | Verdict | Evidence |\n|---|---|---|---|\n'
        docs = {'03-barrett': 'No mini yet; it is small.\n', '09-infint': '## Contracts\n\nNo mini (user decision 2026-12-12): the arena.\n',
                '11-rational': 'Rational has no mini, user decision 2026-11-30.\n',
                '07-modint': table + '| `pow` | aligned table | adopted | GCC 15: 0.9; judge-unverified |\n| `inv` | huge pages | adopted | GCC 15: 0.8 |\n'
                                     '\n## History\n\n- 2026-12-01: judge-unverified mentioned outside the table\n',
                '08-modintmini': table + '| `pow` | mini table | adopted | GCC 15: 0.9; judge-unverified |\n',
                '13-matrix': table + '| `mul` | page size | adopted | judge-unverified |\n\n### Optimality Gap\n\n| `mul` | after | x | judge-unverified |\n'}
        for n, text in docs.items():
            (core / 'Docs' / f'{n}.md').write_text(text)
        lone = ['01-Core/03-barrett.hpp', '01-Core/23-fastio.hpp']
        gains = ['01-Core/Docs/07-modint.md: aligned table', '01-Core/Docs/13-matrix.md: page size']
        self.assertEqual((PLAN.without_mini(self.root), PLAN.unconfirmed(self.root)), (lone, gains))
        self.prs([])
        with self.environ('maintainer'):
            self.assertEqual(PLAN.waiting(self.root).split('\n'), [
                'Role: maintainer', 'Waiting on you:',
                '- decide whether each gets a mini, recording `No mini (user decision <date>)` in its evidence otherwise (03-cpp.md, Headers): '
                + ', '.join(lone), '- submit to a judge to confirm (05-testing.md, Benchmarks; judge-unverified): ' + '; '.join(gains)])
        with self.environ('contributor'):
            self.assertEqual(PLAN.waiting(self.root).split('\n'), ['Role: contributor', 'Waiting on you: nothing'])
        plan = self.root / '00-Guidelines/13-Plan'
        plan.mkdir(parents=True, exist_ok=True)
        (plan / 'packages.json').write_text(json.dumps({'packages': [
            {'folder': '01-Core', 'label': '01-Core — fastiomini'}, {'folder': 'support', 'label': 'barrettmini notes'}]}))
        self.assertEqual(PLAN.without_mini(self.root), ['01-Core/03-barrett.hpp'],
                         'a Core entry names a mini by its label; a support entry does not')
        (core / 'Docs/03-barrett.md').write_text('no MINI (User Decision 2026-12-14)\n')
        self.assertEqual(PLAN.without_mini(self.root), [], 'the line in any case')
        (plan / 'packages.json').unlink()
        (core / '00-index.md').write_text((core / '00-index.md').read_text() + '| `24-fastiomini.hpp` | yes | x | planned |\n')
        self.assertEqual(PLAN.without_mini(self.root), [], 'a mini row added')

    def test_syn_topic_index(self):
        """render writes the topic block of the root 00-index.md: each topic once, sorted, with the folders holding its
        rows linked to its section and counted, the text around the markers kept; inventories() reads each row's tier from
        its Tier cell and its topic from the section; check reports a stale block and doctor --fix re-renders it."""
        self.tools()
        head = '| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
        for f in ('07-Strings', '02-Data Structures'):
            (self.root / f).mkdir(exist_ok=True)
        (self.root / '07-Strings/00-index.md').write_text(
            '# 07\n\n## Tries\n\n' + head + '| `01-s.hpp` | Basic | s | planned |\n| `02-t.hpp` | Esoteric | t | planned |\n'
            '\n## Half-Planes, and Hulls\n\n' + head + '| `03-u.hpp` | Advanced | u | planned |\n')
        (self.root / '02-Data Structures/00-index.md').write_text('# 02\n\n## Tries\n\n' + head + '| `001-dsu.hpp` | Basic | DSU | planned |\n')
        (self.root / '00-index.md').write_text('# Root\n\nBefore.\n\n<!-- topics:begin -->\nold\n<!-- topics:end -->\n\nAfter.\n')
        self.assertEqual(PLAN.inventories(self.root, topics=True), {'02-Data Structures/001-dsu.hpp': 'Tries',
                         '07-Strings/01-s.hpp': 'Tries', '07-Strings/02-t.hpp': 'Tries', '07-Strings/03-u.hpp': 'Half-Planes, and Hulls'})
        self.assertEqual({t: tier for t, (_, tier) in PLAN.inventories(self.root).items() if t.startswith('07')},
                         {'07-Strings/01-s.hpp': 'Basic', '07-Strings/02-t.hpp': 'Esoteric', '07-Strings/03-u.hpp': 'Advanced'})
        stale = lambda: [e for e in PLAN.check(self.root) if 'topic block' in e]
        self.assertEqual(stale(), ['00-index.md topic block out of sync; run plan.py render'])
        self.assertEqual(self.run_py(self.cli, 'render', cwd=self.root, role='maintainer').returncode, 0)
        self.assertEqual((self.root / '00-index.md').read_text(), '# Root\n\nBefore.\n\n<!-- topics:begin -->\n\n| Topic | Rows |\n|---|---|\n'
                         '| Half-Planes, and Hulls | [07 Strings](<07-Strings/00-index.md#half-planes-and-hulls>) 1 |\n'
                         '| Tries | [02 Data Structures](<02-Data Structures/00-index.md#tries>) 1, [07 Strings](<07-Strings/00-index.md#tries>) 2 |\n'
                         '\n<!-- topics:end -->\n\nAfter.\n')
        self.assertEqual(stale(), [])
        (self.root / '07-Strings/00-index.md').write_text((self.root / '07-Strings/00-index.md').read_text().replace('## Tries', '## Prefix Trees'))
        self.assertEqual(stale(), ['00-index.md topic block out of sync; run plan.py render'])
        self.run_py(self.cli, 'doctor', '--fix', cwd=self.root, role='maintainer')
        self.assertEqual(stale(), [])
        self.assertIn('| Prefix Trees | [07 Strings](<07-Strings/00-index.md#prefix-trees>) 2 |', (self.root / '00-index.md').read_text())
        index = self.root / '07-Strings/00-index.md'  # a row above the first topic: the validator's error, no crash here
        index.write_text(index.read_text().replace('# 07\n\n', '# 07\n\n' + head + '| `04-v.hpp` | Basic | v | planned |\n\n'))
        self.assertEqual(PLAN.inventories(self.root, topics=True)['07-Strings/04-v.hpp'], None)
        self.assertEqual(PLAN.topic_index(self.root), (self.root / '00-index.md').read_text())

    def test_syn_add(self):
        """plan.py add: the next id of the folder's prefix past live and retired ids, tiers from the inventory, the prerequisites given and those the
        targets' includes imply, placed after --after or else after the last entry of its track, after its prerequisites
        in any case, at the end of the plan for an empty track; refusals change nothing."""
        self.tools()
        s = self.root / '07-Strings'
        s.mkdir()
        (s / '00-index.md').write_text('# 07 Strings — Inventory\n\n## Basic\n\n| Header | Tier | Operations | Status |\n|---|---|---|---|\n'
                                       '| `01-s.hpp` | Basic | s | planned |\n| `02-t.hpp` | Basic | t | planned |\n\n## Advanced\n\n| Header | Tier | Operations | Status |\n'
                                       '|---|---|---|---|\n| `03-u.hpp` | Advanced | u | planned |\n')
        (s / '02-t.hpp').write_text('#pragma once\n#include "../02-Data Structures/001-dsu.hpp"\n#include "01-s.hpp"\n')
        cli = lambda *a: self.run_py(self.cli, 'add', *a, cwd=self.root, role='maintainer')
        before = self.manifest.read_text()
        for args, why in ((('nonsense', 'x', '--size', 'S'), 'Folder one of'), (('support', 'x', '--size', 'XXL'), 'Folder one of'),
                          (('support', 'x', '--size', 'S', '--model', 'gpt'), 'Folder one of'),
                          (('support', 'x', '--size', 'S', '--after', 'NOPE01'), 'Folder one of'),
                          (('07-Strings', 'x', '--size', 'S', '--targets', '07-Strings/01-s.hpp'), 'no package owns'),
                          (('07-Strings', 'x', '--size', 'S', '--targets', '07-Strings/02-t.hpp', '07-Strings/02-t.hpp'), 'each once'),
                          (('support', 'a\nb', '--size', 'S'), 'one non-empty line'), (('support', ' ', '--size', 'S'), 'one non-empty line'),
                          (('support', 'x', '--size', 'S', '--command', ''), 'one non-empty line'),
                          (('07-Strings', 'x', '--size', 'S', '--targets', '07-Strings/09-none.hpp'), 'Targets must be inventory rows'),
                          (('02-Data Structures', 'x', '--size', 'S', '--targets', '07-Strings/03-u.hpp'), "rows of the package's folder"),
                          (('07-Strings', 'x', '--size', 'S', '--targets', '07-Strings/02-t.hpp', '--command', '/x'), 'a step owns none'),
                          (('support', 'x', '--size', 'S', '--prerequisites', 'NOPE01'), 'prerequisites must exist'),
                          *((('support', 'x', '--size', 'S', '--support-targets', '07-Strings/01-s.hpp', t), f"Bad target ['{t}']") for t in BAD_TARGETS)):
            r = cli(*args)
            self.assertEqual((r.returncode, why in r.stderr), (1, True), (args, r.stderr))
            self.assertEqual(self.manifest.read_text(), before, args)
        r = self.run_py(self.cli, 'add', 'support', 'x', cwd=self.root, role='maintainer')
        self.assertEqual(r.returncode, 2, '--size is required')
        m = json.loads(self.manifest.read_text())
        self.manifest.write_text(json.dumps({**m, 'retired': ['SUP22', 'SUP23']}, indent=2) + '\n')  # deleted ids are never reused
        steps = [(('07-Strings', 'new strings', '--size', 'M', '--targets', '07-Strings/02-t.hpp'), 'ST02', 'MA01'),
                 (('research', 'survey', '--size', 'S', '--prerequisites', 'ST02'), 'RE01', 'ST02'),
                 (('01-Core', 'core step', '--size', 'S', '--model', 'fable', '--command', '/speed-sweep C08 verify'), 'C09', 'C08'),
                 (('05-Mathematics', 'math', '--size', 'L', '--after', 'SUP17'), 'MA02', 'SUP17'),
                 (('05-Mathematics', 'math two', '--size', 'XL', '--after', 'SUP17', '--prerequisites', 'DS02', 'DS02', '--focus', 'F'), 'MA03', 'DS02'),
                 (('07-Strings', 'more strings', '--size', 'S', '--targets', '07-Strings/03-u.hpp'), 'ST03', 'ST02'),
                 (('support', 'tool', '--size', 'S'), 'SUP24', 'SUP21')]
        for k, (args, pid, after) in enumerate(steps, 1):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stdout), (0, f'Added {pid}\nRendered 01-prompts.md ({12 + k} entries) and the topic index of 00-index.md\n'), (args, r.stderr))
            order = self.order()
            self.assertEqual(order[order.index(pid) - 1], after, (args, order))
        self.assertEqual(self.order(), ['ST01', 'SUP17', 'MA02', 'SUP18', 'SUP19', 'C07', 'C08', 'C09', 'DS01', 'DS02', 'MA03', 'GR01', 'MA01',
                                        'ST02', 'ST03', 'RE01', 'SUP20', 'SUP21', 'SUP24'])
        got = {p['id']: p for p in json.loads(self.manifest.read_text())['packages']}
        self.assertEqual(got['ST02'], entry('ST02', '07-Strings', targets=['07-Strings/02-t.hpp'], prerequisites=['DS01', 'ST01']) | {
            'label': 'new strings', 'focus': 'new strings'}, 'include-derived prerequisites, sorted, its own folder too')
        self.assertEqual(got['ST03']['tiers'], ['Advanced'])
        self.assertEqual(got['C09'], entry('C09', '01-Core', model='fable', size='S') | {'label': 'core step', 'focus': 'core step',
                                                                                          'command': '/speed-sweep C08 verify'})
        self.assertEqual((got['MA03']['focus'], got['MA03']['size'], got['MA03']['prerequisites']), ('F', 'XL', ['DS02']))
        self.assertEqual(got['RE01']['prerequisites'], ['ST02'])
        check = [l for l in self.run_py(self.cli, 'check', cwd=self.root, role='maintainer').stdout.splitlines()
                 if l.startswith(('Bad', 'Duplicate', 'Prerequisite after', 'A step owns', 'Unknown/self', '01-prompts.md'))]
        self.assertEqual(check, [], 'the added entries pass check')
        self.assertIn('- [ ] **C09** (fable, S): core step: `/speed-sweep C08 verify`.', (self.root / '01-prompts.md').read_text())

    def test_syn_move(self):
        """plan.py move <id> --before/--after <id>: every other entry keeps its order; refused, changing nothing, when an
        open package would come before an open prerequisite; allowed when one of the two is verified."""
        self.tools()
        cli = lambda *a: self.run_py(self.cli, 'move', *a, cwd=self.root, role='maintainer')
        moved = lambda order, x, anchor, after: (lambda rest: rest[:rest.index(anchor) + after] + [x] + rest[rest.index(anchor) + after:])(
            [i for i in order if i != x])
        order = list(SYN_ORDER)
        for args in (('SUP20', '--before', 'ST01'), ('SUP20', '--after', 'SUP21'), ('C08', '--before', 'C07'), ('ST01', '--after', 'MA01'),
                     ('SUP18', '--before', 'SUP17'), ('SUP21', '--after', 'C07')):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stdout), (0, 'Rendered 01-prompts.md (12 entries) and the topic index of 00-index.md\n'), (args, r.stderr))
            order = moved(order, args[0], args[2], args[1] == '--after')
            self.assertEqual(self.order(), order, args)
        self.assertEqual(order, ['SUP18', 'SUP17', 'SUP19', 'C08', 'C07', 'SUP21', 'DS01', 'DS02', 'GR01', 'MA01', 'ST01', 'SUP20'], 'by hand from SYN_ORDER')
        for args, bad in ((('GR01', '--before', 'DS01'), 'GR01 -> DS01'), (('DS01', '--after', 'GR01'), 'GR01 -> DS01'),
                          (('SUP19', '--before', 'SUP18'), 'SUP19 -> SUP18'), (('SUP21', '--before', 'C07'), 'SUP21 -> C07')):
            before = self.manifest.read_bytes()
            r = cli(*args)
            self.assertEqual((r.returncode, r.stderr), (1, f'Not moved:\n  Prerequisite after its package: {bad} (plan.py move)\n'), args)
            self.assertEqual(self.manifest.read_bytes(), before, args)
        # Regression (SUP37): move read the refusal from check, which stops before the order at a field error or bad target.
        for fields in ({'support_targets': ['.claude/hooks/shell.py']}, {'extra': 1}):
            self.edit('SUP21', **fields)
            r = cli('SUP19', '--before', 'SUP18')
            self.assertEqual((r.returncode, r.stderr), (1, 'Not moved:\n  Prerequisite after its package: SUP19 -> SUP18 (plan.py move)\n'), fields)
            self.edit('SUP21', support_targets=[], extra=None)
        self.assertEqual(self.order(), order)
        # Regression (SUP37): with two entries late, each repair was refused for the other one, and so was any unrelated move.
        data = json.loads(self.manifest.read_text())
        pk = {p['id']: p for p in data['packages']}
        late = [i for i in order if i not in ('SUP18', 'DS01')]
        self.manifest.write_text(json.dumps({**data, 'packages': [pk[i] for i in [*late, 'SUP18', 'DS01']]}))
        self.assertEqual((cli('SUP20', '--before', 'ST01').returncode, cli('SUP18', '--before', 'SUP19').returncode), (0, 0))
        r = cli('SUP21', '--before', 'C07')
        self.assertEqual((r.returncode, r.stderr), (1, 'Not moved:\n  Prerequisite after its package: SUP21 -> C07 (plan.py move)\n'), 'only what the move breaks')
        self.assertEqual(cli('DS01', '--before', 'GR01').returncode, 0)
        self.assertEqual([p['id'] for p in PLAN.load(self.root)['packages'] if p['id'] in ('SUP18', 'SUP19', 'DS01', 'GR01')], ['SUP18', 'SUP19', 'DS01', 'GR01'])
        self.manifest.write_text(json.dumps(data))
        for args in (('NOPE01', '--before', 'C07'), ('C07', '--before', 'NOPE01'), ('C07', '--before', 'C07'), ('C07',),
                     ('C07', '--before', 'C08', '--after', 'C08')):
            r = cli(*args)
            self.assertEqual((r.returncode, r.stderr), (1, 'Give a known id and exactly one of --before or --after another known id\n'), args)
        self.edit('DS01', status='verified')
        order = self.order()
        self.assertEqual(cli('GR01', '--before', 'DS01').returncode, 0, 'a verified prerequisite may come later')
        self.assertEqual(self.order(), moved(order, 'GR01', 'DS01', False))

    IMPACT_FILES = {'07-Strings/a.hpp': 'zork', '04-Graphs/b.hpp': 'graue', '08-Python/001-x.py': 'zork', '96-Local Testing/t.py': 'zork',
                    '09-Contest Testing/c.py': 'zork', '97-Online Testing/o.cpp': 'zork', '98-Team Notebook/n.tex': 'zork',
                    '99-Workspace/template.cpp': 'zork', '00-Guidelines/13-Plan/Docs/x.md': 'zork', '00-Guidelines/05-testing.md': 'zork',
                    '.claude/skills/x/SKILL.md': 'zork', '.github/workflows/c.yml': 'zork', '95-Resources/00-index.md': 'zork',
                    'CLAUDE.md': 'zork', 'AGENTS.md': 'zork', 'LICENSE': 'zork', 'notes.txt': 'nothing', 'cache/big.txt': 'zork',
                    '.gitignore': '.claude/finish/\n.claude/pause/\ncache/\n'}
    AREAS = ['folders 01–07', '08-Python', '96-Local Testing', '09-Contest Testing', '97-Online Testing', '98-Team Notebook and the site',
             '99-Workspace', 'the plan', 'guides and sweep ledgers', '.claude', '.github', '95-Resources', 'root documents', 'work in flight',
             'every other tracked file']

    def impact(self, terms, gh=True, flight=True, files=None):
        """PLAN.impact on the synthetic tree (rg on PATH, stdin closed): {area: (names in backticks, cell)}."""
        for d in (self.bin, self.nogh):
            if not (d / 'rg').exists():
                (d / 'rg').symlink_to(shutil.which('rg'))
        for f, text in (files or self.IMPACT_FILES).items():
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text(text + '\n')
        if flight:
            for f, text in (('.claude/finish/K.txt', 'zork'), ('.claude/finish/L.txt', 'other'), ('.claude/pause/h.md', 'a zork')):
                (self.root / f).parent.mkdir(parents=True, exist_ok=True)
                (self.root / f).write_text(text + '\n')
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '--allow-empty', '-m', 'tree')
        closed = lambda *a, **k: REAL_SUBPROCESS_RUN(*a, **({} if 'input' in k else {'stdin': subprocess.DEVNULL}) | k)  # stdin closed unless the call sets it
        with self.environ('maintainer', gh=gh), patch.object(PLAN.subprocess, 'run', closed):
            text = PLAN.impact(self.root, terms)
        lines = text.split('\n')
        self.assertEqual(lines[:4], [f'Impact search for {", ".join(terms)}: mark each area changed (its files, or the package that will change '
                                     'them) or unchanged.', '', '| Area | Files matching |', '|---|---|'])
        rows = {}
        for l in lines[4:]:
            area, cell = l[2:-2].split(' | ', 1)
            rows[area] = (re.findall(r'`([^`]*)`', cell), cell)
        self.assertEqual(list(rows), self.AREAS)
        return rows

    def test_syn_impact(self):
        """plan.py impact (01-principles.md, Scope Discipline, Impact): the files git does not ignore matching any term,
        one row per area; then the work in flight: /finish ledgers, /pause handoffs, a linked worktree's own ledgers and
        its changes since it left master (untracked files included, a change only master made not), and open pull requests
        whose diff adds or removes a match, all in ripgrep syntax; a gh SKIP noted; rg missing refused."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        wt = self.tmp / 'wts/w1'
        self.prs([{'number': 7}, {'number': 4}, {'number': 6}])
        self.gh_set('diff4', out=DIFF_HEAD + '+zork here\n')
        self.gh_set('diff6', out=DIFF_HEAD.replace('/x', '/zork') + ' zork context\n+other\n' + DIFF_HEAD.replace('/x', '/graue') + ' y\n')
        self.gh_set('diff7', out=DIFF_HEAD + '--- old graue\n')
        files = dict(self.IMPACT_FILES)
        for f, text in files.items():
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text(text + '\n')
        (self.root / 'keep.md').write_text('zork\n')
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'base')
        git(self.root, 'worktree', 'add', '-q', '-b', 'DS02-alice', str(wt), 'master')
        (self.root / 'keep.md').write_text('zork, changed on master only\n')
        (wt / '.claude/finish').mkdir(parents=True)
        (wt / '.claude/finish/DS02.txt').write_text('a zork row\n')
        (wt / 'w.md').write_text('zork\n')
        git(wt, 'add', 'w.md')
        git(wt, 'commit', '-q', '-m', 'w')
        (wt / 'notes.txt').write_text('now zork\n')
        (wt / 'LICENSE').write_text('changed\n')
        (wt / 'new.txt').write_text('zork, untracked\n')
        (self.root / 'untracked.md').write_text('zork\n')
        rows = self.impact(['zork', 'gr[a]ue'])
        want = {'folders 01–07': ['04-Graphs/b.hpp', '07-Strings/a.hpp'], '08-Python': ['08-Python/001-x.py'], '96-Local Testing': ['96-Local Testing/t.py'],
                '09-Contest Testing': ['09-Contest Testing/c.py'], '97-Online Testing': ['97-Online Testing/o.cpp'],
                '98-Team Notebook and the site': ['98-Team Notebook/n.tex'], '99-Workspace': ['99-Workspace/template.cpp'],
                'the plan': ['00-Guidelines/13-Plan/Docs/x.md'], 'guides and sweep ledgers': ['00-Guidelines/05-testing.md'],
                '.claude': ['.claude/skills/x/SKILL.md'], '.github': ['.github/workflows/c.yml'], '95-Resources': ['95-Resources/00-index.md'],
                'root documents': ['AGENTS.md', 'CLAUDE.md'], 'every other tracked file': ['LICENSE', 'keep.md', 'untracked.md']}
        self.assertEqual({a: names for a, (names, _) in rows.items() if a != 'work in flight'}, want)
        flight = {'.claude/finish/K.txt', '.claude/pause/h.md', f'{wt}: notes.txt', f'{wt}: w.md', f'{wt}: new.txt', f'{wt}: .claude/finish/DS02.txt',
                  'pull request #4', 'pull request #7'}  # untracked files and ledgers of the worktree; not keep.md, which only master changed
        self.assertEqual(set(rows['work in flight'][0]), flight)
        self.assertEqual(rows['work in flight'][0][-2:], ['pull request #4', 'pull request #7'], 'pull requests last, in number order')
        self.assertEqual([c for c in self.calls() if c[:2] == ['pr', 'diff']], [['pr', 'diff', str(n), '--repo', REPO] for n in (4, 6, 7)])
        rows = self.impact(['zork'], gh=False)
        self.assertEqual(rows['folders 01–07'][0], ['07-Strings/a.hpp'])
        self.assertTrue(rows['work in flight'][1].endswith(' (not searched: pull requests: SKIP, gh not installed)'), rows['work in flight'])
        self.assertEqual(set(rows['work in flight'][0]), flight - {'pull request #4', 'pull request #7'})
        self.assertEqual(set(self.impact([r'\p{Lu}ORK|\bzo\p{Ll}k'], gh=False)['work in flight'][0]), flight - {'pull request #4', 'pull request #7'},
                         'terms in ripgrep syntax, as in the main checkout')
        rows = self.impact(['no such term'])
        self.assertEqual({a: cell for a, (_, cell) in rows.items() if a != 'work in flight'}, {a: 'none' for a in self.AREAS if a != 'work in flight'})
        self.prs([])
        (self.bin / 'rg').unlink(missing_ok=True)
        (self.bin / 'rg').symlink_to(shutil.which('rg'))
        r = self.run_py(self.cli, 'impact', 'zork', cwd=self.root, role='maintainer')
        self.assertEqual((r.returncode, len(r.stdout.rstrip('\n').split('\n'))), (0, 4 + len(self.AREAS)), r.stderr)
        r = self.run_py(self.cli, 'impact', 'zork', cwd=self.root, role='maintainer', gh='interp')  # a PATH without rg
        self.assertEqual((r.returncode, r.stderr), (1, 'impact needs ripgrep (rg); /setup-check prints its install command\n'))

    def test_syn_impact_misses(self):
        """Regressions (SUP37): impact read a bad expression as no match, left out unread pull requests and those past the
        page silently, missed anchored terms in diffs and names outside ASCII, crashed on a deleted worktree's listing,
        and in a linked worktree left out the main checkout."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        cell = lambda *terms, **kw: self.impact(list(terms), **kw)['work in flight']
        self.prs([{'number': 4}, {'number': 5}])
        self.gh_set('diff4', out=DIFF_HEAD + '-zork = 1\n context\n\\ No newline at end of file\n')
        self.gh_set('diff5', fail='HTTP 406: too large\nmore\n')
        self.assertEqual(cell('zork')[0][-1], 'pull request #4')
        self.assertTrue(cell('zork')[1].endswith(' (not searched: pull request #5: HTTP 406: too large)'), cell('zork'))
        self.assertEqual(cell('^zork = 1$')[0], ['pull request #4'])
        self.assertEqual(cell('^-zork')[0], [], 'a sign is no part of the line')
        for terms in (['claims('], ['zork', 'claims(']):
            with self.assertRaisesRegex(SystemExit, r'^impact: rg: regex parse error'):
                self.impact(terms)
        self.prs([{'number': n} for n in range(100, 100 + PLAN.PR_PAGE)])
        for n in range(100, 100 + PLAN.PR_PAGE):
            self.gh_set(f'diff{n}', out='')
        self.assertTrue(cell('zork')[1].endswith(f' (not searched: pull requests older than the newest {PLAN.PR_PAGE})'), cell('zork'))
        self.prs([])
        wt, gone = self.tmp / 'wts/w1', self.tmp / 'wts/gone'
        for t in (wt, gone):
            git(self.root, 'worktree', 'add', '-q', '--detach', str(t), 'master')
        shutil.rmtree(gone)
        (wt / 'nämé committed.txt').write_text('zork\n')
        git(wt, 'add', '-A')
        git(wt, 'commit', '-q', '-m', 'w')
        (wt / 'nämé.txt').write_text('zork\n')
        index = lambda: Path(git(wt, 'rev-parse', '--path-format=absolute', '--git-path', 'index').strip())
        os.utime(wt / 'notes.txt', (1, 1))  # stat-dirty: a git that may lock would refresh the index here
        before = index().read_bytes()
        names, text = cell('zork')
        self.assertEqual({n for n in names if n.startswith(str(wt))}, {f'{wt}: nämé committed.txt', f'{wt}: nämé.txt'})
        self.assertTrue(text.endswith(f' (not searched: {gone}: no longer a checkout (git worktree prune))'), text)
        self.assertEqual(index().read_bytes(), before, "another checkout's index is only read")
        git(self.root, 'worktree', 'prune')
        (self.root / 'main edit.md').write_text('zork\n')
        with self.environ('maintainer'):
            text = PLAN.impact(wt, ['zork'])
        flight = re.findall(r'`([^`]*)`', next(l for l in text.split('\n') if l.startswith('| work in flight')))
        self.assertEqual(set(flight), {f'{self.root}: {f}' for f in ('.claude/finish/K.txt', '.claude/pause/h.md', 'main edit.md')})
        self.assertIn('| every other tracked file | `LICENSE`, `nämé committed.txt`, `nämé.txt` |', text)
        git(self.root, 'branch', '-m', 'master', 'trunk')
        with self.environ('maintainer'):
            text = PLAN.impact(self.root, ['zork'])
        self.assertIn(f'(not searched: commits on master, no local master; {wt}: its commits, no fork point from master)', text)

    def test_syn_impact_unread(self):
        """Regressions (SUP37): what git or ripgrep could not read in a checkout was left out without a word: a corrupt index,
        a worktree inside the main checkout without its .git file (git answered for the main one), files without read
        permission, commits only master has; names and diffs outside UTF-8 ended in a traceback."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        cell = lambda root: next(l for l in text(root).split('\n') if l.startswith('| work in flight'))

        def text(root):
            with self.environ('maintainer'):
                return PLAN.impact(root, ['zork'])
        self.prs([])
        self.impact(['zork'])  # the tree, committed
        corrupt, bare = self.tmp / 'wts/corrupt', self.root / '.claude/worktrees/bare'
        (self.root / '.git/info/exclude').write_text('.claude/worktrees/\n')
        for t in (corrupt, bare):
            git(self.root, 'worktree', 'add', '-q', '--detach', str(t), 'master')
            (t / 'new.txt').write_text('zork\n')
        Path(git(corrupt, 'rev-parse', '--path-format=absolute', '--git-path', 'index').strip()).write_bytes(b'junk')
        (bare / '.git').unlink()
        got = cell(self.root)
        for want in (f'{corrupt}: its uncommitted changes, git status failed', f'{bare}: no longer a checkout (git worktree prune)'):
            self.assertIn(want, got)
        (bare / '.git').mkdir()  # git passes over an empty one too
        self.assertIn(f'{bare}: no longer a checkout (git worktree prune)', cell(self.root))
        shutil.rmtree(bare)
        shutil.rmtree(corrupt)
        git(self.root, 'worktree', 'prune')
        wt = self.tmp / 'wts/w'
        git(self.root, 'worktree', 'add', '-q', '--detach', str(wt), 'master')
        odd = os.fsencode(self.root) + b'/caf\xe9.txt'
        with open(odd, 'w') as f:
            f.write('zork\n')
        self.gh_set('diff4', out=DIFF_HEAD.encode() + b'+zork caf\xe9\n')
        self.prs([{'number': 4}])
        self.assertIn('`caf\\udce9.txt`', text(self.root))
        self.assertIn('`pull request #4`', cell(self.root))
        self.assertIn(f'`{self.root}: caf\\udce9.txt`', cell(wt))
        self.assertNotIn('not searched', cell(wt))
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'only master has it')
        self.assertIn('(not searched: 1 commit(s) on master since this checkout left it)', cell(wt))
        if os.geteuid():  # root reads everything
            shut = [self.root / f'shut{k}.txt' for k in range(5)]
            for f in shut:
                f.write_text('zork\n')
                f.chmod(0)
            got = cell(self.root)
            for f in shut:
                self.assertEqual(got.count(f.name + ':'), 1, (f.name, got))

    def test_syn_impact_root_prompts(self):
        """Regression (SUP37): AREAS filed the root's 01-prompts.md under 'folders 01–07' (its
        pattern `0[1-7]-` matched it before the root documents' `01-prompts\\.md$`)."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        self.prs([])
        rows = self.impact(['zork'], files={'01-prompts.md': 'zork'})
        self.assertEqual((rows['folders 01–07'][0], rows['root documents'][0]), ([], ['01-prompts.md']))

    def test_syn_impact_no_flight_dirs(self):
        """Regression (SUP37): without .claude/finish and .claude/pause the in-flight rg got no path, so it
        searched the whole tree with --no-ignore (or standard input) and listed every match as work in flight."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        self.prs([])
        rows = self.impact(['zork'], flight=False, files={'CLAUDE.md': 'zork'})
        self.assertEqual((rows['root documents'][0], rows['work in flight'][0]), (['CLAUDE.md'], []))

    def test_syn_impact_gh_junk(self):
        """Regression (SUP37): impact parsed gh's pull-request list without the guard claims() has, so output that is not
        JSON (an update notice) or JSON of another shape raised instead of a SKIP."""
        if not shutil.which('rg'):
            self.skipTest('SKIP: ripgrep (rg) is not installed')
        for out, why in (('Notice: update available\n', 'no JSON'), ('{"message": "rate limited"}', 'JSON of another shape'), ('[4]', 'JSON of another shape'),
                         ('[{"number": 4}, {"number": "6"}]', 'JSON of another shape'), ('[{"number": 4}, {}]', 'JSON of another shape')):
            self.gh_set('prs', out=out)
            rows = self.impact(['zork'])
            self.assertTrue(rows['work in flight'][1].endswith(f' (not searched: pull requests: SKIP, gh pr list printed {why})'), (out, rows['work in flight']))

    def gaps(self, *arg, role='contributor', gh=True, branch=None):
        if branch == '':
            git(self.root, 'checkout', '-q', '--detach')
        elif branch:
            git(self.root, 'checkout', '-q', '-B', branch, 'master')
        r = self.run_py(GAPS_PY, *arg, cwd=self.root, role=role, gh=gh)
        lines = r.stdout.split('\n')
        i = lines.index('### Target') + 1
        self.assertTrue(lines[i].startswith('key '), r.stdout[:500])
        self.key = lines[i][4:].split(' | ')[0]
        i += lines[i + 1].startswith('WARNING ')
        return r, lines[i + 1]

    def test_gaps_review_record(self):
        section = lambda out: out.split('### Review record (/package step 10)\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        for f, text in (('07-Strings/01-s.hpp', 'h\n'), ('07-Strings/Docs/01-s.md', 'd\n'), ('96-Local Testing/07-Strings/01-s_tester.py', 't\n'),
                        ('96-Local Testing/07-Strings/02-other_tester.py', 'o\n')):
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text(text)
        r, _ = self.gaps('ST01', role='maintainer', branch='master')
        self.assertEqual(section(r.stdout), ['none: step 2 runs the full audit'], r.stderr)
        w = REAL_SUBPROCESS_RUN([sys.executable, str(GAPS_PY), '--reviewed', 'ST01'], cwd=self.root, capture_output=True, text=True,
                                input='1. finding\n2. limit\n', env=self.env('maintainer', True, None), timeout=300)
        self.assertEqual((w.returncode, w.stdout), (0, 'review of ST01 recorded: 3 files, .claude/finish/ST01.review.json\n'), w.stderr)
        r, _ = self.gaps('ST01', role='maintainer')
        self.assertEqual(section(r.stdout), ['covers the current files: step 2 reuses this report and starts no audit', '1. finding', '2. limit'])
        (self.root / '07-Strings/01-s.hpp').write_text('h2\n')
        (self.root / '96-Local Testing/07-Strings/01-s_tester.py').unlink()
        (self.root / '96-Local Testing/07-Strings/01-s_extra.cpp').write_text('e\n')
        r, _ = self.gaps('ST01', role='maintainer')
        self.assertEqual(section(r.stdout), ['changed since the review: step 2 reviews only these changes, in .claude/finish/ST01.since-review.diff:',
                                             '07-Strings/01-s.hpp', '96-Local Testing/07-Strings/01-s_extra.cpp', '96-Local Testing/07-Strings/01-s_tester.py'])
        self.assertEqual((self.root / '.claude/finish/ST01.since-review.diff').read_text(),
                         '=== 07-Strings/01-s.hpp\n@@ -1 +1 @@\n-h\n+h2\n=== 96-Local Testing/07-Strings/01-s_extra.cpp: new since the review\n'
                         '=== 96-Local Testing/07-Strings/01-s_tester.py: deleted since the review\n', 'the diff since the review (user decision 2026-11-26)')
        blob = git(self.root, 'hash-object', '-w', '07-Strings/01-s.hpp').strip()
        self.assertEqual(GAPS.since(self.root, 'x.hpp', 'f' * 40, blob), '=== x.hpp: its reviewed blob is gone, so the whole file\n')
        w = REAL_SUBPROCESS_RUN([sys.executable, str(GAPS_PY), '--reviewed', 'ST01', '--wrong'], cwd=self.root, capture_output=True, text=True,
                                input='1. wrong answer\n', env=self.env('maintainer', True, None), timeout=300)
        self.assertEqual(w.returncode, 0, w.stderr)
        self.assertTrue(json.loads((self.root / '.claude/finish/ST01.review.json').read_text())['wrong'])
        r, _ = self.gaps('ST01', role='maintainer')
        self.assertEqual(section(r.stdout), ['the review found a wrong answer or undefined behavior: step 2 runs the full audit'],
                         'a review that found a wrong answer leaves the full audit to /finish, even over unchanged files')
        bad = REAL_SUBPROCESS_RUN([sys.executable, str(GAPS_PY), '--reviewed', 'nothing'], cwd=self.root, capture_output=True, text=True,
                                  input='', env=self.env('maintainer', True, None), timeout=300)
        self.assertNotEqual(bad.returncode, 0)

    def test_gaps_review_record_support(self):
        """A package without targets (SUP18; user decision 2026-11-23): the record covers the package's evidence and every
        file the branch or the working tree changed, except the plan files plan.py rewrites and .claude/finish, so a later
        edit or a newly changed file reopens the review."""
        section = lambda out: out.split('### Review record (/package step 10)\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        record = self.root / '.claude/finish/SUP18.review.json'
        git(self.root, 'checkout', '-q', '-B', 'side', 'master')
        (self.root / 'tools').mkdir()
        (self.root / 'tools/b.py').write_text('b\n')
        git(self.root, 'add', 'tools/b.py')
        git(self.root, 'commit', '-q', '-m', 'b')
        (self.root / 'tools/a.py').write_text('a\n')
        (self.root / '01-prompts.md').write_text('rendered\n')
        (self.root / 'notes/sup18.md').write_text('# SUP18\n\n## Limits\n\n- one\n')
        w = REAL_SUBPROCESS_RUN([sys.executable, str(GAPS_PY), '--reviewed', 'SUP18'], cwd=self.root, capture_output=True, text=True,
                                input='1. finding\n', env=self.env('maintainer', True, None), timeout=300)
        self.assertEqual((w.returncode, w.stdout), (0, 'review of SUP18 recorded: 3 files, .claude/finish/SUP18.review.json\n'), w.stderr)
        self.assertEqual(sorted(json.loads(record.read_text())['files']), ['notes/sup18.md', 'tools/a.py', 'tools/b.py'],
                         'evidence, the uncommitted file and the committed one; not 01-prompts.md or the record itself')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(section(r.stdout), ['covers the current files: step 2 reuses this report and starts no audit', '1. finding'])
        limits = r.stdout.split('### Recorded limits (evidence headings)\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        self.assertEqual(limits, ['notes/sup18.md:3: ## Limits', '- one'], "the facts read the package's evidence too")
        (self.root / '01-prompts.md').write_text('rendered again\n')
        self.manifest.write_text(json.dumps(json.loads(self.manifest.read_text()), indent=1))  # plan.py set rewrites it after the review
        with open(self.root / '00-Guidelines/13-Plan/finish-log.tsv', 'a') as f:
            f.write('2026-11-23\tSUP99\tm\th\t0\t0\t0\tpartial\tnone\n')
        (self.root / '.claude/finish/SUP18.txt').write_text('A1 | defect | x:1 | g | s | open\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(section(r.stdout)[0], 'covers the current files: step 2 reuses this report and starts no audit', 'bookkeeping edits')
        (self.root / 'tools/b.py').write_text('b2\n')
        (self.root / 'tools/c.py').write_text('c\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(section(r.stdout), ['changed since the review: step 2 reviews only these changes, in .claude/finish/SUP18.since-review.diff:', 'tools/b.py', 'tools/c.py'])

    def test_gaps_undecided_and_follow_ups(self):
        """gaps.py's Undecided limits (plan.undecided over the package's evidence, a hand-off counting while its package has an
        open follow-up, user decision 2026-11-27) and Follow-ups sections (user decision 2026-11-26), printed right after the
        review record."""
        part = lambda out, head: out.split(f'### {head}', 1)[1].split('\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        (self.root / 'notes/sup18.md').write_text('# SUP18\n\n## Limits and Handoffs\n\n- open item\n- kept, user decision 2026-11-20\n'
                                                  '- handed (follow-up on ST01)\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual((part(r.stdout, 'Undecided limits'), part(r.stdout, 'Follow-ups of SUP18')),
                         (['notes/sup18.md:5: - open item', 'notes/sup18.md:7: [no open follow-up on ST01] - handed (follow-up on ST01)'], ['(none)']),
                         r.stderr)
        for pid, text in (('SUP18', 'recheck'), ('ST01', 'do the handed work')):
            self.assertEqual(self.run_py(self.cli, 'follow-up', pid, text, cwd=self.root, role='maintainer').returncode, 0)
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual((part(r.stdout, 'Undecided limits'), part(r.stdout, 'Follow-ups of SUP18')), (['notes/sup18.md:5: - open item'], ['1. recheck']))
        heads = [l.split(' (')[0] for l in r.stdout.splitlines() if l.startswith('### ')]
        self.assertEqual(heads[heads.index('### Review record'):][:3], ['### Review record', '### Undecided limits', '### Follow-ups of SUP18'])

    def section(self, out, head):
        """The lines of the facts section whose title starts with head, or None when the output has none."""
        found = [lines for title, lines in sections_of(out) if title.startswith(head)]
        return found[0] if found else None

    def test_gaps_coverage(self):
        """gaps.py's Coverage records (05-testing.md, Coverage): each changed library header or module, committed on the
        branch or uncommitted, needs a `Coverage run` line naming its current blob and no `Mutation sample` line (user decision
        2026-12-21); a Lite form needs the `lite blob` line of its header's document (a header line does not count for it),
        aggregates are left out, another blob's line is stale, and a header's `Machine code` line of its current blob
        (identical or printing only, not another verdict) against a recorded base blob stands for it; a Lite form takes the
        `lite blob` lines alone."""
        head = 'Coverage records of changed headers'
        facts = lambda: self.section((self.root / f'.claude/finish/{self.key}.facts.txt').read_text(), head)
        n = '07-Strings/02-n.hpp'  # on master before the branch starts, without a record
        (self.root / n).parent.mkdir(parents=True, exist_ok=True)
        (self.root / n).write_text('template<class T> T same(T x) { return x; }\n')
        git(self.root, 'add', n)
        git(self.root, 'commit', '-q', '-m', 'landed header')
        self.gaps('ST01', role='maintainer', branch='feature')
        self.assertEqual(facts(), ['(none)'])
        files = {'07-Strings/01-s.hpp': True, '01-Core/13-matrix.hpp': True, '01-Core/14-matrixmini.hpp': True, '08-Python/01-p.py': True,
                 '07-Strings/998-basic.hpp': False, '07-Strings/01-s_lite.hpp': True}  # False: an aggregate, which needs no record
        for f in files:
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text(f'// {f}\n')
        git(self.root, 'add', '07-Strings/01-s.hpp')
        git(self.root, 'commit', '-q', '-m', 'branch header')
        blob = lambda f: git(self.root, 'hash-object', f).strip()[:12]
        doc = lambda f: self.root / GAPS.evidence_doc(f.replace('_lite', ''))
        stem = lambda f: Path(f).stem.removesuffix('_lite')
        word = lambda f: 'lite' if '_lite' in f else 'header'
        self.gaps('ST01', role='maintainer')
        want = [f"{f}: no Coverage run line ({word(f)} blob now {blob(f)}): run 96-Local Testing/07-checks.py --headers '{f}' --only '{stem(f)} coverage' and record it"
                for f, needed in sorted(files.items()) if needed]
        self.assertEqual(facts(), want)
        lite = '07-Strings/01-s_lite.hpp'
        for f, needed in files.items():
            if needed and f != lite:
                doc(f).parent.mkdir(parents=True, exist_ok=True)
                doc(f).write_text(f'Coverage run (2026-12-14, {"module" if f.endswith(".py") else "header"} blob `{blob(f)}`, test support blob `abc`).\n')
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), [l for l in want if l.startswith(lite)], 'the header\'s lines are no records of its Lite form')
        doc(lite).write_text(doc(lite).read_text() + f'Coverage run (2026-12-14, lite blob `{blob(lite)}`).\n')
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), ['(none)'])
        was = blob('07-Strings/01-s.hpp')
        (self.root / '07-Strings/01-s.hpp').write_text('// changed since\n')
        m = '01-Core/14-matrixmini.hpp'
        doc(m).write_text(doc(m).read_text().replace(f'header blob `{blob(m)}`', 'header blob `000000000000`'))
        self.gaps('ST01', role='maintainer')
        f = '07-Strings/01-s.hpp'
        stale = lambda f: f"{f}: the coverage run of 2026-12-14 names another blob (header blob now {blob(f)}): run 96-Local Testing/07-checks.py --headers '{f}' --only '{stem(f)} coverage' and record it"
        self.assertEqual(facts(), [stale(m), stale(f)])
        doc(f).write_text(doc(f).read_text() + f'Machine code (2026-12-20, header blob `{blob(f)}`, base blob `{was}`): printing only against abc, 2 builds\n')
        doc(m).write_text(doc(m).read_text() + f'Machine code (2026-12-20, header blob `{blob(m)}`, base blob `{blob(m)}`): different against abc\n'
                          + f'Machine code (2026-12-20, header blob `{blob(m)}`, base blob `ffffffffffff`): identical against abc\n')
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), [stale(m)],
                         'a Machine code line of the current blob, identical or printing only, against a recorded base blob stands for the record; '
                         'one of another verdict or against an unrecorded base does not')
        old = blob(lite)
        (self.root / lite).write_text('// moved\n')
        line = lambda kind: f'Machine code (2026-12-23, {kind} blob `{blob(lite)}`, base blob `{old}`): identical against abc, 2 builds\n'
        for kind, want in (('header', [stale(m), stale(lite).replace('(header blob', '(lite blob')]), ('lite', [stale(m)])):
            text = doc(lite).read_text()
            doc(lite).write_text(text + line(kind))
            self.gaps('ST01', role='maintainer')
            self.assertEqual(facts(), want, kind)
            doc(lite).write_text(text)
        # a header of master without any record whose template keyword alone changed: an identical line against master's blob is
        # enough, a printing-only one is not, nor an identical one once the header holds new code, which no test need call
        old, respelled = blob(n), 'template<typename T>\nT same(T x) { return x; }\n'
        for verdict, base, text, missing in (('printing only', old, respelled, True), ('identical', 'ffffffffffff', respelled, True),
                                             ('identical', old, respelled + 'template<typename T> T fresh(T x) { return x; }\n', True),
                                             ('identical', old, respelled, False)):
            (self.root / n).write_text(text)
            doc(n).write_text(f'Machine code (2026-12-24, header blob `{blob(n)}`, base blob `{base}`): {verdict} against abc, 2 builds\n')
            self.gaps('ST01', role='maintainer')
            self.assertEqual(any(l.startswith(n) for l in facts()), missing, f'{verdict} against {base}: {text}')

    def test_gaps_sweep_rows(self):
        """gaps.py sweep_rows on a synthetic duplicates.md: a package's own section whole (table header and rule rows apart), of
        a section it shares only the rows locating an item in its targets or naming it, elsewhere the lines naming it, and
        nothing from the settled sections (Recorded Decisions, Kept by the Sweep, Conventions)."""
        lines = ['# Duplicates', '', '## DS23 Own', '', '| Item | Location |', '|---|---|', '| `a` | `005-x.hpp:3` |', '- a note', '',
                 '## GE05/DS24/GE44 Shared', '', '- shared prose', '| Item | Location |', '|---|---|', '| `b` | `005-x.hpp:3` |', '| `c` | `007-y.hpp:9` |',
                 '| `d` | for DS24 |', '', '## Kept by the Sweep', '', '| `e` | DS24 `005-x.hpp:1` |', '', '## Open Questions', '', '- DS24 decides x',
                 '- GE05 decides y', '- DS23 decides z']
        f = self.tmp / 'ledgers/duplicates.md'
        f.parent.mkdir(parents=True)
        f.write_text('\n'.join(lines) + '\n')
        at = lambda text: f'ledgers/duplicates.md:{lines.index(text) + 1}: {text}'
        keep = lambda pid, prefixes: lambda line: pid in line or bool(PLAN.row_refs(line) & prefixes)  # as main() builds it, names aside
        self.assertEqual(GAPS.sweep_rows(f, {'id': 'DS24'}, self.tmp, keep('DS24', {5})),
                         [at('| `b` | `005-x.hpp:3` |'), at('| `d` | for DS24 |'), at('- DS24 decides x')])
        self.assertEqual(GAPS.sweep_rows(f, {'id': 'DS23'}, self.tmp, keep('DS23', {1})),
                         [at('| `a` | `005-x.hpp:3` |'), at('- a note'), at('- DS23 decides z')])
        self.assertEqual(GAPS.sweep_rows(self.tmp / 'none.md', {'id': 'DS23'}, self.tmp, keep('DS23', set())), [])

    def test_gaps_rule_changes(self):
        """gaps.py's Rule changes (01-principles.md, Rule freeze): a changed guideline 0*.md, CLAUDE.md or file under .claude/
        (the /finish ledgers and /pause handoffs aside) needs an entry of 10-decisions.md dated from the earlier of the package's
        start record and the branch's first commit to today that names it beside a user decision; none while /reflect ran in that span (a process batch)."""
        head = 'Rule changes without a user decision'
        facts = lambda: self.section((self.root / f'.claude/finish/{self.key}.facts.txt').read_text(), head)
        self.gaps('ST01', role='maintainer', branch='feature')
        self.assertEqual(facts(), ['(none)'])
        today = datetime.date.today().isoformat()
        changed = ['00-Guidelines/05-testing.md', '.claude/skills/finish/SKILL.md', '.claude/agents/reviewer.md', 'CLAUDE.md', '.claude/hooks/shell.py',
                   '.claude/finish/x.txt', '.claude/pause/h.md', '00-Guidelines/13-Plan/Docs/x.md', 'sub/CLAUDE.md']
        for f in changed:
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_text('x\n')
        log = self.root / '00-Guidelines/10-decisions.md'
        log.write_text(f'# Decisions\n\n## {today} Now\n\nBy user decision, `05-testing.md` and `/finish` change.\n\n'
                       '## 2020-01-01 Old\n\nuser decision on `CLAUDE.md`.\n\n'
                       f'## Gate Loop ({today})\n\nNo decision words: `reviewer.md`, `shell.py`.\n')
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'branch work')
        self.gaps('ST01', role='maintainer')
        line = lambda f: f'{f}: no entry of 00-Guidelines/10-decisions.md dated {today} to {today} names it with a user decision'
        self.assertEqual(facts(), [line('.claude/agents/reviewer.md'), line('.claude/hooks/shell.py'), line('CLAUDE.md')])
        log.write_text(log.read_text() + f'\n## {today} Later\n\nThe user decided: @reviewer reads `shell.py` (user decision {today}).\n')
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), [line('CLAUDE.md')])
        begun = self.root / f'.claude/finish/{self.key}.start.json'
        begun.write_text('{"files": {}}')
        os.utime(begun, (datetime.datetime(2020, 1, 1, 12).timestamp(),) * 2)
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), ['(none)'], 'the span starts at the package start record, before its first commit (on master, the only start)')
        begun.unlink()
        reflect = self.root / '.claude/reflect/last.json'
        reflect.parent.mkdir(parents=True)
        reflect.write_text(json.dumps({'time': datetime.datetime.now().timestamp()}))
        self.gaps('ST01', role='maintainer')
        self.assertEqual(facts(), ['(none)'], 'a process batch')

    def test_gaps_collisions(self):
        """gaps.py's Name collisions: the validator's name_collisions entries naming a target row, from a report cached
        while the inventories and the validator's scripts are unchanged; absent without the validator, one line when it
        prints no report."""
        head = 'Name collisions naming a target row'
        read = lambda: self.section((self.root / f'.claude/finish/{self.key}.facts.txt').read_text(), head)
        self.gaps('ST01', role='maintainer', branch='master')
        self.assertIsNone(read(), 'no validator, no section')
        stub = self.root / '96-Local Testing/03-consistency.py'
        stub.parent.mkdir(parents=True, exist_ok=True)
        report = {'errors': [], 'name_collisions': ['f: 02-Data Structures/02-x.hpp, 07-Strings/01-s.hpp', 'g: 03-x/1.hpp, 04-y/2.hpp',
                                                     'h: 07-Strings/01-s.hpp.bak, 07-Strings/01-ss.hpp']}
        stub.write_text(f'import json, pathlib\np = pathlib.Path("runs.txt")\np.write_text(p.read_text() + "x" if p.exists() else "x")\n'
                        f'print("note")\nprint(json.dumps({report!r}))\n')
        facts = lambda: self.gaps('ST01', role='maintainer')[0] and read()
        runs = lambda: len((self.root / 'runs.txt').read_text())
        self.assertEqual((facts(), runs()), (['f: 02-Data Structures/02-x.hpp, 07-Strings/01-s.hpp'], 1))
        self.assertEqual((facts(), runs()), (['f: 02-Data Structures/02-x.hpp, 07-Strings/01-s.hpp'], 1), 'cached')
        (self.root / '07-Strings').mkdir(exist_ok=True)
        (self.root / '07-Strings/00-index.md').write_text('# S\n')
        self.assertEqual((facts(), runs()), (['f: 02-Data Structures/02-x.hpp, 07-Strings/01-s.hpp'], 2), 'an inventory changed')
        stub.write_text('print("no report")\n')
        self.assertEqual(facts(), ['the validator printed no name_collisions report: run 96-Local Testing/03-consistency.py --again'])

    def test_gaps_ledger_cli(self):
        """gaps.py --decided and --not-done on the synthetic plan: the Decided Alone list, and the landing check reading the
        plan's follow-ups for a filed row."""
        ledger = self.root / '.claude/finish/ST01.txt'
        ledger.parent.mkdir(parents=True)
        ledger.write_text('A1 | decision | f:1 | kept x; or y | alone | alone\nA2 | defect | f:2 | g | review | filed ST01: `recheck the table`\n')
        run = lambda flag: self.run_py(GAPS_PY, flag, 'ST01', cwd=self.root, role='maintainer')
        r = run('--decided')
        self.assertEqual((r.returncode, r.stdout), (0, 'Decided Alone\n- kept x; or y (alone) [A1]\n'), r.stderr)
        r = run('--not-done')
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('names no package with an open follow-up', r.stdout)
        self.assertEqual(self.run_py(self.cli, 'follow-up', 'ST01', 'recheck the table of x', cwd=self.root, role='maintainer').returncode, 0)
        r = run('--not-done')
        self.assertEqual((r.returncode, r.stdout), (0, 'Not Done\n- follow-up on ST01: g (review; "recheck the table") [A2]\n'), r.stderr)

    def test_gaps_sources(self):
        """gaps.py's Sources section (95-Resources/00-index.md, Filing; user decision 2026-11-27): 00-sources.py check of
        the checkout, counting files placed for the key or its package; after the follow-ups; absent without the script."""
        part = lambda out, head: out.split(f'### {head}', 1)[1].split('\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertNotIn('### Sources', r.stdout, r.stderr)
        res = self.root / '95-Resources'
        (res / '00-Inbox').mkdir(parents=True)
        shutil.copy(ROOT / '95-Resources/00-sources.py', res / '00-sources.py')
        (res / '99-sources.json').write_text(json.dumps({'description': 'd', 'resources': []}))
        (res / '00-Inbox/00-requests.md').write_text('- 2026-11-27 | SUP18 | T | u | mine.pdf\n- 2026-11-27 | ST01 | T | u | theirs.pdf\n')
        for name in ('mine.pdf', 'theirs.pdf', 'stray.pdf'):
            (res / '00-Inbox' / name).write_text(name)
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(part(r.stdout, 'Sources'), ['00-Inbox/mine.pdf: placed for SUP18; file it (00-sources.py file)',
                                                     '00-Inbox/stray.pdf: no request line; file it if this work used it (00-sources.py file), else ask the user'],
                         r.stderr)
        heads = [l.split(' (')[0] for l in r.stdout.splitlines() if l.startswith('### ')]
        self.assertEqual(heads[heads.index('### Follow-ups of SUP18') + 1], '### Sources')

    def test_gaps_review_start(self):
        """gaps.py's start() (SUP34): once per key it records the files uncommitted when /package starts, and a package without
        targets leaves those out of its review while they keep that content; one changed since, and every file absent
        from the record, is covered. An unknown id records nothing; an unreadable record covers every file."""
        section = lambda out: out.split('### Review record (/package step 10)\n', 1)[1].split('\n\n### ', 1)[0].split('\n')
        start, record = self.root / '.claude/finish/SUP18.start.json', self.root / '.claude/finish/SUP18.review.json'
        run = lambda *a, stdin='': REAL_SUBPROCESS_RUN([sys.executable, str(GAPS_PY), *a], cwd=self.root, capture_output=True, text=True,
                                                       input=stdin, env=self.env('maintainer', True, None), timeout=300)
        (self.root / 'tools').mkdir()
        for name in ('other', 'shared'):  # another package's uncommitted work in the main checkout
            (self.root / f'tools/{name}.py').write_text(f'{name}\n')

        def begin(arg):
            with self.environ('maintainer'):
                GAPS.start(self.root, arg)
        begin('nothing')
        self.assertFalse(start.parent.exists(), 'no package: no record')
        begin('SUP18')
        blob = lambda f: git(self.root, 'hash-object', f).strip()
        want = {f: blob(f) for f in ('notes/sup18.md', 'tools/other.py', 'tools/shared.py')}
        self.assertEqual(json.loads(start.read_text())['files'], want)
        first = start.read_bytes()
        (self.root / 'tools/shared.py').write_text('shared, edited by the package\n')
        (self.root / 'tools/a.py').write_text('a\n')
        begin('SUP18')
        self.assertEqual(start.read_bytes(), first, 'a resumed /package keeps the first record')
        w = run('--reviewed', 'SUP18', stdin='1. finding\n')
        self.assertEqual((w.returncode, w.stdout), (0, 'review of SUP18 recorded: 3 files, .claude/finish/SUP18.review.json\n'), w.stderr)
        self.assertEqual(sorted(json.loads(record.read_text())['files']), ['notes/sup18.md', 'tools/a.py', 'tools/shared.py'],
                         'the evidence, a new file and one changed since the start; not the untouched other work')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(section(r.stdout)[0], 'covers the current files: step 2 reuses this report and starts no audit')
        (self.root / 'tools/other.py').write_text('other, edited later\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        self.assertEqual(section(r.stdout), ['changed since the review: step 2 reviews only these changes, in .claude/finish/SUP18.since-review.diff:', 'tools/other.py'],
                         'other work changed after the start is covered (a recorded limit)')
        start.write_text('{"files": 3}')
        w = run('--reviewed', 'SUP18', stdin='')
        self.assertEqual(w.stdout, 'review of SUP18 recorded: 4 files, .claude/finish/SUP18.review.json\n', 'an unreadable record leaves nothing out')

    def test_gaps_limits_facts(self):
        """Recorded limits (user decision 2026-11-24): the facts file holds every line of each Limits section in full, past
        400 lines and 160 characters; the printed copy keeps its 12-line cap within the room."""
        bullets = [f'- limit {i} ' + 'w' * 300 for i in range(450)]
        (self.root / 'notes/sup18.md').write_text('# SUP18\n\n## Limits\n\n' + '\n'.join(bullets) + '\n\n## History\n\n- h\n')
        r, _ = self.gaps('SUP18', role='maintainer')
        facts = dict(sections_of((self.root / '.claude/finish/SUP18.facts.txt').read_text()))
        self.assertEqual(facts['Recorded limits (evidence headings)'], ['notes/sup18.md:3: ## Limits', *bullets])
        self.assertLessEqual(len(r.stdout), max(o_room((GAPS_PY.parent / 'SKILL.md').read_text()), FLOOR))
        shown = dict(sections_of(r.stdout)).get('Recorded limits (evidence headings)')
        self.assertTrue(shown is None or (len(shown) <= CAP_LINES + 1 and shown[-1].endswith(' more in the facts file')), shown)

    def test_gaps_core_full(self):
        part = lambda _, title: dict(sections_of((self.root / f'.claude/finish/{self.key}.facts.txt').read_text()))[title]  # all of it, not the fitted print
        undecided, record = 'Optimization records (Core full evidence: candidates, Rounds, Optimality Gap)', 'Comparison record (05-testing.md, Stale evidence)'
        r, _ = self.gaps('ST01', role='maintainer', branch='master')
        self.assertNotIn(record, r.stdout, 'a contest package has neither section')
        self.assertNotIn(undecided, r.stdout)
        core, doc = self.root / '01-Core', self.root / '01-Core/Docs/13-matrix.md'
        doc.parent.mkdir(parents=True, exist_ok=True)
        files = {'13-matrix.hpp': 'm\n', '01-template.hpp': 't\n'}
        for f, text in files.items():
            (core / f).write_text(text)
        rig = self.root / '96-Local Testing/01-Core/13-matrix_compare.cpp'
        rig.parent.mkdir(parents=True, exist_ok=True)
        rig.write_text('rig\n')
        doc.write_text('## Benchmarks\n\nThe window size was not tried.\n')
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, undecided), ['01-Core/Docs/13-matrix.md:3: The window size was not tried.', '01-Core/Docs/13-matrix.md: no "### Optimization Candidates" table',
                                                     '01-Core/Docs/13-matrix.md: no "Rounds: <n>" line under ## Benchmarks (05-testing.md, Rounds)'])
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: no Comparison line (96-Local Testing/06-compare.py)'])
        fake = self.bin / 'fakecxx'
        fake.write_text('#!/bin/sh\necho 15.3.0\n')
        fake.chmod(0o755)
        blob = lambda p: git(self.root, 'hash-object', str(p))[:12]
        line = lambda version='15.3.0', extra='': (f'Comparison: 2026-11-17, rig 96-Local Testing/01-Core/13-matrix_compare.cpp {blob(rig)}, base {"b" * 12}, headers '
                                                   f'01-template.hpp {blob(core / "01-template.hpp")} 13-matrix.hpp {blob(core / "13-matrix.hpp")}, fakecxx {version}, {extra}CPU Test, 3 passes, 4 rows, 0 losing over 3%.')
        old = 'Comparison: 2026-11-01, rig gone.cpp aaaaaaaaaaaa, base bbbbbbbbbbbb, headers 13-matrix.hpp cccccccccccc, fakecxx 1.0.0, CPU Test, 3 passes, 4 rows, 0 losing over 3%.'
        doc.write_text(f'## Benchmarks\n\nRounds: 2 (05-testing.md)\n\n### Optimization Candidates\n\n| Operation | Candidate | Verdict | Evidence |\n\n{old}\n\n- {line()}\n')
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, undecided), ['(none)'])
        whole = doc.read_text()
        gap = '01-Core/Docs/13-matrix.md: no "### Optimality Gap" section, though 13-matrix.hpp has a Library Checker problem: run /speed-sweep scout first'
        src = self.root / '97-Online Testing/src/01-Yosupo/01-Linear Algebra/det.cpp'
        src.parent.mkdir(parents=True)
        for text, doc_text, want in (('// PROBLEM: https://judge.yosupo.jp/problem/matrix_det\n#include "13-matrix.hpp"\n', whole, [gap]),
                                     ('// PROBLEM: https://codeforces.com/problemset/problem/1/A\n#include "13-matrix.hpp"\n', whole, ['(none)']),
                                     ('// PROBLEM: https://judge.yosupo.jp/problem/x\n#include "14-matrixmini.hpp"\n', whole, ['(none)']),
                                     ('', whole + '\n## Library Checker\n', [gap]),
                                     ('// PROBLEM: https://judge.yosupo.jp/problem/matrix_det\n#include "13-matrix.hpp"\n', whole + '\n### Optimality Gap\n\nx\n', ['(none)']),
                                     ('', whole.replace('Rounds: 2', 'Rounds:'), ['01-Core/Docs/13-matrix.md: no "Rounds: <n>" line under ## Benchmarks (05-testing.md, Rounds)'])):
            src.write_text(text)
            doc.write_text(doc_text)
            r, _ = self.gaps('C07', role='maintainer')
            self.assertEqual(part(r.stdout, undecided), want, (text, doc_text[-40:]))
        shutil.rmtree(self.root / '97-Online Testing')
        doc.write_text(whole)
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-17 is current'], 'the newest line counts')
        whole = doc.read_text()
        for only in ('only the rows changed since b26/X', 'only the rows matching T|a'):  # a gate after a round, a decision run: neither is the gate of the verified header
            doc.write_text(whole + '\n' + line().replace('3 passes, ', f'2 passes and one more over 3 rows, {only}, ') + '\n')
            r, _ = self.gaps('C07', role='maintainer')
            self.assertEqual(part(r.stdout, record), [f'01-Core/Docs/13-matrix.md: comparison of 2026-11-17 is current; NOT THE FULL GATE ({only}): run 06-compare.py run --gate without --since and --filter'])
        # a gate on the changed rows after a correctness fix rests on the full gate when its base commit holds the headers the
        # full gate timed (05-testing.md, Gate loop), and on another such gate the same way back to a full one
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'gated header')
        first = git(self.root, 'rev-parse', '--short=12', 'HEAD').strip()
        since = lambda date, base: line().replace('2026-11-17', date).replace(f'base {"b" * 12}', f'base {base}').replace(
            '3 passes, ', '2 passes and one more over 1 rows, only the rows changed since x, ')
        (core / '13-matrix.hpp').write_text('m fixed\n')
        doc.write_text(whole + '\n' + since('2026-11-18', first) + '\n')
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-18 is current; rows changed since the full gate of 2026-11-17 timed again'])
        git(self.root, 'add', '-A')
        git(self.root, 'commit', '-q', '-m', 'fixed header')
        second = git(self.root, 'rev-parse', '--short=12', 'HEAD').strip()
        (core / '13-matrix.hpp').write_text('m fixed twice\n')
        doc.write_text(doc.read_text() + '\n' + since('2026-11-19', second) + '\n')
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-19 is current; rows changed since the full gate of 2026-11-17 timed again'])
        (core / '13-matrix.hpp').write_text('m fixed\n')
        doc.write_text(whole + '\n' + since('2026-11-18', first).replace('2 passes and one more over 1 rows', '0 passes').replace(', 4 rows, ', ', 0 rows, ') + '\n')
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-18 is current; rows changed since the full gate of 2026-11-17 timed again'], 'a gate with nothing to time')
        (core / '13-matrix.hpp').write_text('m fixed twice\n')
        doc.write_text(whole + '\n' + since('2026-11-19', second) + '\n')  # its base holds the fixed header, not the gated one
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-19 is current; NOT THE FULL GATE (only the rows changed since x): '
                                                  'run 06-compare.py run --gate without --since and --filter'])
        (core / '13-matrix.hpp').write_text('m\n')
        doc.write_text(whole)
        t1 = blob(core / '01-template.hpp')
        (core / '01-template.hpp').write_text('t2\n')
        rig.write_text('rig2\n')
        doc.write_text(doc.read_text().replace('fakecxx 15.3.0, ', 'fakecxx 15.2.0, no-such-cxx 9.1, '))
        r, _ = self.gaps('C07', role='maintainer')
        self.assertEqual(part(r.stdout, record), ['01-Core/Docs/13-matrix.md: comparison of 2026-11-17 is STALE, rerun it: the rig changed, 01-template.hpp changed, '
                                                  'fakecxx 15.2.0 is now 15.3.0'], 'only the deciding compiler, the first listed, counts (user decision 2026-11-26)')
        tdoc = self.root / '01-Core/Docs/01-template.md'
        for verdict, want in (('printing only', '01-template.hpp changed, '), ('identical', '')):
            tdoc.write_text(f'Machine code (2026-12-20, header blob `{blob(core / "01-template.hpp")}`, base blob `{t1}`): {verdict} against abc\n')
            r, _ = self.gaps('C07', role='maintainer')
            self.assertEqual(part(r.stdout, record), [f'01-Core/Docs/13-matrix.md: comparison of 2026-11-17 is STALE, rerun it: the rig changed, {want}'
                                                      'fakecxx 15.2.0 is now 15.3.0'], f'a Machine code line, {verdict}, of the header timed')
        tdoc.unlink()
        doc.write_text(doc.read_text().replace('fakecxx 15.2.0, no-such-cxx 9.1, ', 'no-such-cxx 9.1, fakecxx 15.2.0, '))
        r, _ = self.gaps('C07', role='maintainer')
        self.assertIn('no-such-cxx 9.1 is now not installed', part(r.stdout, record)[0])
        self.assertNotIn('fakecxx', part(r.stdout, record)[0])
        (core / '13-matrix.hpp').unlink()
        r, _ = self.gaps('C07', role='maintainer')
        self.assertIn('13-matrix.hpp changed', part(r.stdout, record)[0])

    def test_gaps_facts(self):
        """gaps.py end to end: the ledger section from the ledger file, the facts file in full, the printed copy within the
        room the real SKILL.md leaves (o_room, floor 1500), ledger first and sections in order of need."""
        ledger, facts = self.root / '.claude/finish/ST01.txt', self.root / '.claude/finish/ST01.facts.txt'
        led = 'Ledger .claude/finish/ST01.txt (open rows)'
        room = max(o_room((GAPS_PY.parent / 'SKILL.md').read_text()), FLOOR)

        def warn(n, shown):
            return (f'WARNING {n} stray line(s) in .claude/finish/ST01.txt (lines {shown}): keep only rows; move each experiment to '
                    '.claude/finish/ST01.lab.tsv as one row per attempt (SKILL.md, Ledger)')

        def run():
            r, _ = self.gaps('ST01', role='maintainer', branch='master')
            self.assertEqual((r.returncode, r.stderr), (0, ''))
            self.assertLessEqual(len(r.stdout), room, f'printed {len(r.stdout)} characters, room {room}')
            text = facts.read_text()
            lines = r.stdout.split('\n')
            self.assertIn(f'Full facts: .claude/finish/ST01.facts.txt ({len(text)} characters); read it at step 1 when sections below '
                          'are cut or not printed.', lines)
            brief = dict(sections_of(text))['Brief']
            head = lines[:lines.index(next(x for x in lines if x.startswith('Full facts: ')))]
            want = [x for k, x in enumerate(brief) if not k or re.match(r'(WARNING|STOP)\b', x)]
            self.assertEqual(head[-len(want):], want, 'the head keeps the brief\'s first line and its WARNING and STOP lines, however cut')
            self.assertFalse((self.root / '.claude/finish/ST01.facts.md').exists())
            got = sections_of(r.stdout)
            self.assertEqual(got[0][0], led, 'the ledger first')
            printed = [t for t, _ in got if t != 'Not printed (in the facts file)']
            skipped = got[-1][1] if got[-1][0] == 'Not printed (in the facts file)' else []
            titles = printed + skipped
            known = lambda ts: [t for t in ts if o_rank(t) < len(FACTS_ORDER)]  # the brief's own '### ' headings are no sections
            printed, skipped, titles = known(printed), known(skipped), known(titles)
            self.assertEqual(sorted(titles), sorted(known(t for t, _ in sections_of(text))), 'each section printed or named as not printed')
            # a section whose first line does not fit is named, and a later one that fits still prints
            self.assertEqual(printed, sorted(printed, key=o_rank), 'printed sections in order of need')
            self.assertEqual(skipped, sorted(skipped, key=o_rank), 'not printed sections in order of need')
            return dict(got), dict(sections_of(text))
        out, _ = run()
        self.assertEqual(out[led], ['(none: start at step 1)'])
        ledger.parent.mkdir(parents=True, exist_ok=True)
        ledger.write_text('A1 | decision | x:1 | y | user | fixed\n')
        self.assertEqual(run()[0][led], ['1 closed rows not shown', '(no open rows)'])
        o1, o2 = 'O1 | defect | 07-Strings/01-s.hpp:3 | gap | review | open', 'O2 | decision | x:2 | y | z | ask the user'
        ledger.write_text(f'{o1}\n\nA1 | decision | x:1 | y | user | answered 2026-11-22 (was: open)\ntried: 5% slower\n{o2}\n'
                          'C1 | defect | x | y | z | done\n')
        out, full = run()
        self.assertEqual(out[led], [warn(2, '4, 6'), '1 closed rows not shown', o1, o2], 'a done row is stray; the warning first')
        self.assertIn('Brief', out, 'a small ledger leaves room for the brief')
        long = lambda k, n: f'L{k} | defect | x:1 | ' + 'g' * (n - len(f'L{k} | defect | x:1 |  | review | open')) + ' | review | open'
        rows = [long(1, 600), long(2, 601), long(3, 900)]
        ledger.write_text('\n'.join(rows) + '\nA1 | decision | x:1 | ' + 'y' * 700 + ' | user | fixed\n')
        self.assertEqual([len(r) for r in rows], [600, 601, 900])
        self.assertEqual(run()[1][led], ['WARNING 2 open row(s) over 600 characters (L2, L3): keep one line of state in each and move the rest to '
                                         '.claude/finish/ST01.lab.tsv (SKILL.md, Ledger)', '1 closed rows not shown', *rows],
                         'an open row holds one line of state (user decision 2026-12-02); a closed one is not shown anyway')
        lines, opened, stray = [], [], []
        for i in range(1, 101):
            if i % 7 == 0:
                lines.append(f'attempt {i}: 2% slower')
                stray.append(i)
            elif i % 9 == 0:
                lines.append('')
            elif i % 31 == 0:
                lines.append(f'C{i} | defect | 07-Strings/01-s.hpp:{i} | gap | review | fixed')
            else:
                lines.append(f'O{i:03} | defect | 07-Strings/01-s.hpp:{i} | a gap that takes some words to state | review | open')
                opened.append(lines[-1])
        ledger.write_text('\n'.join(lines) + '\n')
        out, full = run()
        self.assertEqual(len(stray), 14)
        whole = [warn(14, '7, 14, 21, 28, 35, 42, 49, 56, 63, 70 ...'), '3 closed rows not shown'] + opened
        self.assertEqual(full[led], whole, 'the facts file holds the whole ledger section')
        k = len(out[led]) - 1
        self.assertTrue(2 < k < len(whole), k)
        self.assertEqual(out[led], whole[:k] + [f'... {len(whole) - k} more in the facts file'], 'the warning, the count, then open rows as many as fit')
        self.assertNotIn('Brief', out)
    def test_gaps_head_brief(self):
        """The head keeps the brief's first line and every WARNING and STOP line of it (step 1 acts on them) before the facts
        pointer, whatever the room cuts: C07 is maintainer-only, so a contributor's brief holds a STOP line."""
        stop = 'STOP: C07 is maintainer-only (Fable); pick another package (`plan.py ready`).'
        for ident, role in (('C07', 'contributor'), ('C07', 'maintainer'), ('ST01', 'maintainer')):
            r, _ = self.gaps(ident, role=role, branch='master')
            lines = r.stdout.split('\n')
            head = lines[:next(i for i, x in enumerate(lines) if x.startswith('Full facts: '))]
            brief = dict(sections_of((self.root / f'.claude/finish/{ident}.facts.txt').read_text()))['Brief']
            want = [brief[0]] + [x for x in brief[1:] if x.startswith(('WARNING', 'STOP'))]
            self.assertEqual(head[-len(want):], want, (ident, role))
            self.assertEqual(stop in want, role == 'contributor' and ident == 'C07', (ident, role, want))

    def test_gaps_role_line(self):
        """gaps.py's role line: the maintainer lands on master; a contributor commits on the claim branch (plan.claim_branch:
        their own claim's branch, the current branch when it claims the package in either form, else `<id>-<login>`, or
        `<id>-FU<yymmdd>-<login>` for a verified package with follow-ups), naming the repository and their own pull request.
        The package is the id in the argument, else in the branch and worktree names (a WARNING when the argument names
        none); without one the branch is the scope."""
        self.gh_set('user', out='Dana.K\n')
        r, line = self.gaps('SUP18', role='maintainer', branch='master')
        self.assertEqual((r.returncode, line), (0, 'role maintainer: step 7 lands on master'), r.stderr)
        self.prs(SYN_PRS + [pr(1, 'c08-dana-k', 'DANA-K', True)])  # C08 is claimed by this user, MA01 by bob (#5 before alice's #11)
        today = f'FU{datetime.date.today():%y%m%d}'
        self.edit('ST01', followups=['recheck'])
        for arg, branch, want in ((('SUP18',), 'master', 'SUP18-Dana-K'), (('sup18',), 'master', 'SUP18-Dana-K'),
                                  ((), 'SUP19-erin', 'SUP19-erin'), ((), 'sup19-erin', 'sup19-erin'), ((), 'SUP19-FU261126-erin', 'SUP19-FU261126-erin'),
                                  ((), 'SUP19-fu261126-erin', 'SUP19-fu261126-erin'), ((), 'SUP19-FU-erin', 'SUP19-FU-erin'), ((), 'SUP19-FU7-erin', 'SUP19-Dana-K'), ((), 'SUP19', 'SUP19-Dana-K'),
                                  (('SUP18',), 'DS02-x', 'SUP18-Dana-K'), (('DS02',), 'DS02-y/z', 'DS02-y/z'), (('DS02',), 'DS020-x', 'DS02-Dana-K'),
                                  (('SUP19',), 'SUP18-erin', 'SUP19-Dana-K'), (('C08',), 'master', 'c08-dana-k'), (('C08',), 'C08-other', 'c08-dana-k'),
                                  (('MA01',), 'master', 'MA01-Dana-K'), (('MA01',), 'MA01-mine', 'MA01-mine'), (('ST01',), 'master', f'ST01-{today}-Dana-K'),
                                  (('ST01',), 'ST01-FU261126-x', 'ST01-FU261126-x'), (('ST01',), 'st01-x', 'st01-x'),
                                  ((), 'feature-x', 'feature-x'), ((), '', '(detached)')):
            r, line = self.gaps(*arg, branch=branch)
            self.assertEqual((r.returncode, line), (0, o_gaps_line(want, REPO, 1 if want == 'c08-dana-k' else None)), f'{arg} on {branch!r}: {r.stderr}')
        for branch, key in (('SUP19-erin', 'SUP19'), ('sup19-fu261126-erin', 'SUP19'), ('ZZ99-c07-bob', 'C07'), ('feature-x', 'feature-x'),
                            ('feat/a@b', 'feat_a_b')):  # the first whole token naming a package, a claim-shaped one or not
            self.gaps(branch=branch)
            self.assertEqual(self.key, key, f'no argument on {branch}')
        r, line = self.gaps('nothing', branch='SUP19-erin')
        self.assertEqual((self.key, line), ('SUP19', o_gaps_line('SUP19-erin', REPO)))
        self.assertIn('WARNING no package id in "nothing": the branch and worktree names decide', r.stdout.split('\n'))
        r, line = self.gaps('C08', branch='master', role='maintainer')
        self.assertEqual(line, 'role maintainer: step 7 lands on master')
        r = self.run_py(GAPS_PY, 'DS02', cwd=self.root, role='contributor', cfg={'compprog.repo': 'fork/Lib'})
        self.assertIn(o_gaps_line('DS02-Dana-K', 'fork/Lib'), r.stdout.split('\n'), 'compprog.repo override')
        r, line = self.gaps('DS02', branch='master', gh=False)
        self.assertEqual(line, o_gaps_line('DS02-Repo-User', REPO), 'gh missing: git user.name')
        self.gh_set('prs', fail='HTTP 401\n')
        self.calls()
        r, line = self.gaps('DS02', branch='master')
        self.assertEqual(line, o_gaps_line('DS02-Repo-User', REPO), 'claims SKIP: git user.name')
        self.assertEqual(self.api_calls(), [], 'after a SKIP neither gaps.py nor its brief asks gh for the login')
        self.prs(SYN_PRS)
        r, line = self.gaps('DS02', role=None, branch='master')
        self.assertEqual(line, o_gaps_line('DS02-Dana-K', REPO), 'unset role is contributor')
        r = self.run_py(GAPS_PY, 'DS02', cwd=self.root, role='boss')
        self.assertEqual(r.returncode, 1)
        self.assertIn("'boss'", r.stderr)


class Real(Base):
    """The real repository, read only, with role and gh overridden."""
    def setUp(self):
        super().setUp()
        self.data = json.loads((ROOT / '00-Guidelines/13-Plan/packages.json').read_text())
        self.pl = self.data['packages']
        self.gh_set('user', out='alice\n')
        self.prs([])

    def oracle_next(self, role, prs):
        cl = o_claims(prs, self.data)
        me = 'alice' if cl or role == 'contributor' else ''
        return o_ready(self.data, o_block(role, me, cl, self.data)), cl

    def first(self, cond):
        p = next((p for p in self.pl if p['status'] != 'verified' and cond(p)), None)
        if p is None:
            self.skipTest('SKIP: the real plan has no such package')
        return p

    def test_real_show_stop_and_claims(self):
        f = self.first(lambda p: p['model'] == 'fable')
        with self.environ('contributor'):
            out = PLAN.show(ROOT, f['id']).split('\n')
        self.assertEqual(out[1:3], ['Role: contributor; claims: none open',
                                    f'STOP: {f["id"]} is maintainer-only (Fable); pick another package (`plan.py ready`).'])
        o = self.first(lambda p: p['model'] == 'opus')
        self.prs([pr(7, f'{o["id"].lower()}-bob', 'bob', True), pr(9, f'{o["id"]}-alice', 'alice')])
        for role in ('contributor', 'maintainer'):
            with self.environ(role):
                out = PLAN.show(ROOT, o['id']).split('\n')
            self.assertEqual(out[1:3], [f'Role: {role}; claims: 1 open', f'STOP: {o["id"]} is claimed by @bob in draft pull request #7 '
                                        f'({o["id"].lower()}-bob); pick another package (`plan.py ready`).'])
        mine = f'{o["id"]}-alice'
        self.prs([pr(9, mine, 'ALICE')])
        with self.environ('contributor'):
            out = PLAN.show(ROOT, o['id']).split('\n')
        here = git(ROOT, 'branch', '--show-current').strip()
        self.assertEqual(out[2], f'Claimed by you: pull request #9 on {mine}' + ('.' if here == mine
                                 else f'; work on it after `git fetch origin {mine} && git switch {mine}`.'))
        for open_fu in (False, True):  # a verified package's claim names its follow-ups while any is open (user decision 2026-11-26)
            v = next((p for p in self.pl if p['status'] == 'verified' and p['model'] == 'opus' and bool(p.get('followups')) == open_fu), None)
            if v:
                self.prs([])
                with self.environ('contributor'):
                    out = PLAN.show(ROOT, v['id']).split('\n')
                fu = f'FU{datetime.date.today():%y%m%d}' if open_fu else None
                want = o_claim_branch(v['id'], fu, here, {}, 'alice')
                self.assertEqual(out[2], o_claim_line(False, v['id'], fu, want, REPO, here=here == want), f'a verified package, follow-ups {open_fu}')

    def test_real_show_unclaimed(self):
        p = self.first(lambda p: p['model'] == 'opus' and not p['targets'])
        branch = git(ROOT, 'branch', '--show-current').strip()
        for cfg, repo in ((None, REPO), ({'compprog.repo': 'fork/x'}, 'fork/x')):
            with self.environ('contributor', cfg=cfg):
                cb = o_claim_branch(p['id'], None, branch, {}, 'alice')
                self.assertEqual(PLAN.show(ROOT, p['id']).split('\n')[2], o_claim_line(False, p['id'], None, cb, repo, here=branch == cb), repo)
        with self.environ('maintainer'):
            self.assertEqual(PLAN.show(ROOT, p['id']).split('\n')[1:3], ['Role: maintainer; claims: none open', ''])

    def test_real_launch_one_effort_per_preset(self):
        """Every package's brief prints its preset's own effort, whatever its size (CLAUDE.md, Models and Delegation)."""
        want = {}
        for f in (ROOT / '.claude/agents').glob('*-session.md'):
            head = [l.split(':', 1) for l in f.read_text().split('---')[1].strip().split('\n')]
            meta = {k.strip(): v.strip() for k, v in head}
            want[meta['model']] = f'launch: claude --agent {meta["name"]} --effort {meta["effort"]}'
        sizes = set()
        with self.environ('maintainer'):
            for p in self.pl:
                if p['model'] == 'fable' or p['size'] == 'XL':
                    first = PLAN.show(ROOT, p['id']).split('\n')[0].split(' | ')
                    self.assertEqual(first[5], want[self.data['models'][p['model']]], p['id'])
                    sizes.add((p['model'], p['size']))
        self.assertIn('fable', {m for m, _ in sizes})
        self.assertGreater(len({s for m, s in sizes if m == 'fable'}), 1)

    def cli(self, *args, role):
        return self.run_py(PLAN_PY, *args, cwd=self.tmp, role=role)

    def check_cli(self, role, prs, info=''):
        self.prs(prs)
        want, cl = self.oracle_next(role, prs)
        r = self.cli('next', role=role)
        self.assertEqual((r.returncode, r.stdout), (0, want + '\n') if want else (1, ''), f'{info} {r.stderr}')
        r = self.cli('status', role=role)
        label = next((p['label'] for p in self.pl if p['id'] == want), '')
        self.assertEqual(r.stdout.rstrip('\n').split('\n')[-2:], [o_line(role, cl, ''), f'Next: {want} — {label}' if want else
                                                                  'Next: none ready (all verified, blocked or claimed).'], info)
        r = self.cli('show', 'next', role=role)
        self.assertEqual((r.stdout.split(' — ')[0], r.returncode) if want else (r.stderr.strip(), r.returncode),
                         (want, 0) if want else ('No package is ready', 1), info)
        return want

    def test_real_next_status_show_next(self):
        for role in ('contributor', 'maintainer'):
            want = self.check_cli(role, [])
            if want:
                self.check_cli(role, [pr(3, f'{want}-bob', 'bob')], f'{role}: {want} claimed by bob')
                self.check_cli(role, [pr(3, f'{want.lower()}-alice', 'Alice')], f'{role}: {want} claimed by you')

    def test_real_all_claimed(self):
        fu = f'FU{datetime.date.today():%y%m%d}-'  # a verified package with open follow-ups is ready work, claimed on their branch
        prs = [pr(i + 1, f'{p["id"]}-{fu if p["status"] == "verified" else ""}bob', 'bob') for i, p in enumerate(self.pl) if o_pending(p)]
        self.assertIsNone(self.check_cli('maintainer', prs))

    def test_real_next_random(self):
        rng = random.Random(SEED + 4)
        open_ = {'packages': [p for p in self.pl if o_pending(p)][:30]}
        for r in range(4 if MODE != 'stress' else max(4, ROUNDS // 20)):
            prs = rand_prs(rng, open_, ['bob', 'alice', 'ALICE'], rng.randint(0, 25))
            self.check_cli(rng.choice(['contributor', 'maintainer']), prs, self.fail_info(round=r, prs=json.dumps(prs)))

    def test_real_ready_text(self):
        rows = o_ready_rows(self.data)
        opus = [pid for pid, _ in rows if next(p for p in self.pl if p['id'] == pid)['model'] == 'opus']
        prs = [pr(4 + i, f'{pid}-{u}', u, i == 0) for i, (pid, u) in enumerate(zip(opus[:2], ('bob', 'alice')))]
        self.prs(prs)
        for role in ('contributor', 'maintainer'):
            self.check_ready_text(ROOT, role, 3, self.data, prs)

    def test_real_ready_text_random(self):
        rng = random.Random(SEED + 5)
        ready = {'packages': [p for p in self.pl if p['id'] in {pid for pid, _ in o_ready_rows(self.data)}]}
        for r in range(3 if MODE != 'stress' else max(3, ROUNDS // 20)):
            prs = rand_prs(rng, ready, ['bob', 'alice'], rng.randint(0, 15))
            self.prs(prs)
            self.check_ready_text(ROOT, rng.choice(['contributor', 'maintainer']), rng.randint(1, 6), self.data, prs)

    def test_real_rooms(self):
        """Every package of the real plan with work left (SUP34; quick: the first 12 and 4 verified with follow-ups): gaps.py's
        printed facts within the room of /finish's SKILL.md, and /package's brief.py, run without its start record, within
        the room of its SKILL.md in both roles, with the first line of plan.py's brief whole, its Focus line, the migration lines,
        every follow-up, cut or whole, and a contributor's claim commands whole; gh faked, without claims, eight runs at a time, the
        facts files restored afterwards."""
        import concurrent.futures
        import time
        ids, done = ([p['id'] for p in self.pl if (p['status'] == 'verified') is v and (not v or p.get('followups'))] for v in (False, True))
        ids = ids[:12] + done[:4] if MODE == 'quick' else ids + done
        many = {p['id']: len(p.get('followups', [])) for p in self.pl}
        rooms = {s: max(o_room((ROOT / '.claude/skills' / s / 'SKILL.md').read_text()), FLOOR) for s in ('finish', 'package')}
        probe = f'import sys; sys.path.insert(0, {str(BRIEF_PY.parent)!r}); import brief; print(brief.text(sys.argv[1]))'
        jobs = [(GAPS_PY, (i,), 'finish', 'maintainer') for i in ids] + [('-c', (probe, i), 'package', r) for i in ids for r in ('maintainer', 'contributor')]
        fable = {p['id'] for p in self.pl if p['model'] == 'fable'}
        t0 = time.monotonic()
        with real_facts(), concurrent.futures.ThreadPoolExecutor(8) as pool:
            results = list(pool.map(lambda j: self.run_py(j[0], *j[1], cwd=ROOT, role=j[3]), jobs))
        print(f'  {len(ids)} open packages, {len(jobs)} runs in {time.monotonic() - t0:.1f} s', file=sys.stderr, flush=True)
        worst = {}
        for (script, args, skill, role), r in zip(jobs, results):
            info = f'{skill} {args[-1]} {role}: {len(r.stdout)} characters, room {rooms[skill]}\n{r.stderr[-1500:]}'
            self.assertEqual(r.returncode, 0, info)
            self.assertLessEqual(len(r.stdout), rooms[skill], info)
            if skill != 'finish':
                self.assertRegex(r.stdout.split('\n')[0], rf'^{args[-1]} — .* \| launch: (none \(.*\)|claude --agent \S+ --effort \w+( \| this session: .*)?)$', info)
                self.assertTrue( f'\nMigration work of {args[-1]} ' in r.stdout, info)
                self.assertIn('\nFocus: ', r.stdout, info)
                self.assertTrue(all(f'\n{n}. ' in r.stdout for n in range(1, many[args[-1]] + 1)), info)
                if role == 'contributor':
                    self.assertRegex(r.stdout, r'\nSTOP: ' if args[-1] in fable else r'\nUnclaimed: claim .* --repo \S+`\.\n', info)
            worst[skill] = max(worst.get(skill, 0), len(r.stdout))
        print(f'  largest printed: {worst}, rooms {rooms}', file=sys.stderr, flush=True)

    def test_real_gaps_role_line(self):
        branch = git(ROOT, 'branch', '--show-current').strip()
        p = self.first(lambda p: p['model'] == 'opus')
        for role in ('contributor', 'maintainer'):
            want = o_claim_branch(p['id'], None, branch, {}, 'alice')
            with real_facts():
                r = self.run_py(GAPS_PY, p['id'], cwd=ROOT, role=role)
                lines = r.stdout.split('\n')
                key = lines[lines.index('### Target') + 1][4:].split(' | ')[0]
                facts = ROOT / '.claude/finish' / f'{key}.facts.txt'
                self.assertTrue(facts.is_file() and any(l.startswith(f'Full facts: .claude/finish/{key}.facts.txt ({len(facts.read_text())} characters)')
                                                        for l in lines), r.stdout[:800])
                self.assertFalse((ROOT / '.claude/finish' / f'{key}.facts.md').exists())
            self.assertEqual(key, p['id'])
            i = lines.index('### Target') + 2
            i += lines[i].startswith('WARNING ')
            self.assertEqual((r.returncode, lines[i]), (0, o_gaps_line(want, REPO) if role == 'contributor' else 'role maintainer: step 7 lands on master'),
                             r.stderr)



class Usage(Base):
    """context_usage.py run on transcripts below a temporary HOME."""

    def entry(self, uid, mid, context, output, day='2026-12-20', effort='high'):
        """One reply: `context` tokens split over the three input counts, 10 of them fresh and 100 written to the cache."""
        usage = {'input_tokens': 10, 'cache_creation_input_tokens': 100, 'cache_read_input_tokens': context - 110, 'output_tokens': output}
        return {'type': 'assistant', 'uuid': uid, 'timestamp': f'{day}T10:00:00Z', 'effort': effort,
                'message': {'id': mid, 'model': 'claude-opus-5-6', 'usage': usage}}

    def command(self, uid, text, day='2026-12-20'):
        name, _, args = text.partition(' ')
        return {'type': 'user', 'uuid': uid, 'timestamp': f'{day}T09:00:00Z',
                'message': {'content': f'<command-name>{name}</command-name>\n<command-args>{args}</command-args>'}}

    def usage(self, *args):
        r = subprocess.run([sys.executable, str(USAGE_PY), *args], cwd=self.repo, capture_output=True, text=True, timeout=60,
                           env=dict(self.env(), HOME=str(self.tmp / 'home')))
        self.assertEqual((r.returncode, r.stderr), (0, ''))
        return r.stdout.splitlines()

    def test_context_usage(self):
        folder = self.tmp / 'home/.claude/projects' / re.sub(r'[^A-Za-z0-9]', '-', str(self.repo.resolve()))
        (folder / 'one/subagents').mkdir(parents=True)

        def write(name, entries, tail=''):
            (folder / name).write_text(''.join(json.dumps(e) + '\n' for e in entries) + tail)
        first = [self.command('u0', '/effort high'), self.command('u1', '/package C04 x'), self.entry('a1', 'm1', 600_000, 1000),
                 self.entry('a2', 'm1', 600_000, 3000), self.entry('a3', 'm2', 900_000, 2000), {'type': 'system', 'subtype': 'compact_boundary', 'uuid': 's1'},
                 {'type': 'attachment', 'uuid': 'd1', 'attachment': {'type': 'diagnostics', 'text': 'x changes signedness, y changes signedness'}}]
        write('one.jsonl', first, 'no json\n' + ' ' * 4000 + '\n')  # the larger file is read first, so the copy adds only its own entry
        write('two.jsonl', first + [self.entry('b1', 'm3', 550_000, 500)])
        write('old.jsonl', [self.command('c0', '/finish C04', '2026-12-01'), self.entry('c1', 'm4', 20_000, 100, '2026-12-01')])
        write('one/subagents/agent.jsonl', [self.entry('e1', 'm5', 900_000, 700, effort='xhigh')])
        (folder / 'one/subagents/agent.meta.json').write_text('{"agentType": "reviewer"}')
        out = self.usage('--windows', '800000')
        self.assertEqual(out[0], '2 sessions (first command /package, since the start); tokens in M = millions')
        # one: 600k then 900k = 1.5M, output 3,000 + 2,000; at an 800k window the second call restarts at 60k: 0.66M, one compaction, 56% less
        self.assertEqual([l.split() for l in out[2:4]],
                         [['2026-12-20', '/package', 'C04', '2', '900k', '2M', '5k', '1', '1', '1M', '2M', '1M', '(1,', '56%)'],
                          ['2026-12-20', '/package', 'C04', '1', '550k', '1M', '0k', '0', '0', '0M', '1M', '1M', '(0,', '0%)']])
        self.assertEqual(out[4:], ['totals: main input 2M, subagent input 1M, compactions 1, sign-conversion diagnostics 2'])
        self.assertTrue(self.usage('--skill', '')[0].startswith('3 sessions (first command any, since the start)'))
        self.assertTrue(self.usage('--skill', '', '--since', '2026-12-02')[0].startswith('2 sessions'))
        split = [l.split() for l in self.usage('--split')]
        self.assertIn(['opus-5-6', 'high', '3', '2M', '0.0M', '0.01M'], split)
        self.assertIn(['reviewer', 'opus-5-6', 'xhigh', '1', '1M', '0.0M', '0.00M'], split)


if __name__ == '__main__':
    args = _00_tool_tests.parser(__doc__, 300, 'random rounds per random test in stress mode').parse_args()
    MODE, SEED, ROUNDS = args.mode, args.seed, args.rounds
    suite = _00_tool_tests.tests((Units, Facts, Synthetic, Real, Usage), args.k, lambda n: MODE != 'quick' or n not in RANDOM)
    print(f"plan role/claim checks: mode={MODE} seed={SEED} rounds={ROUNDS if MODE == 'stress' else '-'} tests={suite.countTestCases()}", flush=True)
    raise SystemExit(_00_tool_tests.run(suite, args.k))
