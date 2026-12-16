"""Typed tools available to a repair proposer.

The same toolbox backs the LLM agent's tool calls and can be exposed over MCP. Every
tool has a JSON schema, a call budget, and writes to a trace so cost per accepted
repair can be measured.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from ..apidiff import ApiChange
from ..models import Example, ExecResult
from ..ranking.text import BM25, tokenize
from .verifier import RepairCheck, RepairVerifier


class ToolBudgetExceeded(RuntimeError):
    pass


@dataclass
class ToolCall:
    tool: str
    input: dict
    output: Any
    duration_s: float
    error: str | None = None


@dataclass
class RepairToolbox:
    example: Example
    old_reference: ExecResult
    new_failure: ExecResult
    changes: list[ApiChange]
    surfaces: dict[str, dict]                # {"old": surface, "new": surface}
    corpus: list[Example]
    verifier: RepairVerifier
    max_calls: int = 12
    trace: list[ToolCall] = field(default_factory=list)
    checks: list[tuple[str, RepairCheck]] = field(default_factory=list)

    # -- schemas ---------------------------------------------------------------------
    SCHEMAS: tuple[dict, ...] = (
        {
            "name": "list_api_changes",
            "description": "List the API changes between the old and new library release, with repair hints "
                           "(renames, keyword renames). Call this first.",
            "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
        },
        {
            "name": "get_signature",
            "description": "Get the signature, return type and docstring of a symbol in the old or new release. "
                           "Use fully-qualified names such as 'pkg.Class.method'.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Fully-qualified symbol name."},
                    "release": {"type": "string", "enum": ["old", "new"]},
                },
                "required": ["symbol", "release"],
                "additionalProperties": False,
            },
        },
        {
            "name": "search_examples",
            "description": "Search other documentation examples (BM25) to see how an API is used elsewhere.",
            "input_schema": {
                "type": "object",
                "properties": {"query": {"type": "string"}, "k": {"type": "integer", "description": "Number of results, 1-5."}},
                "required": ["query", "k"],
                "additionalProperties": False,
            },
        },
        {
            "name": "propose_patch",
            "description": "Submit a complete replacement for the example's code. It is executed against the NEW "
                           "release and accepted only if every assert is unchanged, it runs without error, and its "
                           "printed output and top-level values match the OLD release. Returns the verdict.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "The full repaired example."},
                    "rationale": {"type": "string", "description": "One sentence on what changed and why."},
                },
                "required": ["code", "rationale"],
                "additionalProperties": False,
            },
        },
    )

    def dispatch(self, name: str, args: dict) -> Any:
        handlers: dict[str, Callable[..., Any]] = {
            "list_api_changes": self.list_api_changes,
            "get_signature": self.get_signature,
            "search_examples": self.search_examples,
            "propose_patch": self.propose_patch,
        }
        if len(self.trace) >= self.max_calls:
            raise ToolBudgetExceeded(f"tool budget of {self.max_calls} calls exhausted")
        if name not in handlers:
            raise KeyError(f"unknown tool {name!r}")
        start = time.perf_counter()
        try:
            out = handlers[name](**args)
            self.trace.append(ToolCall(name, args, out, time.perf_counter() - start))
            return out
        except Exception as exc:
            self.trace.append(ToolCall(name, args, None, time.perf_counter() - start, repr(exc)))
            raise

    # -- tools -------------------------------------------------------------------------
    def list_api_changes(self) -> list[dict]:
        return [{"symbol": c.symbol, "kind": c.kind, "detail": c.detail, "hints": c.hints}
                for c in self.changes if c.kind != "DOC_CHANGED"]

    def get_signature(self, symbol: str, release: str) -> dict:
        for s in self.surfaces[release]["symbols"]:
            if s["qualname"] == symbol or symbol in s.get("aliases", []):
                return {k: s[k] for k in ("qualname", "kind", "signature", "returns", "doc")}
        return {"error": f"{symbol} does not exist in the {release} release"}

    def search_examples(self, query: str, k: int = 3) -> list[dict]:
        others = [e for e in self.corpus if e.id != self.example.id]
        if not others:
            return []
        scores = BM25([tokenize(e.code + " " + e.context) for e in others]).score(tokenize(query))
        best = sorted(zip(scores, others), key=lambda x: -x[0])[: max(1, min(k, 5))]
        return [{"id": e.id, "code": e.code} for s, e in best if s > 0]

    def propose_patch(self, code: str, rationale: str = "") -> dict:
        chk = self.verifier.check(self.example, code, self.old_reference)
        self.checks.append((code, chk))
        return {"accepted": chk.accepted, "reasons": chk.reasons,
                "new_release_output": None if chk.result is None else {
                    "status": chk.result.status, "stdout": chk.result.stdout[-1500:],
                    "values": [o[1] for o in chk.result.observations],
                    "error": chk.result.exc_type and f"{chk.result.exc_type}: {chk.result.exc_message}"},
                "expected_old_output": {"stdout": self.old_reference.stdout[-1500:],
                                        "values": [o[1] for o in self.old_reference.observations]}}

    def trace_dicts(self) -> list[dict]:
        return [{"tool": t.tool, "input": t.input, "error": t.error, "duration_s": round(t.duration_s, 4),
                 "output": t.output if len(json.dumps(t.output, default=str)) < 4000 else "<truncated>"}
                for t in self.trace]
