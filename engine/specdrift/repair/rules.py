"""Mechanical repairs derived from the API diff: symbol renames and keyword renames.

Edits are applied at AST-reported source positions (not by regex), so only references
that statically resolve to the changed symbol are touched.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

from ..apidiff import REMOVED, SIGNATURE_CHANGED, ApiChange
from ..models import Example
from ..symbols import ApiIndex, SymbolResolver


@dataclass(frozen=True)
class Edit:
    line: int        # 1-based
    start: int       # UTF-8 byte offset (ast convention)
    end: int
    text: str


def apply_edits(code: str, edits: list[Edit]) -> str:
    lines = code.splitlines(True)
    for e in sorted(set(edits), key=lambda e: (e.line, e.start), reverse=True):
        raw = lines[e.line - 1].encode("utf-8")
        lines[e.line - 1] = (raw[:e.start] + e.text.encode("utf-8") + raw[e.end:]).decode("utf-8")
    return "".join(lines)


def _leaf(q: str) -> str:
    return q.rsplit(".", 1)[-1]


class RuleProposer:
    name = "rules"

    def __init__(self, changes: list[ApiChange], index: ApiIndex):
        self.index = index
        # Renames, and removed functions with a call-compatible sibling that survived.
        self.renames = {c.symbol: c.hints.get("renamed_to") or c.hints["replaced_by"] for c in changes
                        if c.kind == REMOVED and ("renamed_to" in c.hints or "replaced_by" in c.hints)}
        # Every spelling a removed symbol was reachable under (numpy.NaN is numpy.NAN).
        self.spellings = {c.symbol: {_leaf(c.symbol)} | {_leaf(a) for a in (c.old or {}).get("aliases", [])}
                          for c in changes if c.symbol in self.renames}
        self.moved = {c.symbol for c in changes if c.kind == REMOVED and c.hints.get("moved")}
        self.kw_renames = {c.symbol: c.hints["param_renames"] for c in changes
                           if c.kind == SIGNATURE_CHANGED and c.hints.get("param_renames")}

    def propose(self, example: Example) -> list[dict]:
        try:
            tree = ast.parse(example.code)
        except SyntaxError:
            return []
        resolved = SymbolResolver(self.index).resolve(example)
        edits: list[Edit] = []
        notes: list[str] = []

        src_lines = [ln.encode("utf-8") for ln in example.code.splitlines()]
        for use in resolved.uses:
            new = self.renames.get(use.qualname)
            if not new or use.kind not in ("attr", "name"):
                continue
            token = src_lines[use.line - 1][use.col:use.end_col].decode("utf-8", "replace")
            if token not in self.spellings.get(use.qualname, {_leaf(use.qualname)}):
                continue   # a local alias (`from pkg import old as x`) keeps its own name
            if use.qualname in self.moved:
                root = use.qualname.split(".", 1)[0]
                if use.kind != "attr" or use.qualname.rsplit(".", 1)[0] != root:
                    continue   # only `pkg.name` can be rewritten to `pkg.submodule.name` in place
                edits.append(Edit(use.line, use.col, use.end_col, new[len(root) + 1:]))
            else:
                edits.append(Edit(use.line, use.col, use.end_col, _leaf(new)))
            notes.append(f"{use.qualname} -> {new}")

        # `from pkg import old_name [as alias]` must import the new name.
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                for a in node.names:
                    q = self.index.canonical(f"{node.module}.{a.name}")
                    if q in self.renames and q not in self.moved:
                        start = src_lines[node.lineno - 1].find(a.name.encode(), node.col_offset)
                        edits.append(Edit(node.lineno, start, start + len(a.name.encode()), _leaf(self.renames[q])))
                        notes.append(f"{q} -> {self.renames[q]}")

        # Keyword renames on calls that resolve to a changed callable.
        call_targets = {(u.line, u.col, u.end_col): u.qualname for u in resolved.uses if u.kind == "call"}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            target = call_targets.get((node.lineno, node.col_offset, node.end_col_offset))
            mapping = self.kw_renames.get(target or "")
            if not mapping:
                continue
            for kw in node.keywords:
                if kw.arg in mapping:
                    edits.append(Edit(kw.lineno, kw.col_offset, kw.col_offset + len(kw.arg), mapping[kw.arg]))
                    notes.append(f"{target}({kw.arg}=) -> {mapping[kw.arg]}=")
        if not edits:
            return []
        return [{"code": apply_edits(example.code, edits), "source": self.name,
                 "rationale": "; ".join(dict.fromkeys(notes)) or "renamed imports"}]
