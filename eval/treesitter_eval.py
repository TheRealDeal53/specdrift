"""Tree-sitter vs the AST resolver's text fallback on cut-off snippets.

Reference: symbols the AST resolver finds in each intact example. Then every example is cut
mid-way through its last line (as elided doc snippets often are); `ast` can no longer parse it,
so the AST resolver falls back to text matching. Measures how many reference symbols from the
intact lines each method still recovers.

    engine/.venv/bin/python eval/treesitter_eval.py     # writes eval/results/treesitter.json
"""
from __future__ import annotations

import ast
import dataclasses
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "engine"))
from specdrift.config import SuiteConfig  # noqa: E402
from specdrift.models import Example  # noqa: E402
from specdrift.pipeline import Pipeline  # noqa: E402
from specdrift.symbols import ResolvedExample, SymbolResolver  # noqa: E402
from specdrift.tsresolve import TreeSitterResolver  # noqa: E402


def cut(code: str) -> str | None:
    lines = code.rstrip("\n").split("\n")
    last = lines[-1]
    for k in range(len(last) // 2, len(last)):
        broken = "\n".join(lines[:-1] + [last[:k]])
        try:
            ast.parse(broken)
        except SyntaxError:
            return broken
    return None


def main():
    out = {"by_lib": {}}
    tot = {"examples": 0, "ref": 0, "fallback": 0, "ts": 0, "agree_intact": 0, "intact_n": 0, "t_ast": 0.0, "t_ts": 0.0}
    for lib in ["networkx", "numpy", "pandas"]:
        p = Pipeline(SuiteConfig.load(ROOT / lib / "suite.toml")).prepare()
        ar, tr = SymbolResolver(p.index), TreeSitterResolver(p.index)
        s = {"examples": 0, "ref": 0, "fallback": 0, "ts": 0}
        for e in p.examples:
            t0 = time.perf_counter(); ref_full = ar.resolve(e).symbols; tot["t_ast"] += time.perf_counter() - t0
            t0 = time.perf_counter(); ts_full = tr.resolve_code(e.id, e.code).symbols; tot["t_ts"] += time.perf_counter() - t0
            if ref_full:
                tot["intact_n"] += 1
                tot["agree_intact"] += len(ref_full & ts_full) / len(ref_full)
            broken = cut(e.code)
            if broken is None:
                continue
            head = "\n".join(e.code.rstrip("\n").split("\n")[:-1])
            ref = ar.resolve(dataclasses.replace(e, code=head)).symbols if head.strip() else set()
            try:
                ast.parse(head)
            except SyntaxError:
                continue
            if not ref:
                continue
            fbr = ResolvedExample(e.id); ar._fallback(broken, fbr); fb = fbr.symbols   # the old text-only fallback
            ts = tr.resolve_code(e.id, broken).symbols
            s["examples"] += 1; s["ref"] += len(ref); s["fallback"] += len(ref & fb); s["ts"] += len(ref & ts)
        out["by_lib"][lib] = {**s, "fallback_recall": s["fallback"] / s["ref"], "ts_recall": s["ts"] / s["ref"]}
        for k in s:
            tot[k] += s[k]
        print(lib, out["by_lib"][lib], flush=True)
    out["total"] = {"examples": tot["examples"], "reference_symbols": tot["ref"],
                    "fallback_recall": tot["fallback"] / tot["ref"], "treesitter_recall": tot["ts"] / tot["ref"],
                    "agreement_on_intact": tot["agree_intact"] / tot["intact_n"],
                    "ms_per_example": {"ast": tot["t_ast"] / 3515 * 1e3, "treesitter": tot["t_ts"] / 3515 * 1e3}}
    (ROOT / "results" / "treesitter.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["total"], indent=1))


if __name__ == "__main__":
    main()
