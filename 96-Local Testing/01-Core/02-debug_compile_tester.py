"""Standalone headers, macro syntax, ODR linkage in LOCAL/mixed builds, and what a process shows on its real streams.

quick, full and stress run the same checks. Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED; the seed is unused.
"""
import argparse
import itertools
import os
import pty
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap
from _00_cpp_test_runner import Builder, compiler_command, timed_run

os.environ['CP_TEST_PREFLIGHT'] = '0'  # every mode runs the same checks: a quick pre-flight would run them twice
_00_memory_cap.ensure()

ROOT = Path(__file__).resolve().parents[2]

# Lines 1 to 9 of a program: cout before cerr on one stream, debugv in both modes, 1000 prints of a line, the report at exit.
STREAMS = '''#include "{header}"
int main() {{
    cerr.tie(nullptr); cout << "a\\n"; debug(1);
    cout << "b\\n"; {{ trace("t"); cout << "c\\n"; }}
    int x = 5;
    cout << (debugv(x) += 2) << '\\n';
    [[maybe_unused]] int k = 0;
    for (int i = 0; i < 1003; ++i) {{ debug(k); }}
    cout << x << endl; }}
'''
PLAIN = "a\n[L3] [1]: 1\nb\n>> t\nc\n<< t\n[L6] [x]: 5\n7\n" + "[L8] [k]: 0\n" * 1000 + (
    "[L8] [k]: printed 1000 times, the rest is suppressed\n7\n[L8]: 3 prints suppressed\n")


def terminal_run(command, **variables):
    """What command writes to a terminal that is its stdout and stderr, with its exit code; NO_COLOR and TERM only as given."""
    env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "TERM")} | variables
    master, slave = pty.openpty()
    with subprocess.Popen(command, stdout=slave, stderr=slave, env=env) as process:
        os.close(slave)
        chunks = []
        while True:
            try:
                chunk = os.read(master, 65536)
            except OSError:  # Linux reports the closed terminal as an error
                break
            if not chunk:
                break
            chunks.append(chunk)
        os.close(master)
        code = process.wait(timeout=60)
    return code, b"".join(chunks).decode().replace("\r\n", "\n")


