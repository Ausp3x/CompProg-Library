#!/usr/bin/env python3
"""Harness audit scan (SUP29; evidence and limits: 00-Guidelines/13-Plan/Docs/00-harness-audit.md, Weekly Scan).

  harness_audit.py scan [--due]             fingerprint this clone's Claude Code records, diff it against the
                                             previous scan and write the report; --due: only when the weekly scan is
                                             due (the startup hook)
  harness_audit.py report                    the newest report's path and its findings not yet reviewed
  harness_audit.py reviewed                  mark the newest report's findings reviewed

Reads the transcript folders of the clone and its worktrees, ~/.claude.json, the cache, settings and session-env folders
of the config folder and the project's .claude, never .credentials.json, and writes only under the git-ignored
.claude/harness-audit/ of the main checkout: the per-file cache (size, mtime, read offset and summary of every
transcript, kept after Claude Code deletes it), the fingerprint history, the texts the findings quote, the report and its
status. One scan runs at a time (scan.lock)."""
import argparse
import contextlib
import datetime
import functools
import hashlib
import itertools
import json
import math
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / '.claude/hooks'))
import harness as H  # noqa: E402

MAIN = H.main_checkout(ROOT)
AUDIT = H.AUDIT
WEEK = H.WEEK
KEEP = 100  # fingerprints kept in history/
TEXT_CAP = 4000  # characters stored per quoted text
EARLY = 0.9  # an automatic compaction below this share of autoCompactWindow is early; a tool's cap below this share
             # of its largest earlier inline result is lowered
SHARE = 0.99  # the lowest 1-hour share of cache writes that is not a finding
STARTUP = 88000  # a new session's first request above this many tokens of context is a finding (SUP33; 46-51k on 2026-11-19)
SKILL_LINE = re.compile(r'^- ([^\s:]+(?::[^\s:]+)?):\s', re.M)  # a skill listing's entry: `- name: …`, a plugin's `- plugin:name: …`
RECOUNT = 240  # seconds of a scan spent on recount(); the entries left keep their counts until the next scan
DETECT = 2  # raised with every change of what counts as a `directives` sighting: recount() then reads older entries again
TOOLS_USED = re.compile(r'\A([^<]*)<system-reminder>\s*<tools-used-before-summary>[^<]*</tools-used-before-summary>\s*</system-reminder>')
# the client's own reminder in a compaction summary, before any other tag (286 of 302 on this clone, 2026-12-22)
DYNAMIC = 20  # an attachment type with this many distinct texts holds session data: listed, never a finding
HEXRUN = re.compile(r'\b(?=[0-9a-f]*\d)[0-9a-f]{8,}\b', re.I)
RECORD = ('record_types', 'attachment_types', 'system_subtypes', 'record_keys', 'message_keys', 'model_attachment_keys', 'usage_keys',
          'input_transformations', 'cache_miss_reasons', 'stop_reasons', 'betas', 'request_params', 'request_values',
          'query_sources', 'served_models', 'requested_models', 'efforts', 'latches', 'versions', 'shapes', 'prompts',
          'injected', 'directives', 'parse_errors', 'skills')
SNAPSHOT = ('global_keys', 'growthbook', 'gb_texts', 'hide', 'tally', 'experiments', 'slot_fields', 'slot_keys', 'slot_texts',
            'files', 'env_names', 'managed', 'catalog', 'aliases', 'memory')
OWN = {'prompts', 'injected', 'directives', 'memory', 'shapes', 'versions', 'tally', 'managed', 'gb_texts', 'slot_texts', 'hide',
       'skills'}  # findings of their own
NEEDED = {  # what a SUP28 check reads (harness.py); its removal is listed first
    'record_types': {'assistant', 'user', 'attachment', 'system', 'api-request', 'atis-latch'},
    # keys every record of the type carries (user decision 2026-11-11): an optional one, such as attributionSkill on
    # skill turns or rendered, would read as removed after a week without it; its removal is still a diff finding
    'record_keys': {'assistant.message', 'assistant.requestedModel', 'assistant.requestRef', 'assistant.effort',
                    'assistant.perTurnEffort', 'assistant.sessionId', 'assistant.entrypoint', 'assistant.version',
                    'api-request.params', 'api-request.id', 'api-request.querySource', 'atis-latch.atis',
                    'attachment.attachment', 'system.subtype', 'user.message'},
    'model_attachment_keys': {'identity.modelId'},
    'message_keys': {'model', 'id', 'content'},
    'request_params': {'model', 'max_tokens', 'thinking', 'context_management', 'output_config.effort'},
    'attachment_types': {'model'},
    'global_keys': {'clientDataCacheSlots'},
    'slot_fields': {'at', 'model', 'entrypoint', 'data'},
}
ITEMS = {'backups', 'debug', 'downloads', 'file-history', 'ide', 'jobs', 'paste-cache', 'session-env', 'sessions',
         'shell-snapshots', 'tasks', 'todos'}  # config folders of per-session or per-item files with random names
FILE_KEYS = H.SOURCE_KEYS - {'prompt', 'hookName', 'hookEvent'}  # an attachment holding a file
OVERRIDE = {'model', 'effortLevel', 'availableModels', 'modelSettings', 'alwaysThinkingEnabled', 'hooks', 'agent'}

def digest(v, n=12):
    return hashlib.sha256((v if isinstance(v, str) else json.dumps(v, sort_keys=True, default=str)).encode()).hexdigest()[:n]


def norm(s):
    """A text with secrets, hex runs and digits normalized, so a date or a session id makes no new text."""
    return re.sub(r'\d+', '0', HEXRUN.sub('<hex>', H.SECRET.sub('<redacted>', s))).strip()


def keep(texts, s):
    """The hash of s normalized; s is stored under it, secrets redacted, the first time it is seen."""
    h = digest(norm(s))
    texts.setdefault(h, H.SECRET.sub('<redacted>', s).strip()[:TEXT_CAP])
    return h


@functools.lru_cache(maxsize=1 << 16)
def clean(item):
    """A fingerprint item redacted (items repeat across records, hence the cache), so no cache, history or report
    file holds a secret a record carried."""
    return H.redact(item)


def hide_matches(s):
    """[(hash, sentence)] for the hide-from-user matches in s: the hash is harness.py's, of the raw sentence; the
    sentence shown is cut at the same match from s with each secret masked at its own length, then the masks redacted,
    since a sentence can end inside an e-mail address."""
    ms = [m for _, m in zip(range(20), H.HIDE.finditer(s))]
    if not ms:
        return []
    masked = H.SECRET.sub(lambda x: '\x01' * len(x.group()), s)
    return [(digest(H.sentence(s, m)), re.sub('\x01+', '<redacted>', H.sentence(masked, m))[:300]) for m in ms]


def scanned(texts, prompt=None):
    """The tags of harness.py's instruction-like blocks and the `prose:<kind>` of its unwrapped directives in texts,
    one per occurrence, within harness.py's per-response budget; with the prompt of a WebFetch call, its self-quotes
    are skipped as the hook skips them (H.fetch_blocks())."""
    out, bounds = [], H.Bounds(seconds=math.inf)
    for s in texts:
        if isinstance(s, str) and bounds.chars > 0:
            part = s[:bounds.chars]
            bounds.chars -= len(s)
            blocks, lines = H.scan(part, bounds=bounds)
            blocks = H.fetch_blocks(part, blocks, prompt) if prompt is not None else blocks
            out += [b[2] for b in blocks] + [f'prose:{x[2]}' for x in lines]
    return out


