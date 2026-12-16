"""Resolve which library symbols an example touches, and index them as a graph.

Resolution is static (Python ``ast``): imports and aliases, attribute chains, calls and
keyword arguments, plus a light, flow-insensitive type propagation so that
``t = tabula.load_csv(...); t.sort(...)`` resolves ``t.sort`` to ``tabula.Table.sort``
using return annotations from the API surface. It never executes the example.
"""

from __future__ import annotations

import ast
import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Iterable

from .models import Example


@dataclass(frozen=True)
class SymbolUse:
    qualname: str
    line: int
    col: int
    end_col: int
    kind: str                       # "import" | "attr" | "name" | "call"
    keywords: tuple[str, ...] = ()


@dataclass
class ResolvedExample:
    example_id: str
    uses: list[SymbolUse] = field(default_factory=list)
    imports: set[str] = field(default_factory=set)      # top-level modules imported
    parse_ok: bool = True

    @property
    def symbols(self) -> set[str]:
        return {u.qualname for u in self.uses}


class _Instance:
    """Marker: the expression evaluates to an instance of ``cls``."""

    __slots__ = ("cls",)

    def __init__(self, cls: str):
        self.cls = cls


class ApiIndex:
    """What the resolver needs to know about a library's API (built from an API surface)."""

    def __init__(self, packages: Iterable[str], aliases: dict[str, str] | None = None,
                 returns: dict[str, str] | None = None, classes: Iterable[str] = ()):
        self.packages = set(packages)
        self.aliases = dict(aliases or {})   # alternative public path -> canonical
        self.returns = dict(returns or {})   # callable qualname -> class qualname it returns
        self.classes = set(classes)

    @classmethod
    def from_surfaces(cls, *surfaces: dict) -> "ApiIndex":
        idx = cls(packages=[s["package"] for s in surfaces])
        for s in surfaces:
            for sym in s["symbols"]:
                for a in sym.get("aliases", []):
                    idx.aliases.setdefault(a, sym["qualname"])
                if sym["kind"] == "class":
                    idx.classes.add(sym["qualname"])
                if sym.get("returns"):
                    idx.returns.setdefault(sym["qualname"], sym["returns"])
        return idx

    def canonical(self, qualname: str) -> str:
        if qualname in self.aliases:
            return self.aliases[qualname]
        # A prefix may be aliased: tabula.table.Table.sort -> tabula.Table.sort
        parts = qualname.split(".")
        for i in range(len(parts) - 1, 0, -1):
            head = ".".join(parts[:i])
            if head in self.aliases:
                return self.aliases[head] + "." + ".".join(parts[i:])
        return qualname

    def in_scope(self, qualname: str) -> bool:
        return qualname.split(".")[0] in self.packages


class SymbolResolver:
    def __init__(self, index: ApiIndex):
        self.index = index

    def resolve(self, example: Example) -> ResolvedExample:
        res = ResolvedExample(example.id)
        try:
            tree = ast.parse(example.code)
        except SyntaxError:
            try:  # error-tolerant parse keeps import aliases and variable types (optional dependency)
                from .tsresolve import TreeSitterResolver
                res = TreeSitterResolver(self.index).resolve_code(example.id, example.code)
                res.parse_ok = False
                self._fallback(example.code, res)   # also catch fully-qualified names with no import line
                return res
            except ImportError:
                pass
            res.parse_ok = False
            self._fallback(example.code, res)
            return res
        _Visitor(self.index, res).visit(tree)
        return res

    def _fallback(self, code: str, res: ResolvedExample) -> None:
        """Unparseable snippet (e.g. elided with '...'): match dotted names textually."""
        for lineno, line in enumerate(code.splitlines(), 1):
            for m in re.finditer(r"\b([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+)", line):
                q = self.index.canonical(m.group(1))
                if self.index.in_scope(q):
                    res.uses.append(SymbolUse(q, lineno, m.start(), m.end(), "attr"))


