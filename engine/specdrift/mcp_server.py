"""MCP server: symbol-graph lookup and example retrieval for scanned suites.

    SPECDRIFT_SUITES=eval/numpy/suite.toml,eval/pandas/suite.toml \
    SPECDRIFT_REDIS=redis://localhost:6379/0 python -m specdrift.mcp_server

Any MCP client (Claude Code, Claude Desktop, an agent) can ask which examples use a changed
API, what changed about it, and which examples to look at first. Read-only: it never runs code.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from .config import SuiteConfig
from .pipeline import Pipeline
from .retrieval import Retriever

server = MCPServer("specdrift", instructions="Look up documentation examples affected by API changes "
                                              "between two releases of a Python library.")


@lru_cache(maxsize=None)
def _suites() -> dict[str, tuple[SuiteConfig, object]]:
    out = {}
    for path in filter(None, os.environ.get("SPECDRIFT_SUITES", "").split(",")):
        cfg = SuiteConfig.load(Path(path))
        out[cfg.library] = (cfg, Pipeline(cfg).prepare())
    return out


@lru_cache(maxsize=None)
def _retriever(library: str) -> Retriever:
    cfg, p = _suites()[library]
    rr = None
    if os.environ.get("SPECDRIFT_RERANK", "1") == "1":
        from .retrieval import CrossEncoderReranker
        rr = CrossEncoderReranker(os.environ.get("SPECDRIFT_RERANKER", "cross-encoder/ms-marco-MiniLM-L-6-v2"))
    return Retriever(library, (str(cfg.old.requirements), str(cfg.new.requirements)), p.examples, p.changes,
                     os.environ.get("SPECDRIFT_REDIS"), rr)


def _prep(library: str):
    suites = _suites()
    if library not in suites:
        raise ValueError(f"unknown library {library!r}; loaded: {sorted(suites)}")
    return suites[library][1]


@server.tool()
def list_libraries() -> list[dict]:
    """Libraries this server has scanned, with their release pair and example counts."""
    return [{"library": lib, "old": cfg.old.requirements, "new": cfg.new.requirements,
             "examples": len(p.examples), "api_changes": len(p.changes)} for lib, (cfg, p) in _suites().items()]


@server.tool()
def list_api_changes(library: str, kind: str = "", limit: int = 50) -> list[dict]:
    """API changes between the two releases. kind filters, e.g. REMOVED, SIGNATURE_CHANGED, DEPRECATED."""
    p = _prep(library)
    rows = [c for c in p.changes if c.kind != "ADDED" and (not kind or c.kind == kind.upper())]
    return [{"symbol": c.symbol, "kind": c.kind, "detail": c.detail, "hints": c.hints} for c in rows[:limit]]


@server.tool()
def lookup_symbol(library: str, symbol: str) -> dict:
    """What changed about a symbol and which examples use it, from the AST symbol graph."""
    p = _prep(library)
    canon = p.index.canonical(symbol)
    change = next((c for c in p.changes if c.symbol in (symbol, canon)), None)
    users = p.graph.affected([canon])
    return {"symbol": canon, "change": None if change is None else
            {"kind": change.kind, "detail": change.detail, "hints": change.hints},
            "used_by": [{"example": e, "via": sorted({m.used_as for m in ms})} for e, ms in sorted(users.items())]}


@server.tool()
def retrieve_examples(library: str, symbol: str, k: int = 5) -> list[dict]:
    """Examples most likely affected by a change to symbol: BM25 then cross-encoder rerank, cached in Redis."""
    _prep(library)
    return [{"id": h.id, "score": round(h.score, 4), "code": h.code} for h in _retriever(library).retrieve(symbol, max(1, min(k, 20)))]


def main() -> None:
    server.run()


if __name__ == "__main__":
    main()
