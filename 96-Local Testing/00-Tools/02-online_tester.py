#!/usr/bin/env python3
"""Fixture checks for online expansion (a fake --bundler and the default grab bundler) and explicit workspace generation.

quick, full and stress run the same checks. Modes/seeds also come from CP_TEST_MODE/CP_TEST_SEED; the seed is unused.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _00_memory_cap
from _00_cpp_test_runner import Builder, compiler_command

os.environ['CP_TEST_PREFLIGHT'] = '0'  # every mode runs the same checks: a quick pre-flight would run them twice
_00_memory_cap.ensure()


ROOT = Path(__file__).resolve().parents[2]
ONLINE = ROOT / "97-Online Testing"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(script), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=20)


def test_expander(temp: Path) -> None:
    online = temp / "library with spaces" / "97-Online Testing"
    online.mkdir(parents=True)
    script = online / "01-expander.py"
    shutil.copy2(ONLINE / script.name, script)
    source_dir = online / "src" / "judge with spaces" / "topic"
    source_dir.mkdir(parents=True)
    a, b = source_dir / "a.cpp", source_dir / "b.cpp"
    a.write_text("A1\n", encoding="utf-8")
    b.write_text("B1\n", encoding="utf-8")
    (source_dir / "already.expanded.cpp").write_text("FAIL must not be input\n", encoding="utf-8")
    (source_dir / "native.py").write_text("print(1)\n", encoding="utf-8")
    bundler = temp / "fake bundler"
    bundler.write_text(
        "#!/usr/bin/env python3\n"
        "import sys, time\nfrom pathlib import Path\n"
        "source = Path(sys.argv[1]).read_text()\n"
        "if 'SLEEP' in source: time.sleep(2)\n"
        "if 'FAIL' in source:\n"
        "    print('forced failure', file=sys.stderr)\n"
        "    sys.exit(1)\n"
        "sys.stdout.write('bundled:' + source)\n", encoding="utf-8")
    bundler.chmod(0o755)

    def expand(*flags: str) -> subprocess.CompletedProcess[str]:
        return run(script, "--bundler", str(bundler), *flags, cwd=temp)

    output_a = online / "expanded" / "judge with spaces" / "topic" / "a.expanded.cpp"
    output_b = output_a.with_name("b.expanded.cpp")
    manifest = online / "02-expansion.json"
    result = expand()
    require(result.returncode == 0, f"initial expansion: {result.stderr}")
    require(output_a.read_text() == "bundled:A1\n" and output_b.read_text() == "bundled:B1\n",
            "recursive paths or bundled content differ")
    require(a.read_text() == "A1\n" and b.read_text() == "B1\n", "canonical sources changed")
    require("Python sources: 1" in result.stdout, "Python source was silently skipped")

    require(len(json.loads(manifest.read_text())["outputs"]) == 2, "expanded input was consumed")
    previous_manifest = manifest.read_bytes()
    a.write_text("A2\n", encoding="utf-8")
    b.write_text("FAIL\n", encoding="utf-8")
    result = expand()
    require(result.returncode != 0 and "forced failure" in result.stderr, "bundler failure not reported")
    require(output_a.read_text() == "bundled:A1\n" and output_b.read_text() == "bundled:B1\n",
            "failed batch changed existing outputs")
    require(manifest.read_bytes() == previous_manifest, "failed batch changed manifest")
    b.write_text("SLEEP\n", encoding="utf-8")
    result = expand("--timeout", "0.05")
    require(result.returncode != 0 and "exceeded" in result.stderr, "timeout not reported")
    require(manifest.read_bytes() == previous_manifest and output_a.read_text() == "bundled:A1\n", "timeout changed prior outputs")
    print("PASS online: recursive expansion, expanded-input exclusion, preservation and timeout")

    b.write_text("B2\n", encoding="utf-8")
    require(expand().returncode == 0 and output_a.read_text() == "bundled:A2\n",
            "successful expansion did not replace output")
    b.unlink()
    require(expand("--noclean").returncode == 0 and output_b.exists(), "--noclean removed orphan")
    require(expand("--clean").returncode == 0 and not output_b.exists(), "--clean left owned orphan")
    require(len(json.loads(manifest.read_text())["outputs"]) == 1, "orphan remains in manifest")
    a.unlink()
    output_a.write_text("user edit\n", encoding="utf-8")
    result = expand()
    require(result.returncode == 0 and output_a.read_text() == "user edit\n",
            "modified orphan was deleted")
    require("Retained modified orphan" in result.stderr, "modified orphan was not reported")
    require(not json.loads(manifest.read_text())["outputs"], "modified orphan still claimed")
    a.write_text("A3\n", encoding="utf-8")
    require(expand().returncode != 0 and output_a.read_text() == "user edit\n",
            "unowned output was overwritten")
    print("PASS online: clean/noclean and manifest ownership")

    output_a.unlink()
    outside = temp / "outside"
    outside.write_text("keep\n", encoding="utf-8")
    output_a.symlink_to(outside)
    require(expand().returncode != 0 and outside.read_text() == "keep\n",
            "output symlink was followed")
    output_a.unlink()
    manifest.write_text(json.dumps({"version": 1, "outputs": {
        "src/../outside.cpp": {"output": "../../outside", "sha256": "0" * 64}}}), encoding="utf-8")
    require(expand().returncode != 0 and outside.read_text() == "keep\n",
            "unsafe manifest entry was accepted")
    manifest.unlink()
    manifest.symlink_to(outside)
    require(expand().returncode != 0 and outside.read_text() == "keep\n",
            "manifest symlink was followed")
    print("PASS online: symlinks and unsafe manifest paths")


def test_expander_grab(temp: Path) -> None:
    """The default grab bundler on a temporary library holding the expander, grab, the dependency scanner and the
    template, debug and DSU headers, which it indexes itself."""
    library = temp / "grab library"
    online = library / "97-Online Testing"
    for rel in ("97-Online Testing/01-expander.py", "09-Contest Testing/10-grab.py", "09-Contest Testing/_11_search.py", "98-Team Notebook/05-dependencies.py",
                "01-Core/01-template.hpp", "01-Core/02-debug.hpp", "02-Data Structures/001-dsu.hpp"):
        (library / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, library / rel)
    source = online / "src" / "judge" / "dsu.cpp"
    source.parent.mkdir(parents=True)
    text = ('#include "../../../02-Data Structures/001-dsu.hpp"\n\nint main() {\n    int n, q;\n    cin >> n >> q;\n    DSU d(n);\n'
            '    while (q--) { int a, b; cin >> a >> b; d.uniteSets(a, b); }\n    cout << d.count() << " " << d.isSameSet(0, 2) << "\\n";\n}\n')
    source.write_text(text, encoding="utf-8")
    script = online / "01-expander.py"
    result = subprocess.run([sys.executable, str(script)], cwd=temp, capture_output=True, text=True, timeout=600)
    require(result.returncode == 0, f"grab expansion: {result.stdout}{result.stderr}")
    output = online / "expanded" / "judge" / "dsu.expanded.cpp"
    bundled = output.read_text(encoding="utf-8")
    require(bundled.startswith('#line 1 "01-Core/01-template.hpp"\n') and '#line 2 "97-Online Testing/src/judge/dsu.cpp"' in bundled
            and "struct DSU {" in bundled and '#include "' not in bundled and "#pragma once" not in bundled,
            f"grab output lacks the template, #line directives or DSU, or keeps a local include:\n{bundled[:600]}")
    require(source.read_text(encoding="utf-8") == text, "canonical source changed")
    exe = temp / "dsu-grab"
    try:
        Builder(compiler_command(), temp).build("bundled DSU compile", ["-std=gnu++20", "-O2", "-Wall", "-Wextra"], [output], exe, 600)
    except Exception as error:
        require(False, f"bundled output does not compile with {shlex.join(compiler_command())}: {str(error)[-2000:]}")
    run_result = subprocess.run(_00_memory_cap.capped([str(exe)], 512), input="5 3\n0 1\n1 2\n3 4\n", capture_output=True, text=True, timeout=60)
    require(run_result.returncode == 0 and run_result.stdout == "2 1\n", f"bundled DSU printed {run_result.stdout!r}, expected '2 1'")
    manifest = online / "02-expansion.json"
    previous = (manifest.read_bytes(), output.read_bytes())
    (source.parent / "local.hpp").write_text("#pragma once\n", encoding="utf-8")
    bad = source.with_name("bad.cpp")
    bad.write_text('#include "../../../02-Data Structures/001-dsu.hpp"\n#include "local.hpp"\nint main() {}\n', encoding="utf-8")
    result = subprocess.run([sys.executable, str(script)], cwd=temp, capture_output=True, text=True, timeout=600)
    require(result.returncode != 0 and "97-Online Testing/src/judge/bad.cpp:2: local.hpp is not a library header" in result.stderr
            and not (output.parent / "bad.expanded.cpp").exists(), f"non-library include not refused: {result.stderr}")
    require((manifest.read_bytes(), output.read_bytes()) == previous, "failed grab expansion changed prior outputs")
    print("PASS online: default grab bundler (template, #line, compiled DSU run, non-library include refused atomically)")


def test_workspace(temp: Path) -> None:
    library = temp / "workspace fixture with spaces"
    core = library / "01-Core"
    online = library / "97-Online Testing"
    core.mkdir(parents=True)
    online.mkdir()
    for name in ("01-template.hpp", "02-debug.hpp", "02-debug_lite.hpp"):
        shutil.copy2(ROOT / "01-Core" / name, core / name)
    script = online / "03-workspace.py"
    shutil.copy2(ONLINE / script.name, script)
    target, lite = library / "99-Workspace" / "template.cpp", library / "99-Workspace" / "template_lite.cpp"
    require(run(script, "--check", cwd=temp).returncode != 0, "check accepted a missing snapshot")
    result = run(script, cwd=temp)
    require(result.returncode == 0, f"workspace generation: {result.stderr}")
    fresh = run(script, "--check", cwd=temp)
    require(fresh.returncode == 0 and all(f"Current: {file}\n" in fresh.stdout for file in (target, lite)), "fresh snapshots failed --check")
    umask = os.umask(0)
    os.umask(umask)
    def code(name: str) -> set[str]:
        lines = (core / name).read_text(encoding="utf-8").splitlines()
        return {line for line in lines if line.strip() and not line.strip().startswith(("//", "#pragma once", "#include"))}
    for file, own, other in ((target, "02-debug.hpp", "02-debug_lite.hpp"), (lite, "02-debug_lite.hpp", "02-debug.hpp")):
        contents = file.read_text(encoding="utf-8")
        require("#pragma once" not in contents and '#include "' not in contents, "snapshot contains duplicate local directives")
        require(contents.startswith("// 知彼知己，百战不殆\n"), "snapshot does not open with the motto line")
        require(contents.count("void solve(int t)") == 1 and contents.count("int main()") == 1, "snapshot has duplicate solve/main")
        require(all(part in contents for part in ("ios::sync_with_stdio(false);", "cin.tie(nullptr);",
                                                  "int t = 1;", "cin >> t;", "solve(i);")), "workspace main is incomplete")
        comments = [line for line in contents.splitlines() if line.strip().startswith("//")]
        require(comments == ["// 知彼知己，百战不殆", "    // trace(to_string(t));"], f"snapshot keeps Core comment lines: {comments[:4]}")
        require(code(own) <= set(contents.splitlines()) and not code(other) <= set(contents.splitlines()), f"{file.name} holds the wrong debug header")
        require(file.stat().st_mode & 0o777 == 0o666 & ~umask, "generated snapshot mode ignores the umask")
    for file in (target, lite):
        text = file.read_text(encoding="utf-8")
        file.write_text(text + "// by hand\n", encoding="utf-8")
        result = run(script, "--check", cwd=temp)
        require(result.returncode != 0 and "-// by hand" in result.stdout and f"Current: {file}\n" not in result.stdout
                and result.stdout.count("Current: ") == 1, f"--check does not single out a changed {file.name}")
        file.unlink()
        require(run(script, "--check", cwd=temp).returncode != 0, f"--check accepted a missing {file.name}")
        file.write_text(text, encoding="utf-8")
    contents, small = target.read_text(encoding="utf-8"), lite.read_text(encoding="utf-8")
    debug = core / "02-debug.hpp"
    original = debug.read_text(encoding="utf-8")
    debug.write_text(original.replace('#include "01-template.hpp"', '#include "01-template.hpp" // aliases'), encoding="utf-8")
    require(run(script, "--check", cwd=temp).returncode == 0, "trailing comment on the template include was not stripped")
    debug.write_text(original + '\n#include "missing.hpp" // fixture\n', encoding="utf-8")
    result = run(script, cwd=temp)
    require(result.returncode != 0 and "unexpanded local include" in result.stderr
            and target.read_text(encoding="utf-8") == contents and lite.read_text(encoding="utf-8") == small, "unexpanded include did not fail atomically")
    debug.write_text(original, encoding="utf-8")
    with (core / "01-template.hpp").open("a", encoding="utf-8") as file:
        file.write("\nconstexpr int FIXTURE_CHANGE = 0;\n")
    result = run(script, "--check", cwd=temp)
    require(result.returncode != 0 and result.stdout.count("FIXTURE_CHANGE") == 2,
            "stale snapshot did not produce a diff")
    require(target.read_text(encoding="utf-8") == contents, "--check modified the snapshot")
    require(run(script, cwd=temp).returncode == 0 and all("FIXTURE_CHANGE" in file.read_text(encoding="utf-8") for file in (target, lite)),
            "explicit regeneration did not update snapshot")
    print("PASS online: script-relative workspace generation and check")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=("quick", "full", "stress"), default=os.environ.get("CP_TEST_MODE", "full"),
                        help="every mode runs the same checks (default %(default)s)")
    parser.add_argument("--seed", type=int, default=int(os.environ.get("CP_TEST_SEED", "42")), help="unused: no randomness")
    parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="online-tools-test-") as directory:
            temp = Path(directory)
            test_expander(temp)
            test_expander_grab(temp)
            test_workspace(temp)
        return 0
    except (AssertionError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL online tools: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