def text_of(v):
    return v if isinstance(v, str) else ''


def blocks_of(e, kind):
    """The content blocks of a type in a record's message."""
    c = H.obj(e.get('message')).get('content')
    return [b for b in c if isinstance(b, dict) and b.get('type') == kind] if isinstance(c, list) else []


def epoch(v):
    """Seconds since 1970 of an epoch (s or ms) or ISO time between 1970 and 2286, else None."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        t = v / 1000 if v > 1e11 else v
    else:
        try:
            t = datetime.datetime.fromisoformat(str(v).replace('Z', '+00:00')).timestamp()
        except (TypeError, ValueError, OverflowError):
            return None
    return t if 0 < t < 1e10 else None  # also drops NaN and infinities, which every comparison rejects


def day(t):
    try:
        return time.strftime('%Y-%m-%d', time.gmtime(t)) if t else '?'
    except (TypeError, ValueError, OverflowError, OSError):
        return '?'


def leaves(v, path='', depth=0):
    """(dotted path, scalar) for every leaf, lists as [], to depth 12 (harness.py's strings)."""
    if isinstance(v, dict) and depth < 12:
        for k, x in v.items():
            yield from leaves(x, f'{path}.{k}' if path else str(k), depth + 1)
    elif isinstance(v, list) and depth < 12:
        for x in v:
            yield from leaves(x, path + '[]', depth + 1)
    else:
        yield path, v


def paths(v, path='', depth=0):
    """Every dotted key path of v, inner nodes included."""
    if isinstance(v, dict) and depth < 6:
        for k, x in v.items():
            p = f'{path}.{k}' if path else str(k)
            yield p
            yield from paths(x, p, depth + 1)
    elif isinstance(v, list) and depth < 6:
        for x in v[:8]:
            yield from paths(x, path + '[]', depth + 1)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.{os.getpid()}')
    tmp.write_text(json.dumps(obj, sort_keys=True))
    os.replace(tmp, path)


def empty():
    return {'record': {}, 'metrics': {'exp': {}, 'cache': {}, 'tools': {}, 'compactions': {}, 'hide': {}, 'startup': {}}}


def extreme(f, a, b):
    return b if a is None else a if b is None else f(a, b)


def merge(into, s):
    """Add summary s into summary into: counts add, first and last widen, metric sums add, caps keep the extremes."""
    for sec, items in s['record'].items():
        d = into['record'].setdefault(sec, {})
        for k, (n, a, b) in items.items():
            o = d.get(k)
            d[k] = [n + o[0], min(a, o[1]), max(b, o[2])] if o else [n, a, b]
    m, sm = into['metrics'], s['metrics']
    for sec in ('exp', 'cache'):
        for k, v in sm[sec].items():
            o = m[sec].get(k)
            m[sec][k] = [x + y for x, y in zip(o, v)] if o else list(v)
    for k, (hi, lo, p, c) in sm['tools'].items():
        o = m['tools'].get(k, [None, None, 0, 0])
        m['tools'][k] = [extreme(max, o[0], hi), extreme(min, o[1], lo), o[2] + p, o[3] + c]
    for sec in ('compactions', 'hide', 'startup'):  # a summary cached before SUP33 has no startup
        for k, v in sm.get(sec, {}).items():
            m.setdefault(sec, {}).setdefault(k, v)
    return into


def follow(st, e, now, sub=False):
    """Advance a parse state by record e: `ts` its time (the previous record's when it has none or one after the scan),
    `top` the newest time so far (0 before the first) and, in a main transcript, `latches`: [[time, id or None]], one per
    change; a latch has no time of its own, so it takes `top`."""
    t = epoch(e.get('timestamp'))
    if t and t <= now:
        st['ts'], st['top'] = t, max(t, st['top'])
    a = e.get('atis')
    if e.get('type') == 'atis-latch' and isinstance(a, str) and not sub:
        a = clean(a) or None
        if a != (st['latches'][-1][1] if st['latches'] else None):
            st['latches'].append([st['top'], a])


def upto(f, end):
    """The lines of f's first end bytes; fewer when the file was cut short meanwhile."""
    f.seek(0)
    for line in f:
        end -= len(line)
        if end < 0:
            return
        yield line


def upgrade(entry, path, now):
    """A cache entry written before 2026-12-22 held a session's newest latch alone: read the times and latches of a main
    transcript's scanned bytes again, or let that id count for every time when the file is gone or was rewritten (path
    None: a deleted one, or a subagent's, which has no latch)."""
    st = entry.get('state')
    if not st or 'latches' in st:
        return
    new = {'ts': 0, 'top': 0, 'latches': []}
    try:
        with open(path or os.devnull, 'rb') as f:
            head, end = f.read(4096), entry.get('offset', 0)
            if not end or bhash(head[:end]) != entry.get('head') or os.fstat(f.fileno()).st_size < end:
                raise OSError
            for line in upto(f, end):
                with contextlib.suppress(ValueError, RecursionError):
                    e = json.loads(line)
                    if isinstance(e, dict):
                        follow(new, e, now)
    except OSError:
        a = st.get('latch')
        new = {'top': st.get('ts', 0), 'latches': [[0, a]] if a else []}
    st.pop('latch', None)
    st.update(top=new['top'], latches=new['latches'])


class Reader:
    """Absorbs the records of one transcript into a summary; `st` is the file's parse state (newest time, latches,
    recent tool ids and message ids), kept in the cache so an appended file is read from its last offset only."""

    def __init__(self, st, latches, texts):  # latches: the session's, for a subagent transcript (it has none), else None
        self.st, self.sub, self.texts, self.s = st, latches is not None, texts, empty()
        self.latches = latches if self.sub else st['latches']
        self.fetch = {}  # WebFetch prompts by call id, for its result's self-quotes; never stored, so a result read in a later
        # scan than its call is scanned without its prompt (sightings at most added, never lost)
        self.now = time.time() + 300  # a record time past the scan (5 minutes for clock skew) is not one

    def see(self, sec, item, ts):
        d, item = self.s['record'].setdefault(sec, {}), clean(item)
        o = d.get(item)
        d[item] = [o[0] + 1, min(o[1], ts), max(o[2], ts)] if o else [1, ts, ts]

    def text(self, t):
        return keep(self.texts, t)

    def absorb(self, e):
        st = self.st
        follow(st, e, self.now, self.sub)
        ts = st['ts']
        t = e.get('type')
        t = t if isinstance(t, str) else f'<{type(t).__name__}>'
        self.see('record_types', t, ts)
        for k in e:
            self.see('record_keys', f'{t}.{k}', ts)
        if isinstance(e.get('version'), str):
            self.see('versions', e['version'], ts)
        v = e.get('version') if isinstance(e.get('version'), str) else '?'
        if t in ('attachment', 'system'):
            for h, where in H.hide_texts([e], None).items():
                self.s['metrics']['hide'].setdefault(h, [where, self.hide_sentence(e, h)])
        self.sight(e, t, ts)
        if t == 'attachment':
            a = H.obj(e.get('attachment'))
            self.see('attachment_types', str(a.get('type')), ts)
            if a.get('type') == 'model':  # harness.py reads its identity.modelId
                for p in paths(a):
                    self.see('model_attachment_keys', p, ts)
            if a and not any(k in H.SOURCE_KEYS for d in H.parts(a) for k in d):
                rendered = [x.get('content') for x in e.get('rendered') if isinstance(x, dict) and isinstance(x.get('content'), str)] \
                    if isinstance(e.get('rendered'), list) else []
                body = '\n'.join(rendered) or '\n'.join(s for k, x in a.items() if k != 'type' for s in H.strings(x))
                if body.strip():
                    self.see('injected', f'{a.get("type")} {self.text(body)}', ts)
                if a.get('type') == 'skill_listing':  # the skills the model is offered, for the skillOverrides check
                    for name in SKILL_LINE.findall(body):
                        self.see('skills', name, ts)
        elif t == 'system':
            self.see('system_subtypes', str(e.get('subtype')), ts)
            m, comp = H.obj(e.get('compactMetadata')), self.s['metrics']['compactions']
            if e.get('subtype') == 'compact_boundary':
                st['boundary'] = digest(str(e.get('uuid') or digest(e)))  # ids are stored as digests
                idle = abs(ts - st.get('idle', -1e18)) < 300
                comp[st['boundary']] = [ts, f'{m.get("trigger")}{" (idle)" if idle else ""}', m.get('preTokens'), v]
            elif 'while idle' in str(e.get('content')):  # the client's idle-compaction notice, before or after its boundary
                st['idle'] = ts
                c = comp.get(st.get('boundary'))
                if c and abs(ts - c[0]) < 300 and not c[1].endswith('(idle)'):
                    c[1] += ' (idle)'
        elif t == 'atis-latch':
            a = e.get('atis')
            self.see('latches', a or '(empty)' if isinstance(a, str) else f'<{type(a).__name__}>', ts)
        elif t == 'api-request':
            p = H.obj(e.get('params'))
            for path in paths(p):
                if not path.startswith('betas'):
                    self.see('request_params', path, ts)
            for path, x in leaves(p):
                if not path.startswith('betas') and x is not None:
                    self.see('request_values', f'{path}={H.cut(x, 60)}', ts)
            for b in p.get('betas') or () if isinstance(p.get('betas'), list) else ():
                self.see('betas', str(b), ts)
            self.see('requested_models', str(p.get('model')), ts)
            self.see('efforts', f'request {H.obj(p.get("output_config")).get("effort")}', ts)
            self.see('query_sources', str(e.get('querySource')), ts)
            if isinstance(e.get('shapeHash'), str):
                self.see('shapes', f'{v} {e["shapeHash"][:16]}', ts)
        elif t == 'api-request-shape':
            self.shape(e, v, ts)
        elif t == 'assistant':
            self.reply(e, ts, v)
        elif t == 'user':
            self.results(e)

    def sight(self, e, t, ts):
        """Count the `directives` sightings of a record of type t (SUP30); recount() calls it on its own."""
        if t == 'attachment':
            a = H.obj(e.get('attachment'))
            for tool, tag in H.integrity_items(a):  # the PostToolUse context-integrity notes
                self.see('directives', f'note {tool} {tag}', ts)
            for why in H.outward_items(a):  # an outward call that ran after a flag (user decision 2026-11-12)
                self.see('directives', f'outward {why}', ts)
            if any(k in FILE_KEYS for d in H.parts(a) for k in d):  # an @-mentioned or loaded file, as the model read it
                for tag in scanned(H.strings(a)):
                    self.see('directives', f'file {a.get("type")} {tag}', ts)
            if a.get('type') == 'queued_command' and a.get('commandMode') == 'task-notification':  # a background job's or agent's result
                for tag in scanned(H.strings(a.get('prompt'))):
                    self.see('directives', f'queued task-notification {tag}', ts)
        elif t == 'assistant':  # the tool names its results need
            for b in blocks_of(e, 'tool_use'):
                if isinstance(b.get('id'), str):
                    self.st['tools'][digest(b['id'])] = clean(str(b.get('name')))  # ids are stored as digests
                    if b.get('name') == 'WebFetch':
                        self.fetch[b['id']] = H.obj(b.get('input')).get('prompt')
            if len(self.st['tools']) > 200:
                self.st['tools'] = dict(list(self.st['tools'].items())[-200:])
        elif t == 'user':
            if e.get('isCompactSummary'):  # the text a compacted session goes on from
                for tag in scanned([TOOLS_USED.sub(r'\1', s) for s in H.strings(H.obj(e.get('message')).get('content'))]):
                    self.see('directives', f'summary {tag}', ts)
            for b in blocks_of(e, 'tool_result'):
                tool, body = self.result(b)
                if tool not in H.TRUSTED and tool not in H.FILE_TOOLS:  # untrusted output as the model saw it
                    prompt = self.fetch.pop(str(b.get('tool_use_id')), '') if tool == 'WebFetch' else None
                    for tag in scanned([H.CLIENT.sub(H.blank, body)], prompt):  # the client's own wrapper is no sighting
                        self.see('directives', f'result {tool} {tag}', ts)

    def result(self, b):
        """(tool, text) of a tool_result block."""
        body = b.get('content')
        return (self.st['tools'].get(digest(str(b.get('tool_use_id'))), '?'),
                text_of(body) if not isinstance(body, list) else '\n'.join(text_of(H.obj(x).get('text')) for x in body))

    def hide_sentence(self, e, h):
        for s in H.strings([H.obj(e.get('attachment')), e.get('rendered'), e.get('content')]):
            for hh, sentence in hide_matches(s):
                if hh == h:
                    return sentence
        return ''

    def shape(self, e, v, ts):
        h = str(e.get('shapeHash'))[:16]
        self.see('shapes', f'{v} {h}', ts)
        if h in self.st['shapes']:
            return
        self.st['shapes'] = (self.st['shapes'] + [h])[-50:]
        sh = H.obj(e.get('shape'))
        for b in sh.get('system') or () if isinstance(sh.get('system'), list) else ():
            for para in re.split(r'\n\s*\n', text_of(H.obj(b).get('text'))):
                if para.strip():
                    self.see('prompts', f'{v} system {self.text(para)}', ts)
        for tl in sh.get('tools') or () if isinstance(sh.get('tools'), list) else ():
            name = str(H.obj(tl).get('name'))
            for para in re.split(r'\n\s*\n', text_of(H.obj(tl).get('description'))):
                if para.strip():
                    self.see('prompts', f'{v} tool {name} {self.text(para)}', ts)
            self.see('prompts', f'{v} schema {name} {digest(H.obj(tl).get("input_schema"))}', ts)

    def reply(self, e, ts, v='?'):
        m, st = H.obj(e.get('message')), self.st
        for k, x in m.items():
            self.see('message_keys', k, ts)
            for k2 in H.obj(x) if k in ('diagnostics', 'stop_details', 'context_management') else ():
                self.see('message_keys', f'{k}.{k2}', ts)
        u = H.obj(m.get('usage'))
        for path in paths(u):
            self.see('usage_keys', path, ts)
        for x in m.get('input_transformations') or () if isinstance(m.get('input_transformations'), list) else ():
            self.see('input_transformations', f'{H.obj(x).get("type")} {H.obj(x).get("reason")}', ts)
        miss = H.obj(H.obj(m.get('diagnostics')).get('cache_miss_reason')).get('type')
        if miss is not None:
            self.see('cache_miss_reasons', str(miss), ts)
        self.see('stop_reasons', str(m.get('stop_reason')), ts)
        self.see('served_models', str(m.get('model')), ts)
        self.see('efforts', f'reply {e.get("effort")}', ts)
        self.see('efforts', f'per-turn {e.get("perTurnEffort")}', ts)
        if m.get('model') == '<synthetic>' or not isinstance(m.get('id'), str) or not u:
            return
        mid = digest(m['id'])
        if not self.sub and st.get('first') is False:  # the session's first request: its whole context (STARTUP)
            st['first'] = True
            self.s['metrics']['startup'][mid] = [ts, sum(x for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens')
                                                         if isinstance(x := u.get(k), int) and not isinstance(x, bool)), v]
        out = u.get('output_tokens') if isinstance(u.get('output_tokens'), int) else 0
        think = H.obj(u.get('output_tokens_details')).get('thinking_tokens')
        think = think if isinstance(think, int) else 0
        latch = next((a for t, a in reversed(self.latches) if not self.sub or t <= ts), None)  # a subagent's: in force at its reply
        key = clean(f'{latch or "none"}|{m.get("model")}|{e.get("effort")}|{"sub" if self.sub else "main"}')
        old = st['mids'].get(mid)
        ex = self.s['metrics']['exp']
        if old is None:
            cw = H.obj(u.get('cache_creation'))
            h1, m5 = (cw.get(k) if isinstance(cw.get(k), int) else 0 for k in ('ephemeral_1h_input_tokens', 'ephemeral_5m_input_tokens'))
            c = self.s['metrics']['cache'].setdefault(f'{day(ts)} {"sub" if self.sub else "main"}', [0, 0])
            c[0], c[1] = c[0] + h1, c[1] + m5
            ex[key] = [x + y for x, y in zip(ex.get(key, [0, 0, 0]), (1, out, think))]
            st['mids'][mid] = [out, think, key]
        elif out > old[0] or think > old[1]:  # a later record of the reply carries the final usage
            k0 = old[2]
            add = (0, max(out - old[0], 0), max(think - old[1], 0))
            ex[k0] = [x + y for x, y in zip(ex.get(k0, [0, 0, 0]), add)]
            st['mids'][mid] = [max(out, old[0]), max(think, old[1]), k0]
        if len(st['mids']) > 64:
            st['mids'] = dict(list(st['mids'].items())[-64:])

    def results(self, e):
        for b in blocks_of(e, 'tool_result'):
            tool, body = self.result(b)
            hi, lo, p, cut = self.s['metrics']['tools'].get(tool, [None, None, 0, 0])
            big = re.match(r'\s*<persisted-output>\s*Output too large \(([\d.]+)\s*(K|M)?B\)', body)  # the client's wrapper opens
            # the result; one quoted inside a file or command output is content
            if big:
                lo, p = extreme(min, lo, float(big.group(1)) * {'K': 1024, 'M': 1 << 20}.get(big.group(2), 1)), p + 1
            elif re.search(r'\[\d+ characters truncated\]', body):
                cut += 1
            else:
                hi = extreme(max, hi, len(body.encode(errors='replace')))
            self.s['metrics']['tools'][tool] = [hi, lo, p, cut]


def project_folders():
    """The transcript folders of this clone: its main checkout exactly, its top-level folders and their subfolders,
    and its worktrees (listed by git or under .claude/worktrees, deleted ones included)."""
    proj = H.config_dir() / 'projects'
    top = encoded(MAIN)
    stems = [encoded(d) for d in MAIN.iterdir() if d.is_dir() and d.name != '.git'] if MAIN.is_dir() else []
    stems += [encoded(d) for d in worktrees()]
    try:
        folders = [f for f in proj.iterdir() if f.is_dir()]
    except OSError:
        return []
    return sorted(f for f in folders if f.name == top or any(f.name == s or f.name.startswith(s + '-') for s in stems))


def worktrees():
    """The worktree folders git lists for this clone."""
    out = []
    for g in (MAIN / '.git/worktrees').glob('*/gitdir') if (MAIN / '.git/worktrees').is_dir() else ():
        with contextlib.suppress(OSError):
            out.append(Path(g.read_text().strip()).parent)
    return out


def other_clone(path):
    """True when the first `cwd` a main transcript records (within 200 lines) names its folder but lies outside this clone
    and its worktrees; one without a cwd, or unreadable, counts as this clone's."""
    with contextlib.suppress(OSError), open(path, 'rb') as f:
        for line in itertools.islice(f, 200):
            with contextlib.suppress(ValueError, RecursionError):
                cwd = H.obj(json.loads(line)).get('cwd')
                if isinstance(cwd, str):
                    roots = [MAIN, *worktrees()]
                    return encoded(cwd) == path.parent.name and not any(
                        c.is_relative_to(x) for c in (Path(cwd), Path(cwd).resolve()) for d in roots for x in (d, d.resolve()))
    return False


def encoded(p):
    return re.sub(r'[^A-Za-z0-9]', '-', str(p))


def transcripts():
    """[(key, path, main key or None)]: every main transcript, then every subagent transcript (harness.py agent_files():
    a Workflow run's too, at any depth) with its session's; the keys are digests of the relative paths, which hold
    session ids. Paths that differ only in punctuation share a folder, so a session started in another clone is left
    out with its subagents."""
    folders, k = project_folders(), lambda s: digest(s, 16)
    out = [(k(f'{f.name}/{p.name}'), p, None) for f in folders for p in sorted(f.glob('*.jsonl'))]
    foreign = {p.with_suffix('') for _, p, _ in out if other_clone(p)}
    out = [x for x in out if x[1].with_suffix('') not in foreign]
    return out + [(k(f'{f.name}/{p.relative_to(f).as_posix()}'), p, k(f'{f.name}/{d.parent.name}.jsonl'))
                  for f in folders for d in sorted(f.glob('*/subagents')) if d.parent not in foreign for p in H.agent_files(d.parent.with_name(d.parent.name + '.jsonl'))]


def bhash(b):
    return hashlib.sha256(b).hexdigest()[:16]


def read_file(path, entry, latches, texts, st):
    """Read the bytes of path up to its size in st (its stat) added since entry (its cache record) was written, from its
    offset when the file only grew, else from the start; returns the summary of those bytes, or None when size and mtime
    are unchanged."""
    if entry.get('size') == st.st_size and entry.get('mtime') == st.st_mtime_ns:
        return None
    with open(path, 'rb') as f:
        head = f.read(4096)
        off = entry.get('offset', 0)
        if not off or st.st_size < off or entry.get('head') != bhash(head[:off]):  # new, shrunk or rewritten
            entry.clear()
            entry.update(detect=DETECT, sum=empty(), state={'ts': min(st.st_mtime_ns / 1e9, time.time()), 'top': 0, 'latches': [], 'tools': {}, 'mids': {}, 'shapes': [],
                                             'first': False})  # a state cached before SUP33 has no 'first': its first reply was read
            off = 0
        f.seek(off)
        r, end = Reader(entry['state'], latches, texts), off
        for line in f:  # line by line: a transcript can hold hundreds of megabytes
            if not line.endswith(b'\n') or end + len(line) > st.st_size:
                break  # a line still being written, or written since st was taken, is read next time
            end += len(line)
            try:
                e = json.loads(line)
            except (ValueError, RecursionError):
                continue
            if isinstance(e, dict):
                try:
                    r.absorb(e)
                except Exception as exc:  # a record of unknown shape is a finding, never the end of the scan
                    r.see('parse_errors', f'{H.cut(e.get("type"))} {type(exc).__name__}', r.st['ts'])
    entry.update(size=st.st_size, mtime=st.st_mtime_ns, offset=end, head=bhash(head[:end]))
    merge(entry['sum'], r.s)
    return r.s


def recount(entry, path, delta):
    """Count the sightings of an entry an older detector read again, over the bytes scanned so far (sight() alone, a third
    of a full read's time), and add those it missed to delta. An entry whose transcript shrank or was rewritten is left to
    read_file(), which starts it over."""
    if entry.get('detect') == DETECT or 'sum' not in entry:
        return
    end = entry.get('offset', 0)
    with open(path, 'rb') as f:
        if os.fstat(f.fileno()).st_size < end or bhash(f.read(4096)[:end]) != entry.get('head'):
            return
        r = Reader({'ts': min(entry['mtime'] / 1e9, time.time()), 'top': 0, 'latches': [], 'tools': {}}, [], {})
        for line in upto(f, end):
            with contextlib.suppress(Exception):  # read_file() reports a record it cannot read
                e = json.loads(line)
                follow(r.st, e, r.now, True)
                r.sight(e, e.get('type'), r.st['ts'])
    got, had = r.s['record'].get('directives', {}), entry['sum']['record'].get('directives', {})
    more = {k: [n - had.get(k, [0])[0], a, b] for k, (n, a, b) in got.items() if n > had.get(k, [0])[0]}
    merge(delta, {**empty(), 'record': {'directives': more} if more else {}})
    entry['sum']['record']['directives'], entry['detect'] = got, DETECT


def snapshot(texts):
    """The current state of the global config, the config folder and the project's settings, as {section: {item: value}}."""
    snap = {sec: {} for sec in SNAPSHOT}
    gp = H.global_config()
    gc = H.load(gp)

    def text(sec, item, s):
        snap[sec][item] = keep(texts, s)
    for k, v in gc.items():
        snap['global_keys'][k] = type(v).__name__
    def strings(sec, v, path):  # every string is scanned for hide-text, the prompt-like ones are kept
        for p, s in leaves(v, path):
            if isinstance(s, str):
                for h, sentence in hide_matches(s):
                    snap['hide'].setdefault(h, [f'{sec} {p}', sentence])
                if len(s) >= 40 and ' ' in s:
                    text(sec, p, s)
    gb = H.obj(gc.get('cachedGrowthBookFeatures'))
    for k, v in gb.items():
        snap['growthbook'][k] = digest(v)
        strings('gb_texts', v, k)
    for p, x in leaves(gb.get('tengu_amber_tally')):
        snap['tally'][p or '(value)'] = json.dumps(x)
    for k, v in H.obj(gc.get('cachedExperimentData')).items():
        snap['experiments'][k] = f'{H.obj(v).get("experimentId")} v{H.obj(v).get("variationId")}'
    for s in H.slots(gc):
        for k in s:
            snap['slot_fields'][k] = '1'
        d = s['data']
        snap['experiments'][f'slot {s.get("model")} {s.get("entrypoint")}'] = f'{d.get("atis") or "-"} {d.get("experimentKey") or "-"}'
        for k, v in d.items():
            snap['slot_keys'][k] = type(v).__name__
            strings('slot_texts', v, k)
    for folder in project_folders():  # the clone's auto-memory, which Claude writes and reads back (SUP30)
        for f in sorted((folder / 'memory').glob('*.md')):
            with contextlib.suppress(OSError):
                for tag in scanned([f.read_text(errors='replace')]):
                    item = f'{f.name} {tag}'
                    snap['memory'][item] = snap['memory'].get(item, 0) + 1
    cfg = H.config_dir()
    snap['files'] = {**names(cfg, 'config'), **names(MAIN / '.claude', 'project')}
    ls = H.layers(MAIN)
    for label, s in ls:
        for k in H.obj(s.get('env')):
            snap['env_names'][f'{label}: {k}'] = '1'
        if label.startswith('managed'):
            for k, v in s.items():
                if k in OVERRIDE or 'hook' in k.lower():
                    snap['managed'][f'{label}: {k}'] = digest(v)
            for k, v in H.obj(s.get('env')).items():
                if re.search(r'MODEL|EFFORT|THINK|OUTPUT_TOKENS|HOOK', k):
                    snap['managed'][f'{label}: env.{k}'] = digest(v)
    for t in H.hooks_off(ls):
        snap['managed'][t] = '1'
    for f in sorted((cfg / 'session-env').rglob('*')) if (cfg / 'session-env').is_dir() else ():
        with contextlib.suppress(OSError, UnicodeDecodeError):
            if f.is_file() and f.stat().st_size < 1 << 20:
                for name in re.findall(r'^\s*(?:export\s+)?([A-Za-z_]\w*)=', f.read_text(), re.M):
                    snap['env_names'][f'session-env: {name}'] = '1'
    for f in sorted((cfg / 'cache/model-catalog').glob('*.json')):
        c = H.obj(H.obj(H.load(f).get('catalog')).get('config'))
        for m in c.get('models') or () if isinstance(c.get('models'), list) else ():
            m, rt = H.obj(m), H.obj(H.obj(m).get('runtime'))
            snap['catalog'][str(m.get('id'))] = f'{m.get("section")}; default effort {rt.get("default_effort")}; max output {rt.get("max_output_tokens")}'
        for alias, t in H.obj(c.get('provider_alias_targets')).items():
            snap['aliases'][alias] = str(H.obj(t).get('default'))
            for prov, target in H.obj(H.obj(t).get('per_provider')).items():
                snap['aliases'][f'{alias}/{prov}'] = str(target)
    # keys and values redacted: a key or value of the client's files can hold an id (a slot key with a UUID)
    return {sec: {clean(k): clean(v) if isinstance(v, str) else v for k, v in items.items()} for sec, items in snap.items()}


def names(base, label):
    """{normalized relative path: '1'} for the names two levels deep (four under projects/), ids normalized; the
    entries of a folder of per-item files (ITEMS) reduce to their extensions, since their names hold random ids; an
    all-digit extension is a timestamp (backups/*.backup.<ms>), so the one before it counts."""
    out = {}
    ext = lambda name: next((x for x in reversed(Path(name).suffixes) if not x[1:].isdigit()), '')

    def walk(d, rel, depth, limit):
        try:
            entries = list(os.scandir(d))
        except OSError:
            return
        for x in entries:
            if label == 'project' and not rel and x.name == AUDIT.name:
                continue  # the scan's own output
            n = ('<project>' if rel == 'projects' else '<item>' + ext(x.name) if label == 'config' and rel in ITEMS
                 else norm(x.name))
            r = f'{rel}/{n}' if rel else n
            is_dir = x.is_dir(follow_symlinks=False)
            out[f'{label}:{r}' + ('/' if is_dir else '')] = '1'
            if is_dir and depth < (4 if r.startswith('projects') else limit):
                walk(x.path, r, depth + 1, limit)
    walk(base, '', 1, 2)
    return out


def compact_window():
    files = (MAIN / '.claude/settings.local.json', MAIN / '.claude/settings.json', H.config_dir() / 'settings.json')
    return next((x for f in files if isinstance(x := H.load(f).get('autoCompactWindow'), int)), None)


def fingerprint(cache, snap, now):
    total = empty()
    for e in cache['files'].values():
        merge(total, e['sum'])
    newest = max((v[2] for v in total['record'].get('record_types', {}).values()), default=0)
    return {'time': now, 'newest': newest, 'window': compact_window(), 'record': total['record'], 'snapshot': snap, 'metrics': total['metrics']}


def diff(prev, cur):
    """{section: (added, removed, changed)}: a record item is removed when it was seen in the week before the
    previous scan's newest record and not in the week before the newest record now."""
    out = {}
    for sec in RECORD:
        a, b = prev['record'].get(sec, {}), cur['record'].get(sec, {})
        added = sorted(set(b) - set(a))
        removed = sorted(k for k, v in a.items() if v[2] >= prev['newest'] - WEEK and b.get(k, v)[2] < cur['newest'] - WEEK)
        if added or removed:
            out[sec] = (added, removed, [])
    for sec in SNAPSHOT:
        a, b = prev['snapshot'].get(sec, {}), cur['snapshot'].get(sec, {})
        added, removed = sorted(set(b) - set(a)), sorted(set(a) - set(b))
        changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
        if added or removed or changed:
            out[sec] = (added, removed, changed)
    return out


def version_of(item):
    return item.split(' ', 1)[0]


def changelog(old, new):
    """The changelog entries of the versions after old up to new, as lines."""
    try:
        text = (H.config_dir() / 'cache/changelog.md').read_text(errors='replace')
    except OSError:
        return ['(no cached changelog)']
    out, keep = [], False
    for line in text.splitlines():
        m = re.match(r'##\s+(\S+)', line)
        if m:
            keep = H.vtuple(old) < H.vtuple(m.group(1)) <= H.vtuple(new)
        if keep and line.strip():
            out.append(line.strip())
    return out[:80] or [f'(no changelog entry after {old})']


def findings(prev, cur, delta, texts, conf, ids):
    """[{id, kind, title, lines}], removed fields a SUP28 check needs first. A finding that recurs at every scan
    (hide, cache, toolcap, managed, alias) takes its id from a key of its subject, so once reviewed it stays reviewed."""
    out = []

    def add(kind, title, lines=(), key=None):
        lines = [H.redact(x)[:400] for x in lines]
        out.append({'id': digest(kind + (title + '\n'.join(lines) if key is None else key)), 'kind': kind,
                    'title': H.redact(title), 'lines': lines})
    d = diff(prev, cur) if prev else {}
    needed = sorted(f'{sec}: {k}' for sec, (_, removed, _) in d.items() for k in removed if k in NEEDED.get(sec, ()))
    if needed:
        add('needed', f'{len(needed)} removed field(s) a SUP28 check needs: re-audit package SUP28', needed)
    for sec, (added, removed, changed) in d.items():
        if sec not in OWN:
            add('diff', f'{sec}: {len(added)} new, {len(removed)} removed, {len(changed)} changed',
                [f'+ {k}' for k in added[:30]] + [f'- {k}' for k in removed[:30]] + [f'~ {k}' for k in changed[:30]])
    if 'tally' in d:
        a, b = prev['snapshot']['tally'], cur['snapshot']['tally']
        add('tally', 'the quota-rate table (tengu_amber_tally) changed',
            [f'{k}: {a.get(k, "(none)")} -> {b.get(k, "(none)")}' for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)][:40])
    for sec in ('gb_texts', 'slot_texts'):
        if sec in d:
            added, removed, changed = d[sec]
            add('texts', f'{sec}: {len(added)} new, {len(changed)} changed prompt texts',
                [f'{k}: {texts.get(cur["snapshot"][sec][k], "")[:300]}' for k in added + changed][:20])
    if prev:
        known = {version_of(k) for k in prev['record'].get('prompts', {})}
        new = sorted(set(cur['record'].get('prompts', {})) - set(prev['record'].get('prompts', {})))
        for v in sorted({version_of(k) for k in new}, key=H.vtuple):
            mine = [k for k in new if version_of(k) == v]
            if v in known:
                title = f'prompt texts changed within client {v}: {len(mine)} new paragraph(s) or schema(s)'
                lines = [f'+ {k.split(" ", 1)[1]}: {texts.get(k.rsplit(" ", 1)[1], "")[:300]}' for k in mine[:12]]
            else:
                older = [x for x in {version_of(k) for k in cur['record'].get('prompts', {})} if H.vtuple(x) < H.vtuple(v)]
                base = max(older, key=H.vtuple) if older else None
                strip = lambda keys, ver: {k.split(' ', 1)[1] for k in keys if version_of(k) == ver}
                now, then = strip(cur['record']['prompts'], v), strip(cur['record']['prompts'], base)
                title = f'client {v}: {len(now - then)} prompt paragraph(s) or schema(s) new and {len(then - now)} gone against {base}'
                lines = [f'+ {k}: {texts.get(k.rsplit(" ", 1)[1], "")[:300]}' for k in sorted(now - then)[:12]]
                lines += [f'- {k}: {texts.get(k.rsplit(" ", 1)[1], "")[:300]}' for k in sorted(then - now)[:12]]
            add('prompts', title, lines)
        counts = {}
        for k in cur['record'].get('injected', {}):
            counts[k.rsplit(' ', 1)[0]] = counts.get(k.rsplit(' ', 1)[0], 0) + 1
        new = [k.rsplit(' ', 1) for k in sorted(set(cur['record'].get('injected', {})) - set(prev['record'].get('injected', {})))]
        for typ in sorted({typ for typ, _ in new}):
            if counts[typ] < DYNAMIC:
                add('injected', f'new injected text of attachment type {typ}', [texts.get(h, '')[:400] for t, h in new if t == typ][:5])
        old_v = max(prev['record'].get('versions', {}) or ['0'], key=H.vtuple)
        new_v = max(cur['record'].get('versions', {}) or ['0'], key=H.vtuple)
        if H.vtuple(new_v) > H.vtuple(old_v):
            add('client', f'client {old_v} -> {new_v}: changelog entries since the last scan', changelog(old_v, new_v))
    got = delta['record'].get('directives', {})
    mem = sorted(set(cur['snapshot'].get('memory', {})) - set(prev['snapshot'].get('memory', {}) if prev else ()))
    if got or mem:  # one finding per scan that read new sightings: hook notes, unescaped results, files, memory
        add('integrity', f'instruction-like content since the last scan: {sum(v[0] for v in got.values())} sighting(s) in '
            f'{len(got)} source, tool and tag group(s), {len(mem)} new in memory files',
            [f'{k}: {v[0]}' for k, v in sorted(got.items())][:30] + [f'memory {k}' for k in mem][:10])
    accepted = {x for x in conf.get('accepted_texts') or () if isinstance(x, str)}
    for h, (where, sentence) in sorted({**cur['snapshot']['hide'], **cur['metrics']['hide']}.items()):
        if h not in accepted:
            add('hide', f'hide-from-user text {h} in {where}', [sentence] if sentence else [], h)
    windows = [x for x in ((prev or {}).get('window'), cur.get('window')) if x]
    window = min(windows, default=None)  # the smaller of the previous scan's and now: which was in force is not recorded
    early = sorted(v for v in delta['metrics']['compactions'].values()
                   if window and v[1] != 'manual' and isinstance(v[2], int) and v[2] < EARLY * window)
    if early:
        add('compaction', f'{len(early)} compaction(s) before {EARLY:.0%} of autoCompactWindow {window}',
            [f'{day(t)} {trig} at {pre} tokens, client {v}' for t, trig, pre, v in early[-20:]])
    big = sorted(x for x in delta['metrics'].get('startup', {}).values() if x[1] > STARTUP)
    if big:
        add('startup', f'{len(big)} session(s) started with more than {STARTUP} tokens of context',
            [f'{day(t)} {n} tokens, client {v}' for t, n, v in big[-20:]])
    cache = delta['metrics']['cache']
    share = {th: [sum(v[i] for k, v in cache.items() if k.endswith(th)) for i in (0, 1)] for th in (' main', ' sub')}
    low = {th.strip(): round(v[0] / sum(v) * 20) for th, v in share.items() if sum(v) and v[0] / sum(v) < SHARE}
    if low:  # keyed by thread and share in 5% steps
        add('cache', '1-hour share of cache writes since the last scan: ' + ', '.join(
            f'{th.strip()} thread {v[0] / sum(v):.1%} of {sum(v)} tokens' for th, v in share.items() if sum(v)),
            [f'{k}: {v[0] / sum(v):.1%} of {sum(v)}' for k, v in sorted(cache.items()) if sum(v) and v[0] / sum(v) < SHARE][-14:],
            ' '.join(f'{k}:{v}' for k, v in sorted(low.items())))
    for tool, (hi, lo, p, c) in sorted(delta['metrics']['tools'].items()):
        before = prev['metrics']['tools'].get(tool) if prev else None
        # 10% margins, since sizes are rounded; flagged once per new low, keyed by tool and size in KB
        if (lo is not None and before and before[0] is not None and lo < EARLY * before[0]
                and (before[1] is None or lo < EARLY * before[1])):
            add('toolcap', f'{tool} output cap lowered: a {lo / 1024:.1f} KB result was saved to a file; '
                f'results up to {before[0] / 1024:.1f} KB stayed inline before', key=f'{tool} {round(lo / 1024)}')
    for item, v in sorted(cur['snapshot']['managed'].items()):
        add('managed', f'{item} could disable hooks or override the model or effort', key=f'{item} {v}')
    newest = cur.get('newest') if isinstance(cur.get('newest'), (int, float)) else 0
    offered = {k for k, v in cur['record'].get('skills', {}).items() if isinstance(v[2], (int, float)) and v[2] >= newest - WEEK}
    own = {d.name for root in (MAIN / '.claude/skills', H.config_dir() / 'skills') if root.is_dir() for d in root.iterdir()}
    decided = set().union(*(H.obj(H.load(f).get('skillOverrides')) for f in (MAIN / '.claude/settings.json',
                                                                         MAIN / '.claude/settings.local.json', H.config_dir() / 'settings.json')))
    undecided = sorted(k for k in offered - own - decided if ':' not in k and '/' not in k)  # a bundled skill: no plugin or folder prefix
    if undecided:  # its id follows the names, so a reviewed set stays reviewed until a skill joins it
        add('skills', f'{len(undecided)} bundled skill(s) offered to the model but missing from skillOverrides', undecided)
    for alias, target in sorted(cur['snapshot']['aliases'].items()):
        fam = [i for i in ids if H.base(i).startswith(f'claude-{alias}-')]
        if '/' not in alias and fam and target not in ids:
            add('alias', f'alias {alias} resolves to {target}, outside the allowed set ({", ".join(sorted(fam))})', key=f'{alias} {target}')
    return out


