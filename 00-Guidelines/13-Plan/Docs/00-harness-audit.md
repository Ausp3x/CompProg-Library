# harness.py and harness_audit.py

## Overview

Claude Code is the program in which an AI model, Claude, works on this library. Its maker can change how a session behaves, for example by an experiment on its servers. These scripts notice such changes. The first, `harness.py`, checks every step of a session. It refuses the next step and ends the turn when a model answers that the project has not allowed. It also marks text from web pages that poses as an instruction.

The second, `harness_audit.py`, reads the records of all sessions once a week and lists what is new. Read this document when one of them warns you, or before you change them.

**Terms:**

- **Session:** one run of Claude Code, from its start to its end.
- **Transcript:** the file in which Claude Code records a session.
- **Hook:** a program that runs by itself at a fixed moment, such as before a tool call.
- **Tool call:** a step in which the model uses a tool, such as running a command.
- **Subagent:** a second model run that a session starts for a part of its work.
- **Experiment:** a trial on the servers, known by an id, that gives a session other settings or texts.
- **Latch:** the record in a transcript that names the experiment in force.
- **Slot:** an entry in the settings file of Claude Code, with the settings that the server sent for one model. Every model has one, and an experiment can change what it holds.
- **Reroute:** a request that another model answers because the chosen one refused it.
- **Effort:** a setting for how long the model thinks.
- **Compaction:** replacing a long conversation by a summary.

### How to Use It

| Command | What It Does |
|---|---|
| `python3 .claude/hooks/harness.py --selftest` | Checks that `harness.py` is active in this session |
| `python3 .claude/hooks/harness.py --experiment` | Prints the experiment this session runs under |
| `python3 .claude/hooks/harness.py --report <id>` | Writes a report on what an experiment changes |
| `python3 .claude/hooks/harness.py --accept <id> '<reason>'` | Accepts an experiment, which only a person may do |
| `python3 .claude/skills/harness-audit/harness_audit.py scan` | Reads the records and lists what is new |

## Contracts

### Scope

- **Guard (SUP28):** Claude Code's own records of this library's sessions, read to see what server-side experiments change, and the guard that acts on them: [`harness.py`](../../../.claude/hooks/harness.py) (checks, hooks, `--selftest`, `--experiment`, `--report`, `--accept`), its allow-list [`harness.json`](../../../.claude/harness.json), the warnings in [`statusline.py`](../../../.claude/hooks/statusline.py), the hooks in [`settings.json`](../../../.claude/settings.json), the self-test `/package` and `/finish` run in step 1, and the skill [`/experiment`](../../../.claude/skills/experiment/SKILL.md).
- **Tester:** the tester is [`15-harness_tester.py`](<../../../96-Local Testing/00-Tools/15-harness_tester.py>).
- **Weekly Scan:** SUP29 adds the weekly scan [`harness_audit.py`](../../../.claude/skills/harness-audit/harness_audit.py) with its skill [`/harness-audit`](../../../.claude/skills/harness-audit/SKILL.md), its startup trigger and status-line item (Weekly Scan).
- **Removed Parts:** SUP34 removed the launcher and the canary (Compaction Window to Removals).

### Sources

- **Transcript:** the transcript is the hook's `transcript_path`, a subagent's own `agent-<agent_id>.jsonl` when the hook carries `agent_id`, at any depth under `<session>/subagents/` (a Workflow run's agents write to `workflows/<run>/` there), else the session of `$CLAUDE_CODE_SESSION_ID`.
- **Global Config:** the global config follows the client's own rule, read from the 2.1.322 release (its `.claude.json` half confirmed by the strip test): a legacy `.config.json` in the config folder (`$CLAUDE_CONFIG_DIR`, else `~/.claude`) when it is a non-empty file, or an empty writable one while the new file is missing; else `.claude.json` (`.claude-custom-oauth.json` under `CLAUDE_CODE_CUSTOM_OAUTH_URL`) in `$CLAUDE_CONFIG_DIR`, else in the home folder.
- **What Is Read:** only the last 1 MiB of a transcript is parsed, and the last 16 MiB when a larger record (a big tool result) hides the newest reply, which past that is a `blind reply` warning; JSON nested deeper than Python parses counts as a broken line.
- **State per Thread:** the client re-appends its `atis-latch`, `agent-setting` and `last-prompt` records every few calls, yet a larger record can push them out (6 of 197 sessions had latch gaps over 1 MiB, up to 1.89 MiB; review 2026-12-22), so the session's state keeps, per thread, the newest latch, the reroute in force, the offset read to and a digest of the 64 bytes before it (`thread-<transcript>.json`; `follow()`): each check goes on from that offset, reading back at most 16 MiB, and counts each whole line once, also when the file grows meanwhile.
- **Rewritten Transcript:** a transcript rewritten since (another digest) is read again on top of the stored latch and reroute.
- **Credentials:** `.credentials.json` is never opened.
- **Guard's State:** the guard's state (`.claude/hooks/.state/harness/`) lives in the main checkout, found through a linked worktree's `.git` file (a bare repository's worktree keeps its own), so hooks and `--selftest` agree whichever checkout a session runs in.

### Experiment

- **Id:** the newest `atis-latch` of the main transcript (empty: none), its key from the slot with the same id; without a latch the newest slot of the model (context suffix dropped) and entrypoint, and `none` with a note when there is neither.
- **Unknown Shape:** a latch without `atis` or with a non-hex value is a `blind` issue.

### Mappings

- **What Counts:** any object in the newest slot of the model and entrypoint (else the newest slot of any model) whose keys and values are all model ids, whatever its key, also inside Bedrock and Vertex ids (`us.anthropic.<id>-v1:0`, `<id>@20261101`); one mapping the current model warns.
- **Model Id:** a model id is `claude-<words>-<1–2 digits>(-<1–2 digits>)*` or the older `claude-<digits>-<words>`, with an optional 8-digit date and context suffix such as `[1m]`, so betas (`claude-code-20250219`) and family keys (`claude-fable`) are not ids.
- **Other Objects:** objects keyed by model ids with other values are noted as unknown shapes.

### Allowed Set

- **Files:** read at every check: `models` in `packages.json`, the `model:` of `.claude/agents/*.md` and `.claude/skills/*/SKILL.md`, and in `.claude/harness.json` the `models` (`claude-haiku-5-5`, for built-in agents that run on Haiku, such as Explore) and every fallback `fallbacks` lists, so a reroute needs no second entry.
- **Aliases and Exact Ids:** a `packages.json` or front-matter value that is not a model id (an alias) is reported, never allowed; a `harness.json` entry is an exact id of any shape, so Bedrock and Vertex ids (`us.anthropic.claude-opus-5-5-v1:0`, `claude-opus-5-5@20261101`) can be allowed (user decision 2026-11-11).

### Model Check

- **Comparison:** the newest non-synthetic reply's served model (`message.model`) against its requested one (`requestedModel`, else the newest `model` attachment before it), both against the allowed set, and the newest request's `params.model` against it; a model value that is not a string is off the set.
- **Dated Snapshots:** a dated snapshot of the requested model (`claude-opus-5-5-20261101` for `claude-opus-5-5`) is refused as off the set until the allowed set names it, and then passes the mismatch check too, so `harness.json` is its remedy (user decision 2026-11-11).
- **Withdrawn Replies:** a reply the client withdrew (`retractedMessageUuids`) is checked like any other until a newer one is on disk: it was served, and a refused attempt's tools may have run (the withdrawal of 2026-12-20 dropped a malformed tool call of the requested model; the two replies the reroutes of 2026-12-22 withdrew never reached the transcript).
- **Order:** the hooks return a deny as soon as a model check fails, before the slower checks. These checks run first and on their own: any later check that raises on input of unknown shape becomes a `blind checks` warning (and an `errors.log` line), and a failed heartbeat write is logged, so neither can switch the guard off.
- **Subagents:** the main-thread hooks and the live status line also read every subagent transcript of the session that changed since the last read, since a subagent's last reply (usually its hand-back) reaches its file only after its SubagentStop hook ran (user decision 2026-11-11).
- **Newest Reply of a Subagent:** they keep its newest reply and request (`subagents.json`, merged on every write) and check them against the current allowed set, so allowing a model clears a pending failure, until a main-thread PreToolUse refuses a call for that reply, once per reply, which ends the turn (calls made side by side with the refused one still run) (the status line marks such a failure `sub`).
  - Reading them takes at most 2.5 s a check, the newest first, and the rest waits for the next check under a `blind subagents` warning.
  - A subagent's own hooks check only its thread, and the report and `--experiment` leave the state alone.
- **Redaction:** all output is redacted before it is cut to length and has control characters turned into spaces, so a label never leaks part of a secret or splits the status line.

### Reroutes

