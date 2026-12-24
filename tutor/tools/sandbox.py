"""Task 1: the sandbox. A safe place to run a student's code, in Python or C++."""
from __future__ import annotations

import difflib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass

try:
    import resource  # Linux / macOS only. On Windows, use WSL (see setup/setup_guide.md).
except ImportError:  # pragma: no cover
    resource = None

LANGUAGES = ("python", "cpp")


@dataclass
class RunResult:
    verdict: str
    stdout: str
    stderr: str
    returncode: int | None
    seconds: float

    @property
    def ok(self) -> bool:
        return self.verdict == "OK"


@dataclass
class SyntaxIssue:
    line: int
    message: str


GUARD = '''\
import runpy, sys
BLOCKED = ("socket.", "subprocess.", "os.system", "os.exec", "os.fork", "os.posix_spawn",
           "os.spawn", "ctypes.", "shutil.rmtree")
def guard(event, args):
    if event.startswith(BLOCKED):
        raise PermissionError("blocked by the sandbox: " + event)
sys.addaudithook(guard)
runpy.run_path(sys.argv[1], run_name="__main__")
'''

CPP_FLAGS = ["-std=c++17", "-O1", "-g", "-fsanitize=address,undefined",
             "-fno-sanitize-recover=all", "-D_GLIBCXX_DEBUG"]
CPP_COMPILER = os.environ.get("CXX", "g++")


def cpp_available() -> bool:
    return shutil.which(CPP_COMPILER) is not None


_COMPILE_CACHE = os.path.join(tempfile.gettempdir(), "dsa_tutor_cpp_cache")


def compile_cpp(code: str, folder: str) -> tuple[str | None, str]:
    """Compile `code` into a program. Given."""
    import hashlib
    key = hashlib.sha256((" ".join([CPP_COMPILER, *CPP_FLAGS]) + "\n" + code).encode()).hexdigest()[:16]
    cache = os.path.join(_COMPILE_CACHE, key)
    exe = os.path.join(cache, "main")
    if os.path.exists(exe):
        return exe, ""
    os.makedirs(cache, exist_ok=True)
    src = os.path.join(folder, "main.cpp")
    with open(src, "w", encoding="utf-8") as f:
        f.write(code)
    tmp_exe = os.path.join(folder, "main")
    p = subprocess.run([CPP_COMPILER, *CPP_FLAGS, src, "-o", tmp_exe],
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return None, p.stderr
    shutil.copy2(tmp_exe, exe + ".part")
    os.replace(exe + ".part", exe)
    return exe, ""

def _limit_resources(memory_mb: int | None, output_mb: int, cpu_seconds: int):
    """Given."""
    try:
        os.setsid()
    except OSError:
        pass
    if memory_mb is not None:
        mem = memory_mb * 1024 * 1024
        try:
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        except (ValueError, OSError):
            pass  # macOS Apple Silicon rejects a low memory limit
    out = output_mb * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_FSIZE, (out, out))
    except (ValueError, OSError):
        pass
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
    except (ValueError, OSError):
        pass

def _run_with_limits(cmd: list[str], input_text: str, folder: str, time_limit: float,
                     memory_mb: int | None, output_mb: int):
    """Given."""
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8",
           "ASAN_OPTIONS": "detect_leaks=0:handle_abort=1"}
    out_path = os.path.join(folder, "stdout.txt")
    preexec = None
    if resource is not None:
        preexec = lambda: _limit_resources(memory_mb, output_mb, int(time_limit) + 1)  # noqa: E731
    timed_out = False
    start = time.perf_counter()
    with open(out_path, "w", encoding="utf-8") as out_file:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=out_file, stderr=subprocess.PIPE,
                             text=True, cwd=folder, env=env, preexec_fn=preexec)
        try:
            _, err = p.communicate(input_text, timeout=time_limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, AttributeError, PermissionError):
                p.kill()
            _, err = p.communicate()
    seconds = time.perf_counter() - start
    with open(out_path, encoding="utf-8", errors="replace") as f:
        out = f.read()
    return (None if timed_out else p.returncode), out, (err or ""), timed_out, seconds