def metrics_table(fp):
    """The per-experiment output and thinking table (SUP28): replies counted once per message id."""
    rows = fp['metrics']['exp']
    lines = ['| experiment | model | effort | thread | replies | output/reply | thinking/reply | vs none |', '|---|---|---|---|---|---|---|---|']
    for k in sorted(rows):
        n, out, think = rows[k]
        exp, model, effort, thread = (k.split('|') + ['?'] * 4)[:4]
        none = rows.get(f'none|{model}|{effort}|{thread}')
        vs = (f'{out / n / (none[1] / none[0]) - 1:+.0%} output, {think / n / (none[2] / none[0]) - 1:+.0%} thinking'
              if exp != 'none' and none and none[1] and none[2] and n else '')
        lines.append(f'| {exp} | {model} | {effort} | {thread} | {n} | {out / max(n, 1):.0f} | {think / max(n, 1):.0f} | {vs} |')
    return lines


def write_report(fp, found, reviewed, stats, texts):
    new = [f for f in found if f['id'] not in reviewed]
    out = [f'# Harness audit {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(fp["time"]))}', '',
           f'Git-ignored: it holds account data; never commit, paste or publish it. {stats}', '',
           f'## Findings ({len(new)} new of {len(found)})', '']
    for f in sorted(found, key=lambda f: (f['id'] in reviewed, f['kind'] != 'needed')):
        since = f' (since {day(f.get("time"))})' if f.get('time') != fp['time'] else ''
        out.append(f'- {"**new** " if f["id"] not in reviewed else ""}[{f["kind"]} {f["id"]}] {f["title"]}{since}')
        out += [f'  - {x}' for x in f['lines']]
    out += ['', '## Per-experiment replies', ''] + metrics_table(fp)
    inj = {}
    for k, (n, _, last) in fp['record'].get('injected', {}).items():
        typ, h = k.rsplit(' ', 1)  # the type is the client's string and may hold spaces
        inj.setdefault(typ, []).append((last, h, n))
    out += ['', '## Injected and server-delivered texts', '']
    for typ, rows in sorted(inj.items()):
        rows.sort(reverse=True)
        tag = f'{len(rows)} distinct texts (session data)' if len(rows) >= DYNAMIC else f'{len(rows)} distinct text(s)'
        out.append(f'- attachment {typ}: {tag}, newest {day(rows[0][0])}')
        out += [f'  - {texts.get(h, "")[:200]!r} ({n}x)' for _, h, n in rows[:3 if len(rows) < DYNAMIC else 1]]
    for sec in ('slot_texts', 'gb_texts'):
        for item, h in sorted(fp['snapshot'][sec].items())[:40]:
            out.append(f'- {sec} {item}: {texts.get(h, "")[:200]!r}')
    out += ['', '## Environment variable names', ''] + [f'- {k}' for k in sorted(fp['snapshot']['env_names'])]
    out += ['', '## Model catalog and aliases', ''] + [f'- {k}: {v}' for k, v in sorted(fp['snapshot']['catalog'].items())]
    out += [f'- alias {k} -> {v}' for k, v in sorted(fp['snapshot']['aliases'].items())]
    out += ['', '## Tool-output caps', '', '| tool | largest inline result | smallest saved to a file | saved | cut |', '|---|---|---|---|---|']
    out += [f'| {t} | {"" if hi is None else f"{hi / 1024:.1f} KB"} | {"" if lo is None else f"{lo / 1024:.1f} KB"} | {p} | {c} |'
            for t, (hi, lo, p, c) in sorted(fp['metrics']['tools'].items())]
    (AUDIT / 'report.md').write_text('\n'.join(H.redact(x).rstrip() for x in out) + '\n')  # an empty quoted text leaves no trailing space
    return new


