#!/usr/bin/env python3
"""Status line: model, effort, context against the auto-compact window, prompt cache (`miss N` once it has missed), the
experiment id, plan usage, session cost (a list-price estimate), `audit N new` while the weekly audit has unreviewed
findings, and the harness warnings of harness.py. Reads Claude
Code's status JSON on stdin as UTF-8 whatever the locale; a missing field, or one of another type, is left out, and a
failure prints `status line error: <exception> at line N` for a report."""
import datetime
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def field(d, keys, kind=object):
    """d[k1][k2]... when each level is a dict and the value a `kind` (a bool counts as no number), else None."""
    for k in keys:
        d = d.get(k) if isinstance(d, dict) else None
    return d if isinstance(d, kind) and (kind is object or not isinstance(d, bool)) else None


def clock(value):
    """Local HH:MM of an epoch (s or ms) or ISO timestamp, or ''."""
    try:
        if isinstance(value, (int, float)):
            return f'{datetime.datetime.fromtimestamp(value / 1000 if value > 1e11 else value):%H:%M}'
        return f'{datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone():%H:%M}'
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    d = json.loads(sys.stdin.buffer.read())
    parts = [field(d, ('model', 'display_name'), str) or field(d, ('model', 'id'), str) or '?', field(d, ('effort', 'level'), str)]
    use = field(d, ('context_window', 'current_usage'), dict)
    ctx = sum(field(use, (k,), int) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
    try:
        root = Path(field(d, ('workspace', 'project_dir'), str) or '.')
        window = field(json.loads((root / '.claude/settings.json').read_text()), ('autoCompactWindow',), int)
    except (OSError, ValueError):
        window = None
    window = window or field(d, ('context_window', 'context_window_size'), int)
    parts.append(f'ctx {ctx // 1000}k' + (f'/{window // 1000}k' if window else ''))
    cache = field(d, ('prompt_cache',), dict)
    if cache:
        until = clock(cache.get('expires_at'))
        parts.append(f'cache {field(cache, ("ttl",), str) or ""} ' + (('warm to ' + until if until else 'warm') if cache.get('warm') else 'cold')
                     + (f' miss {cache["misses"]}' if type(cache.get('misses')) is int and cache['misses'] > 0 else ''))
    try:
        import harness
        exp, warnings = harness.status(d)
    except Exception:  # The warnings must not take the status line down with them.
        exp, warnings = '', ['harness needs Python 3.11+' if sys.version_info < (3, 11) else 'harness error']  # setup_check.py floor
    parts.append(exp)
    for label, key in (('5h', 'five_hour'), ('7d', 'seven_day')):
        pct = field(d, ('rate_limits', key, 'used_percentage'), (int, float))
        if pct is not None:
            parts.append(f'{label} {pct:.0f}%')
    cost = field(d, ('cost', 'total_cost_usd'), (int, float))
    if cost is not None:
        parts.append(f'${cost:.2f}')
    try:
        parts.append(harness.audit_label())
    except Exception:
        pass
    parts += [f'⚠ {w}' for w in warnings]
    print(' · '.join(p.replace('  ', ' ').strip() for p in parts if p))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # A broken status line must not break the session.
        line = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == __file__][-1:] or ['?']
        print(f'status line error: {type(e).__name__} at line {line[0]}')
