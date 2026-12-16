"""Tokenisation, BM25 and lightweight dense encoders."""

from __future__ import annotations

import functools
import hashlib
import math
import re
from collections import Counter
from typing import Protocol, Sequence

_STOP = {
    "the", "and", "for", "with", "this", "that", "from", "are", "was", "were", "has", "have", "use", "you",
    "your", "its", "can", "into", "not", "but", "all", "any", "new", "now", "import", "def", "return",
    "none", "true", "false", "self", "print", "assert", "range", "len", "list", "dict", "str", "int",
}


def split_identifier(token: str) -> list[str]:
    parts = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", token).replace("_", " ").split()
    return [p.lower() for p in parts]


def tokenize(text: str) -> list[str]:
    out: list[str] = []
    for raw in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        low = raw.lower()
        pieces = split_identifier(raw)
        if len(pieces) > 1 and low not in _STOP:
            out.append(low)            # keep the whole identifier as well as its parts
        out.extend(p for p in pieces if len(p) > 1 and p not in _STOP)
    return out


class BM25:
    def __init__(self, docs: Sequence[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(d) for d in docs]
        self.lengths = [len(d) for d in docs]
        self.avgdl = (sum(self.lengths) / len(self.lengths)) if self.lengths else 0.0
        df: Counter = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query: list[str]) -> list[float]:
        q = Counter(query)
        scores = []
        for d, dl in zip(self.docs, self.lengths):
            s = 0.0
            for t, qtf in q.items():
                tf = d.get(t)
                if not tf:
                    continue
                denom = tf + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1))
                s += self.idf.get(t, 0.0) * tf * (self.k1 + 1) / denom * (1 + math.log(qtf))
            scores.append(s)
        return scores


class Encoder(Protocol):
    name: str

    def encode(self, texts: Sequence[str]) -> list[list[float]]: ...


@functools.lru_cache(maxsize=1 << 18)
def _hash(feature: str) -> int:
    return int.from_bytes(hashlib.blake2b(feature.encode(), digest_size=8).digest(), "little")


def max_sim_sparse(docs: Sequence[dict[int, float]], queries: Sequence[dict[int, float]]) -> list[float]:
    """For each doc, its highest cosine with any query (vectors already L2-normalised),
    via an inverted index over query dimensions."""
    index: dict[int, list[tuple[int, float]]] = {}
    for qi, q in enumerate(queries):
        for i, v in q.items():
            index.setdefault(i, []).append((qi, v))
    out = []
    for d in docs:
        acc: dict[int, float] = {}
        for i, v in d.items():
            for qi, qv in index.get(i, ()):
                acc[qi] = acc.get(qi, 0.0) + v * qv
        best = max(acc.values(), default=0.0)
        out.append(best if len(acc) == len(queries) else max(best, 0.0))
    return out


class HashingEncoder:
    """Dependency-free stand-in for a sentence encoder.

    Hashes word unigrams and character n-grams of identifier parts into a fixed-size,
    L2-normalised vector. It captures sub-word overlap (``load_csv`` ~ ``read_csv``) but
    not semantics; use :class:`SentenceTransformerEncoder` for real dense retrieval.
    """

    name = "hashing-ngram"

    def __init__(self, dim: int = 4096, ngram: tuple[int, int] = (3, 5)):
        self.dim, self.ngram = dim, ngram

    def _features(self, text: str) -> Counter:
        feats: Counter = Counter()
        for tok in tokenize(text):
            feats["w:" + tok] += 2
            padded = f"<{tok}>"
            for n in range(self.ngram[0], self.ngram[1] + 1):
                for i in range(len(padded) - n + 1):
                    feats["c:" + padded[i:i + n]] += 1
        return feats

    def encode_sparse(self, texts: Sequence[str]) -> list[dict[int, float]]:
        """The same vectors as :meth:`encode`, as {dimension: value} (most entries are zero)."""
        out = []
        for text in texts:
            vec: dict[int, float] = {}
            for f, c in self._features(text).items():
                h = _hash(f)
                i = h % self.dim
                vec[i] = vec.get(i, 0.0) + (1.0 if (h >> 63) & 1 else -1.0) * (1 + math.log(c))
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            out.append({i: v / norm for i, v in vec.items() if v})
        return out

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        out = []
        for sparse in self.encode_sparse(texts):
            vec = [0.0] * self.dim
            for i, v in sparse.items():
                vec[i] = v
            out.append(vec)
        return out


class SentenceTransformerEncoder:
    """Real dense retrieval via sentence-transformers (optional dependency)."""

    def __init__(self, model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer  # noqa: PLC0415 - optional

        self.name = model
        self._model = SentenceTransformer(model)

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        return self._model.encode(list(texts), normalize_embeddings=True).tolist()


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))
