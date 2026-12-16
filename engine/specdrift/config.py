"""Suite configuration (TOML), with relative paths resolved against the config file."""

from __future__ import annotations

import copy
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .envs import EnvSpec


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


@dataclass
class SuiteConfig:
    name: str
    library: str
    docs: list[Path]
    old: EnvSpec
    new: EnvSpec
    changelog: str = ""
    repeats: int = 2
    timeout_s: float = 20.0
    budget_s: float = 0.0          # 0 = unlimited
    sandbox: str = "local"
    workers: int = 4
    ranker: str = "hybrid"
    repair: bool = True
    replay: Path | None = None
    llm: bool = False
    llm_model: str = "claude-opus-5-5"
    cache_dir: Path = field(default_factory=lambda: Path(os.environ.get("SPECDRIFT_HOME", "~/.specdrift")).expanduser())
    raw: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path | str, overrides: dict | None = None) -> "SuiteConfig":
        path = Path(path).resolve()
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        return cls.from_dict(data, path.parent, overrides)

    @classmethod
    def from_dict(cls, data: dict, base: Path, overrides: dict | None = None) -> "SuiteConfig":
        data = _deep_merge(data, overrides or {})
        suite, ex, rep = data["suite"], data.get("execution", {}), data.get("repair", {})

        def rel(p: str) -> Path:
            q = Path(os.path.expanduser(p))
            return q if q.is_absolute() else (base / q).resolve()

        changelog = ""
        if suite.get("changelog"):
            changelog = rel(suite["changelog"]).read_text(encoding="utf-8")
        cfg = cls(
            name=suite["name"],
            library=suite["library"],
            docs=[rel(d) for d in suite["docs"]],
            old=EnvSpec.from_dict(data["old"], base),
            new=EnvSpec.from_dict(data["new"], base),
            changelog=changelog,
            repeats=int(ex.get("repeats", 2)),
            timeout_s=float(ex.get("timeout_s", 20)),
            budget_s=float(ex.get("budget_s", 0)),
            sandbox=ex.get("sandbox", "local"),
            workers=int(ex.get("workers", 4)),
            ranker=ex.get("ranker", "hybrid"),
            repair=bool(rep.get("enabled", True)),
            replay=rel(rep["replay"]) if rep.get("replay") else None,
            llm=bool(rep.get("llm", False)),
            llm_model=rep.get("model", "claude-opus-5-5"),
            raw=data,
        )
        if suite.get("cache_dir"):
            cfg.cache_dir = rel(suite["cache_dir"])
        return cfg