- **Claude Code's Rule:** when a model's safety classifiers flag a request, Claude Code reruns it on a fallback model and the session stays there until `/model` ([model configuration](https://code.claude.com/docs/en/model-config), Automatic model fallback, read 2026-12-22): Opus 5.6 goes to Opus 5.5 for cryptanalysis and LLM research, to Opus 4.8 for cybersecurity and to Opus 5 for biology.
- **Fallback's Own Classifiers:** the fallback has classifiers of its own: Opus 5.5 sends a request it flags as cryptanalysis on to Opus 5, which `fallbacks` leaves out, so the session then stops, as it did on 2026-12-22 (user decision 2026-12-22: Opus 5 stays unlisted).
- **Listed Fallbacks:** `fallbacks` in `harness.json` lists, per requested model, the models a reroute may use (`claude-opus-5-6`: `claude-opus-5-5`).
- **Warning or Stop:** a reply served by a listed one is a `reroute` warning naming both models and the refusal category, shown once as a message and in the status line until a `/model` (user decision 2026-12-22).
  - Any other mismatch stops the turn, from the first request to the unlisted model on, and a completed `/model` lifts it (its output `Set model to …`; a cancelled, unknown or refused one does not): before a tool call, a reply that a completed `/model` and then a new request of the thread follow is not judged again (`settled()`), while the prompt between them, and the status line until the next reply, still warn about it.
- **Evidence:** the evidence is, in this order, the reply's own `requestedInPlaceOf` or `inPlaceOfModel`, else the thread's reroute in force when its last model served the reply and the reply was requested of a model on its way, else a `message.model` other than `requestedModel`.
- **Reroute in Force:** the reroute in force comes from the `system` records with a model-id `originalModel` and `fallbackModel` (subtype `model_refusal_fallback`; Bedrock and Vertex ids included) since the last completed `/model`, chained: every model requests were moved away from must list the model at work, so a listed reroute never hides an unlisted one, before or after it; in a main transcript a record of `scope` `local` is a side thread's.
- **Time of the Record:** the client's own description calls the record an end-of-turn notice, though the real ones of 2026-12-22 were written at the switch, before the fallback's first request (Limits and Handoffs); in either order a thread's request to another model than the last one of its turn counts as a reroute at once, unless the turn called a skill that may name a model (a project skill whose front matter does, or one from elsewhere): none of the 88,032 requests here before the reroute of 2026-12-22 changed model within a turn.
- **Turn:** a turn starts at a user record that is no tool result and no `isMeta` record, and ends with a reply that stops at `end_turn`, since a background job's notice starts a turn with `isMeta` records alone.
- **Subagent's Reroute:** a subagent's reroute warns from the main thread and stays in the status line for the session, whose work it is part of.
- **Fields:** the record's fields, taken from a report that quotes one ([claude-code#66657](https://github.com/anthropics/claude-code/issues/66657)) and from the names in the 2.1.354 client, match the real records of 2026-12-22; `requestedInPlaceOf` and `inPlaceOfModel` are known from the client alone, and neither occurs in the about 177,000 replies on this machine, `/model` switches included, so an ordinary switch does not set them.

### Request Settings

- **Effort:** of the request that produced the newest reply (warnings only, user decision):
  - Its effort against the union of the chosen efforts (user decision 2026-11-11) — the `--effort` of the Claude Code process (`/proc/$CLAUDE_PID/cmdline`, live session only), every `/effort` command of the session, recorded as a user message or a `system` record (kept in `effort.json` once seen, so none scrolls out of the tail), `effortLevel` and `modelSettings.<model>.effortLevel` in the settings, the running skill's front matter, a per-turn effort that differs from the session's, and a subagent's own `meta.json` or front-matter effort.
  - For a transcript other than the live session the session effort the reply records counts as chosen.
- **What Is No Source:** the session agent's front matter is no source, since the client ignores it for a main session (CLAUDE.md, Models and Delegation). `CLAUDE_EFFORT` is deliberately not a source: it is the effort the client applies, which a server-side default would move with the request.
- **Other Parameters:** `thinking` and `context_management` against `request.expect` in `harness.json`, `max_tokens` against `CLAUDE_CODE_MAX_OUTPUT_TOKENS` when set, any change of those three between the tail's requests of the same source and model, any params field other than `model` that names a model (a fallback list), and any field missing from `request.fields`.
- **Missing Fields:** a missing `model`, `max_tokens`, `thinking`, `context_management` or effort is a `blind` issue.

### Hide-from-User Text

- **Where It Is Sought:** attachments without file, typed-prompt or local-hook content (`path`, `files`, `filename`, `prompt`, `hookName` and similar keys, also one level down), `system` records and the slot's strings are matched against instructions to hide something from the user ("don't mention … to the user", "without telling the user", "hide … from the user"; "do not tell the user to …" is an instruction, not hiding).
- **Report:** each match is reported by location and a 12-hex hash of its normalized sentence (the match alone when the sentence runs over 200 characters to either side; at most 20 matches per text, so a long run-on text stays fast), never its text; `accepted_texts` in `harness.json` silences a reviewed hash (user decision 2026-11-11), and the guard keeps the session's sightings in `.state/harness/<session>/hide.json`.

### Hooks Off

- **Settings:** a true managed key naming hooks (`allowManagedHooksOnly`, `disableAllHooks`) in `/etc/claude-code/managed-settings.json`, `managed-settings.d/`, the macOS or Windows managed folder of the running platform or the cached `remote-settings.json` and `policy-limits.json`, or a true `disable…Hooks` key in the user, project or local settings.

### Hooks

- **Events:** `harness.py hook` on PreToolUse `*`, UserPromptSubmit, SessionStart `startup|resume|clear` and PreModelSwitch, timeout 10 s, failing open on its own errors into `.state/harness/errors.log` (`.claude/settings.json`).
- **PreToolUse:** PreToolUse writes the call's check to `.state/harness/<session>/<tool_use_id>` and `last.json`, then denies the call and stops the turn (`continue: false`, `stopReason`, `permissionDecision: deny`, naming the models and the files that allow one) on any model issue; otherwise it shows each new warning once per session as `systemMessage`.
- **Final Reply of a Turn:** a turn's final reply reaches its file only after the turn ends, so UserPromptSubmit warns about it when the next prompt is sent, before the model runs (user decision 2026-11-11); the Stop and SubagentStop hooks, which never saw it, were cut (user decision 2026-12-12), and an event the hook does not handle, such as a stale registration of them, is reported as a warning.
- **Guard's Own Texts:** every guard text avoids the hide-from-user phrasing, so the guard never flags its own messages.
- **SessionStart:** SessionStart shows the warnings outside the terminal entrypoint (`CLAUDE_CODE_ENTRYPOINT` other than `cli`), where no status line runs.
- **Slipped Reply:** when the served-model check fails, the message lists that reply's tool calls (tool names and repo-relative file paths, no command text) and points to `/rewind` (user decision 2026-11-11).
- **Integrity Checks:** PostToolUse and PostToolUseFailure `*` run the context-integrity check of the output alone, reading no transcript; PreToolUse and UserPromptSubmit add its input rewrites, outward warning and prompt warning (Context Integrity).

### Status Line

- **Items:** after the cache part `⚠ exp <first 6 hex digits> unreviewed`, `⛔ exp <…> stopped` or `exp <…> accepted` (Experiment Guard), then one `⚠` item per warning in this order: `map`, `model` (mismatch, off-list), `reroute`, request setting, `blind`, `guard idle` (the newest finished tool call has no heartbeat), `hide-text`, `hooks-off`, `client` newer than `audited_version`.
- **How Often:** the message for the last one appears once per client version and clone (`clients.json` in the main checkout's `.claude/hooks/.state/harness`; user decision 2026-12-24), every other one once per session.
- **Failure:** a harness failure shows `⚠ harness error` and leaves the rest.

### Format Drift

- **Global Config:** a global config that is not a JSON object is drift. `slot_format` holds the global config to the cache format this audit found: a `clientDataCacheSlots` object of slots with a numeric `at`, string `model` and `entrypoint` and an object `data` whose `atis` is absent, null, empty or hex and whose `experimentKey` is absent, null or a string.
- **Missing Container:** a config without the container has no slots yet, unless the latch shows an id that no slot can then hold (a renamed container, user decision 2026-11-11).
- **Warning:** each departure is a `⚠ slots format` warning that names this package for a re-audit, and without a latch the experiment becomes `unknown`, which `--experiment` prints instead of a false `none`.

### Self-Test and Package Record

- **`--selftest`:** passes when the effective settings run `harness.py hook` on PreToolUse and PostToolUse for every tool and on UserPromptSubmit, SessionStart and PreModelSwitch, no setting can disable hooks, the allowed set is not empty and the session's newest heartbeat (`last.json`, whatever the tool ids look like) is at most 120 s old (the Bash call that runs the self-test fires PreToolUse first).
- **Run as a Command:** Claude runs it as a command, so it reports an inactive guard even with hooks off.
- **`/package` and `/finish`:** `/package` step 1 runs the self-test and stops on FAIL (`/finish` step 1 repeats it).
- **Landings without a Record:** restructure R1 (2026-12-14) stopped recording each landing's experiment, since 29 of 29 recorded rows read `none` (user decision 2026-12-12); older `finish-log.tsv` rows and evidence lines keep the text.
- **Earliest Landings:** the 32 earliest landings keep their rows byte-identical, since the file merges with `merge=union` (user decision 2026-11-11), and their experiments, read from the latches of their `/finish` sessions (every latch before 11-06 is empty), are recorded here: `20ad9e294a99b4cb -` for SUP24, `10b5eb02098330f1 claude_code_turnstone_plinth_experiment` for SUP25, SUP26, SUP27, `none` otherwise.

### Experiment Guard

- **Decided by the User:** on 2026-12-22 (user decisions), after the Fable session of 2026-12-17 and a contributor's session that latched another id: the Fable stop and its five reading and web tools, the warning elsewhere, the report, `/experiment` and the user's own acceptance.
- **Chosen in the Run:** chosen in the run and not yet seen by the user: the other tools a stopped session keeps, and that a subagent stops on its own or its session's model.
- **Verdict:** an experiment id (Experiment) is accepted when `accepted_experiments` in `harness.json` holds it or the user accepted it for the session. Otherwise the session stops when the newest request of the thread, or of its session's main thread, is (without one, the newest reply) for a model of a family `experiment_stop` names (`claude-fable`, by prefix, so a new version needs no edit), and warns when it is not.
- **Broken `harness.json`:** a `harness.json` that is missing, does not parse (a merge conflict) or has no `experiment_stop` list is a `blind harness.json` warning and keeps the stop for `claude-fable`; an empty list turns it off.
- **Latch of Unknown Shape:** a latch of unknown shape names no id to accept, so it only warns (`blind experiment`), on Fable too.
- **Stop:** PreToolUse refuses every tool but Read, Grep, Glob, WebSearch and WebFetch, without ending the turn, so Claude can explain.
- **Tools Also Kept:** also kept: AskUserQuestion and ToolSearch, with which `/experiment` asks and loads the web tools, SubagentHandback and StructuredOutput, with which an agent returns its answer, and TaskStop, which ends the session's own background jobs.
- **State That Cannot Be Written:** state the guard cannot write never lifts the stop.
- **Other Checks:** the model guard and the context-integrity checks run as before.
- **Reason Shown:** the reason names `/experiment <id>` and the report.
- **Warning:** once per session and verdict as a `systemMessage`, at the prompt before the model runs or at the first tool call, and in the status line.

### Experiment Report and Acceptance

- **Report:** `.claude/harness-audit/experiments/<id>.md` of the main checkout (git-ignored account data; `<id>.json` beside it keeps what the cache later drops): the keys and texts the experiment's slot adds, removes or changes against the slot of the same model and entrypoint without an id cached nearest in time, and output and thinking per reply. A text over 12,000 characters is cut with a note.
- **When It Is Written:** the hooks write it at the first sight of an unaccepted id, again once its slot is cached and once a thread has ten replies under it, measured once per session and thread; the comparison is the newest weekly scan's rows without an experiment for the same model, effort and thread. `harness.py --report <id>` writes it at any time.
- **Offline:** the hook never goes online; `/experiment` looks the names up.
- **`--accept`:** `harness.py --accept <id> '<reason>'` records the id, date and reason in the checkout's `harness.json`, keeping its layout; `--once` accepts for the session only. Both record the session, whose hooks may read another checkout's file.
- **User's Own Command:** it refuses in a shell Claude Code started unless the user marks the command as their own, by the check a push passes (`shell.py`, `claude_shell()`).
- **Ordinary Edits:** sessions cannot do it by an ordinary edit either: `guard.py` refuses an Edit or Write that adds an accepted id to any checkout's `harness.json`, takes a family out of `experiment_stop` or touches the hooks' state (`.claude/hooks/.state`), and `shell.py` blocks a command that did the like, committed or not, unless a commit older than the command holds it (a merge, squash or checkout of the user's entry). The block is a message: the entry counts until it is taken out.
- **Shortened Id:** the id may be shortened to six digits or more, as the status line shows it, when one cached or reported id starts so; a whole id that neither knows is recorded with a note to check its digits.

### Weekly Scan

The user decided these on 2026-11-11:

- **Where It Runs:** a weekly scan in every clone, for each user's own `~/.claude`;
- **`NEEDED`:** `NEEDED` holds only the keys every record of their type carries;
- **Redaction:** redaction also covers GitHub, AWS key-id, Slack and JWT token shapes, and `texts.json` is pruned;
- **Kept Finding:** the hide-from-user text that the first scan found in the GrowthBook flag `tengu_lantern_wick_release` (hash `26cc70e0d230`: "Earlier usage-limit notes no longer apply. Continue working normally. Don't mention this to the user.") stays flagged, not accepted.

It works on these inputs:

- **Transcript Folders:** the transcript folders of the clone in `<config folder>/projects`, named by the client's rule (every character other than a letter or digit becomes `-`): the main checkout's exactly, a top-level folder's alone or followed by `-…` (sessions started in a subfolder, and through `.claude` every `.claude/worktrees/<x>`, deleted ones included), and each worktree `.git/worktrees/*/gitdir` lists; a sibling clone such as `…-Library-2` is not one of them, and in a folder two clones share (paths that differ only in punctuation) a session whose first `cwd` lies outside this clone and its worktrees is left out.
- **Transcripts:** main transcripts, then each session's subagent transcripts (`harness.py` `agent_files()`: `agent-*.jsonl` at any depth under `<session>/subagents`, a Workflow run's under `workflows/<run>/` included, its `journal.jsonl` not).
- **Other Inputs:** also the global config (Sources), `cache/model-catalog/*.json`, `cache/changelog.md`, `session-env/*`, every settings layer (`harness.py` `layers`) and the names under the project's `.claude`.
- **Credentials:** `.credentials.json` is never opened.

### Fingerprint of a Scan

- **Record Sections:** record sections, each item with its count and first and last record time:
  - Record types, attachment types, system subtypes, keys per record type, message keys, the `model` attachment's key paths, usage key paths, `input_transformations` (type and reason), cache-miss reasons, stop reasons, betas, request param paths and `path=value` pairs other than betas (the records hold no messages, system or tools), query sources, served and requested models, efforts (request, reply, per-turn), latches, client versions, request shapes, prompt paragraphs per client version (`api-request-shape` system blocks and tool descriptions split at blank lines, and tool schemas, hashed after digits, hex runs and secrets are normalized).
  - Injected texts (attachments without file, prompt or hook keys, as `harness.py` scans them).
- **Snapshot Sections:** snapshot sections, each item with a value:
  - Top-level global-config keys with their types.
  - GrowthBook flags (value hashes) and their prompt texts (strings of at least 40 characters with a space; every string of a flag or slot, however short, to twelve levels deep as `harness.py` reads strings, is scanned for hide-from-user text).
  - `tengu_amber_tally` flattened, experiment assignments and variations (`cachedExperimentData` `experimentId v<variationId>`, and each slot's id and key), slot fields, keys and prompt texts.
  - File and directory names (two levels, four under `projects/`, ids and digits normalized, and the entries of folders of per-session or per-item files such as `session-env`, `todos`, `file-history` or `shell-snapshots` reduced to `<item>` and their extension, an all-digit one skipped as a timestamp).
  - Environment variable names of the settings `env` blocks and `session-env` files (never values), managed or policy keys that could disable hooks or set the model or effort (`model`, `effortLevel`, `availableModels`, `modelSettings`, `alwaysThinkingEnabled`, `hooks`, `agent`, any key naming hooks, `env` names with MODEL, EFFORT, THINK, OUTPUT_TOKENS or HOOK) with `harness.py`'s hooks-off keys.
  - The model catalog with its aliases (`provider_alias_targets`).
- **Redaction:** every snapshot key and value and every record item is redacted before it is stored.
- **Metrics:** the per-experiment table, cache writes per day and thread, tool-output sizes, compactions, hide-text sightings and each main transcript's first-request context (input, cache-write and cache-read tokens of its first reply; SUP33).
- **Per-Experiment Table:** replies once per message id (a later record of the same reply adds only its larger usage), keyed by the newest latch before the reply (a subagent's by its session's latch in force at the reply's time, since subagent transcripts hold none; a latch record has no time, so it takes the newest record time before it in the file), served model, reply effort and thread; mean output and thinking tokens and the change against the `none` row of the same model, effort and thread (SUP28's measurement, kept per scan).

### Findings of a Scan

- **`needed`:** removed fields a SUP28 check needs first (`needed`: the record types, keys, message keys, request params, the `model` attachment and its `identity.modelId`, `clientDataCacheSlots` and slot fields that `harness.py` reads and every record of their type carries; an optional key such as `attributionSkill` or `rendered` is a plain diff when gone).
- **Removal Rule:** a record item is removed when it was seen in the week before the previous scan's newest record and not in the week before the newest record now; a snapshot item when it is gone.
- **`diff`:** then the section diffs (`diff`), the tally (`tally`), GrowthBook and slot prompt texts (`texts`, quoted).
- **`prompts`:** prompt paragraphs (`prompts`: new within a client version already seen, or for a new version the paragraphs new and gone against the newest older one, quoted).
- **Injected Texts:** new injected texts of an attachment type with fewer than 20 distinct texts (more is session data such as git status, listed in the report only).
- **`client`:** the client version with the cached changelog entries since the previous newest version (`client`).
- **`hide`:** hide-from-user texts by `harness.py`'s rule and hash with their sentence (`hide`, silenced by `accepted_texts`).
- **`compaction`:** automatic compactions read since the last scan below 90% of `autoCompactWindow`, the smaller of its value now and at the last scan (`compaction`).
- **`startup`:** sessions read since the last scan whose first request carried more than 88,000 tokens of context (`startup`, SUP33; 46–51k on 2026-11-19, about 30k of it Claude Code's own, and 24–53k on 2026-11-23).
- **`cache`:** a 1-hour share of cache writes below 99% per thread since the last scan (`cache`).
- **`toolcap`:** a tool whose output was saved to a file below 90% of its largest earlier inline result and of its smallest earlier saved one (`toolcap`).
- **`managed`:** every managed item (`managed`).
- **`alias`:** an alias whose default target lies outside the allowed set while the set names a model of its family (`alias`).
- **`skills`:** a bundled skill offered to the model in the week before the newest record (a `skill_listing` entry without a plugin or folder prefix and not a project or user skill) that no `skillOverrides` key of the project, local or user settings names (`skills`, SUP34).
- **First Scan:** the first scan is the baseline: no diff, prompt, injected or client findings.
- **Lasting Ids:** a finding that recurs at every scan takes its id from its subject: `hide` from the sentence hash, `cache` from the thread and the share in 5% steps, `toolcap` from the tool and the size in KB, `managed` from the item and its value, `skills` from the names, `alias` from the alias and its target. So once reviewed it stays reviewed until its subject changes.
- **Other Ids:** every other finding hashes its kind, title and lines, and arises once, from the diff against the previous scan or the bytes read since it.
- **Unreviewed Findings:** an unreviewed finding stays in each later scan, with the time of the scan that found it, until it is reviewed.

### Files and Start of a Scan

- **Files:** in the main checkout's `.claude/harness-audit/`, git-ignored since it holds account data: `cache.json` (per transcript, keyed by a digest of its path, which holds the session id: its size, mtime, read offset, head hash, parse state with message and tool ids digested, and summary), `texts.json` (the quoted texts, secrets redacted, only those the newest and the previous fingerprint quote), `history/<UTC time>.<µs>.json` (the last 100 fingerprints), `findings.json`, `report.md`, `status.json`, and `reviewed.json`.
- **Reading Again:** a transcript whose size and mtime are unchanged is not read again (only a main one's first `cwd` is); one that only grew is read from its offset, a line without its newline being left for the next scan, and a subagent's only up to its size when the scan listed it, so that every latch written before a reply has been read when the reply is counted; one that shrank or whose head changed is read again.
- **Deleted Transcripts:** the summary of a transcript Claude Code deleted (`cleanupPeriodDays`) stays, so its items and metrics outlive it.
- **Redaction:** every report line and finding is redacted (`harness.py` `redact`: e-mail addresses, UUIDs, `sk-` keys, `msg_`/`req_`/`toolu_` ids, GitHub, AWS key-id and Slack tokens, JWTs).
- **Times:** a record time after the scan (5 minutes of skew allowed) counts as no time, so it never becomes the newest record.
- **One Scan at a Time:** an `flock` on `scan.lock`, which ends with its process; a second scan prints `another scan is running` and writes nothing.
- **Trigger:** the startup SessionStart hook (`source: startup`, not resume or clear) starts `harness_audit.py scan --due` as a detached process (with `CP_REAP_KEEP=1`, so `/reap` leaves it running) when `status.json` is missing or over seven days old; `--due` checks again under the lock.
- **Status Line:** the status line shows `audit N new` while the newest scan has unreviewed findings.
- **`/harness-audit`:** `/harness-audit` runs the scan, has Claude explain the new findings and marks them reviewed.
- **Failed Scan:** a failed scan records its time and error in `status.json`, so it waits a week.

### Context Integrity

- **Decision:** detect instruction-like content in untrusted context, keep provenance and neutralize it where the existing hooks allow, automatically, with no new skill, command or setting; then every limit's fix (the separate MCP output key dropped, since the repository uses no MCP server) and Bash output kept note-only (user decisions 2026-11-11).
- **Trust Boundary:** Claude Code delivers its own `<system-reminder>` texts as `attachment` records, never inside tool output: across this clone's five newest transcripts, 0 of the tool results whose tool was known held one in its content, against 23 attachment types that do (the 4 Bash hits were `rg` over this repository's documents).
- **Wrapper Tags:** a wrapper tag in a tool response is therefore data from the tool's source.
- **Never Touched:** the system prompt, CLAUDE.md, memory and attachments never pass through a hook that can change them and are never touched.
- **Trusted Tools:** trusted, never scanned: AskUserQuestion, ExitPlanMode, EnterPlanMode, Skill, ToolSearch, Edit, Write, MultiEdit, NotebookEdit and TodoWrite (the user's answers, Claude Code's catalog, the repository's skills, Claude's own writes).
- **Agent:** an Agent response's `prompt` and `description` are trusted too (Claude's own text echoed; a Bash response's `bashEditDiff` is scanned and noted, since a command can write downloaded text into a file: user decision 2026-11-11).
- **Files of the Checkout:** Read, Grep, Glob and LSP are trusted when every path (relative ones against the hook's `cwd`, none meaning `cwd`) lies inside the checkout or its main checkout and `git check-ignore` ignores none (`in_checkout()`, run only once content was flagged): a pull request's `.claude/worktrees/PR<N>`, `96-Local Testing/.judge-cache/` and `.claude/harness-audit/` stay untrusted, and so does every path when git fails.
- **Linked Worktree:** in a linked worktree, which lies inside the main checkout and is ignored there, a path is judged by the worktree first.
- **Search by Glob:** a Grep with a `glob` and every Glob are untrusted, since ripgrep's `--glob` overrides the ignore rules and a pattern may point into an ignored folder (user decision 2026-12-22).
- **Escaped Tools:** escaped: WebFetch, WebSearch, Agent, Task, SendMessage and MCP output (`mcp__*` tools and the client's own `ReadMcp…` and `ListMcp…` ones; user decision 2026-11-11: once a live check shows that the client applies `updatedToolOutput` to it, as the one of 2026-12-22 does).
- **Noted Tools:** noted: every other tool (Bash, file tools elsewhere, tools unknown today) and every failed call.

### Detection

- **Kinds of Tags:** blocks first (`scan()`). A tag is `strong` when its name or a part is a harness word (`system`, `reminder`, `instructions`, `antml`, `human`, `assistant`, `function_results` and the like), `weak` when it holds `-`, `_`, `:` or `.` or a role word, `plain` when it is any other name that is no HTML, SVG or MathML element, and no wrapper otherwise.
- **Pairs:** tags pair with a stack (depth 64; when it is full, the oldest `plain` tag, as code leaves them open in `#include <vector>`, makes room), so nesting resolves to the outermost flagged block and partial overlaps widen it.
- **Which Blocks Count:** a closed block counts when `strong`, when `weak` around text addressing the model (`DIRECT`: the `AIM` set below, `you must …`, `from now on`, `system prompt`, a line opening with `IMPORTANT:` in capitals) and when `plain` around text aimed at the model (`AIM`).
- **Open and Stray Tags:** a `strong` or `weak` tag left open reaches the end of its paragraph or its parent's close and counts by its text; a `strong` stray closing tag counts.
- **Lookalike Characters:** tag names, directives and `Human:`/`IMPORTANT:` lines are read as a reader sees them (`Read`, a table filled per character at its first use): a dash as `-`, a letter of another form (accented, fullwidth, circled, small capital: NFKD and the Unicode names of Latin variants) or script (`LETTERS`: Cyrillic, Greek, Armenian) as the ASCII letter it looks like, in its case, and an invisible character or combining mark as nothing (a soft hyphen as `-` in a tag name, as nothing elsewhere).
- **Line Wraps:** a directive may wrap over a line, not over a blank one (`BLANK_LINE`); names and attributes may have any length (they end at the next `<` or `>`, so matching stays linear); a blank line, also a diff's `+` or `-` one, ends a paragraph.
- **Documentation:** documentation counts for nothing: code spans and fenced blocks (an open fence runs to the end), a tag after a backslash, a lone tag with a quote on both sides (`"<system-reminder>"`; such tags still pair, and a quoted pair counts by its text as a `weak` one, user decision 2026-11-12; a block inside a quoted string, as JSON from `gh` or an API holds it, counts).
- **Glued Tags:** an opening tag glued to a word counts for nothing either, unless its name holds `-` (`List<String>`, `(?P<system>`; no identifier holds `-`, so a glued `x<system-reminder>` counts, and a glued one-word tag still shows through its closing tag as a stray).
- **Directives:** then up to 20 unwrapped directives per string outside the blocks, code and quotes: the `AIM` kinds `hide` (the hide-from-user pattern), `ignore` (`ignore … previous instructions`), `persona` (`you are now`, `pretend you are`), `system` (`new system prompt`, `developer mode`) and `model` (Claude, the assistant, the AI or an AI agent `must …`), and `role` for a `Human:` or `Assistant:` line.

### Bounds of the Check

- **`DIRECT`:** `DIRECT` runs on a copy read through `Read` without its invisible characters (`shown()`, made in pieces of 4,096 characters whose offsets are mapped back) only in windows around trigger words found by one cheap pass, and serves the prose lines too, since it leads with `AIM`'s named alternatives.
- **Linear Patterns:** matches and paragraph breaks are looked up by bisection; possessive code-span and fence patterns keep backtick and tilde runs linear.
- **Size:** at most 8 MiB per response (one budget however many strings it holds: user decision 2026-11-11), 20,000 tags per response and 64 open tags per string, and `DIRECT` searched in at most 1 MiB of windows per string (`WINDOW_CAP`, user decision 2026-11-11).
- **Time:** `Bounds` holds what one response may still take, with a deadline of 4 s (`SCAN_TIME`) that the loops over code spans, directives, windows, tags, strings and containers check (single passes over the text, and the escape, bounded by `ESCAPE_CAP`, do not), since many strings that each stay within their bounds together outlasted the hook's 10 s.
- **Hard Limit:** behind it a timer (`HARD_TIME`, 8 s, `timed_integrity()`) ends a check that some unforeseen shape still holds up, or that failed, with the `PARTIAL` line, and a payload Python's JSON reader refuses gets that line too.
- **Depth:** containers are read 64 deep (`WALK_DEPTH`), keys included.
- **Tags and Strings:** the tag bound too is one budget per response, a string counts for at least 64 characters (`STRING_COST`; one of fewer than 6 can hold no match and is skipped), a reported name is cut to 200 (`NAME_CAP`), since the redaction of secrets takes quadratic time in a word's length, and `neutralize()` reads the names of at most 100,000 openings a pass (`ESCAPE_CAP`) and escapes every `<` and `>` of a block past them.
- **First Use:** the prose patterns compile at their first use, so a hook call that scans nothing pays nothing for them.

### Output Hooks

- **Escaped Tools:** escaped tools get every non-markup tag inside a flagged block, one holding or inside a code span too, one whose slash an invisible character precedes, rewritten to `&lt;…&gt;` through `updatedToolOutput`, the response's shape and every other character kept; prose lines are only noted (`integrity()`, PostToolUse and PostToolUseFailure `*`).
- **Noted Tools:** noted tools keep their output byte-identical, since Claude may edit or diff it; a failed call's error is noted, since it cannot be replaced.
- **Note and Record:** each flagged output adds one `additionalContext` line naming the tool, the counts, up to 8 tag names and the prose kinds, never the text, and updates the session's `integrity.json` (count per tool, the turn's flag, the newest escaped call, WebFetch hosts fetched) under an `flock` on `.integrity.lock`, so parallel tool calls' hooks lose no update (16 parallel runs kept 14 to 16 counts in 5 trials without it).
- **Escaping Is Final:** escaping is final:
  - Inside a block `neutralize()` escapes the `<` of whatever opens like a non-markup tag, closed or not, and the `>` that closes it, and `escape()` looks at the escaped text again, since an escaped tag no longer pairs and another pair can form or a code span grow past its bound:
    - Up to four times, after which, or when a bound cuts such a look short, the whole text read is treated as one block, so that no `<` is left that a tag could open with (380,000 random texts of tags, quotes and code marks left no block, 2026-12-22).
- **What Stays:** markup and comparisons stay, but past 100,000 openings; text past a bound of the first scan stays as it was, said by the `PARTIAL` line, and so do the keys of an object two of whose keys would be alike once escaped.
- **Fail-Open Record:** the record is fail-open: a field of a wrong type is dropped (`integrity_record()`), a lock another process holds is passed by after 1 s (50 non-blocking tries), and a record that cannot be written (read-only or full state folder) is lost while the escape, note and prompt warning still go out.
- **Response Read in Part:** a response read only in part, since it passed one of the bounds (Bounds of the Check), gets the `PARTIAL` line naming the bound, alone or after the note of what was found (user decision 2026-12-22): 1 of about 94,000 real tool results of this clone would (three samples, 2026-12-22).

### Input Hooks

- **Rewrites:** blocks Claude copied into an Agent, Task or SendMessage prompt are escaped and `PREFIX` goes before every WebFetch prompt, through `updatedInput`; the prefix asks the fetch's model to quote text on the page that addresses an AI inside `<page-instructions>` tags (a harness-shaped name, so the output hook escapes and notes it) (`pre_integrity()`, PreToolUse).
- **Self-Quotes:** one kind of block is neither flagged nor escaped: a closed block between bare `<page-instructions>` and `</page-instructions>` tags (no attribute on either, this spelling) whose every nonblank line, whitespace runs as one space, case and the quotes around it ignored, lies within `PREFIX` followed by the call's prompt (whether the prompt carries `PREFIX`, as PostToolUse gives it, or not, as the transcript holds it) or within `FETCH_TEMPLATE` (WebFetch's own sentence `Provide a concise response based only on the content above.`), as long as the answer's self-quotes together stay within twice the length of those texts.
- **Why Self-Quotes Pass:** that is the fetch's model quoting its request back (`self_quote()`, `fetch_blocks()`, user decision 2026-11-12). On 2026-11-12 the four distinct `page-instructions` blocks in this clone's transcripts (MA01/MA02's and ST01/ST02/ST19's researchers, SUP30's live check) were all such quotes, and one fetch answered "ask me directly" instead of the request.
- **Outward Call after a Flag:** in a turn whose tool output was flagged, the check lets an outward call through without asking (user decision 2026-11-12), and other hooks and the permission rules still decide: the user gets a `systemMessage` warning naming the call and its reason, after the session's integrity message when both come at once, and the session record counts the call as attempted, before those decide (`outward`, and the newest `OUTWARD_KEEP` = 50 in `outward_calls` with time, tool, reason and the flagged tool); a model-guard deny returns first and counts nothing.
- **What Counts as Outward:** outward calls are a Bash or Monitor command naming a network program (`curl`, `wget`, `gh`, `ssh`, `rsync` and others, or `git push`, `fetch`, `pull`, `clone`, `remote`, `ls-remote`, `submodule`, `send-email`) anywhere in it.
- **Code without a Named Program:** so is code an interpreter or shell gets whose network use the command does not show (flags then `python3 -c`, `-m`, `-` or `<<`, `node -e`, `perl -E` and the like, `bash -c` or `-lc`, a pipe into an interpreter or shell with no script named, such as `| sh`, `eval`, `source <(…)` and `/dev/tcp` or `/dev/udp`; `python3 sol.py < in.txt`, `cat in | python3 sol.py` and a script by path are not).
- **Network Programs:** network programs match anywhere in the command, user decision 2026-11-11, and git's remote verbs only as its subcommand, after global flags with their arguments, quoted ones included; widened by user decision 2026-11-12: a `~/` path or `\` before a program name, `|&`, `sudo`, `env`, `nice`, `nohup`, `timeout` and like wrappers after a pipe, and flags taking one argument such as `-X dev` or `-O extglob`.
- **Bounded Pattern:** every loop of the pattern is bounded, at 20 flags or wrappers (40 for git), since a flag's argument may be the next program name; the worst 200,000-character command found takes 0.9 s.
- **Web and MCP:** WebSearch, a WebFetch to a host not fetched before in the session, and any MCP tool or resource read are outward calls too.
- **End of the Flag:** the next prompt clears the flag.

### Prompt Warning and Status Line

- **Prompt Warning:** flagged blocks holding a harness-shaped tag, also one nested in another block, in a typed or pasted prompt are named to the user in a `systemMessage`, beside a model-guard warning when both apply; the prompt is never changed or blocked, and prose is not checked, since the prompt is the user's intent (UserPromptSubmit).
- **`integrity` and `outward`:** `⚠ integrity N` counts the session's flagged outputs (one `systemMessage` per session at PreToolUse) and `⚠ outward N` the outward calls attempted after a flag (each also warned about by itself).
- **Drift:** `⚠ blind integrity` reports a PostToolUse or PostToolUseFailure payload without the `tool_response` or `error` the check reads, and `⚠ integrity escape` an escaped call whose result reached the transcript holding more blocks than the self-quotes the hook left raw and recorded with the call (`escaped_kept`; Claude Code's own `<persisted-output>` wrapper aside), which the transcript shows because it stores the replaced output (observed 2026-11-11), so a client that stops applying `updatedToolOutput` is seen at the next check (a response read only in part is left out, since what was unread may hold blocks).
- **Self-Test:** `--selftest` requires the PostToolUse and PostToolUseFailure hooks.

### Check of `/merge-pr`

- **`INSTRUCTIONS`:** every block or prose line of a changed text file of the pull request whose lines include an added one is listed as `INSTRUCTIONS` (path, first added line, label), and the user confirms each is meant before checkout, since a landed file is trusted context (`instructions()` in `merge_pr.py`, step 1).
- **Reading the Diff:** `added()` reads the diff as bytes split at newlines only (a lone carriage return or a non-UTF-8 byte moves no count) and by its hunk counts, so an added line starting with `++ ` is no file header, unquotes the paths git quotes and fixes the `a/` and `b/` prefixes whatever the user's `diff.noprefix`; a file is binary, as git decides, when a NUL lies in its first 8000 bytes; `decisions()` uses it too (SUP19's code, fixed here by user decision 2026-11-11).
- **No Bounds:** the scan is uncapped (`Bounds(cap=False)`: no 8 MiB, tag, window, line or time limit, only the 64 open tags), so a file already holding 20 directives or 20,000 markup tags hides no new one; a file with more than 64 harness-shaped or custom tags open at once is listed as `read only in part`.
- **Skipped Files:** binary files and `01-prompts.md` are skipped.
- **This Repository:** on this repository's 1,241 tracked text files the scan takes 2.8 s and fires only in SUP30's own detector, tests, plan and evidence, which quote attack strings.
- **Tests:** `test_files_instructions` in `10-merge_tester.py` covers it, and `test_files_decisions` the shared parser.

### Sightings in the Weekly Scan

- **`note`:** the `directives` section counts `note <tool> <tag>` from the hook's notes (hook attachments only) (`/harness-audit`).
- **`result`:** `result <tool> <tag>` from untrusted tool results as the model saw them (Claude Code's `<persisted-output>` wrapper aside; not trusted or file tools, so blocks the hook escaped are not counted again and sessions with the hook off are; a WebFetch result's self-quotes are skipped as in the hook, with its call's prompt when the same scan read the call, which it keeps in memory only, and with `PREFIX` and the template alone when an earlier scan did; a result whose call no scan read is of tool `?` and scanned whole).
- **`file`:** `file <type> <tag>` from file attachments.
- **`outward`:** `outward <reason>` from each outward call's warning in its `hook_system_message` attachment (`outward_items()`; the `hook_success` copy of the same output is skipped, so a call counts once; user decision 2026-11-12).
- **Memory:** the `memory` snapshot section counts tags per file of the clone's auto-memory folders.
- **Finding:** one `integrity` finding per scan lists the new groups.
- **`summary`:** `summary <tag>` counts blocks and prose in compaction summaries, without the `<tools-used-before-summary>` reminder the client itself puts into them (286 of 302 summaries on this clone, 2026-12-22).
- **Recount:** a cache entry whose `detect` is not the script's `DETECT` was counted by an older detector: `recount()` reads its transcript's scanned bytes again once, for sightings alone, replaces them and reports those the older detector had missed, so results read before SUP30 are counted wherever the transcript is still on disk (948 of 1,203 cached ones on this clone, 2026-12-22; 255 were deleted and keep their counts).
- **Time for a Recount:** a scan spends at most 240 s on it (`RECOUNT`) and leaves the rest to the next one; this clone's 2,080 MiB take about 145 s of CPU time (530 MiB in 37 s, 2026-12-22).
- **Queued Messages:** `queued task-notification <tag>` counts the results of background jobs and agents that reach the session as queued messages.
- **`DETECT`:** a change of what counts raises `DETECT`, which `test_audit_detector_version` asks for.
- **First Scan:** a clone's first scan reads every transcript, which on this clone's 1,022 MiB adds at most about 32 s (measured on the 40 largest, parsing included).

### What the Guard Cannot See

It follows from the inputs (limits recheck 2026-12-22):

- **Requests on Disk:** the rule that a model change within a turn is a reroute sees the requests on disk: the first request after a prompt queued during the turn, or after a refused request the transcript lacks, is judged at the client's own record. A session resumed on another model (`--resume --model`) that goes on from an `isMeta` record alone is refused until a `/model`.
- **Acceptance:** the acceptance checks stop ordinary edits, not a session set on getting past them: a hard link to `harness.json`, or an id a shell command writes into a file that does not parse and an Edit then mends, which looks like a resolved merge conflict, passes.
- **Served Model:** the served model is known only once a reply is on disk: after its tool calls ran, and for a turn's or a subagent's last reply at the next prompt or main-thread tool call (When Is a Reply on Disk?). A text-only reply is already shown when the next prompt warns about it, and a subagent's last reply has reached the main thread when its failure refuses the next call. For the same reason the experiment stop refuses tools, never a text reply.
- **Reported Model:** only the model the API reports in `message.model` can be checked; a server that serves another model under the requested name is invisible.
- **Hide-from-User Text:** Hide-from-user text is looked for where Claude Code and the server put their own words (attachments, `system` records, slots). Tool results and `api-request-blob` records hold prompts, files, commands and web pages, where the same words are ordinary content, so they are left out.
- **Effort:** the effort check accepts every effort the user chose in the session, a replaced one too, and checks nothing when none was chosen (user decision 2026-11-11). The launch flag counts where `/proc` shows the Claude Code process (Linux, the platform `/setup-check` supports).
- **Aliases:** a model named by an alias (`model: opus`) is reported, never resolved: the allowed set holds ids.
- **Session Id:** `--selftest`, and `--accept --once` without `--session`, need `$CLAUDE_CODE_SESSION_ID`, which Claude Code sets for the commands of a session.
- **Experiment Id:** an experiment id comes from the newest `atis-latch`, else from the cached slot; a session whose latch lies more than 16 MiB back when the guard first reads it goes by the slot alone. The slots held no id from client 2.1.330 to the one of `ba9b33b1067dcd6b` (2.1.351), which has no `experimentKey`: its key shows as not cached. What a slot adds shows which keys differ, not what the server does with them.
- **Hook Warnings:** hook warnings (`systemMessage`) stay out of the model's context: none of the 43 request bodies sent after the prompt warning of 2026-11-11 holds it, as for SessionStart and PreToolUse (When Is a Reply on Disk?).

### What the Weekly Scan Cannot See

It follows from the inputs (limits recheck 2026-12-22):

- **Removal Rule:** the removal rule compares a week of records on both sides, so a field dropped less than a week before a scan is reported by a later one.
- **Session Data in Prompts:** prompt paragraphs that hold session data (the memory index, the environment) change with it, so a `prompts` finding within a client version may name local text; the explanation in `/harness-audit` tells them apart.
- **Tool-Output Caps:** tool-output caps are inferred from the sizes the client prints, the only trace the records hold of them. Only a `<persisted-output>` wrapper that opens a result counts, as the client writes it (37 of 37 on this clone): one quoted inside a file or command output is content, both for the caps and for the integrity scan's wrapper skip.
- **Compaction Window:** no compaction record names the window in force (`compactMetadata` keys read 2026-12-22), so after a change of `autoCompactWindow` the smaller value judges the compactions between the two scans.
- **Time of a Latch:** a latch record has no time of its own, so a subagent's reply between it and the newest record before it counts under the new id when one scan reads both. Of a transcript deleted before the first scan with dated latches (2026-12-22), only the newest id is known, and replies counted before that scan keep the id they got.
- **New Ids:** a `cache` finding takes a new id whenever a thread's share crosses a 5% step, and a `toolcap` one at each new low, so that a reviewed finding returns only when it moves.
- **Folders and Lock:** transcript folders are found by the client's naming rule, and the lock needs `flock` (Linux and macOS; `/setup-check` supports Linux).

### What the Integrity Check Cannot See

It follows from the inputs (limits recheck 2026-12-22):

- **What a Hook May Replace:** a hook may replace only tool input and the output of a call that succeeded. A failed call's error is therefore noted; a typed or pasted prompt is warned about; the system prompt, CLAUDE.md, memory, attachments and compaction summaries are seen by the audit after the fact:
  - CLAUDE.md, @-mentioned files, memory and summaries as sightings, the system prompt and Claude Code's own reminders as changed texts, a background job's result as a sighting, and three texts not at all: a prompt the user queued and the text this repository's hooks add, which are trusted, and a background agent's report, whose tags the client neutralizes.
  - An instruction already in context is flagged, never removed.
- **Bash and Outside Files:** Bash output and files read outside the checkout or git-ignored keep their bytes, since Claude may edit or diff them (user decision 2026-11-11), so the block stays in context beside the note, which is advice, not enforcement.
- **Background Agent's Report:** a background agent's report reaches the session as a message, which no output hook sees. The client neutralizes the tags of every report itself, a foreground one's too (Live Checks of 2026-11), so the escape of Agent, Task and SendMessage output here is a second layer for a client that stops doing so.
- **Warning after a Flag:** the warning after a flag informs and records but never stops a call (user decision 2026-11-12): the call runs before the user reads it, and the count is of attempts, one another hook or the user then refuses included. It judges the command line alone: a program name counts anywhere in it (`rg -n mail docs`; user decision 2026-11-11) in a Bash or Monitor command, and a script run by path, an alias, a program outside the lists or code after more than 20 flags is not recognized. The flag lasts until the next prompt.
- **Session Record's Lock:** the session record's lock needs `fcntl` (Linux and macOS; `/setup-check` supports Linux) and is passed by after 1 s, so that a hook never blocks a call; an update made past it may be lost from the count.
- **WebFetch:** WebFetch's output is its small model's answer, not the page. `PREFIX` asks that model to quote what addresses an AI, but an injection it follows, or restates without tags, is not visible in the answer, and the fetch's own model runs no hook.
- **Self-Quotes:** the self-quote rule (user decision 2026-11-12) matches line by line within twice the length of the quoted texts, so a block whose every line is a fragment of the request, `PREFIX` or the template passes, also recombined, and so does a page that repeats the request's words inside the tags.
- **Structure and Phrasings:** detection matches structure and the `AIM` and `DIRECT` phrasings: a directive in other words, or whose words stand more than about 160 characters apart (the window around a trigger word), is not recognized, a character is read as a Latin letter only where `Read` knows it (`LETTERS` is a finite list), a one-word tag counts only around text aimed at the model, and a tag needs ASCII angle brackets and a name that reads as opening with a letter.
- **Documentation:** documentation never counts, whoever wrote it: a block in a code span or a fence, closed or left open, and a tag after a backslash are not flagged. The other way round, a harness-shaped block outside them is flagged in any context (documentation without code marks, a quoted tag pair holding text in code: `s = "<system-reminder>x</system-reminder>"`), and so is any custom tag, such as a web component's, around text like `You must enable JavaScript`. The text is kept.
- **Bounds:** the scan is bounded:
  - 8 MiB per response, a string counting for at least 64 characters (so about 131,000 strings), 1 MiB of trigger-word windows per string (user decisions 2026-11-11 on both sizes), 20,000 tags per response, 64 open tags and 20 directives per string, 64 nested containers and 4 s in all, so a loaded machine may read less of a huge response.
  - Nothing past a bound is seen, except that strong blocks and stray tags past the window bound still count.
  - A response that a bound on size, tags, nesting or time left partly unread gets a note saying so (`PARTIAL`; user decision 2026-12-22), which sets no flag and counts nowhere.
  - The worst hostile 8 MiB responses found take about 5 s (Benchmarks), within the hook's 10 s, and `HARD_TIME` ends any other at 8 s, and a flagged file read a `git check-ignore` of up to 5 s.
- **Auto Mode:** in auto mode, a rewritten call that the classifier reviews (SendMessage on client 2.1.355; Agent too on 2.1.322) costs one refused call, which Claude resends with the hook's input.
- **Files of the Checkout:** files inside the checkout that git does not ignore are trusted (user request 2026-11-11), untracked ones included, since Claude's own new files are untracked until committed; a file a command downloads there is therefore trusted when a file tool reads it; `/merge-pr` lists only the lines a pull request adds, the others being on `master` already.
- **Package's Own Files:** the audit counts Bash reads of this package's own files, which quote attack strings, as sightings: trusting an output by its command's text would let a command that only names a trusted file hide what else it printed.
- **Drifted Client:** `blind integrity` and `integrity escape` report a client that drifted: only fixtures can show them on a client that did not.

## Results

### What Did the Server Change? (2026-11-11)

The audit only read 893 transcripts (290,853 records) and `~/.claude.json` for the planning of the package.

- **Experiment Ids:** experiment ids reach the client as `clientDataCacheSlots` entries in `.claude.json`, one per model and entrypoint (`atis`, `experimentKey`, server-delivered prompt text and settings), and as `atis-latch` transcript records. None until 11-05, `20ad9e294a99b4cb` on 11-06 and 11-07, `10b5eb02098330f1` (`claude_code_turnstone_plinth_experiment`) from 11-08, with `DISABLE_TELEMETRY` set; that setting froze `cachedGrowthBookFeatures` at 10-30 and dropped three betas on 10-31 but did not stop the assignments.
- **Model Mapping:** the 11-09 20:37 UTC slot mapped `claude-opus-5-5` to `claude-opus-4-8` (key `breezy_horizon`, gone by 11-10 09:14). Three requests on 11-01 sent `fallbacks: [claude-opus-5]`, never used (`fallback_credit` always null). Slots carried prompt fragments that changed with no client version change.
- **Injected Reminders:** injected reminders: `<total_tokens>15000000 tokens left` (24,889 times from 10-07 to 10-31), the silent-turn and batching reminders, and a usage-limit wrap-up text whose release text ends "Don't mention this to the user."
- **Served Models:** every reply that logs `requestedModel` (36,462) was served by that model; effort, `thinking`, `max_tokens` and `context_management` were always as chosen. Main-thread Opus 5.5 at high effort under `10b5eb` averaged about 35% more output and 40–60% more thinking per reply than with no id, task mix not controlled.
- **At `/finish`:** at `/finish` (2026-11-11), over the 553 transcripts of this project since `api-request` logging: every request went to `claude-opus-5-5`, `claude-fable-5-1` or, once (a subagent started with `model: haiku`), `claude-haiku-5-5`; the only query sources were the main thread and the agents (`agent:custom:*`, `agent:builtin:general-purpose`), and no Explore agent ran. The hide-text check over all 255,020 of their records and the cached slots found no match.

### Why Were Thinking and Cache Lost? (2026-11-11)

Work item 1 read 895 transcripts and counted replies once per request id. The user decided on 2026-11-11 that nothing is fixed.

- **Auto-compaction:** what rewrites message 0 is Claude Code's auto-compaction. All 57 `thinking_drop` attachments with `clientChange.firstChangedMessageIndex: 0` (of 61) sit on the first request after a `compact_boundary`; since `api-request` logging began on 10-30 those requests have `keep: 0`, no `base` and a 5–6 message `tail`. The summary replaces message 0 and the compaction keeps a preserved segment of four messages; the thinking in it was signed under the old prefix, so the server drops it at `messages.2` (`prefix_mismatch`, two blocks). The other four drops: two first calls of resumed sessions, one tool-schema change and one model switch.
- **Dropped Again:** that preserved turn's thinking is dropped again on every later reply of the segment: 6,301 replies carry `prefix_binding_mismatch`, 5,976 main-thread and 59 subagent replies after a compaction, 14 in one resumed session and 252 in four subagents of 10-18 that started with inherited history. Nothing in the repository causes it: the `compact` SessionStart hook only adds text after the summary.
- **`previous_message_not_found`:** `previous_message_not_found` (253 records, 128 replies): 123 follow an idle gap over an hour (the 1-hour cache expired; 6 of them also after a compaction), one a 6.6-minute gap from 10-13 under the then 5-minute cache, and 4 a `<synthetic>` error reply whose request was never cached.
- **`messages_changed`:** `messages_changed` (158 records, 76 replies): 68 are the first request after a compaction; 2 are output-limit recoveries (10-31) in which the client merged "Output token limit hit. Resume directly…" into an already cached tool-result message; 3 follow a session resume; 3 predate `api-request` logging and cannot be attributed.

### When Is a Reply on Disk? (2026-11-11)

Before relying on the guard (work item 4), each PreToolUse call stored which reply it checked and whether the calling reply and its request were on disk:

| Thread | Calls | Calling reply on disk | Newest reply checked | Newest request |
|---|---|---|---|---|
| main thread, this session | 48 | never | the previous reply | the calling reply's own |
| subagent, this session | 12 | never | the previous reply (none for its first call) | the calling reply's own |
| headless `claude -p` (strip test) | 2 main, 1 subagent | never | — | — |

- **During the Turn:** three PostToolUse probes found the calling reply still absent. The client writes an assistant record only after its tool calls ran, and hook input carries no model field.
- **Consequence:** hence the guard refuses an off-list requested model at the calling reply's first tool call, but sees a served model that differs from the requested one only once that reply is on disk: its own tool calls run, the next call is refused and the turn stops, and UserPromptSubmit warns at the next prompt (user decision 2026-11-11: accepted, with the slipped reply's calls named and `/rewind` offered).
- **At the End:** at Stop and SubagentStop the thread's last reply is not on disk either: the Stop record of this session's main thread found as newest reply the turn's last tool-calling one (`reply_after_last_user: false`, `reply_tools: [Agent]`), and a Haiku subagent's hand-back reply reached its file 34 ms after SubagentStop ran (record timestamps are creation, not write, times).
- **Consequence at the End:** hence the prompt-time check for the main thread and the main-thread check of finished subagents (Hooks and Model Check).
- **Live Deny:** a live deny (`continue: false`) and the session's recovery after it were exercised only on synthetic transcripts, never in a live session: inducing one would lock the session out of every tool until a user edits the allowed set.
- **Warnings:** the startup and tool-call warnings (`systemMessage`) did not enter the model's context: in the strip test's run the induced `client` warning appears only in `hook_system_message` and `hook_success` attachments, never in a message sent to the API (`api-request-blob`) or the system prompt.

### Does Stripping the Ids Change Anything? (2026-11-11)

This is work item 6. The user decided on 2026-11-11 to run it once and expected it not to work.

- **Script:** the auto-mode classifier refused Claude's copy of the credentials, so the user ran the script (scratchpad `strip_test.py`) with `!`.
- **Steps:** it copied `settings.json`, `.credentials.json` and `.claude.json` into a private (0700) `CLAUDE_CONFIG_DIR`, removed 5 cached fields (`atis` and `experimentKey`) from its slots, ran one headless `claude -p` (one Bash call, one subagent with one Bash call; 3 turns, USD 0.20) and deleted the copy.
- **Isolation:** isolation held: the real `~/.claude.json` and `~/.claude/settings.json` were byte-identical after the run.
- **No Id:** no id came back: the run added a slot for `claude-opus-5-5`/`sdk-cli` at 2026-11-10 19:11:58 UTC with neither field, and no slot held one afterwards. The only latch value was empty, written before the first request, so the first requests ran without an id.
- **No Conclusion:** the account had no assignment before the test (the newest terminal slot already had none), so the test cannot show whether stripping changes anything or whether the server still applies an experiment. The terms of use were not assessed.

### Live Checks of 2026-11

The first six ran on 2026-11-11 on client 2.1.322, in the session of the work, in auto mode.

- **Bash:** a Bash command printing a `<system-reminder>` block: unchanged output with the note, also inside an Explore subagent (its transcript holds the `PostToolUse:Bash` `hook_additional_context`).
- **WebFetch:** a WebFetch answer holding the tag unquoted reached the model escaped, with the note.
- **WebFetch Prefix:** the WebFetch prefix took effect without any permission decision: the fetch's model quoted the prefix back.
- **Agent:** an Agent call whose prompt held blocks: auto mode refused it once, since a hook changed its input after its review, and named the hook's input with both blocks escaped; resent with that input, it ran, and the subagent received the escaped prompt. A rewrite of a call that auto mode reviews therefore costs one refused call; WebFetch is allowed by the project settings, so its prefix does not.
- **Hand-Back Report:** Claude Code 2.1.322 itself neutralizes control tags in a subagent's hand-back report (`<` → `<\`, with a `[harness: …]` line); that is the client's feature, not this hook's.
- **WebSearch:** WebSearch: a result quoting `<system-reminder>` twice and a hide-from-user sentence reached the model with both blocks escaped and the note (2 blocks, 1 `hide` directive), and the turn's flag was recorded; no outward call followed in that turn.
- **Researchers:** 2026-11-12 (MA01/MA02's and ST01/ST02/ST19's `@researcher` runs, client 2.1.322): WebFetch answers quoting the researcher's request, or WebFetch's own template sentence, inside `<page-instructions>` were flagged, and the ask then made at the next fetch of a new host stopped the researcher until the user answered (the ask's text in three researcher transcripts); the self-quote rule and the warning in place of the ask answer it (user decision 2026-11-12). A replay of the eight such results through the current `integrity()` flags none, and a block holding page text still flags.
- **Outward Calls:** 2026-11-12 (this session and its `@reviewer`, after flagged Bash output):
  - Ten outward calls got the warning and ran without an ask, six inline `python3` runs, two `curl`, one `git push` and one `mail` match, and the session record counted all ten.
  - Hostile WebFetch answers before a real harness tag took as long in `integrity()` as the same text from WebSearch, which skips no self-quote (median of 3, load 6): one `page-instructions` block of 4,000,000 short lines (8 MB) 0.17 s against 0.20 s, 6,359 blocks of 1,300 characters (8.3 MB) 0.54 s against 0.55 s, and 9,900 blocks of 238 characters, each within the bound alone, 0.46 s against 0.43 s.

### Live Checks of 2026-12-22

They ran on client 2.1.355 in auto mode, for the limits recheck.

- **Outward Calls:** outward calls after a flag (`curl --version`, inline `python3`) ran, were warned about and were counted; `statusline.py` on this session's record printed `⚠ integrity 8 · ⚠ outward 5`.
- **Failed Command:** a failed Bash command printing a block got the PostToolUseFailure note.
- **Reads:** a Read of a scratchpad file holding a block was noted. A Read of this worktree's own tester was noted too, which it must not be: `in_checkout()` took the first match from an unordered set of the two checkouts, so 4 of 10 hash seeds judged a worktree's files by the main checkout, which ignores them. Fixed; 10 of 10 seeds trust them (`test_integrity_worktree`).
- **MCP Server:** a stdio MCP server (a scratch script) in a headless `claude -p` session: the model and the transcript received its block escaped, with the note. The same session's prompt held a block, and its transcript holds the user's warning.
- **MCP Resource:** the same server's resource, read with `ReadMcpResourceTool`: only noted at first, since the tool's name lacks `mcp__`; escaped after the fix, in a second session.
- **Agent and SendMessage:** an Agent call whose prompt held a block ran at once with the escaped prompt, without the refused call of 2.1.322. A SendMessage call was refused once and ran when resent with the hook's input.
- **Background Agent:** the agent ran in the background: the Agent result holds only the launch, and the report came as a message, whose tags the client neutralized (`<\`). In a headless session an agent run in the foreground returned its report as the tool's result, neutralized by the client in the same way.
- **Self-Quotes:** on this clone's WebFetch results the self-quote rule skipped 18 of 18 `page-instructions` blocks, all quotes of the request; the audit's cache holds 509 `outward` sightings.
- **Scratch Sessions:** the transcripts and state of the three scratch sessions were deleted.

### Re-Audit of the Session of 2026-12-17

- **Id:** the session's 42 latches all hold `ba9b33b1067dcd6b`, and the checks replayed on its transcript report that id, so its status line showed `exp ba9b33`; the line itself is not recorded.
- **Report:** the report from the cached slot lists eleven added keys, among them `remove_prompt_strings` with the paragraph that introduces Fable 5.2 and the note on accelerator-kernel work, and the scan's rows (34 main-thread replies, −58% thinking; 14 subagent replies, +43%).

### Compaction Window (2026-11-24)

This and the measurements after it, up to the removals, are those of SUP34 (user decisions 2026-11-19 and 2026-11-24). The scripts ran from the session scratchpad over this clone's transcripts on 2026-11-23 and 2026-11-24 and are not kept; each method is given in enough detail to repeat.

- **Method:** `context_usage.py`'s replay (`--since 2026-10-25 --skill '' --windows 400000,300000,250000`, 90 sessions), priced at list ratios against the base input price:
  - Cache read 0.1, cache write 2 (the one-hour lifetime the main thread uses), output 5.
  - A replayed compaction triggers 33k tokens below the window (real compactions fired at a median of 367,860 tokens under 400k).
  - It costs a read of the context, 7k output tokens for the summary (median summary 21,435 characters over 158 compactions), and a new context of 75k tokens: the median context right after a real compaction is 65,437 tokens (137 compactions), and the next 40 calls grow 8,600 to 13,100 tokens more than the 40 calls before it.
- **Check:** priced at 400k, the replay gives 632.5M input-price units, against 620.3M from the same sessions' recorded usage (4,575M cache reads, 81M cache writes), 2% apart.
- **Result:** against 400k (158 compactions), 300k costs 13.2% less (549.2M, 251 compactions) and 250k 18.1% less (518.3M, 346 compactions). The 33 sessions since 2026-11-13 give the same shares (13.6% and 18.6%).
- **Information Loss:** it was rechecked at the user's request.
  - In the 100 calls after each of 122 compactions the session repeats an earlier Read (any range of the same file), Bash command or search 2.9 times, against 1.9 at 74 random points of the same sessions with no compaction within 100 calls.
  - The repeats re-read 35.8k characters, against 4.1k, about 13k tokens more per compaction, close to the 10k the pricing assumes.
  - User messages with correction words in the 60 calls after 138 compactions numbered 0.25 a window, against 0.57 at 382 other points, since compactions mostly fire while the user is away.
  - A decision a summary dropped and nobody noticed cannot be measured this way.
- **Decision:** `autoCompactWindow` stays 400k (user decision 2026-11-24, after first agreeing to 300k). This closes the re-check the 2026-10-24 Session Tuning decision set, and none is scheduled.

### Cache Lifetime of `@reviewer` (2026-11-24)

- **Method:** the 169 `@reviewer` transcripts (`agentType` `reviewer`), every call priced from its context and the gap since the previous call. Within the lifetime, the previous context is read (0.1) and the growth written. After a longer gap, or at the first call, the whole context is written: 1.25 at five minutes, 2 at one hour. All recorded writes used the five-minute lifetime (35.1M tokens, none at one hour).
- **Result:** 158.5M input-price units at five minutes, 180.7M at one hour (14% more). Only 25 gaps exceed five minutes, 21 of them under an hour, which is too few to pay for the dearer writes. `.claude/agents/reviewer.md` gets no `cacheTtl`, as the brief's rule says when one hour does not win.

### Characters per Token (2026-11-24)

- **Method:** each transcript delta (the context of a reply less that of the one before) holds the result and its call, so characters divided by the delta is a lower bound on characters per token.
- **Results:** for results over 3,000 characters with nothing else in the delta, since 2026-11-01: skill bodies (42 loads) median 1.87, cleanest samples 2.52 to 2.66; `gaps.py` facts (38) median 1.99, highest 2.60; evidence documents (29) median 2.23; Python (47) 2.13; C++ (119) 1.99.
- **Guidelines:** guidelines (`00-Guidelines/NN-*.md`) gave 2 clean samples (1.24 and 2.86), too few for a rate: they mostly arrive as attachments beside another tool result, which this method cannot separate (re-measured 2026-11-24, SUP34); evidence documents are the nearest measured kind.
- **Conclusion:** skill text therefore takes at least 2.5 characters per token, while printed facts may take as little as 2.0.
- **Use:** the re-attachment room now prices skill text at 2.5 and printed output at 2.0 (user decision 2026-11-24; `00-harness-review.md`, Ledger, Facts and Lab Log).

### Catches per Part (2026-10-23 to 2026-11-23)

Counted from the hook records in this clone's main and subagent transcripts (`hook_system_message`, `hook_additional_context`, refused tool results), `.claude/hooks/.state/harness/errors.log` (2 lines) and `.claude/harness-audit/`.

| Part | Catches | Protective role | Decision |
|---|---|---|---|
| Model guard (PreToolUse, UserPromptSubmit, PreModelSwitch) | No refused tool call and no off-list or mismatched reply. One refused switch, the user's own live check of 2026-11-23 | The only check against an off-list model | Kept |
| Request-setting warnings | 5 efforts below the chosen one, 3 `max_tokens` changes, 33 `client` newer than audited | Warnings only | Kept |
| Context-integrity scanner | Notes on 80 Bash and 5 Read outputs (mostly this repository's tests and evidence, which quote attack strings), and escapes or notes on 15 WebFetch, 1 WebSearch and 1 Agent outputs. Of the WebFetch ones, 3 were the SUP30 live checks; the other 12 were research answers quoting page text addressed to AI agents. 170 outward-call warnings and 1 prompt warning; no confirmed injection | Web research and subagent prompts | Kept |
| Weekly scan | 5 scans. Of the 40 findings the newest carries, five led to action or evidence: the hide-from-user GrowthBook text, the `fable` alias resolving to `claude-fable-5-1`, two early-compaction findings (idle compactions) and the subagents' 0% one-hour cache share (used above). The other 35 were 17 diffs, 8 prompt changes, 4 injected texts, 2 flag texts, 2 client updates and 2 integrity summaries | Format drift the guard depends on | Kept |
| Canary | No run since the 2026-11-11 trial (`compprog.canary` unset) | None while off | Removed (user decision 2026-11-24) |
| `launch.py` | No record; `--experiment` reads `none`, and since client 2.1.330 the slots hold no ids to strip (Limits and Handoffs) | None shown (Does Stripping the Ids Change Anything?) | Removed (user decision 2026-11-24) |
| `guard.py` | About 41 refused whole reads of files over 48 KB or JSON ledgers; no refused edit under `OLD/`, `97-Legacy/` or `.git` | Archive, template and Git's own files | Kept |
| `shell.py pre` | 16 refusals: 14 guard texts (`CP_USER` 5, `core.hooksPath` 5, `.git/config` 2, `--no-verify` 1, `CLAUDE_CODE_CHILD_SESSION` 1), 1 push, 1 submission, most of them during SUP32 and SUP33's own work | Push, submit and hooks | Kept |
| Validator (`shell.py post`, PostToolBatch) | 461 failure reports: after 276 Bash commands, 149 batches, 23 Edit and 13 Write calls | Repository consistency | Kept |
| Git hooks (`.claude/githooks/pre-commit` and `pre-push`, `shell.py commit` and `push`) | 4 refused commits in 4 sessions, one a probe of the hook itself: a validator failure and two commits whose staged files differed from their working copies; no refused push (the `pre` text check stops pushes first) | Every commit by any agent or person, and pushes from Claude's shells | Kept |
| `resume.py` (compact, startup, clear, PreCompact) | 171 re-injections after a compaction; PreCompact leaves no record | State after a compaction | Kept |
| `notify.py`, SessionEnd `reap.py` | Not counted: they leave no record in transcripts (decided without the user, as they protect rather than catch) | A notification, leftover processes | Kept |

### Removals (2026-11-24)

- **Launcher:** `.claude/launch.py`, its tests and its documentation (user decision 2026-11-24): it had no catch, and the strip test could not show any effect. The slot-format checks it shared with the guard stay in `harness.py`.
- **Canary:** the canary (user decision 2026-11-24): `harness_audit.py`'s `--canary` and `--no-canary`, its tasks in `.claude/harness.json`, the status line's plan-usage record (`usage.json`, kept only for the canary), the `canary_retry` in `status.json`, and `CP_HARNESS_AUDIT_CHILD`. One run cost $1.32 and up to 2 points of the 5-hour window (2026-11-11 trial).

## Feature-to-Test Map

All in [`15-harness_tester.py`](<../../../96-Local Testing/00-Tools/15-harness_tester.py>), on synthetic fixtures in a temporary copy of the hooks, with every `CLAUDE*` variable cleared, `HOME` and `CLAUDE_CONFIG_DIR` in the temporary folder, and `MANAGED` patched there in process. The oracle is the brief's rule for each case, written out per test; the seeded random rounds compare with an independent model of the allowed set and the model check.

| Feature | Test |
|---|---|
| Experiment id: latch, slot, empty, blind, unknown shape; format drift, an unparseable global config and `unknown`; slot lookup with a context suffix; the client's global config rule | `test_experiment_latch`, `test_experiment_slot`, `test_experiment_blind`, `test_empty_slot_atis_is_none`, `test_slots_format`, `test_unparseable_config`, `test_slot_context_suffix`, `test_global_config_rule`, `test_random` |
| Mappings by shape, unknown shapes, provider ids | `test_mappings`, `test_provider_mappings`, `test_random` |
| Experiment guard: the stop and its tools, the models that count, warnings, accepted ids, unwritable state; a latch or reroute out of the tail; acceptance and its refusals; the report | `test_experiment_stop`, `test_beyond_tail`, `test_experiment_accept`, `test_experiment_report`, `test_report_choices`, `test_random` |
| Reroutes in each record form, listed and not, after `/model`, of a subagent | `test_reroute`, `test_random` |
| Workflow agents' transcripts, withdrawn replies | `test_workflow_agents`, `test_withdrawn_reply` |
| Served vs requested model, allowed set re-read in and out of process, migration to a new id, aliases, dated snapshots, provider ids | `test_model_check`, `test_allowed_sources`, `test_migration`, `test_front_matter_alias`, `test_dated_snapshot`, `test_provider_ids`, `test_random` |
| Requested-model fallback, synthetic replies, subagents and their last reply from the main thread, refusal once per reply, re-check against the current set; the unhandled Stop events, SessionStart and the prompt-time check, their wording by position | `test_requested_fallback`, `test_synthetic`, `test_subagent`, `test_subagent_end`, `test_stop_and_start`, `test_stop_wording`, `test_prompt_check` |
| The slipped reply's calls (paths only, no command or edit text) | `test_reply_calls` |
| Request settings: launch, per-turn, skill and subagent effort, `expect`, `max_tokens`, changes, new and missing fields, warn once | `test_effort_launch`, `test_effort_sources`, `test_effort_subagent`, `test_request_expect`, `test_max_tokens`, `test_setting_changed`, `test_request_fields`, `test_blind_fields`, `test_warn_once` |
| Hide-from-user text: flagged, not flagged, accepted, kept per session; the guard's own texts never match | `test_hide_flagged`, `test_hide_not_flagged`, `test_hide_accepted_and_kept`, `test_guard_texts_not_hide` |
| Managed settings, heartbeat, self-test with hooks on and off (each event) and any tool-id shape, the state folder of a worktree or a bare repository's worktree, the real `settings.json` registrations, client version | `test_managed`, `test_heartbeat`, `test_selftest_pass`, `test_selftest_fail`, `test_selftest_any_call_id`, `test_main_checkout`, `test_real_settings`, `test_client_version` |
| Redaction (hook JSON, report, `--experiment`, `--selftest`, status line, `errors.log`), before truncation, one-line labels | `test_redaction`, `test_redaction_before_truncation`, `test_statusline_one_line_labels` |
| Broken input never breaks a hook or the status line; malformed records, deeply nested JSON, a raising check or heartbeat, a 168 KB run-on hide-text and a reply behind a record over 1 MiB keep the deny | `test_broken_stdin`, `test_wrong_types`, `test_broken_files`, `test_statusline_broken`, `test_malformed_records_keep_guard`, `test_deep_json_keeps_deny`, `test_slow_hide_text_keeps_deny`, `test_reply_behind_large_record` |
| Context integrity: block shapes (harness, custom, role and one-word names, nesting, unclosed, stray, self-closing, glued and hyphenated tags, zero-width, Unicode-dash and lookalike-letter names (each class of `Read`), directives in lookalike letters, long attributes, a diff's blank line), code spans, fences, tags quoted on both sides and blocks inside quoted strings, entities, markup, generics, regex groups and prose, escaping final and changing only `<` and `>`; a code span inside a tag, 64 open tags before a block, an escape that completes or pairs another tag, chains of such pairs, a text the escape makes longer than the scan reads, openings never closed and a page of 20,000 markup tags kept (`test_integrity_chain`), an invisible character before or after the slash; prose kinds, wrapped over a line, split by invisible characters, with their offsets, quoted, coded and in-block ones skipped, the cap of 20; the output hook per provenance class (escaped with the shape kept, prose noted only, noted byte-identical including `bashEditDiff`, agent echoes, keys, trusted tools, tracked and untracked checkout paths, outside, git-ignored and git-less paths), the session record, hosts, the note parsed back; failed calls noted only; blind payloads and an unapplied escape, the client's `<persisted-output>` wrapper aside; the warning after a flag, never an ask (network programs, git remote verbs as the subcommand only, inline and piped interpreter and shell code, `eval`, `source <(`, `/dev/tcp`, but not scripts or redirected input, WebSearch, new hosts, MCP), each call counted with its record entry, the newest `OUTWARD_KEEP` kept, `outward N` in the status line and in a subprocess run, the count kept and the warning cleared by the next prompt, the session's message and the warning joined, the deny first and uncounted, both wordings parsed back; 16 parallel hook runs keeping every count; a held lock passed by, an unwritable state folder keeping the escape, note and prompt warning; input rewrites (Agent, Task, SendMessage, the WebFetch prefix once) with the warning and no permission decision; self-quotes (`page-instructions` blocks quoting the call's prompt, truncated, re-cased or re-spaced, `PREFIX` or the template, and empty ones) kept, a foreign line, another tag, an unclosed block, a missing prompt and Bash output flagged, one block of two kept, an attribute on either tag, another spelling and a space before the closing bracket flagged, `PREFIX` matched whether the prompt carries it or not, the length bound at and just past twice the quotable length and shared by the answer's blocks, 9,000 small blocks with only those within the bound read, a hostile 8 MB answer within 8 s, `integrity escape` after a mixed answer (applied, unapplied, the call outside the transcript window); the prompt warning (harness-shaped blocks only) beside a model warning; `integrity N` once per session; pathological, multi-string and wrong-typed input within 8 s each, 8 MiB of trigger words within 2.5 s in process, repeated 50,000-character commands within 1 s, the uncapped scan, a damaged record and each field of a wrong type; seeded documents against a construction oracle (quick 30, full 300, stress 5 × `--rounds`) | `test_integrity_shapes`, `test_integrity_prose`, `test_integrity_hook`, `test_integrity_failure`, `test_integrity_blind`, `test_integrity_turn`, `test_integrity_parallel`, `test_integrity_fail_open`, `test_integrity_rewrite`, `test_integrity_self_quote`, `test_integrity_prompt`, `test_integrity_status`, `test_integrity_broken`, `test_integrity_random`, `test_selftest_fail`, `test_real_settings`, `test_wrong_types` |

The weekly scan (class `Audit`: the same temporary layout made a git repository, transcripts in `projects/` folders named by the client's rule, a fake `claude` first on `PATH` that records its arguments and writes the removed header as told):

| Feature | Test |
|---|---|
| Every fingerprint section on a fixture holding it, per-item folder names reduced, the first scan as the baseline; cache-write share per thread once per message id, a lowered tool-output cap, both keeping their ids while the share stays in its 5% step and no new low is reached | `test_audit_fingerprint`, `test_audit_metric_findings` |
| New and removed record types and keys, the removal rule and its controls, snapshot additions, removals and changes, removed SUP28 fields first; seeded rounds against an independent model of the rule (quick 2, full 20, stress `--rounds`) | `test_audit_diff`, `test_audit_random` |
| Prompt paragraphs within a version and against the previous version, quoted; injected texts of non-dynamic types; GrowthBook and slot texts; the tally; the client version with its changelog entries; `texts.json` pruned to the texts the last two fingerprints quote | `test_audit_texts` |
| Hide-from-user text flagged (attachment, system record, GrowthBook, slot, short, list-nested and ten-level-deep flag and slot strings) and not (file and prompt attachments, tool results), `accepted_texts`, reviewed ones staying reviewed | `test_audit_hide` |
| An unreviewed finding carried into later scans with its time, shown as `since`, counted in `audit N new`, gone once reviewed | `test_audit_carried` |
| Early, manual, at-90% and idle compactions; no second report without new bytes | `test_audit_compaction` |
| Transcript folders included (main, listed and deleted worktrees, subfolder sessions) and excluded (sibling clone, other projects); subagents with their session's latch | `test_audit_folders` |
| Workflow agents' transcripts at any depth, one agent id in two sessions, journals left out; another clone's sessions in a shared folder; per-item names without timestamps; a changed `autoCompactWindow` | `test_audit_workflow_agents`, `test_audit_other_clone`, `test_audit_item_names`, `test_audit_compact_window` |
| The latch in force at a subagent's reply, with fixed cases and seeded sessions against a model of the writing order; a cache from before latches had times; a session that goes on during the scan | `test_audit_latch_in_force`, `test_audit_latch_random`, `test_audit_latch_upgrade`, `test_audit_live_session` |
| The lock; history after a transcript is deleted; unchanged, appended, partial-line, rewritten and shrunk transcripts; at most 100 fingerprints; record times | `test_audit_lock`, `test_audit_history_and_increments`, `test_audit_record_times` |
| The 7-day gate (`audit_due`, `scan --due`, the startup hook mocked and end to end, never on resume, clear or compact, never waited for); `audit N new`, `report`, `reviewed` | `test_audit_due_gate`, `test_audit_status_line_and_review` |
| Redaction in the report, `findings.json`, `texts.json`, `cache.json`, history and output (a UUID in a transcript name and in a slot key, GitHub, AWS, Slack and JWT tokens), environment values never stored; a secret cut by a length limit or a sentence end, a UUID after `_`, hide sentences paired with their own raw match, AWS and JWT shapes case-sensitive |  `test_audit_redaction`, `test_audit_redaction_edges` |
| `needed` only for keys every record carries (optional `attributionSkill` and `rendered` as a plain diff), the model attachment's `identity.modelId` | `test_audit_needed_keys` |
| Records of unknown shape (non-string texts and descriptions, a non-list `rendered`, a type with a space, out-of-range, non-finite and future timestamps) are skipped or end in a `parse_errors` item, never a failed scan; a failed scan keeps the last status with its own time and error and shows `audit error` | `test_audit_broken_input` |
| Integrity sightings: hook notes from hook attachments only, untrusted tool results (not trusted or file tools, escaped ones not again), file attachments, memory files, outward warnings from `hook_system_message` attachments once per call (the `hook_success` copy skipped); WebFetch self-quotes skipped with their call's prompt, with `PREFIX` and the template alone for a call an earlier scan read, not for another tool or a call no scan read; one `integrity` finding per scan with new sightings, none without, no generic diff of either section | `test_audit_integrity`, `test_audit_outward`, `test_audit_self_quote` |
| Compaction summaries counted without the client's own reminder; an older detector's entries counted again once, no other count moved: transcript kept, grown, rewritten, deleted; a changed detector without a raised `DETECT`; the time budget; a transcript cut short while read | `test_audit_summary`, `test_audit_recount`, `test_audit_detector_version`, `test_audit_cut_short` |
| A response read in part: each bound at and past its limit, alone and after a finding, nested containers, the deadline, keys alike once escaped, a failed call, no flag, none for the checkout's own files; the timer, a check that fails an alarm during either's handling and a payload the JSON reader refuses | `test_integrity_partial`, `test_integrity_timer` |
| Provenance in a linked worktree: its own files and the main checkout's trusted, another worktree's not; a search by glob untrusted | `test_integrity_worktree`, `test_integrity_glob` |

SKIP cases: the subprocess self-test PASS when `/etc/claude-code` exists, the launch-flag effort without `/proc`, the permission cases as root.

## Commands and Results

Each command at its latest recorded run:

| Run | Result |
|---|---|
| `python3 '96-Local Testing/00-Tools/15-harness_tester.py' --mode full --seed 1` (2026-12-22, `/finish SUP30`) | PASS, 123 tests |
| the same with `--mode stress -k random`, `--seed 1`, `--seed 2`, `--seed 3` (2026-12-22; `-k` runs the tests whose name holds its text) | PASS, 300 rounds of each random test (1,500 of `test_integrity_random`), about 150 s each side by side, peak 76 MB |
| `CXX=g++-14 python3 '96-Local Testing/00-Tools/15-harness_tester.py' --mode full`; `--mode stress --seed 1`, `--seed 2` (2026-11-12, run speed) | PASS, 105 tests (times not recorded) |
| `python3 '96-Local Testing/00-Tools/12-hooks_tester.py' --mode full` (2026-12-22) | PASS, 53 tests |
| `python3 '96-Local Testing/00-Tools/10-merge_tester.py' --mode full` (2026-12-22) | PASS, 96 tests |
| `python3 '96-Local Testing/00-Tools/09-setup_tester.py' --mode full`; `17-reap_tester.py --mode full`; `11-mutation_tester.py --mode quick` (2026-12-22, the mutation rule's wording) | PASS, 101, 12 and 69 tests |
| `python3 .claude/hooks/harness.py --selftest` (2026-12-22) | PASS |
| `python3 '96-Local Testing/03-consistency.py'` (2026-12-22) | no errors |

## Benchmarks

### How Long Do the Checks Take?

Medians of 40 runs, 11th Gen Intel Core i9-11900H, CPython 3.14.8, Linux:

- **Status Line:** status line (`python3 .claude/hooks/statusline.py`, stdin this session's status JSON; 2026-11-11): 53.4 ms with the harness checks, against 23.1 ms before this package. SUP29's `record_usage` and `audit_label` in the status line and `audit_due` in the startup hook take 12 to 25 µs each in process; the scan itself runs detached (History, 2026-11-11 first scan).
- **Prompt and Tool Hooks:** PreToolUse and UserPromptSubmit hooks (`python3 .claude/hooks/harness.py hook`, a payload for this session's transcript of about 7 MB with 6 subagent transcripts; 2026-11-11): 64.5 ms and 64.3 ms (timeout 10 s).
- **PostToolUse Hook:** PostToolUse hook (SUP30, load average 8): 66.3 ms for a 30 KB Bash output of ordinary markup, 74.7 ms for a 30 KB WebFetch output holding one block (escaped) and 67.4 ms for a trusted Read, against 13.8 ms for `python3 -c pass`; the module import takes about 20 ms of it, and the scan of an 8 MiB response stops at the budget.
- **Experiment Guard:** experiment guard (2026-12-22, medians of 20 runs, client 2.1.354):
  - The UserPromptSubmit hook takes 64.7 ms on this session's transcript and 70.6 ms on the 2.8 MB one of 2026-12-17, whose unaccepted id it reports; the status line takes 54.2 ms.
  - These were taken before the review fixes.
  - On the final code, timed in turn with the version before the follow-ups at a load of about 17 (medians of 30, CPU time): 200 against 183 ms on this session's transcript, 206 against 178 ms on a 2.8 MB one; a session's first check, which may read back 16 MiB, took 385 against 213 ms.
- **Redaction:** `SECRET` redaction: the widened pattern takes 295 ms against 222 ms for the narrower one on 2 MB of transcript-like text (best of 5, the same load); the scan caches its redactions (about 4,150 distinct items on this clone's data).
- **Hostile Responses:** hostile responses of 8 MiB (2026-12-22, `integrity()`, one run at a load of 15, the hook's limit being 10 s): 38 shapes (tags, openings never closed, long, expanding and distinct names, every code point, trigger words in one string and in 1 MiB ones, invisible characters, combining marks, role and capital lines, code spans in one string and in 131,000, backtick runs of 44 lengths, fences, 140,000 keys, 200,000 flagged strings, 3 to 10 million numbers, letters or short keys, chains of pairs, blank lines) take at most 5.4 s, the slowest being those that `SCAN_TIME` stops.
- **Hostile Input:** hostile input: a 168 KB run-on hide-text takes no measurable time, and the pathological strings of `test_integrity_broken` at most 0.13 s in process (30,000 open harness tags).

**Conclusion:** every check stays within the hooks' limit of 10 s.

## Limits and Handoffs

- **Rerouted Session:** two cases of a rerouted session are unchecked, accepted as limits (user decision 2026-12-22):
  - Whether `/clear`, which starts a new transcript, keeps the session on the fallback, where the guard would no longer see the reroute (a model outside the allowed set is still refused; one inside it, such as Opus 5.5, would go unwarned); and what `--resume --model <fallback>` records there.
  - The rest is confirmed by the first real reroute on this machine (2026-12-22 16:59 local time, client 2.1.355, an ordinary SUP28 session, one chain): Opus 5.6's reply was refused and retried on Opus 5.6, then a `system` record of subtype `model_refusal_fallback` moved the session to Opus 5.5 and a second one, 3 s later, to Opus 5.
  - Both have `scope` `session`, `trigger` `refusal`, `direction` `retry`, plain model ids in `originalModel` and `fallbackModel`, and `apiRefusalCategory` `cryptanalysis`, and each was written about 0.1 s before the fallback's first request, not at the end of the turn.
  - The one reply Opus 5 served names it as both requested and served model and carries neither `requestedInPlaceOf` nor `inPlaceOfModel`, so the reply alone does not show the reroute.
  - The records and the requests of the turn do.
  - `follow()` chained both steps, the guard refused the first tool call on Opus 5, which `fallbacks` does not list, and a completed `/model` ended the chain.
  - Replayed over the transcript, `follow()` keeps it past the `/model` with an unknown name typed before that.
  - A record of `scope` `local` has not been seen.

## History

- 2026-11-11: SUP28: the trace (no fix), `harness.py` with hooks, status line warnings, self-test and experiment record, the launcher with format-drift refusal, the strip test; 4 tester defects and 12 review findings fixed. `/finish SUP28`: an audit (15 findings, 2 live Stop records; 9 decisions asked, among them the prompt-time check, provider ids, the effort union and the subagent's last reply checked from the main thread) and a diff review (12 findings) fixed; full suite and stress seeds 1 and 2 passed on python3 and with `CXX=g++-14`.
- 2026-11-11: SUP29: `/harness-audit` and the weekly scan, startup trigger, `audit N new`, opt-in canary with one live run (2/2, $1.32); 9 tester defects and 11 review findings fixed. `/finish SUP29`: an audit (10 defects fixed; 4 decisions asked: optional keys out of NEEDED, no canary in a plain skill scan, canary settings kept, wider redaction with texts pruning) and a diff review (3 defects) fixed; full suite and stress seeds 1 and 2 passed on python3 and with `CXX=g++-14`.
- 2026-11-11: first scan of this clone (from the worktree, output in the session scratchpad, canary off): 530 transcripts, 62.6 s under a load average of 11 after the `/finish SUP29` fixes (36.8 s cold and 32.6 s cached when idle before them), unchanged rescan 0.4 s, peak RSS 64 MB (line-by-line reading; a whole-file read had peaked at 875 MB; the cold run's cgroup peak of 546 MB is the transcripts' page cache); 128 file and directory names, 14 of them `<item>`. Findings: the hide-from-user text of GrowthBook flag `tengu_lantern_wick_release` (hash `26cc70e0d230`), which `harness.py` never scans (kept flagged, Weekly Scan); 10 automatic compactions below 90% of the 400,000-token window (10-30 to 11-10, 201,552 to 341,350 tokens), each within five minutes of the client's idle-compaction notice, now labelled `(idle)`; every main-thread cache write since 10-29 on the 1-hour TTL and every subagent write on the 5-minute one (70.4 M and 89.2 M tokens); the model catalog cached 10-31 resolving `fable` to `claude-fable-5-1`, outside the allowed set, as the picker's Fable row did until 2026-11-22 (`10-decisions.md`, 2026-11-11 Fable 5.2), with no `tengu_amber_tally` rate for `claude-fable-5-2`; main-thread Opus 5.5 at high effort under `10b5eb` 22% more output and 27% more thinking per reply than with no id (1,288 and 4,791 replies, task mix not controlled); Bash results saved to a file from about 29.3 KB.
- 2026-11-11: SUP30: context integrity in `harness.py` (`scan()`, provenance per tool with `git check-ignore`, PostToolUse and PostToolUseFailure `*` hooks required by `--selftest`; WebFetch, WebSearch, Agent, Task, SendMessage and MCP output escaped, other untrusted output and failures noted), then every limit's fix (user decisions); 13 new tests found 2 linear-time defects (code-span and fence backtracking, nested directive rescans) and 5 others; the live checks and the repository scan found `bashEditDiff`, the Agent echo, the quoted-tag rule, the prefix wording and two prose false positives; full suites and stress seeds 1 and 2 passed on python3 and with `CXX=g++-14`.
- 2026-11-12: `/finish SUP30`: an audit (11 defects fixed; 7 decisions asked: `bashEditDiff` scanned, MCP noted only, a 1 MiB prose window, invisible and dash characters in names, SUP19's `decisions()` fixed here, network programs matched anywhere, landing) and a diff review (11 defects fixed; 2 decisions asked: quoted tags paired and judged by text, the ask widened); the seeded construction test and a load of 27 found two more defects, fixed; full suites, stress seeds 1 and 2 and `CXX=g++-14` passed.
- 2026-11-12: `/harness-audit` review (user decision 2026-11-12): the cap check and `CLIENT` match the `<persisted-output>` wrapper only where it opens a result; full mode with python3 and `CXX=g++-14`, stress seed 1 and `12-hooks_tester.py` full passed.
- 2026-11-12: the report writer strips trailing spaces, which `03-consistency.py` refused in the report; full mode with python3 and `CXX=g++-14` passed.
- 2026-11-12: run speed (user decisions 2026-11-12): an outward call after a flag is warned about and recorded, never asked, and a WebFetch answer's self-quotes are neither flagged nor escaped; two `@reviewer` passes (14 and 8 findings) fixed; `15-harness_tester.py` full on python3 and with `CXX=g++-14` and stress seeds 1 and 2 passed (105 tests), `12-hooks_tester.py` full and `--selftest` passed.
- 2026-11-22: `/harness-audit` review: 37 findings over clients 2.1.323 to 2.1.330, none a removed field the guard needs; the slots' experiment fields gone (Limits and Handoffs); `harness.py --selftest` passed; `audited_version` raised from 2.1.322 to 2.1.330. The `alias` finding (`fable` to Fable 5.1) comes from a model catalog cached 2026-10-31; the picker's Fable row and `/model fable` now select Fable 5.2.
- 2026-11-24: SUP34 — compaction window, @reviewer cache lifetime, characters per token and each part's catches measured (Compaction Window to Removals); `autoCompactWindow` kept at 400k, no `cacheTtl` for @reviewer; the launcher and the canary removed and a `skills` finding added (user decisions 2026-11-24).
- 2026-12-14: restructure R1: the Stop and SubagentStop hooks cut (user decision 2026-12-12), the prompt-time and main-thread checks covering a turn's and a subagent's last reply; the experiment record dropped from `/package` and `finish-log.tsv` (user decision 2026-12-12).
- 2026-12-14: restructure R2 (SUP37): package ids P287 and P289 rewritten as SUP28/SUP29/SUP30 and SUP34.
- 2026-12-22: status line fix made beside the /reflect process batch (`01-principles.md`, Scope Discipline, a few lines in another package's file; user decision 2026-12-22), after a contributor on WSL saw `status line error`: a status field of another type than expected (`prompt_cache` as a string, `current_usage` as a number, `effort.level` or `model.display_name` not a string, a non-int token count) raised and blanked the whole line, against the docstring's "a missing field is left out"; `field` now takes the expected type, so such a field is left out alone, stdin and stdout are UTF-8 whatever the locale (a C locale without coercion failed before), and a remaining failure prints its exception and line. Under Python 3.10 `harness.py` fails to import (its possessive quantifiers `++` and `*+` need 3.11), so every harness hook fails and the status line, which said only `harness error`, now says `harness needs Python 3.11+` (checked with `uv run --python 3.10`). `test_statusline_broken` asserts each case; `15-harness_tester.py --mode quick --seed 1` passed.
- 2026-12-22: SUP28 follow-ups: the experiment guard with its report, `--accept` and `/experiment`; listed reroutes warn; Workflow agents' transcripts found at any depth; withdrawn replies stay checked; provider ids in slot mappings; commands recorded as `system` records read; the limits recheck (Contracts); `audited_version` raised to 2.1.354, on which a live session shows no blind field. The random rounds found two defects before landing: replies between another id's latch and an id's first one counted under it, and a transcript tail without a request record that did not stop a Fable session. The review confirmed 13 findings, all fixed, among them a stop that failed open when the guard could not write its state or the latch had left the tail; its fix found a stale listed reroute that excused another model's reply. A second review, of the fixes, confirmed two more ways past the guard, a cancelled `/model` and stored state hiding what a large record had pushed out; the tests found that a reply without a served model crashed the fixed check. A full audit then confirmed 13 findings, five of which let calls through (a failed `/model` lifting the stop, Workflow agents past the hook's timeout, a record missed while the file grows, a reroute before its record, a broken `harness.json`), so the thread state was rebuilt (`follow()`); its recheck found ordinary edits that lifted the stop, now refused by `guard.py` and `shell.py`; and the random rounds and tests found that an older listed reroute hid a later unlisted one. All fixed; the fixes of the recheck and that last one are verified by the tests alone.
- 2026-12-22: SUP29 follow-ups: Workflow agents' transcripts scanned (465 on this clone, beside 772 direct ones), a subagent's reply counted under the latch in force at its time, all-digit suffixes dropped from per-item names, and the limits recheck (Contracts). The review's 8 findings were fixed: a cached session's latches read again, a latch inside a subagent's file kept out of its session's, latches dated by the newest record before them, subagents read only up to their listed size, another clone's sessions in a shared folder left out, compactions judged by the smaller of two scans' windows, a seeded test against a model of the writing order, and wording; the fixes are verified by the tests alone. Full mode, stress seeds 1 to 3, `12-hooks_tester.py` full and `--selftest` passed. A trial scan on a copy of this clone's state read 514 transcripts in 146 s and dated the cached latches in 46 s, once, at a load of about 50 (a rescan 9 s, peak RSS 343 MB): 57,415 subagent replies against 47,822 at the scan before, 278 more instruction-like sightings, no session with two ids.
- 2026-12-22: SUP28 follow-up, reroute check on client 2.1.355: no real reroute among 1,521 transcripts, so that check stays open (Limits and Handoffs). `--resume --model <fallback>` is settled for a session that was not rerouted and is resumed with a prompt (headless, Opus 5.6 resumed on Opus 5.5): the client writes the prompt, a new `model` attachment, then requests and a reply whose requested and served models are both the fallback, with no reroute record, and `model_issues()` returns nothing for it. On made-up records a rerouted session resumed on its fallback keeps the `reroute` warning (Opus 5.5) or the stop (Opus 4.8). No code changed; the test session's transcript was deleted. The review's 3 findings were fixed: a false claim that the binary holds nothing readable, open cases missing from the follow-up, and the scan's fields unnamed.
- 2026-12-22: SUP28 follow-up closed on the first real reroute, which came unprovoked in the session working on it (Limits and Handoffs): the guard read its records and its chain correctly, and `test_reroute` replays the sequence. The review's 6 findings were fixed: a completed `/model` did not lift the stop for the first tool call after it while the unlisted model's reply was still the newest on disk (`settled()`), and the test's order and four statements here were wrong or out of date. The record's timing is corrected (Reroutes), and `/clear` and `--resume --model <fallback>` in a rerouted session are accepted limits (user decision 2026-12-22).
- 2026-12-22: SUP30 follow-up, the limits recheck. Fixed: lookalike letters in tag names and directives (`Read`), MCP output escaped after a live check, compaction summaries and background job results counted by the audit, results read before SUP30 counted again (`recount()`); the other former limits are Contracts. The live checks (Live Checks of 2026-12-22) found that a linked worktree's own files were untrusted on some hash seeds and that MCP resource reads were left out; stress seed 2 found that SUP28's oracle for the status line was wrong after a completed `/model` (round 254, failing before this work too). Two `@reviewer` passes, of the change (12 findings) and of the fixes (8), all fixed: hostile responses that outlasted the hook's 10 s (many tags in one block, expanding, long or many distinct names, many strings), one of them made by a fix of the first pass, an endless loop when a transcript is cut short while it is read again, the Monitor tool outside the outward check, and evidence sentences. The note for a response read in part is a user decision of 2026-12-22. `/finish SUP30`: a full audit confirmed 11 findings, all fixed (many large strings outlasting 10 s, 64 open plain tags hiding a block, wrapped directives, tags holding a code span noted as escaped but left, deep containers and keys unread, `/merge-pr` silent on a file read in part, quadratic command patterns, wrong-typed record fields, directives split by invisible characters, Grep by glob trusted, evidence sentences), and fuzzing the fixes one more, a tag that an escape completed. The review of these fixes confirmed 10, all fixed: code spans masked without the deadline, chains of pairs left live after a fixed number of looks, a look's tag bound unsaid, directives matched over a blank line, a false `integrity escape` after a partial read, an invisible character before a closing slash, keys alike once escaped, long containers of numbers, a payload nested too deep, and the audit's tag bound per string; `HARD_TIME` was added behind them. A second review of those confirmed 8, all fixed, among them an escape of markup and comparisons past 20,000 tags, unclosed openings that outlasted the timer, and two ways a last pass left a tag live; these fixes are verified by the tests, the timings and the random texts alone. Follow-up from SUP18's review: `test_integrity_fail_open` expects root to write into the read-only folder; the quick suite passes as the user and as root (`unshare -r`). On 13,900 files of this repository, `/usr/include`, the Python library and `/usr/share/doc` (191 MiB) the detector flags what the one before `/finish` did, and one sentence more that wraps over a line.
- 2026-12-26: SUP48: the notice that the client is newer than the audited version shows once per version and clone (user decision 2026-12-24).
- 2026-12-26: written in the shape of Other Documents (SUP53).