class _Visitor(ast.NodeVisitor):
    def __init__(self, index: ApiIndex, res: ResolvedExample):
        self.index = index
        self.res = res
        self.names: dict[str, object] = {}   # local name -> qualname str | _Instance

    # -- imports -----------------------------------------------------------------
    def visit_Import(self, node: ast.Import) -> None:
        for a in node.names:
            self.res.imports.add(a.name.split(".")[0])
            if a.asname:
                self.names[a.asname] = a.name
            else:
                top = a.name.split(".")[0]
                self.names[top] = top
            if self.index.in_scope(a.name):
                self._use(self.index.canonical(a.name), node, "import")

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if not node.module or node.level:
            return
        self.res.imports.add(node.module.split(".")[0])
        for a in node.names:
            q = self.index.canonical(f"{node.module}.{a.name}")
            self.names[a.asname or a.name] = q
            if self.index.in_scope(q):
                self._use(q, node, "import")

    # -- assignment-driven type propagation -----------------------------------------
    def visit_Assign(self, node: ast.Assign) -> None:
        value = self._eval(node.value)
        for t in node.targets:
            if isinstance(t, ast.Name):
                if value is None:
                    self.names.pop(t.id, None)
                else:
                    self.names[t.id] = value
            else:
                self.visit(t)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None and isinstance(node.target, ast.Name):
            value = self._eval(node.value)
            if value is not None:
                self.names[node.target.id] = value

    def visit_Expr(self, node: ast.Expr) -> None:
        self._eval(node.value)

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, (ast.Call, ast.Attribute, ast.Name)):
            self._eval(node)
            return
        super().generic_visit(node)

    # -- expression evaluation ---------------------------------------------------------
    def _eval(self, node: ast.AST) -> object:
        """Return a qualname (str), an _Instance, or None, recording uses along the way."""
        if isinstance(node, ast.Name):
            value = self.names.get(node.id)
            if isinstance(value, str) and self.index.in_scope(value) and "." in value:
                self.res.uses.append(SymbolUse(value, node.lineno, node.col_offset,
                                               node.col_offset + len(node.id), "name"))
            return value
        if isinstance(node, ast.Attribute):
            base = self._eval(node.value)
            if isinstance(base, str):
                q = self.index.canonical(f"{base}.{node.attr}")
            elif isinstance(base, _Instance):
                q = f"{base.cls}.{node.attr}"
            else:
                return None
            if self.index.in_scope(q):
                end = getattr(node, "end_col_offset", node.col_offset)
                self.res.uses.append(SymbolUse(q, node.lineno, end - len(node.attr), end, "attr"))
            return q
        if isinstance(node, ast.Call):
            target = self._eval(node.func)
            for arg in node.args:
                self._eval_or_visit(arg)
            for kw in node.keywords:
                self._eval_or_visit(kw.value)
            if not isinstance(target, str) or not self.index.in_scope(target):
                return None
            self._use(target, node, "call", tuple(k.arg for k in node.keywords if k.arg))
            if target in self.index.classes or (target.rsplit(".", 1)[-1][:1].isupper()
                                                and target not in self.index.returns):
                return _Instance(target)
            ret = self.index.returns.get(target)
            return _Instance(ret) if ret and ret in self.index.classes else None
        self._eval_children(node)
        return None

    def _eval_or_visit(self, node: ast.AST) -> None:
        self._eval(node)

    def _eval_children(self, node: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.expr):
                self._eval(child)
            else:
                self.visit(child)

    def _use(self, q: str, node: ast.AST, kind: str, keywords: tuple[str, ...] = ()) -> None:
        self.res.uses.append(SymbolUse(q, node.lineno, node.col_offset,
                                       getattr(node, "end_col_offset", node.col_offset) or 0,
                                       kind, keywords))


# -- graph ------------------------------------------------------------------------------

@dataclass
class Match:
    symbol: str          # the changed symbol
    used_as: str         # what the example referenced
    weight: float        # 1.0 direct use, 0.5 owner/member relation


class SymbolGraph:
    """Bipartite example <-> symbol graph with containment edges between symbols."""

    def __init__(self) -> None:
        self.example_uses: dict[str, set[str]] = {}
        self.symbol_users: dict[str, set[str]] = defaultdict(set)
        self.resolved: dict[str, ResolvedExample] = {}

    def add(self, r: ResolvedExample) -> None:
        self.resolved[r.example_id] = r
        syms = r.symbols
        self.example_uses[r.example_id] = syms
        for s in syms:
            self.symbol_users[s].add(r.example_id)

    def matches(self, example_id: str, changed: Iterable[str]) -> list[Match]:
        uses = self.example_uses.get(example_id, set())
        out: list[Match] = []
        for c in changed:
            for u in uses:
                if u == c:
                    out.append(Match(c, u, 1.0))
                elif u.startswith(c + "."):          # changed class/module, example uses a member
                    out.append(Match(c, u, 1.0))
                elif c.startswith(u + ".") and u.count(".") >= 1:   # example uses the owner class
                    out.append(Match(c, u, 0.25))
        return out

    def affected(self, changed: Iterable[str]) -> dict[str, list[Match]]:
        changed = list(changed)
        return {eid: m for eid in self.example_uses if (m := self.matches(eid, changed))}

    def to_dict(self) -> dict:
        nodes = [{"id": e, "type": "example"} for e in self.example_uses]
        nodes += [{"id": s, "type": "symbol"} for s in self.symbol_users]
        edges = [{"from": e, "to": s, "type": "USES"} for e, ss in self.example_uses.items() for s in sorted(ss)]
        for s in self.symbol_users:
            if "." in s and s.rsplit(".", 1)[0] in self.symbol_users:
                edges.append({"from": s, "to": s.rsplit(".", 1)[0], "type": "MEMBER_OF"})
        return {"nodes": nodes, "edges": edges}
