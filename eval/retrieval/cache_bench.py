"""Redis cache for repeat retrieval: p95 of the first lookup vs a repeat lookup, same symbols.

    engine/.venv/bin/python eval/retrieval/cache_bench.py   # needs redis-server on :56379
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "engine"))
from specdrift.config import SuiteConfig  # noqa: E402
from specdrift.pipeline import Pipeline  # noqa: E402
from specdrift.retrieval import CrossEncoderReranker, Retriever  # noqa: E402

URL = "redis://localhost:56379/0"


def main():
    import redis
    redis.Redis.from_url(URL).flushdb()
    rr = CrossEncoderReranker()
    cold, warm, n = [], [], 0
    for lib in ["networkx", "numpy", "pandas"]:
        cfg = SuiteConfig.load(HERE.parent / lib / "suite.toml")
        p = Pipeline(cfg).prepare()
        r = Retriever(lib, (str(cfg.old.requirements), str(cfg.new.requirements)), p.examples, p.changes, URL, rr)
        symbols = [c.symbol for c in p.changes if c.kind == "REMOVED"][:60]
        for s in symbols:
            cold.append(r.timed(s)[1])
        for s in symbols:
            hits, t = r.timed(s)
            warm.append(t)
        n += len(symbols)
    res = {"lookups": n, "first_ms": {"p50": np.percentile(cold, 50) * 1e3, "p95": np.percentile(cold, 95) * 1e3},
           "repeat_ms": {"p50": np.percentile(warm, 50) * 1e3, "p95": np.percentile(warm, 95) * 1e3}}
    res = json.loads(json.dumps(res, default=float))
    (HERE / "cache.json").write_text(json.dumps(res, indent=1))
    print(res)


if __name__ == "__main__":
    main()