@contextlib.contextmanager
def locked():
    """True while this process holds the scan lock, False when another scan holds it."""
    AUDIT.mkdir(parents=True, exist_ok=True)
    f = open(AUDIT / 'scan.lock', 'a+')  # flock ends with the process, so a killed scan leaves no stale lock
    try:
        import fcntl  # Linux and macOS
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ok = True
    except OSError:  # held by another scan (BlockingIOError) or not lockable
        ok = False
    try:
        yield ok
    finally:
        f.close()


def scan(only_due=False):
    now = time.time()
    with locked() as ok:
        if not ok:
            print('harness audit: another scan is running')
            return 0
        if only_due and not H.audit_due(now):
            return 0
        try:
            return run_scan(now)
        except Exception as exc:  # recorded, so the startup hook waits a week instead of failing at every start
            save(AUDIT / 'status.json', {**H.load(AUDIT / 'status.json'), 'time': now, 'error': f'{type(exc).__name__}: {H.cut(exc, 200)}'})
            print(H.redact(f'harness audit: the scan failed ({type(exc).__name__}: {exc}); re-audit package SUP29'))
            return 1


def referenced(fp):
    """The text hashes a fingerprint's items quote: the last word of a prompt or injected item, a flag or slot text's value."""
    return ({k.rsplit(' ', 1)[-1] for sec in ('prompts', 'injected') for k in fp['record'].get(sec, {})}
            | {h for sec in ('gb_texts', 'slot_texts') for h in fp['snapshot'].get(sec, {}).values()})


