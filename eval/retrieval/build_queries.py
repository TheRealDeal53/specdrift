"""Build the retrieval test set shared by every Tier 1/2 retrieval experiment.

One query per changed API symbol that a crash message names (e.g. "`np.NaN` was removed",
"has no attribute 'foo'"). Its relevant documents are the examples that crashed with that
message. Ground truth comes from executed crashes, not from the static symbol graph, so
the graph-based rankers get no head start.

    engine/.venv/bin/python eval/retrieval/build_queries.py   # writes eval/retrieval/dataset.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "engine"))
from specdrift.config import SuiteConfig  # noqa: E402
from specdrift.pipeline import Pipeline  # noqa: E402
from specdrift.ranking.rankers import example_text  # noqa: E402

PAT = [r"has no attribute '(\w+)'", r"`np\.(\w+)` was removed", r"`(\w+)` was removed from the ndarray",
       r"cannot import name '(\w+)'", r"got an unexpected keyword argument '(\w+)'"]


def main() -> None:
    out = {"libraries": {}}
    for lib in ["networkx", "numpy", "pandas"]:
        report = json.loads((ROOT / lib / "report.json").read_text())
        p = Pipeline(SuiteConfig.load(ROOT / lib / "suite.toml")).prepare()
        changes = {c.symbol: c for c in p.changes if c.kind != "ADDED"}
        rel: dict[str, set[str]] = {}
        for v in report["verdicts"]:
            if v["kind"] != "BROKEN":
                continue
            for pat in PAT:
                for m in re.finditer(pat, v["reason"]):
                    hits = [s for s in changes if s.rsplit(".", 1)[-1] == m.group(1)]
                    if hits:
                        rel.setdefault(sorted(hits, key=len)[0], set()).add(v["example_id"])
        queries = [{"id": f"{lib}:{s}", "symbol": s, "kind": changes[s].kind, "text": changes[s].query_text(),
                    "relevant": sorted(ids)} for s, ids in sorted(rel.items())]
        docs = [{"id": e.id, "text": example_text(e), "code": e.code} for e in p.examples]
        out["libraries"][lib] = {"queries": queries, "docs": docs}
        print(lib, len(queries), "queries,", sum(len(q["relevant"]) for q in queries), "relevant,", len(docs), "docs")
    (ROOT / "retrieval" / "dataset.json").write_text(json.dumps(out))


if __name__ == "__main__":
    main()