def expect(actual, wanted, label):
    if actual != wanted:
        rows = itertools.zip_longest(actual.splitlines(), wanted.splitlines())
        k, (got, want) = next(((k, row) for k, row in enumerate(rows, 1) if row[0] != row[1]), (0, ("line breaks", "line breaks")))
        raise RuntimeError(f"{label}: line {k}: expected {want!r}, actual {got!r}")
    print(f"PASS {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=("quick", "full", "stress"), default=os.environ.get("CP_TEST_MODE", "full"),
                        help="every mode runs the same checks (default %(default)s)")
    parser.add_argument("--seed", type=int, default=int(os.environ.get("CP_TEST_SEED", "42")), help="unused: no randomness")
    parser.parse_args()
    compiler = compiler_command()
    if not compiler or shutil.which(compiler[0]) is None:
        raise SystemExit("FAIL: CXX compiler not found")
    command = []

    def run(args, label):
        nonlocal command
        command = [str(x) for x in args]
        result = timed_run(label, command, text=True, capture_output=True, timeout=120)
        if result.returncode:
            raise RuntimeError(f"{label}: exit={result.returncode}\n{result.stdout}{result.stderr}")
        print(f"PASS {label}")

    try:
        flags = ["-std=gnu++20", "-O2", "-Wall", "-Wextra", "-Werror"]
        limit = 240  # seconds of a build: a coverage one took 61 at load 30 on 16 CPUs (2026-12-23)
        with tempfile.TemporaryDirectory(prefix="c01-link-") as temp:
            temp = Path(temp)
            builder = Builder(compiler, temp, failure=RuntimeError)
            for local, header in itertools.product((False, True), ("01-template.hpp", "02-debug.hpp", "02-debug_lite.hpp")):
                define = "#define LOCAL\n" if local else ""
                body = 'int main() {}'
                if header != "01-template.hpp":
                    body = '''int main() {
                        trace("first"); trace("second");
                        if (true) debug(7); else debug(8);
                        int value = (debug(), 42);
                        return value != 42;
                    }'''
                source = temp / f"standalone-{header}-{int(local)}.cpp"
                source.write_text(define + f'#include "{ROOT / "01-Core" / header}"\n' + body)
                builder.syntax(f"standalone {header} LOCAL={local}", flags, source, limit)
                print(f"PASS standalone {header} LOCAL={local}")
            single = "forward_range"
            for name, declared, value, error in (
                    ("single-pass istream_view", "", "std::views::istream<int>(in)", single),
                    ("single-pass subrange", "",
                     "std::ranges::subrange(std::istream_iterator<int>(in), std::istream_iterator<int>())", single),
                    ("struct of nine members", "struct T { int a, b, c, d, e, f, g, h, i; };", "T{}", "only 8 names"),
                    ("struct with a member without a default", "struct N { N(int) {} }; struct T { N a; int b; };", "T{1, 2}", "only 1 name"),
                    ("range neither const nor copyable", "struct T { vector<int> v; T() = default; T(const T&) = delete;"
                     " auto begin() { return v.begin(); } auto end() { return v.end(); } };", "T{}", "deleted"),
                    ("hashed container of elements without a copy", "", "unordered_map<int, std::unique_ptr<int>>{}",
                     "deleted|static assertion failed|construct_at"),
                    ("hashed key without <", "struct T { int a; bool operator==(const T&) const = default; };"
                     " struct H { size_t operator()(const T &x) const { return size_t(x.a); } };", "unordered_set<T, H>{}", "operator<|invalid operands"),
                    ("heap with another c", "struct T : priority_queue<int> { int c = 5; };", "T{}", "container_type"),
                    ("std::nullopt", "", "std::nullopt", "static assertion failed")):
                source = temp / f"rejected-{re.sub('[^a-z]+', '-', name)}.cpp"
                source.write_text(f'#define LOCAL\n#include "{ROOT / "01-Core/02-debug_lite.hpp"}"\n{declared}\n'
                                  f'int main() {{ std::istringstream in; debug(({value})); }}')
                command = [*compiler, *flags, "-fsyntax-only", str(source)]
                result = timed_run(f"rejected {name}", command, text=True, capture_output=True, timeout=limit)
                if not result.returncode or not re.search(error, result.stderr):
                    raise RuntimeError(f"02-debug_lite.hpp accepts a {name}, or its error lacks {error!r}: exit={result.returncode}\n{result.stderr}")
                print(f"PASS 02-debug_lite.hpp rejects a {name}")
            source, binary = temp / "no-local-lite.cpp", temp / "no-local-lite"
            source.write_text(f'#define DEBUG_LITE\n#include "{Path(__file__).resolve().parent / "02-debug_no-local_tester.cpp"}"\n')
            builder.build("disabled macros of 02-debug_lite.hpp", flags, [source], binary, limit)
            run([binary], "disabled macros of 02-debug_lite.hpp")
            for name, mixed in itertools.product(("02-debug.hpp", "02-debug_lite.hpp"), (False, True)):
                stem = f'{Path(name).stem}-{int(mixed)}'
                a, b, binary = temp / f'a-{stem}.cpp', temp / f'b-{stem}.cpp', temp / f'ab-{stem}'
                a.write_text(f'''#define LOCAL
#include "{ROOT / '01-Core' / name}"
string other() {{ return Debug::to_string(std::optional<int>{{7}}); }}
''')
                define = '' if mixed else '#define LOCAL\n'
                b.write_text(define + f'''#include "{ROOT / '01-Core' / name}"
string other();
int main() {{ debug(); return other() != "optional(7)"; }}
''')
                builder.build(f"multiple TU link {name} mixed-LOCAL={mixed}", flags, [a, b], binary, limit)
                print(f"PASS multiple TU link {name} mixed-LOCAL={mixed}")
                run([binary], f"multiple TU execution {name} mixed-LOCAL={mixed}")
            for name, local in itertools.product(("02-debug.hpp", "02-debug_lite.hpp"), (True, False)):
                stem = f"streams-{Path(name).stem}-{int(local)}"
                source, binary = temp / f"{stem}.cpp", temp / stem
                source.write_text(STREAMS.format(header=ROOT / "01-Core" / name))
                builder.build(f"streams {name} LOCAL={local}", flags + ["-DLOCAL"] * local, [source], binary, limit)
                command = [str(binary)]
                result = timed_run(f"one pipe {name} LOCAL={local}", command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
                expect(f"exit {result.returncode}\n{result.stdout}", "exit 0\n" + (PLAIN if local else "a\nb\nc\n7\n7\n"),
                       f"cout before cerr in one pipe, no colour, suppression, debugv {name} LOCAL={local}")
                if local:
                    colored = re.sub(r"(?m)^(\[L\d+\] \[.*\]:)", "\033[1;31m\\1\033[0m", PLAIN)
                    for variables, wanted in (({}, colored), ({"TERM": "xterm", "NO_COLOR": ""}, colored),
                                              ({"TERM": "xterm", "NO_COLOR": "1"}, PLAIN), ({"TERM": "dumb"}, PLAIN)):
                        code, shown = terminal_run(command, **variables)
                        expect(f"exit {code}\n{shown}", "exit 0\n" + wanted, f"colour on a terminal with {variables} {name}")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"FAIL debug compile check\ncommand: {shlex.join(command)}\n{error}")


if __name__ == "__main__":
    main()