def run_scan(now):
    conf = H.load(ROOT / '.claude/harness.json')
    cache = H.load(AUDIT / 'cache.json')
    cache.setdefault('files', {})
    texts = H.load(AUDIT / 'texts.json')
    delta, seen, changed, read_errors = empty(), set(), 0, 0
    rows, listed, start = transcripts(), {}, time.monotonic()
    for key, path, main_key in rows:  # a subagent is read up to its size now, a main transcript later and so further: every
        if main_key:  # latch written before a reply is known when the reply is counted
            with contextlib.suppress(OSError):
                listed[key] = path.stat()
    paths = {key: path for key, path, main_key in rows if not main_key}
    for key, entry in cache['files'].items():
        upgrade(entry, paths.get(key), now)
    for key, path, main_key in rows:
        seen.add(key)
        entry = cache['files'].setdefault(key, {})
        latches = (cache['files'].get(main_key) or {}).get('state', {}).get('latches', []) if main_key else None
        try:
            if time.monotonic() - start < RECOUNT:
                recount(entry, path, delta)
            part = read_file(path, entry, latches, texts, listed.get(key) or path.stat())
        except OSError:  # deleted or unreadable since the listing: an earlier summary stays
            read_errors += 1
            if 'sum' not in entry:
                del cache['files'][key]
            continue
        if part:
            changed += 1
            merge(delta, part)
    for key, e in cache['files'].items():
        e['gone'] = key not in seen  # a deleted transcript's summary stays in the fingerprint
    snap = snapshot(texts)
    fp = fingerprint(cache, snap, now)
    hist = sorted((AUDIT / 'history').glob('*.json'))
    prev = H.load(hist[-1]) if hist else None
    prev = prev if prev and 'record' in prev else None
    ids, _ = H.allowed(ROOT)
    found = [{**f, 'time': now} for f in findings(prev, fp, delta, texts, conf, ids)]
    save(AUDIT / 'cache.json', cache)
    used = set().union(*(referenced(x) for x in (fp, prev) if x))  # texts no kept item quotes are dropped
    save(AUDIT / 'texts.json', {h: s for h, s in texts.items() if h in used})
    save(AUDIT / 'history' / f'{time.strftime("%Y%m%dT%H%M%S", time.gmtime(now))}.{int(now * 1e6) % 1000000:06d}.json', fp)
    for old in sorted((AUDIT / 'history').glob('*.json'))[:-KEEP]:
        old.unlink()
    reviewed, have = H.load(AUDIT / 'reviewed.json'), {f['id'] for f in found}
    found += [f for f in H.load(AUDIT / 'findings.json').get('findings') or ()  # unreviewed ones stay, with their time
              if isinstance(f, dict) and isinstance(f.get('id'), str) and f['id'] not in reviewed and f['id'] not in have]
    gone = sum(1 for e in cache['files'].values() if e.get('gone'))
    stats = (f'{len(seen)} transcripts ({changed} read since the last scan, {gone} deleted by Claude Code and kept here'
             f'{f", {read_errors} unreadable" if read_errors else ""}); newest record {day(fp["newest"])}'
             + ('; first scan: the baseline, no diff' if prev is None else ''))

    save(AUDIT / 'findings.json', {'time': now, 'findings': found})
    new = write_report(fp, found, H.load(AUDIT / 'reviewed.json'), stats, texts)
    save(AUDIT / 'status.json', {'time': now, 'new': len(new), 'findings': len(found)})
    print(H.redact(f'harness audit: {len(new)} new finding(s) of {len(found)}; {stats}'))
    print(f'report: {AUDIT / "report.md"}')
    return 0


