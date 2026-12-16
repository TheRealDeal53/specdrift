"""Core value types shared by every SpecDrift module."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


def sha256(*parts: str) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()


@dataclass(frozen=True)
class Example:
    """One runnable code example lifted from documentation."""

    id: str                 # stable: "<relative path>#L<line>"
    source: str             # documentation file, relative to the docs root
    line: int               # 1-based line of the opening fence
    code: str
    heading: str = ""
    context: str = ""       # prose immediately preceding the block
    style: str = "block"    # "block" | "doctest"
    # doctest only: (line in `code`, expected output text) pairs
    expected: tuple[tuple[int, str], ...] = ()

    @property
    def content_hash(self) -> str:
        return sha256(self.code)[:16]

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["expected"] = [list(e) for e in self.expected]
        return d


class Side(str, Enum):
    OLD = "old"
    NEW = "new"


@dataclass
class ExecResult:
    """The observable outcome of running one example once in one environment."""

    status: str                         # "ok" | "error" | "timeout" | "harness_error"
    duration_s: float
    stdout: str = ""
    stderr: str = ""
    exc_type: str | None = None
    exc_message: str | None = None
    exc_line: int | None = None
    observations: list[list[Any]] = field(default_factory=list)   # [[line, repr], ...]
    execution_key: str = ""
    cached: bool = False
    timing: dict[str, Any] = field(default_factory=dict)   # sandbox phase timings, not part of behaviour

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def fingerprint(self) -> str:
        """What must be identical for two runs to count as the same behaviour."""
        obs = "\n".join(str(o[1]) for o in self.observations)
        return sha256(self.status, self.stdout, obs, self.exc_type or "", self.exc_message or "")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ExecResult":
        return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})


class VerdictKind(str, Enum):
    PASS = "PASS"                               # same observable behaviour old vs new
    BROKEN = "BROKEN"                           # ran on old, raises on new
    BEHAVIOR_CHANGE = "BEHAVIOR_CHANGE"         # runs on both, output differs
    COSMETIC_CHANGE = "COSMETIC_CHANGE"         # output differs only in scalar repr or float rounding noise
    FLAKY = "FLAKY"                             # output varies between repeated runs in one env
    ENV_FAILURE = "ENV_FAILURE"                 # fails on old for environmental reasons (missing module...)
    PREEXISTING_FAILURE = "PREEXISTING_FAILURE" # already failed on old
    FIXED = "FIXED"                             # failed on old, passes on new
    TIMEOUT = "TIMEOUT"
    NOT_RUN = "NOT_RUN"                         # skipped by the execution budget

    @property
    def is_regression(self) -> bool:
        return self in (VerdictKind.BROKEN, VerdictKind.BEHAVIOR_CHANGE)


@dataclass
class Verdict:
    example_id: str
    kind: VerdictKind
    reason: str
    old: list[ExecResult] = field(default_factory=list)
    new: list[ExecResult] = field(default_factory=list)
    matched_symbols: list[str] = field(default_factory=list)
    rank: int | None = None
    doc_mismatch: bool = False   # doctest expected output already disagreed with the old release

    def to_dict(self) -> dict[str, Any]:
        return {
            "example_id": self.example_id,
            "kind": self.kind.value,
            "reason": self.reason,
            "rank": self.rank,
            "matched_symbols": self.matched_symbols,
            "doc_mismatch": self.doc_mismatch,
            "old": [r.to_dict() for r in self.old],
            "new": [r.to_dict() for r in self.new],
        }
