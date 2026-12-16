"""Orchestrates repair proposers; the verifier decides, a human approves.

Proposers run cheapest first: deterministic rules from the API diff, then recorded
candidates (replayed model outputs, for deterministic evaluation), then a live LLM if
configured. Every candidate is verified; the first accepted one becomes a repair that
is PENDING_REVIEW. Nothing is ever applied to the documentation automatically.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..apidiff import ApiChange
from ..models import Example, ExecResult, Verdict, VerdictKind
from .rules import RuleProposer
from .tools import RepairToolbox
from .verifier import RepairVerifier


class ReplayProposer:
    """Replays recorded candidate patches (e.g. captured LLM outputs) keyed by example id."""

    name = "replay"

    def __init__(self, path: Path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.candidates: dict[str, list[dict]] = data.get("candidates", {})

    def propose(self, example: Example) -> list[dict]:
        return [dict(c, source=c.get("source", self.name)) for c in self.candidates.get(example.id, [])]


@dataclass
class RepairResult:
    example_id: str
    status: str                      # PENDING_REVIEW | REJECTED | NOT_ATTEMPTED
    accepted: dict | None = None
    attempts: list[dict] = field(default_factory=list)
    llm: dict | None = None

    def to_dict(self) -> dict:
        return {"example_id": self.example_id, "status": self.status, "accepted": self.accepted,
                "attempts": self.attempts, "llm": self.llm}


class RepairAgent:
    def __init__(self, verifier: RepairVerifier, changes: list[ApiChange], index, surfaces: dict,
                 corpus: list[Example], replay: Path | None = None, llm=None, max_candidates: int = 6):
        self.verifier = verifier
        self.changes, self.surfaces, self.corpus = changes, surfaces, corpus
        self.proposers = [RuleProposer(changes, index)]
        if replay is not None:
            self.proposers.append(ReplayProposer(replay))
        self.llm = llm
        self.max_candidates = max_candidates

    def repair(self, example: Example, verdict: Verdict) -> RepairResult:
        if verdict.kind != VerdictKind.BROKEN:
            return RepairResult(example.id, "NOT_ATTEMPTED")
        old_ref: ExecResult = verdict.old[0]
        result = RepairResult(example.id, "REJECTED")
        tried = 0
        for proposer in self.proposers:
            for cand in proposer.propose(example):
                if tried >= self.max_candidates:
                    break
                tried += 1
                chk = self.verifier.check(example, cand["code"], old_ref)
                attempt = {"source": cand.get("source", proposer.name), "rationale": cand.get("rationale", ""),
                           "code": cand["code"], "accepted": chk.accepted, "reasons": chk.reasons,
                           "diff": chk.diff}
                result.attempts.append(attempt)
                if chk.accepted:
                    result.status, result.accepted = "PENDING_REVIEW", attempt
                    return result
        if self.llm is not None:
            box = RepairToolbox(example, old_ref, verdict.new[0], self.changes, self.surfaces, self.corpus,
                                self.verifier)
            outcome = self.llm.run(box)
            for code, chk in box.checks:
                attempt = {"source": "llm", "rationale": "", "code": code, "accepted": chk.accepted,
                           "reasons": chk.reasons, "diff": chk.diff}
                result.attempts.append(attempt)
                if chk.accepted and result.accepted is None:
                    result.status, result.accepted = "PENDING_REVIEW", attempt
            result.llm = {**outcome, "usage": dict(self.llm.usage), "trace": box.trace_dicts()}
        return result
