from concurrent.futures import ThreadPoolExecutor, wait
import atexit
import contextlib
import functools
import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parent
ROOT = TEST_DIR.parent
sys.path.insert(0, str(TEST_DIR))
import _00_memory_cap  # noqa: E402
import _00_memory_gate  # noqa: E402

CPUS = os.cpu_count() or 4  # the builds and jobs of one process that run at once, memory allowing
HEAVY_MB = 1024  # a compile declared at this peak or more runs outside its tester's cap, admitted by the machine's memory (Builder.outside)


@functools.cache
def _triple(compiler: tuple[str, ...]) -> str:
    try:
        r = subprocess.run([*compiler, "-dumpmachine"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _arch(compiler: list[str] | None) -> str:
    """The compiler's (default ``$CXX`` or ``g++``) target architecture: the first field of its ``-dumpmachine`` triple."""
    return _triple(tuple(compiler or shlex.split(os.environ.get("CXX", "g++")))).split("-")[0]


_COMPILE = re.compile(r"""\[\s*(?:\*?\s*(?:compiler|cxx)\b|['"](?:g\+\+|clang\+\+)['"])|['"]-[co]['"]""")


def bypasses(text: str, contest: bool) -> list[str]:
    """What keeps a tester's C++ builds out of ``Builder``, for ``03-consistency.py``: a contest tester (``contest``) without the
    shared runner, and each line that runs the compiler other than for a rejection probe or a query, which ccache cannot take."""
    found = ["no _00_contest_runner"] if contest and "_00_contest_runner" not in text else []
    return found + [line.strip() for line in text.splitlines()
                    if _COMPILE.search(line) and not any(flag in line for flag in ("-fsyntax-only", "-dumpversion", "-dumpmachine", "-dM"))]


def runs_in_order(text: str) -> bool:
    """Whether a tester compiles its builds at once and then runs them one at a time, for ``03-consistency.py``."""
    return "build_all(" in text and "concurrently(" not in text


def x86(compiler: list[str] | None = None) -> bool:
    """Whether the compiler targets x86-64."""
    return _arch(compiler) == "x86_64"


def x86_only(flags: list[str], compiler: list[str] | None = None) -> list[str]:
    """``flags`` for an x86-64 target, else none: elsewhere the scalar path is the only path."""
    return list(flags) if x86(compiler) else []


def native(compiler: list[str] | None = None) -> bool:
    """Whether the compiler targets this host's architecture; otherwise its binaries run under an emulator (binfmt)."""
    host = platform.machine()
    return _arch(compiler) == {"AMD64": "x86_64", "arm64": "aarch64"}.get(host, host)


def scaled(seconds: int, compiler: list[str] | None = None) -> int:
    """A run timeout: seconds for native binaries, ten times that under an emulator (qemu-user is 10-50x slower)."""
    return seconds if native(compiler) else 10 * seconds


def cpu_runs(features: set[str], compiler: list[str] | None = None) -> bool:
    """Whether binaries using these x86 CPU features (``/proc/cpuinfo`` names) run here."""
    cpu = Path("/proc/cpuinfo")
    return (x86(compiler) and platform.machine() in ("x86_64", "AMD64") and cpu.exists()
            and set(features) <= set(cpu.read_text().split()))


class TestFailure(RuntimeError):
    pass


def compiler_command() -> list[str]:
    """``$CXX`` (default ``g++``, also when empty or blank) as a command prefix; it may hold arguments."""
    return shlex.split(os.environ.get("CXX", "")) or ["g++"]


@functools.cache
def _ccache_prefix(compiler: tuple[str, ...]) -> tuple[str, ...]:
    """``("ccache",)`` when a probe compile through it works; otherwise ``()`` after one SKIP line for this compiler."""
    if Path(compiler[0]).name == "ccache":  # $CXX already names it
        return ()
    if shutil.which("ccache") is None:
        print("SKIP ccache: not installed; plain builds", flush=True)
        return ()
    with tempfile.TemporaryDirectory(prefix="cp-ccache-probe-") as directory:
        (Path(directory) / "probe.cpp").write_text("int main() {}\n")
        try:
            result = subprocess.run(["ccache", *compiler, "-std=gnu++20", "-fsyntax-only", "probe.cpp"], cwd=directory,
                                    capture_output=True, text=True, timeout=120)
            reason = (result.stderr.strip().splitlines() or ["probe failed"])[0] if result.returncode else ""
        except (OSError, subprocess.TimeoutExpired) as error:
            reason = str(error)
    if reason:
        print(f"SKIP ccache: {reason}; plain builds", flush=True)
        return ()
    return ("ccache",)


def cached(compiler: list[str]) -> list[str]:
    """``compiler`` prefixed with ccache when that works. ccache caches ``-c`` and ``-fsyntax-only``, never a compile-and-link."""
    return [*_ccache_prefix(tuple(compiler)), *compiler]


def cache_env(env: dict[str, str] | None = None) -> dict[str, str]:
    """``env`` for a compile: absolute paths under the tree root hash as relative ones, so a shard or scratch copy of the tree hits."""
    return dict(os.environ if env is None else env, CCACHE_NOHASHDIR="1", CCACHE_BASEDIR=str(ROOT))


class Builder:
    """The C++ builds of one test process: each unit compiled with ``-c`` through ccache, then linked with the compiler.

    A unit inside ``directory`` (a generated source) compiles there under its relative name, any other from the tree root,
    so an unchanged unit hits in every run. A compile that must fail stays a plain command: ccache stores no failure.

    A compile declared at ``HEAVY_MB`` or more (``need``) does not share the cap of this process: the compiler runs through
    ``_00_memory_cap.py --quiet`` in a scope of its own, once the memory gate finds its peak free on the machine, so as many
    heavy compiles run at once as measured memory allows, of this and of every other session, and the limit of a compile
    leaves out its time in that queue. ccache starts the compiler through it (its prefix command), so a cached unit
    reserves nothing. While a run of another session waits there, a session keeps two such compiles running or queued (``--build``), and
    the tester reserves the memory of its runs once its builds are done (``_00_memory_cap.runs``). A mutant's test (``fail_fast``), a run with the gate or the scopes off and a build directory with a
    space in its path keep the compile inside the cap, as a lighter compile always is.
    """

    def __init__(self, compiler: list[str], directory: str | Path, *, env: dict[str, str] | None = None,
                 failure: type[Exception] = TestFailure):
        self.compiler, self.directory, self.failure = compiler, Path(directory), failure
        self.prefix, self.env = cached(compiler), cache_env(env)
        # __FILE__ without the checkout and the build directory: the same code gives the same binary in every copy of the tree (digest)
        self.maps = [f"-fmacro-prefix-map={ROOT}=.", f"-fmacro-prefix-map={self.directory}=."]
        self.cond, self.running, self.used, self.local = threading.Condition(), 0, 0, threading.local()
        capped = os.environ.get("CP_MEMORY_CAPPED", "")
        self.budget = int(capped) - 400 if capped.isdigit() else 1 << 40
        self.launcher, self.gated = None, 0
        self.light = 0  # MB the compiles inside the cap declared at once (build_all)
        self.keys: dict[str, str] = {}  # label of a heavy compile -> the .run-stats.json key it records its peak under (06-compare.py)

    def outside(self, need: int | None) -> bool:
        """Whether a compile of ``need`` MB runs in a scope of its own, admitted by the memory gate."""
        return bool(need and need >= HEAVY_MB and not fail_fast() and " " not in str(self.directory)
                    and _00_memory_gate.store() is not None and _00_memory_cap.available())

    def _gated(self, command: list[str], need: int, key: str = "") -> tuple[list[str], dict[str, str], str]:
        """``command`` with its compiler behind the gate, the environment for it and the file that reads ``wait`` while it queues."""
        with self.cond:
            self.gated += 1
            state = str(self.directory / f".gate-{self.gated}")
            if self.launcher is None:  # ccache splits its prefix command at spaces: a script whose path has none
                self.launcher = self.directory / ".gate"
                self.launcher.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(TEST_DIR / "_00_memory_cap.py"))} '
                                         '--quiet --build --time 0 --mb "$CP_BUILD_MB" --need "$CP_BUILD_NEED" ${CP_BUILD_KEY:+--key "$CP_BUILD_KEY"} -- "$@"\n')
                self.launcher.chmod(0o755)
        if os.environ.get("CP_TEST_COVERAGE") == "1":  # an instrumented compile (07-checks.py --coverage): 3,181 MB measured against 2,500 declared
            need, mb = need * 3 // 2, 2 * need + 512
        else:
            mb = need + max(512, need // 4)
        env = dict(self.env, CP_BUILD_MB=str(mb), CP_BUILD_NEED=str(need), CP_BUILD_KEY=key, CP_MEMORY_GATE_STATE=state)
        if Path(command[0]).name == "ccache":
            return command, dict(env, CCACHE_PREFIX=str(self.launcher)), state
        return [str(self.launcher), *command], env, state

    def _run(self, command: list[str], label: str, timeout: int, cwd: Path, need: int | None = None) -> None:
        start = time.monotonic()
        try:
            if self.outside(need):
                command, env, state = self._gated(command, need, self.keys.get(label, ""))
                result = timed_run(label, command, cwd=cwd, env=env, text=True, capture_output=True, timeout=timeout,
                                   encoding="utf-8", errors="replace", queue=state)
            else:
                result = timed_run(label, command, cwd=cwd, env=self.env, text=True, capture_output=True, timeout=timeout,
                                   encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired as error:
            raise self.failure(f"{label}: timeout={timeout}s\ncommand={shlex.join(command)}\n"
                               f"stdout={error.stdout!r}\nstderr={error.stderr!r}") from error
        if result.returncode:
            raise self.failure(f"{label}: exit={result.returncode} expected=0\ncommand={shlex.join(command)}\n"
                               f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}")
        self.local.seconds = self._spent() + time.monotonic() - start

    def _spent(self) -> float:
        """The compile seconds this thread has spent: a build's concurrent neighbours count on their own threads."""
        return getattr(self.local, "seconds", 0.0)

    def _unit(self, source: str | Path) -> tuple[str, Path]:
        path = Path(source)
        return (str(path.relative_to(self.directory)), self.directory) if path.is_relative_to(self.directory) else (str(path), ROOT)

    def compile_unit(self, label: str, options: list[str], source: str | Path, obj: str | Path, timeout: int, need: int | None = None) -> None:
        name, cwd = self._unit(source)
        self._run([*self.prefix, *self.maps, *options, "-c", name, "-o", str(obj)], label, timeout, cwd, need)

    def link(self, label: str, options: list[str], objects: list[str], output: str | Path, timeout: int) -> None:
        self._run([*self.compiler, *options, *objects, "-o", str(output)], label, timeout, ROOT)

    def build(self, label: str, options: list[str], sources: list, output: str | Path, timeout: int, need: int | None = None,
              admit: bool = False) -> float:
        """Compile and link ``sources``, each a path or a (path, its further options) pair, into ``output``; returns the seconds its
        compiles and link took, the memory queue of a compile of ``need`` MB included. The units compile in order, or with
        ``admit`` at once, each holding an admission of its own (``build_all``)."""
        units = [source if isinstance(source, tuple) else (source, []) for source in sources]
        objects = [f"{output}-{k}.o" for k in range(len(units))]

        def unit(k: int) -> float:
            with self.admitted(0 if self.outside(need) else need or 0) if admit else contextlib.nullcontext():
                start = time.monotonic()
                self.compile_unit(label + (f" unit {k + 1} of {len(units)}" if len(units) > 1 else ""), [*options, *units[k][1]], units[k][0], objects[k], timeout, need)
                return time.monotonic() - start
        if admit and len(units) > 1:
            with ThreadPoolExecutor(len(units)) as pool:
                seconds = sum(pool.map(unit, range(len(units))))
        else:
            seconds = sum(map(unit, range(len(units))))
        start = time.monotonic()
        with self.admitted(0) if admit else contextlib.nullcontext():
            self.link(label, options, objects, output, timeout)
        for obj in objects:  # a build directory is often memory (tmpfs): a sanitized object is as large as its binary
            Path(obj).unlink(missing_ok=True)
        if trace := os.environ.get("CP_TEST_TRACE"):
            record = dict(output=self.name(output), sources=[Path(source).name for source, _ in units], digest=digest(output),
                          lines=lines_of(output, os.environ["CP_TEST_TRACE_LINES"]) if os.environ.get("CP_TEST_TRACE_LINES") else None)
            with TRACE_LOCK, open(trace, "a") as sink:
                sink.write(json.dumps(record) + "\n")
        return seconds + time.monotonic() - start

    def name(self, output: str | Path) -> str:
        """A build's name in a trace and in CP_TEST_FIRST: its output from the build directory, the same in every run."""
        return str(Path(output).relative_to(self.directory)) if Path(output).is_relative_to(self.directory) else str(output)

    def syntax(self, label: str, options: list[str], source: str | Path, timeout: int) -> None:
        name, cwd = self._unit(source)
        self._run([*self.prefix, *options, "-fsyntax-only", name], label, timeout, cwd)

    def stopwatch(self) -> tuple[float, float]:
        """A mark for ``report``: the time now and the compile seconds so far."""
        return _clock(), self._spent()

    def report(self, mark: tuple[float, float], name: str, mode: str, compile_seconds: float = 0.0) -> None:
        """Print ``timing`` for the work since ``mark``, counting a build made during it as compile time."""
        spent = self._spent() - mark[1]
        timing(name, mode, compile_seconds + spent, _clock() - mark[0] - spent)

    def admitted(self, need: int) -> "_Admission":
        """Context manager holding one of ``CPUS`` slots and ``need`` MB of the cap in force (a lone build always starts)."""
        return _Admission(self, need)

    def build_all(self, builds: list[tuple[str, str, list[str], list, str | Path, int, int]]) -> dict[str, float]:
        """Run ``(name, label, options, sources, output, timeout, MB)`` builds at once: those below ``HEAVY_MB`` within the cap
        in force, the others as the machine's memory admits them (class docstring), ``MB`` being what one unit needs, since the
        units of a build compile at once too; returns the seconds per name (summed over its units) and raises
        the first failure in ``builds`` order once all have ended. Fail-fast (``fail_fast``): each build waits until
        ``ready`` meets its output, and its seconds count where it runs (``report``)."""
        if fail_fast():
            for name, label, options, sources, output, timeout, _ in builds:
                PENDING[str(output)] = functools.partial(self.build, label, options, sources, output, timeout)
            return {build[0]: 0.0 for build in builds}
        def one(_: str, label: str, options: list[str], sources: list, output: str | Path, timeout: int, need: int) -> float:
            return self.build(label, options, sources, output, timeout, need, admit=True)
        self.light = max(self.light, min(self.budget, sum(len(sources) * need for _, _, _, sources, *_, need in builds if not self.outside(need))))
        futures = _await(lambda pool: [pool.submit(one, *build) for build in builds])
        return {build[0]: future.result() for build, future in zip(builds, futures)}

    def concurrently(self, jobs: list[tuple]) -> None:
        """Run ``(MB, function)`` or ``(MB, function, outputs it runs)`` jobs at once within the cap in force, at most ``CPUS``;
        each job's printed lines appear together, in job order. The first failure kills the processes of the jobs still running,
        skips those not started and is raised. Fail-fast: one job at a time, so that the first failure leaves the later jobs'
        builds unmade, those first that run an output CP_TEST_FIRST names (``04-mutation.py``: the builds holding a mutant's line)."""
        if fail_fast():
            first = set(os.environ.get("CP_TEST_FIRST", "").split(":"))
            for _, job, *_ in sorted(jobs, key=lambda entry: not any(self.name(output) in first for output in (entry[2] if len(entry) > 2 else ()))):
                job()
            return
        _00_memory_cap.runs(self.light)
        output, errors = _JobOutput(sys.stdout, len(jobs)), []

        def one(k: int, need: int, job) -> None:
            try:
                with self.admitted(need):
                    if errors or STOPPING[0]:
                        return
                    output.enter(k)
                    try:
                        job()
                    except BaseException as error:
                        with self.cond:
                            errors.append(error)
                            first = len(errors) == 1
                        if first:
                            _kill_children()
            finally:
                output.leave(k)
        sys.stdout = output
        try:
            _await(lambda pool: [pool.submit(one, k, need, job) for k, (need, job, *_) in enumerate(jobs)])
        finally:
            sys.stdout = output.stream
        if errors:
            raise errors[0]


PENDING: dict[str, object] = {}  # fail-fast: output path -> the build ``build_all`` left unmade
PENDING_LOCK = threading.RLock()  # a build runs the compiler through ``timed_run``, which calls ``ready`` again


def fail_fast() -> bool:
    """True in a mutant's test (``04-mutation.py`` sets ``CP_TEST_FAIL_FAST=1``): a failing header should stop the test after
    one build, so builds are made when first run and jobs run in order (05-testing.md, Mutation Testing)."""
    return os.environ.get("CP_TEST_FAIL_FAST") == "1"


def coverage_run() -> bool:
    """True under the coverage run (``07-checks.py --coverage`` sets ``CP_TEST_COVERAGE=1``), which builds fewer
    configurations: ``sanitized_builds`` and ``covering``."""
    return os.environ.get("CP_TEST_COVERAGE") == "1"


def sanitized_builds(mode: str, compiler: list[str]) -> bool:
    """Whether a tester builds its sanitized configurations: not in quick mode, not under the coverage run, whose checked build
    reaches every line they do (user decision 2026-12-20), and not on ``g++-14``, whose own findings all came from its optimized
    build while the same tests keep their sanitizers on ``g++`` (user decision 2026-12-24; 05-testing.md, Coverage, Builds)."""
    if mode == "quick" or coverage_run():
        return False
    if any(Path(word).name == "g++-14" for word in compiler):
        print("NOTE no sanitized build on g++-14: the run on g++ holds them (05-testing.md, Coverage, Builds)", flush=True)
        return False
    return True


BUILD_MACROS = {"NDEBUG", "_GLIBCXX_DEBUG", "_GLIBCXX_ASSERTIONS", "__OPTIMIZE__"}


def build_tied(tester: str | Path) -> bool:
    """Whether the checks of a Python tester depend on the build: a C++ test file of its number, or a test file one includes,
    names a macro of BUILD_MACROS, or the tester runs a check on its optimized binary alone."""
    tester = Path(tester).resolve()
    if re.search(r"""(?:==|!=)\s*["']optimized|\bin\s*[(\[{]?[^)\]}\n]*["']optimized|["']optimized[\w-]*["']\s*(?:==|!=|(?:not\s+)?in\b)""", tester.read_text(errors="replace")):
        return True
    number = tester.name.split("-")[0]
    seen, todo = set(), [p for p in tester.parent.iterdir() if p.suffix in (".cpp", ".hpp") and p.name.startswith(number + "-")]
    while todo:
        path = Path(os.path.normpath(todo.pop()))
        if path in seen or not path.is_file() or not path.is_relative_to(TEST_DIR):
            continue
        seen.add(path)
        tokens = [token for token, *_ in cpp_tokens(path.read_text(errors="replace"))]
        if not BUILD_MACROS.isdisjoint(tokens):
            return True
        todo += [path.parent / token[1:-1] for before, token in zip(tokens, tokens[1:]) if before == "include" and token[0] == '"']
    return False


def covering(variants: list[tuple], tester: str | Path) -> list[tuple]:
    """``variants`` ((name, ...) each) without the optimized scalar build under the coverage run, when the checked build makes
    the same checks (``build_tied``) and so reaches the same lines (user decision 2026-12-24; 05-testing.md, Coverage)."""
    if not coverage_run() or build_tied(tester):
        return variants
    return [v for v in variants if v[0] not in ("optimized", "optimized-scalar")]


TOKEN = re.compile(r'''(?P<skip>//[^\n]*|/\*.*?\*/|\\\n|\s+)|(?:u8|[uUL])?R"(?P<d>[^(\s]*)\(.*?\)(?P=d)"|(?:u8|[uUL])?"(?:\\.|[^"\\\n])*"'''
                   r'''|(?:u8|[uUL])?'(?:\\.|[^'\\\n])+'|\.?\d(?:[eEpP][-+]|[\w.]|'(?=\w))*|\w+|::|->\*?|<=>|<<=|>>=|\.\.\.|\.\*'''
                   r'''|[-+*/%&|^!=<>]=|&&|\|\||\+\+|--|<<|>>|##|.''', re.S)


EOD = "\n"  # the token ending a preprocessor directive
OPEN_ESCAPE = re.compile(r'(\\+)(?:x[0-9a-fA-F]+|[0-7]{1,2})"$')  # a hex or octal escape the next literal could extend


def cpp_tokens(text: str) -> list[tuple[str, int, int]]:
    """(token, 1-based line, offset) of C++ text without comments, whitespace and line splices, adjacent plain string
    literals joined into one unless the first ends in an escape the second would extend, each preprocessor directive
    closed by EOD and a function-like macro's name followed by "#(": two texts with equal token sequences differ only in
    comments and layout (03-cpp.md, Style)."""
    out, line, at, directive = [], 1, 0, False
    for m in TOKEN.finditer(text):
        line += text.count("\n", at, m.start())
        at = m.start()
        if m["skip"] is not None:
            if directive and "\n" in m[0].replace("\\\n", "") and not m[0].startswith("/*"):
                out.append((EOD, line, m.start()))
                directive = False
            continue
        t = m[0]
        if t == "#" and (not out or out[-1][0] == EOD or out[-1][1] < line):
            directive = True
        if directive and t == "(" and len(out) > 2 and out[-2][0] == "define" and out[-1][2] + len(out[-1][0]) == m.start():
            out.append(("#(", line, m.start()))
        elif out and t[0] == '"' and out[-1][0][0] == '"' and not ((e := OPEN_ESCAPE.search(out[-1][0])) and len(e[1]) % 2):
            out[-1] = (out[-1][0][:-1] + t[1:], out[-1][1], out[-1][2])
        else:
            out.append((t, line, m.start()))
    return out + [(EOD, line, len(text))] * directive


def closing(tokens: list[str], k: int) -> int:
    """Index of the bracket closing the one at k (or the last index)."""
    pair, depth = {"(": ")", "{": "}", "[": "]"}[tokens[k]], 0
    for j in range(k, len(tokens)):
        depth += (tokens[j] == tokens[k]) - (tokens[j] == pair)
        if depth == 0:
            return j
    return len(tokens) - 1


def printing_tokens(tokens: list[str]) -> set[int]:
    """Indices of the printing code among C++ tokens (03-cpp.md, Printing): each declaration or definition of a stream
    `operator<<` (an `ostream` among its parameters) or of `debugView`, template head included, and each protected
    member function that printing calls and no other code names."""
    def spans(match):
        """[(start, end)] of the declarations at namespace or class scope whose name token satisfies match."""
        out, k = [], 0
        while k < len(tokens):
            if match(k) and outer[k]:
                s = k
                while s > 0 and tokens[s - 1] not in (";", "{", "}", EOD) and not (tokens[s - 1] == ":" and s > 1 and tokens[s - 2] in ("public", "protected", "private")):
                    s -= 1
                e = k + 1
                while e < len(tokens) and tokens[e] not in (";", "{"):  # the head: brackets and requires expressions skipped whole
                    if tokens[e] == "requires" and e + 1 < len(tokens) and tokens[e + 1] in ("(", "{"):
                        e = closing(tokens, e + 1) + 1
                        e = closing(tokens, e) + 1 if e < len(tokens) and tokens[e] == "{" and tokens[e - 1] == ")" else e
                    else:
                        e = closing(tokens, e) + 1 if tokens[e] in ("(", "[") else e + 1
                e = closing(tokens, e) if e < len(tokens) and tokens[e] == "{" else e
                out.append((s, e, k))
                k = e
            k += 1
        return out
    outer, scopes = [], []  # outer[k]: token k lies at namespace or class scope
    for k, t in enumerate(tokens):
        outer.append(all(scopes[-1:]))
        if t == "{":
            head = tokens[max(0, k - 12):k]
            scopes.append(any(h in ("namespace", "struct", "class", "union") for h in head) and ")" not in head[-3:] or head[-1:] in (['"C"'], ['"C++"']))
        elif t == "}" and scopes:
            scopes.pop()
    name = lambda k: (tokens[k] == "debugView" or tokens[k] == "<<" and k > 0 and tokens[k - 1] == "operator") and k + 1 < len(tokens) and tokens[k + 1] == "("
    found = [(s, e) for s, e, k in spans(name) if tokens[k] == "debugView" or any("ostream" in t for t in tokens[k + 1:closing(tokens, k + 1)])]
    access, stack, helpers = {}, [], {}  # access at each token inside a class; protected member functions by name
    for k, t in enumerate(tokens):
        if t == "{":
            head = tokens[max(0, k - 12):k]
            kind = next((h for h in reversed(head) if h in ("struct", "class", "union", ";", "{", "}", ")")), None)
            stack.append(["public" if kind in ("struct", "union") else "private"] if kind in ("struct", "class", "union") and "enum" not in head[-3:] else None)
        elif t == "}" and stack:
            stack.pop()
        elif t in ("public", "protected", "private") and k + 1 < len(tokens) and tokens[k + 1] == ":" and stack and stack[-1]:
            stack[-1][0] = t
        elif stack and stack[-1] and stack[-1][0] == "protected" and re.fullmatch(r"[A-Za-z_]\w*", t) and k + 1 < len(tokens) and tokens[k + 1] == "(" \
                and t != "operator" and tokens[k - 1] not in (".", "->", "::", "=", "(", ",", "return", "operator"):
            access[k] = t
    for k, t in access.items():
        for s, e, _ in spans(lambda j, k=k: j == k):
            if e < len(tokens) and tokens[e] == "}":
                helpers.setdefault(t, []).append((s, e))
    inside = lambda k, ranges: any(s <= k <= e for s, e in ranges)
    grew = True
    while grew:
        grew = False
        for t, ranges in list(helpers.items()):
            uses = [k for k, x in enumerate(tokens) if x == t and not inside(k, ranges)]
            if uses and all(inside(k, found) for k in uses):
                found += ranges
                del helpers[t]
                grew = True
    return {k for s, e in found for k in range(s, e + 1)}


def ready(path: str | Path) -> None:
    """Make the build of ``path`` if fail-fast left it pending. ``timed_run`` calls this for every command; a test that
    starts a binary any other way calls it first."""
    with PENDING_LOCK:
        build = PENDING.pop(str(path), None)
        if build:
            build()


STOPPING = [False]  # true once the main thread is interrupted: no further test command starts (a flag, since a handler takes no lock)


def _await(submit) -> list:
    """Run ``submit(pool)`` on a pool of ``CPUS`` threads and wait for the futures it returns. On SIGINT (Ctrl-C, ``01-run.py``),
    from before the first submission, start nothing more, kill what runs until every thread has ended, then raise
    KeyboardInterrupt; the handler only records the signal, so no exception lands inside the futures' locks."""
    hit, old = [], signal.getsignal(signal.SIGINT)
    own = threading.current_thread() is threading.main_thread() and old is signal.default_int_handler
    if own:
        signal.signal(signal.SIGINT, lambda *_: (hit.append(1), STOPPING.__setitem__(0, True)))
    pool = ThreadPoolExecutor(max_workers=CPUS)
    try:
        futures = submit(pool)
        while wait(futures, timeout=0.1).not_done:
            if hit:  # queued jobs still run, and return at once: STOPPING stops every later command
                _kill_children()
    finally:
        if own:
            signal.signal(signal.SIGINT, old)
    pool.shutdown()
    if hit:
        raise KeyboardInterrupt
    return futures


def _kill_children(root: int | None = None) -> None:
    """SIGKILL every descendant of ``root`` (default: this process, so the running builds and test binaries of a failed
    ``concurrently``)."""
    def descendants(pid: int | str):
        for task in Path(f"/proc/{pid}/task").glob("*"):
            try:
                children = (task / "children").read_text().split()
            except OSError:
                continue
            for child in children:
                yield from descendants(child)
                yield int(child)
    for pid in list(descendants(os.getpid() if root is None else root)):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def _run(command: list[str], timeout: float, input=None, capture_output: bool = False, **options) -> subprocess.CompletedProcess:
    """``subprocess.run``, except that a timeout stops the command and kills its descendants before it: a compiler driver's
    ``cc1plus`` would otherwise run on beside the next builds, outside every reservation, and leave its temporary files."""
    if capture_output:
        options.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if input is not None:
        options["stdin"] = subprocess.PIPE
    with subprocess.Popen(command, **options) as process:
        try:
            out, err = process.communicate(input, timeout=timeout)
        except BaseException:  # a timeout (its output so far attached, as subprocess.run gives it) or an interrupt
            if process.poll() is None:
                process.send_signal(signal.SIGSTOP)  # it starts no further child while its descendants die
                _kill_children(process.pid)
            process.kill()
            process.wait()  # not communicate(): a descendant outside its tree may still hold the pipes
            raise
    return subprocess.CompletedProcess(command, process.returncode, out, err)


class _JobOutput:
    """``sys.stdout`` during ``Builder.concurrently``: the first unfinished job writes through, the others hold their lines until their turn."""

    def __init__(self, stream, jobs: int):
        self.stream, self.held, self.finished, self.head = stream, [[] for _ in range(jobs)], [False] * jobs, 0
        self.lock, self.owner = threading.Lock(), {}

    def enter(self, k: int) -> None:
        self.owner[threading.get_ident()] = k

    def write(self, text: str) -> int:
        with self.lock:
            k = self.owner.get(threading.get_ident(), self.head)
            if k == self.head:
                self.stream.write(text)
            else:
                self.held[k].append(text)
        return len(text)

    def flush(self) -> None:
        self.stream.flush()

    def isatty(self) -> bool:
        return False

    def leave(self, k: int) -> None:
        with self.lock:
            self.finished[k] = True
            while self.head < len(self.finished) and self.finished[self.head]:
                self.head += 1
                if self.head < len(self.finished):
                    self.stream.write("".join(self.held[self.head]))
                    self.held[self.head].clear()
            self.stream.flush()


class _Admission:
    def __init__(self, builder: Builder, need: int):
        self.builder, self.need = builder, need

    def __enter__(self) -> None:
        b = self.builder
        with b.cond:
            b.cond.wait_for(lambda: b.running == 0 or b.running < CPUS and b.used + self.need <= b.budget)
            b.used += self.need
            b.running += 1

    def __exit__(self, *_) -> None:
        b = self.builder
        with b.cond:
            b.used -= self.need
            b.running -= 1
            b.cond.notify_all()


def over_half(label: str, seconds: float, limit: float) -> None:
    """Print the line ``01-run.py`` lists as a problem to fix: a command that took over half its limit (05-testing.md, Layout and Modes)."""
    if seconds * 2 > limit:
        print(f"OVERHALF {label}: {seconds:.0f} s of its {limit:.0f} s limit\n", end="", flush=True)


RESULTS = Path(os.environ.get("CP_TEST_CACHE_DIR") or Path.home() / ".cache/cp-results")
CACHED = [0]  # runs this process took from the result cache
SAVED = threading.local()  # .seconds: what the runs this thread took from the result cache had taken


def _clock() -> float:
    """The monotonic clock plus the seconds of this thread's cached runs: a build's TIMING line counts them as run."""
    return time.monotonic() + getattr(SAVED, "seconds", 0.0)
DIGESTS: dict[tuple, str | None] = {}


def digest(binary: str | Path) -> str | None:
    """SHA-256 of a linked binary without its symbols, debug sections, build id and compiler comment, and of the path, size
    and modification time of each shared library the loader resolves for it: two builds with the same code and data agree,
    whatever directory and line table they came from, until a library they run with changes. None without objcopy or for a
    file it cannot read."""
    stat = os.stat(binary)
    key = (str(binary), stat.st_mtime_ns, stat.st_size)
    if key not in DIGESTS:
        with tempfile.NamedTemporaryFile(prefix="cp-digest-") as plain:
            done = shutil.which("objcopy") and subprocess.run(["objcopy", "--strip-all", "--remove-section=.note.gnu.build-id", "--remove-section=.comment",
                                                               str(binary), plain.name], capture_output=True).returncode == 0
            listed = subprocess.run(["ldd", str(binary)], capture_output=True, text=True).stdout if done and shutil.which("ldd") else ""
            libraries = sorted((path, os.stat(path).st_size, os.stat(path).st_mtime_ns) for path in set(re.findall(r"=> (/\S+)", listed)) if os.path.exists(path))
            DIGESTS[key] = hashlib.sha256(plain.read() + json.dumps(libraries).encode()).hexdigest() if done else None
    return DIGESTS[key]


TRACE_LOCK = threading.Lock()


def lines_of(binary: str | Path, name: str) -> list[int]:
    """The lines of the source file ``name`` that hold instructions in ``binary``, from its line table; empty without one or
    without objdump."""
    found: set[int] = set()
    if shutil.which("objdump"):
        with subprocess.Popen(["objdump", "--dwarf=decodedline", str(binary)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            for row in process.stdout:
                if row.startswith(name.encode()) and len(fields := row.split()) > 2 and fields[0] == name.encode() and fields[1].isdigit():
                    found.add(int(fields[1]))
    return sorted(found)


def _result_key(command: list[str], options: dict, reads: dict | None = None) -> str | None:
    """The cache key of a run, or None when it is not one the cache may answer: text in, text out, nothing else read but
    ``reads`` (what else the binary reads, such as a fixture file an environment variable names), which joins the key."""
    if os.environ.get("CP_TEST_CACHE") == "0" or not (options.get("capture_output") and options.get("text")) or options.keys() - {"capture_output", "text", "input", "env", "cwd", "encoding", "errors"}:
        return None
    code = digest(command[0])
    env = options.get("env") or os.environ
    sanitizers = [env.get(name) for name in ("ASAN_OPTIONS", "UBSAN_OPTIONS", "LSAN_OPTIONS")]
    return code and hashlib.sha256(json.dumps([code, command[1:], options.get("input"), sanitizers, *([reads] if reads else [])]).encode()).hexdigest()


def _report_cached() -> None:
    if CACHED[0]:
        print(f"CACHE {CACHED[0]} runs of binaries whose code, arguments and input had passed before were not repeated ({RESULTS}; CP_TEST_CACHE=0 repeats them)", flush=True)


atexit.register(_report_cached)


def timed_run(label: str, command: list[str], *, timeout: float, queue: str | None = None, cache: bool = False, reads: dict | None = None,
              **options) -> subprocess.CompletedProcess:
    """``subprocess.run`` under a limit, reporting a command over half of it; none starts after an interrupt (``STOPPING``).
    With ``queue`` (the file a memory gate below the command writes its state to, CP_MEMORY_GATE_STATE) the limit leaves out
    the time the command waits there, and passing it ends the command's whole process group.
    With ``cache`` a run that exits 0 is remembered under the digest of the binary's code and data (``digest``), its arguments,
    its input text, the sanitizer options and ``reads`` (JSON data standing for anything else it reads), and the same run is
    answered from that record: for a test binary that reads nothing else and whose output depends on nothing else (user
    decision 2026-12-02; Docs/00-parallel.md, Result Cache).
    A remembered run still prints its over-half line and counts its seconds in ``Builder.report``, and a process that
    took one records no peak or seconds in .run-stats.json (nor does 01-run.py for it). CP_TEST_CACHE=0 neither reads
    nor writes records, CP_TEST_CACHE=fresh runs and writes (a campaign's baseline, whose time and memory set the
    mutants' limits)."""
    if STOPPING[0]:
        raise KeyboardInterrupt
    ready(command[0])
    key = _result_key(command, options, reads) if cache else None
    if key and os.environ.get("CP_TEST_CACHE") != "fresh":
        try:
            out, err, seconds = json.loads((RESULTS / key[:2] / key).read_text())
            seconds = float(seconds)
            os.utime(RESULTS / key[:2] / key)
        except (OSError, ValueError, TypeError):  # no record, or not one this version wrote: run
            pass
        else:
            SAVED.seconds = getattr(SAVED, "seconds", 0.0) + seconds
            CACHED[0] += 1
            _00_memory_cap.unrecorded()  # its peak is not the suite's: the supervisor records none (capped_run)
            over_half(label, seconds, timeout)
            return subprocess.CompletedProcess(command, 0, out, err)
    start = time.monotonic()
    if queue is None:
        result = _run(command, timeout, **options)
        spent = time.monotonic() - start
    else:
        spent, capture = 0.0, options.pop("capture_output", False)
        pipes = dict(stdout=subprocess.PIPE, stderr=subprocess.PIPE) if capture else {}
        with subprocess.Popen(command, start_new_session=True, **pipes, **options) as process:
            while True:
                last = time.monotonic()
                try:
                    out, err = process.communicate(timeout=0.25)
                    break
                except subprocess.TimeoutExpired:
                    try:
                        waiting = Path(queue).read_text() == "wait"
                    except OSError:
                        waiting = False
                    spent += 0 if waiting else time.monotonic() - last
                    if spent > timeout or STOPPING[0]:
                        with contextlib.suppress(ProcessLookupError):
                            os.killpg(process.pid, signal.SIGKILL)
                        out, err = process.communicate()
                        if STOPPING[0]:
                            raise KeyboardInterrupt from None
                        raise subprocess.TimeoutExpired(command, timeout, out, err) from None
        spent += time.monotonic() - last
        Path(queue).unlink(missing_ok=True)
        result = subprocess.CompletedProcess(command, process.returncode, out, err)
    if result.returncode == -signal.SIGINT:  # Ctrl-C reached the command before the main thread's handler ran
        STOPPING[0] = True
        raise KeyboardInterrupt
    over_half(label, spent, timeout)
    if key and result.returncode == 0:
        with contextlib.suppress(OSError):
            (RESULTS / key[:2]).mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", dir=RESULTS / key[:2], delete=False) as record:
                json.dump([result.stdout, result.stderr, spent], record)
            os.replace(record.name, RESULTS / key[:2] / key)
            if int(key[2:4], 16) == 0:  # one store in 256 clears the records no run has used for sixty days
                for old in RESULTS.glob("*/*"):
                    if time.time() - old.stat().st_mtime > 60 * 86400:
                        old.unlink(missing_ok=True)
    return result


def timing(name: str, mode: str, compile_seconds: float, run_seconds: float, extra: str = "") -> None:
    """Print one build's times: ``01-run.py --mode quick`` lists the builds whose run exceeds 10 s (05-testing.md, Layout and Modes)."""
    print(f"TIMING {name} mode={mode} compile={compile_seconds:.2f}s run={run_seconds:.2f}s{extra}", flush=True)
