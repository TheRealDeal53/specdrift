"""Example retrieval for a changed symbol: BM25 candidates, cross-encoder rerank, Redis cache.

Used by the MCP server and the repair agent's search tool. Results are cached in Redis under
(library, old version, new version, symbol, k), so a repeat lookup skips BM25 and the reranker.
Redis and the reranker are both optional: without them this is plain BM25.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass

from .apidiff import ApiChange
from .models import Example
from .ranking.rankers import example_text
from .ranking.text import BM25, tokenize

POOL = 50


@dataclass
class Hit:
    id: str
    score: float
    code: str


class CrossEncoderReranker:
    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        from sentence_transformers import CrossEncoder  # optional dependency
        self.ce = CrossEncoder(model)

    def scores(self, query: str, texts: list[str]) -> list[float]:
        return [float(s) for s in self.ce.predict([(query, t) for t in texts], batch_size=32)]


class Retriever:
    def __init__(self, library: str, release_pair: tuple[str, str], examples: list[Example],
                 changes: list[ApiChange], redis_url: str | None = None, reranker=None, ttl_s: int = 7 * 86400):
        self.library, self.pair = library, release_pair
        self.examples = list(examples)
        self.text = [example_text(e) for e in self.examples]
        self.bm25 = BM25([tokenize(t) for t in self.text])
        self.changes = {c.symbol: c for c in changes}
        self.reranker, self.ttl = reranker, ttl_s
        self.redis = None
        if redis_url:
            import redis  # optional dependency
            self.redis = redis.Redis.from_url(redis_url)
        self.stats = {"hits": 0, "misses": 0}

    def _key(self, symbol: str, k: int) -> str:
        raw = f"{self.library}|{self.pair[0]}|{self.pair[1]}|{symbol}|{k}|{bool(self.reranker)}"
        return "specdrift:retrieve:" + hashlib.sha1(raw.encode()).hexdigest()

    def query_for(self, symbol: str) -> str:
        c = self.changes.get(symbol)
        return c.query_text() if c else f"{symbol} {symbol.replace('.', ' ')}"

    def retrieve(self, symbol: str, k: int = 10) -> list[Hit]:
        key = self._key(symbol, k)
        if self.redis is not None:
            cached = self.redis.get(key)
            if cached is not None:
                self.stats["hits"] += 1
                return [Hit(**h) for h in json.loads(cached)]
        self.stats["misses"] += 1
        q = self.query_for(symbol)
        s = self.bm25.score(tokenize(q))
        pool = sorted(range(len(self.examples)), key=lambda i: -s[i])[:POOL]
        if self.reranker is not None:
            rs = self.reranker.scores(q, [self.text[i] for i in pool])
            ranked = [(pool[j], rs[j]) for j in sorted(range(len(pool)), key=lambda j: -rs[j])]
        else:
            ranked = [(i, float(s[i])) for i in pool]
        hits = [Hit(self.examples[i].id, sc, self.examples[i].code) for i, sc in ranked[:k]]
        if self.redis is not None:
            self.redis.set(key, json.dumps([h.__dict__ for h in hits]), ex=self.ttl)
        return hits

    def timed(self, symbol: str, k: int = 10) -> tuple[list[Hit], float]:
        t0 = time.perf_counter()
        hits = self.retrieve(symbol, k)
        return hits, time.perf_counter() - t0
