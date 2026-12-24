#!/usr/bin/env python3
"""Explicitly regenerate or check the templates of 99-Workspace: template.cpp with debug, template_lite.cpp with Debug Lite."""

from __future__ import annotations

import argparse
import difflib
import os
import re
import sys
import tempfile
from pathlib import Path


LIBRARY = Path(__file__).resolve().parent.parent
TARGETS = {LIBRARY / "99-Workspace" / name: debug for name, debug in (("template.cpp", "02-debug.hpp"), ("template_lite.cpp", "02-debug_lite.hpp"))}
TAIL = r"\s*(?://.*|/\*.*\*/\s*)?"
LOCAL_INCLUDE = re.compile(r'^\s*#\s*include\s*"([^"]+)"' + TAIL + "$")
PRAGMA_ONCE = re.compile(r"^\s*#\s*pragma\s+once" + TAIL + "$")
MOTTO = "// 知彼知己，百战不殆"
DRIVER = """\
void solve(int t) {
    // trace(to_string(t));

    return;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t = 1;
    cin >> t;
    for (int i = 1; i <= t; i++) {
        solve(i);
    }

    return 0;
}
"""


def header(name: str) -> str:
    path = LIBRARY / "01-Core" / name
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if PRAGMA_ONCE.fullmatch(line):
            continue
        match = LOCAL_INCLUDE.fullmatch(line)
        if match:
            if name in TARGETS.values() and match.group(1) in ("01-template.hpp", "../01-Core/01-template.hpp"):
                continue
            raise ValueError(f"unexpanded local include in {path}: {line}")
        if line.strip().startswith("//") and line.strip() != MOTTO:
            continue
        lines.append(line)
    return "\n".join(lines).strip() + "\n"


def generate(debug: str) -> str:
    text = header("01-template.hpp") + "\n" + header(debug) + "\n" + DRIVER
    if not text.startswith(MOTTO + "\n"):
        raise ValueError("01-template.hpp must start with the motto line")
    return text


def write(target: Path, text: str) -> None:
    """Replaces the file in one step, in the mode a new file gets."""
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".template-", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
        umask = os.umask(0)
        os.umask(umask)
        os.chmod(temp, 0o666 & ~umask)
        os.replace(temp, target)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="show a diff and exit nonzero if a template is stale")
    args = parser.parse_args()
    try:
        texts = {target: generate(debug) for target, debug in TARGETS.items()}
        stale = False
        for target, expected in texts.items():
            if not args.check:
                write(target, expected)
                print(f"Generated: {target}")
                continue
            actual = target.read_text(encoding="utf-8") if target.exists() else ""
            if actual == expected:
                print(f"Current: {target}")
                continue
            stale = True
            sys.stdout.writelines(difflib.unified_diff(
                actual.splitlines(keepends=True), expected.splitlines(keepends=True),
                fromfile=str(target), tofile=f"regenerated {target.name}"))
        return int(stale)
    except (OSError, ValueError) as exc:
        print(f"Workspace generation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