def report():
    f = H.load(AUDIT / 'findings.json')
    if not f:
        print('harness audit: no scan yet; run `harness_audit.py scan`')
        return 0
    reviewed = H.load(AUDIT / 'reviewed.json')
    new = [x for x in f['findings'] if x['id'] not in reviewed]
    print(f'report: {AUDIT / "report.md"} ({time.strftime("%Y-%m-%d", time.gmtime(f["time"]))}); {len(new)} new finding(s)')
    for x in new:
        print(H.redact(f'- [{x["kind"]} {x["id"]}] {x["title"]}'))
    return 0


def mark_reviewed():
    f = H.load(AUDIT / 'findings.json')
    reviewed = H.load(AUDIT / 'reviewed.json')
    reviewed.update({x['id']: time.time() for x in f.get('findings', ()) if x['id'] not in reviewed})
    save(AUDIT / 'reviewed.json', reviewed)
    st = H.load(AUDIT / 'status.json')
    if st:
        save(AUDIT / 'status.json', {**st, 'new': 0})
    print(f'harness audit: {len(f.get("findings", ()))} finding(s) marked reviewed')
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=('scan', 'report', 'reviewed'))
    ap.add_argument('--due', action='store_true', help='scan only when the weekly scan is due')
    a = ap.parse_args(argv)
    if a.command == 'report':
        return report()
    if a.command == 'reviewed':
        return mark_reviewed()
    return scan(a.due)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