# ----------------------------------------------------------------------------
# check_syntax  (done)
# ----------------------------------------------------------------------------
def check_syntax(code: str, language: str = "python") -> list[SyntaxIssue]:
    """Check whether the code compiles, WITHOUT running it. [] means no syntax problems."""
    if language == "python":
        try:
            compile(code, "main.py", "exec")
        except SyntaxError as e:
            return [SyntaxIssue(line=e.lineno, message=e.msg)]
        return []
    else:  # cpp
        result = subprocess.run(
            [CPP_COMPILER, "-std=c++17", "-fsyntax-only", "-x", "c++", "-"],
            input=code, capture_output=True, text=True,
        )
        issues = []
        for line in result.stderr.splitlines():
            m = re.search(r"<stdin>:(\d+):\d+: error: (.*)", line)
            if m:
                issues.append(SyntaxIssue(line=int(m.group(1)), message=m.group(2)))
        return issues


# ----------------------------------------------------------------------------
# You write: classify
# ----------------------------------------------------------------------------
def classify(returncode: int | None, stderr: str, timed_out: bool) -> str:
    """Turn what happened into one verdict word. See the rules in the task docstring."""
    if timed_out:
        return "TLE"
    if returncode == 0:
        return "OK"
    if "MemoryError" in stderr:
        return "MLE"
    if "File too large" in stderr or (hasattr(signal, "SIGXFSZ") and returncode == -signal.SIGXFSZ):
        return "OLE"
    if hasattr(signal, "SIGXCPU") and returncode == -signal.SIGXCPU:
        return "TLE"
    if hasattr(signal, "SIGKILL") and returncode == -signal.SIGKILL:
        return "MLE"
    return "RE"


# ----------------------------------------------------------------------------
# You write: run_code
# ----------------------------------------------------------------------------
def run_code(code: str, language: str = "python", input_text: str = "", time_limit: float = 2.0,
             memory_mb: int = 256, output_mb: int = 1) -> RunResult:
    """Run the code, feed it `input_text`, and return a RunResult."""
    with tempfile.TemporaryDirectory() as folder:          # step 1: fresh temp folder
        if language == "python":
            issues = check_syntax(code, "python")          # step 2: compile check first
            if issues:                                     # broken -> CE, don't run
                msg = "\n".join(f"line {i.line}: {i.message}" for i in issues)
                return RunResult("CE", "", msg, None, 0.0)
            main_path = os.path.join(folder, "main.py")
            guard_path = os.path.join(folder, "guard.py")
            with open(main_path, "w", encoding="utf-8") as f:
                f.write(code)                              # the student's code
            with open(guard_path, "w", encoding="utf-8") as f:
                f.write(GUARD)                             # the given launcher
            cmd = [sys.executable, "-I", guard_path, main_path]
            mem = memory_mb
        else:  # cpp
            exe, messages = compile_cpp(code, folder)
            if exe is None:                                # didn't compile -> CE
                return RunResult("CE", "", messages, None, 0.0)
            cmd = [exe]
            mem = None                                     # C++ + sanitizer: no memory cap
        rc, out, err, timed_out, seconds = _run_with_limits(   # step 3: run with limits
            cmd, input_text, folder, time_limit, mem, output_mb)
        return RunResult(classify(rc, err, timed_out),         # step 4: verdict + package
                         out, err[-4000:], rc, seconds)


def run_python(code: str, stdin: str = "", time_limit: float = 2.0, memory_mb: int = 256,
               output_mb: int = 1) -> RunResult:
    """Given."""
    return run_code(code, "python", stdin, time_limit, memory_mb, output_mb)


def changed_lines(original: str, repaired: str) -> set[int]:
    """Given."""
    a, b = original.splitlines(), repaired.splitlines()
    out = set()
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            out.update(range(i1 + 1, i2 + 1))
        elif tag == "insert":
            out.add(max(i1, 1))
    return out


def verify_repair(original: str, repaired: str, flagged_lines: list[int],
                  language: str = "python") -> tuple[bool, str]:
    """Optional (no marks)."""
    return False, "verify_repair is optional and not written yet, so a syntax repair is never trusted"