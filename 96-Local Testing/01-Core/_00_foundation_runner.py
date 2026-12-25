"""C01's deterministic GNU++20 feature/configuration runner; artifacts stay in /tmp."""
import argparse
import os
from pathlib import Path
import re
import signal
import shlex
import shutil
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap
from _00_cpp_test_runner import Builder, compiler_command, coverage_run, sanitized_builds, scaled, timed_run

_00_memory_cap.ensure()

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEED = {"02-debug_tester.cpp": (800, 1500), "02-debug_tools_tester.cpp": (700, 1150), "02-debug_dot_tester.cpp": (950, 1400),
        "02-debug_dot_random_tester.cpp": (1400, 1480), "02-debug_lite_tester.cpp": (800, 1500), "02-debug_lite_shared_tester.cpp": (600, 1150), "other": (500, 800)}  # a compile's peak MB, plain and sanitized
COMPILE_SECONDS = 360  # 02-debug_tester.cpp sanitized took 76 s alone; beside other sessions 155 s, and its plain coverage build 174 s (2026-12-22)
# The violated preconditions a tester takes as its argument, each an assertion failure in the checked build.
PRECONDITIONS = {"02-debug_tools_tester.cpp": ("slice-negative-start", "slice-inverted-range", "tracer-depth", "tree-empty-zoom", "tree-no-levels", "heap-root",
                                               "heap-root-low", "rooted-root-low", "rooted-root-high", "rooted-neighbor", "rooted-short-data", "tree-depth-jump"),
                 "02-debug_dot_tester.cpp": ("dot-scalar", "dot-depth-jump", "dot-edge-high", "dot-edge-low", "dot-unwritable")}


def run_suite(name, sources, compile_check=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("quick", "full", "stress"), default=os.getenv("CP_TEST_MODE", "full"))
    parser.add_argument("--seed", type=int, default=int(os.getenv("CP_TEST_SEED", "335597")))
    args = parser.parse_args()
    compiler = compiler_command()
    if not compiler or shutil.which(compiler[0]) is None:
        parser.error("CXX compiler not found")
    configs = [("optimized-NDEBUG", ["-O2", "-DNDEBUG"])]
    if args.mode != "quick" and not coverage_run():
        configs.append(("checked", ["-O0", "-g", "-D_GLIBCXX_ASSERTIONS"]))
    if sanitized_builds(args.mode, compiler):
        configs.append(("ASan-UBSan", ["-O1", "-g", "-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]))
    env = dict(os.environ, CP_TEST_SEED=str(args.seed), CP_TEST_ITERATIONS=str({"quick": 500, "full": 5000, "stress": 30000}[args.mode]),
               ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1:print_stacktrace=1")
    command = []
    done = 0
    total = 2 * len(configs) * len(sources) + (sum(len(PRECONDITIONS.get(x, ())) for x in sources) if len(configs) > 1 else 0) + bool(compile_check)
    terminal = sys.stdout.isatty()
    color = terminal and "NO_COLOR" not in os.environ

    def status(message, passed=True):
        if color:
            message = ("\033[1;32m" if passed else "\033[1;31m") + message + "\033[0m"
        return message

    def execute(cmd, label, expected=0, seconds=180):
        nonlocal command, done
        command = list(map(str, cmd))
        if terminal:
            print(f"\r[{done}/{total}] {label}\033[K", end="", flush=True)
        result = timed_run(label, command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=scaled(seconds))
        if (expected == 0 and result.returncode != 0) or (expected != 0 and (result.returncode != expected or "assert" not in result.stderr.lower())):
            raise RuntimeError(f"{label}: exit={result.returncode}, expected={expected} (assertion message required for aborts)\n{result.stdout}{result.stderr}")
        for over in re.findall(r"^OVERHALF .*$", result.stdout, re.M):  # a nested tester's own (02-debug_compile_tester.py), for 01-run.py
            print(("\r\033[K" if terminal else "") + over, flush=True)
        done += 1
        line = status(f"PASS {name}: [{done}/{total}] {label}")
        print(("\r" if terminal else "") + line + ("\033[K" if terminal else ""), end="" if terminal else "\n", flush=True)

    print(f"{name}: mode={args.mode} seed={args.seed} iterations={env['CP_TEST_ITERATIONS']}", flush=True)
    try:
        with tempfile.TemporaryDirectory(prefix="p002-c01-") as temp:
            builder = Builder(compiler, temp, env=env, failure=RuntimeError)
            warnings = ["-std=gnu++20", "-Wall", "-Wextra", "-Wshadow", "-Wconversion", "-Werror"]
            compiled = builder.build_all([((config, source), f"{config} compile {source}", [*warnings, *flags], [HERE / source], Path(temp) / f"{Path(source).stem}-{config}", scaled(COMPILE_SECONDS),
                                           NEED.get(source, NEED["other"])[config == "ASan-UBSan"]) for config, flags in configs for source in sources])
            done += len(compiled)
            for config, flags in configs:
                for source in sources:
                    binary, mark = Path(temp) / f"{Path(source).stem}-{config}", builder.stopwatch()
                    execute([binary], f"{config} run {source}", seconds=360)  # the ASan stress run of 02-debug_lite_tester.cpp took 109 s at load 25 on 16 CPUs (2026-12-23)
                    if config == "checked":
                        for case in PRECONDITIONS.get(source, ()):
                            execute([binary, case], f"{config} precondition {case}", expected=-signal.SIGABRT)
                    builder.report(mark, f"{Path(source).stem} {config}", args.mode, compiled[config, source])
            if compile_check:
                execute([sys.executable, HERE / compile_check], "standalone/multiple-TU/macro compilation", seconds=1800)  # its uncached coverage builds of both debug headers took 531 s at load 30 on 16 CPUs (2026-12-23)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        message = str(error)
        if not sys.stderr.isatty():
            message = re.sub(r"\x1b\[[0-9;]*m", "", message)
        if terminal:
            print()
        failure = f"FAIL {name}: mode={args.mode} seed={args.seed}\ncommand: {shlex.join(command)}\n{message}"
        if sys.stderr.isatty() and "NO_COLOR" not in os.environ:
            failure = "\033[1;31m" + failure + "\033[0m"
        print(failure, file=sys.stderr)
        raise SystemExit(1)
    if terminal:
        print()
    print(status(f"PASS {name}: all {args.mode} configurations"), flush=True)
