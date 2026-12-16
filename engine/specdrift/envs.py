"""Pinned, cached target environments (one virtualenv per old/new release)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .models import sha256


@dataclass(frozen=True)
class EnvSpec:
    python: str = "python3"
    requirements: tuple[str, ...] = ()   # pip requirement strings, e.g. "pandas==1.5.3"
    paths: tuple[str, ...] = ()          # local source trees put on sys.path via a .pth file

    def key(self) -> str:
        return sha256(self.python, *self.requirements, "|", *self.paths)[:16]

    @classmethod
    def from_dict(cls, d: dict, base: Path | None = None) -> "EnvSpec":
        paths = tuple(str((base / p).resolve()) if base and not os.path.isabs(p) else p
                      for p in d.get("paths", []))
        return cls(d.get("python", "python3"), tuple(d.get("requirements", [])), paths)


@dataclass
class Env:
    spec: EnvSpec
    root: Path
    python: Path
    lock: dict = field(default_factory=dict)

    @property
    def lock_hash(self) -> str:
        return sha256(json.dumps(self.lock, sort_keys=True))[:16]


class EnvError(RuntimeError):
    """Building an environment failed. Permanent causes (no such version, unsupported
    Python) are not retryable; network hiccups and the like are."""

    PERMANENT = ("No matching distribution", "Could not find a version", "Invalid requirement",
                 "requires a different Python", "is not a supported wheel", "No such file or directory")

    def __init__(self, message: str):
        super().__init__(message)
        self.retryable = not any(p in message for p in self.PERMANENT)


def _tree_hash(path: Path) -> str:
    parts = []
    for f in sorted(path.rglob("*.py")):
        parts.append(f.relative_to(path).as_posix())
        parts.append(f.read_text(encoding="utf-8", errors="replace"))
    return sha256(*parts)[:16]


class EnvManager:
    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get(self, spec: EnvSpec) -> Env:
        root = self.cache_dir / spec.key()
        lock_file = root / "specdrift-lock.json"
        py = root / "bin" / "python"
        if lock_file.exists() and py.exists():
            env = Env(spec, root, py, json.loads(lock_file.read_text()))
            # Local sources can change without the spec changing; refresh their hashes.
            env.lock["paths"] = {p: _tree_hash(Path(p)) for p in spec.paths}
            return env
        return self._create(spec, root)

    def _create(self, spec: EnvSpec, root: Path) -> Env:
        interpreter = shutil.which(spec.python) or spec.python
        tmp = root.with_suffix(".tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        self._run([interpreter, "-m", "venv", str(tmp)], "create virtualenv")
        py = tmp / "bin" / "python"
        if spec.requirements:
            self._run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "-q",
                       *spec.requirements], f"install {' '.join(spec.requirements)} for {spec.python}")
        if spec.paths:
            site = subprocess.run([str(py), "-c", "import sysconfig;print(sysconfig.get_paths()['purelib'])"],
                                  capture_output=True, text=True, check=True).stdout.strip()
            (Path(site) / "specdrift_sources.pth").write_text("\n".join(spec.paths) + "\n")
        version = subprocess.run([str(py), "-c", "import sys;print(sys.version.split()[0])"],
                                 capture_output=True, text=True, check=True).stdout.strip()
        frozen = subprocess.run([str(py), "-m", "pip", "freeze", "--disable-pip-version-check"],
                                capture_output=True, text=True).stdout.split()
        lock = {"python": version, "requirements": list(spec.requirements), "frozen": sorted(frozen),
                "paths": {p: _tree_hash(Path(p)) for p in spec.paths}}
        (tmp / "specdrift-lock.json").write_text(json.dumps(lock, indent=1))
        shutil.rmtree(root, ignore_errors=True)
        tmp.rename(root)   # atomic publish: a half-built env is never picked up
        return Env(spec, root, root / "bin" / "python", lock)

    @staticmethod
    def _pip_summary(stderr: str) -> str:
        """The useful part of pip's complaint: its ERROR lines, uncoloured, with the
        (often hundreds long) list of available versions cut short."""
        text = re.sub(r"\x1b\[[0-9;]*m", "", stderr)
        errors = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("ERROR:")
                  and "Ignored the following yanked" not in ln]
        lines = errors or [ln.strip() for ln in text.strip().splitlines()[-8:]]
        out = []
        for ln in lines:
            m = re.search(r"\(from versions: ([^)]*)\)", ln)
            if m:
                versions = [v.strip() for v in m.group(1).split(",") if v.strip()]
                shown = ", ".join(versions[-8:])
                ln = ln.replace(m.group(0), f"(latest available: {shown})" if versions else "(no versions available)")
            out.append(ln)
        return "\n".join(out)[-2000:]

    @staticmethod
    def _run(cmd: list[str], what: str) -> None:
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise EnvError(f"failed to {what}: interpreter not found ({exc.filename}). "
                           f"No such file or directory") from exc
        if proc.returncode != 0:
            raise EnvError(f"failed to {what}:\n{EnvManager._pip_summary(proc.stderr)}")

