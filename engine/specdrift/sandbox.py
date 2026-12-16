"""Isolated execution of untrusted documentation code.

Two backends:

``local``  (default, for development and CI)
    A fresh temporary working directory per run, a scrubbed environment, POSIX
    rlimits (CPU seconds, address space on Linux, file size, open files), a wall-clock
    timeout that kills the whole process group, and an in-process socket guard. This is
    defence in depth, NOT a security boundary: native code can bypass the socket guard.

``docker``
    Runs the same harness in a throwaway container with ``--network none``,
    ``--read-only``, a tmpfs work dir, memory/CPU/PID limits and all capabilities
    dropped. This is the backend to use for code you do not trust.

Every execution is appended to a JSON-lines audit log.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

from .envs import Env
from .models import ExecResult

HARNESS = Path(str(resources.files("specdrift") / "_target" / "harness.py"))
APISURFACE = Path(str(resources.files("specdrift") / "_target" / "apisurface.py"))
DOCCORPUS = Path(str(resources.files("specdrift") / "_target" / "doccorpus.py"))


@dataclass
class Limits:
    timeout_s: float = 20.0
    cpu_s: int = 30
    memory_mb: int = 1024
    max_output_bytes: int = 200_000
    allow_network: bool = False


class Sandbox:
    def __init__(self, limits: Limits | None = None, backend: str = "local",
                 audit_log: Path | None = None, docker_image: str = "specdrift-worker:latest"):
        if backend not in ("local", "docker"):
            raise ValueError(f"unknown sandbox backend {backend!r}")
        self.limits = limits or Limits()
        self.backend = backend
        self.audit_log = audit_log
        self.docker_image = docker_image

    # -- public API ----------------------------------------------------------------------
    def run_code(self, env: Env, code: str, label: str = "") -> ExecResult:
        t_prep = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="specdrift-") as work:
            work_p = Path(work)
            (work_p / "example.py").write_text(code, encoding="utf-8")
            shutil.copy(HARNESS, work_p / "_sd_harness.py")
            args = ["_sd_harness.py", "example.py", "result.json"]
            if self.limits.allow_network:
                args.append("--allow-network")
            prepare_s = time.perf_counter() - t_prep
            result = self._execute(env, work_p, args, label)
        result.timing["prepare_s"] = prepare_s
        return result

    def run_script(self, env: Env, script: Path, args: list[str], label: str = "") -> tuple[int, str, str, Path]:
        """Run a helper script (e.g. API-surface extraction) under the same limits.

        Returns (returncode, stdout, stderr, work_dir_copy_of_outputs)."""
        work = Path(tempfile.mkdtemp(prefix="specdrift-"))
        shutil.copy(script, work / script.name)
        proc, _, _ = self._spawn(env, work, [script.name, *args])
        self._audit(env, label or script.name, proc.returncode, 0.0)
        return proc.returncode, proc.stdout, proc.stderr, work

    # -- internals -----------------------------------------------------------------------
    def _execute(self, env: Env, work: Path, args: list[str], label: str) -> ExecResult:
        start = time.perf_counter()
        spawned_at = time.time()
        proc, timed_out, _ = self._spawn(env, work, args)
        wall = time.perf_counter() - start
        stdout = (proc.stdout or "")[: self.limits.max_output_bytes]
        stderr = (proc.stderr or "")[: self.limits.max_output_bytes]
        result_file = work / "result.json"
        if timed_out:
            res = ExecResult("timeout", wall, stdout, stderr, "Timeout",
                             f"exceeded {self.limits.timeout_s}s wall-clock limit")
        elif result_file.exists():
            data = json.loads(result_file.read_text(encoding="utf-8"))
            res = ExecResult(data["status"], wall, stdout, stderr, data.get("exc_type"),
                             data.get("exc_message"), data.get("exc_line"), data.get("observations", []))
            t = data.get("timing") or {}
            if t:
                res.timing = {"startup_s": max(0.0, t["harness_start"] - spawned_at),
                              "harness_setup_s": max(0.0, t["exec_start"] - t["harness_start"]),
                              "import_s": t["import_s"], "run_s": max(0.0, t["exec_s"] - t["import_s"]),
                              "wall_s": wall}
        else:
            # The harness itself died: killed by an rlimit, segfault, os._exit, ...
            sig = -proc.returncode if proc.returncode < 0 else None
            msg = f"killed by signal {signal.Signals(sig).name}" if sig else f"exit code {proc.returncode}"
            res = ExecResult("error", wall, stdout, stderr, "ProcessDied", msg)
        self._audit(env, label, proc.returncode, wall, res.status)
        return res

    def _spawn(self, env: Env, work: Path, args: list[str]):
        if self.backend == "docker":
            cmd = self._docker_cmd(env, work, args)
            preexec = None
        else:
            cmd = [str(env.python), "-I", *args] if args[0] == "_sd_harness.py" else [str(env.python), *args]
            preexec = self._apply_rlimits
        clean_env = {
            "PATH": "/usr/bin:/bin",
            "HOME": str(work),
            "TMPDIR": str(work),
            "PYTHONHASHSEED": "0",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
            "LANG": "C.UTF-8",
            "MPLBACKEND": "Agg",
        }
        # "-I" (isolated mode) ignores PYTHONPATH and user site; the .pth-based sources still load.
        popen = subprocess.Popen(cmd, cwd=work, env=clean_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, start_new_session=True, preexec_fn=preexec)
        timed_out = False
        try:
            out, err = popen.communicate(timeout=self.limits.timeout_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(popen.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, err = popen.communicate()
        return subprocess.CompletedProcess(cmd, popen.returncode, out, err), timed_out, work

    def _apply_rlimits(self) -> None:  # runs in the child between fork and exec
        import resource
        lim = self.limits
        resource.setrlimit(resource.RLIMIT_CPU, (lim.cpu_s, lim.cpu_s + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (50 * 1024 * 1024,) * 2)
        try:
            resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
        except (ValueError, OSError):
            pass
        if sys.platform.startswith("linux"):   # macOS does not enforce RLIMIT_AS
            mem = lim.memory_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))

    def _docker_cmd(self, env: Env, work: Path, args: list[str]) -> list[str]:
        lim = self.limits
        return [
            "docker", "run", "--rm", "--init",
            "--network", "bridge" if lim.allow_network else "none",
            "--read-only", "--tmpfs", "/tmp:rw,size=64m",
            "--memory", f"{lim.memory_mb}m", "--cpus", "1", "--pids-limit", "128",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--user", "65534:65534",
            "-v", f"{env.root}:{env.root}:ro",
            "-v", f"{work}:/work:rw", "-w", "/work",
            *[f"-v={p}:{p}:ro" for p in env.spec.paths],
            self.docker_image, str(env.python), *args,
        ]

    def _audit(self, env: Env, label: str, returncode: int | None, wall: float, status: str = "") -> None:
        if not self.audit_log:
            return
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)
        rec = {"ts": time.time(), "backend": self.backend, "env": env.spec.key(), "lock": env.lock_hash,
               "label": label, "returncode": returncode, "wall_s": round(wall, 4), "status": status,
               "limits": vars(self.limits)}
        with self.audit_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
