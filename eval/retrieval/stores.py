"""Tier 1/2 retrieval backends on the same test set: PostgreSQL + pgvector (hybrid: Postgres
full-text + vector cosine, fused with RRF in SQL), OpenSearch (BM25 + k-NN), Qdrant (dense).

    engine/.venv/bin/python eval/retrieval/stores.py    # needs Postgres on :55432, OpenSearch on :9200
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
EMB = "sentence-transformers/all-MiniLM-L6-v2"
K = 10


def ndcg(order, rel, k=K):
    dcg = sum(1 / math.log2(i + 2) for i, d in enumerate(order[:k]) if d in rel)
    return dcg / sum(1 / math.log2(i + 2) for i in range(min(len(rel), k)))


def words(text, n=64):
    """Query terms for engines with their own analyzers: identifiers split on . and _."""
    toks = re.findall(r"[A-Za-z][A-Za-z0-9]+", text.replace("_", " "))
    seen = []
    for t in toks:
        if t.lower() not in seen:
            seen.append(t.lower())
    return seen[:n]


def pgvector(data, qvec, dvec):
    import psycopg
    from pgvector.psycopg import register_vector
    conn = psycopg.connect("host=localhost port=55432 user=specdrift dbname=specdrift", autocommit=True)
    register_vector(conn)
    conn.execute("drop table if exists examples")
    conn.execute("create table examples (lib text, id text, body text, tsv tsvector, emb vector(384))")
    with conn.cursor() as cur:
        for lib, d in data.items():
            for doc, v in zip(d["docs"], dvec[lib]):
                cur.execute("insert into examples values (%s,%s,%s,to_tsvector('simple',%s),%s)",
                            (lib, doc["id"], doc["text"], " ".join(words(doc["text"], 10_000)), v))
    conn.execute("create index on examples using hnsw (emb vector_cosine_ops)")
    conn.execute("create index on examples using gin (tsv)")
    sql = """
      with v as (select id, row_number() over (order by emb <=> %(q)s) r from examples where lib=%(lib)s
                 order by emb <=> %(q)s limit 100),
           t as (select id, row_number() over (order by ts_rank_cd(tsv, query) desc) r
                 from examples, to_tsquery('simple', %(tq)s) query where lib=%(lib)s and tsv @@ query
                 order by ts_rank_cd(tsv, query) desc limit 100)
      select coalesce(v.id, t.id) id, coalesce(1.0/(60+v.r),0) + coalesce(1.0/(60+t.r),0) s
      from v full outer join t on v.id = t.id order by s desc limit 10"""
    out = {}
    for lib, d in data.items():
        for q, v in zip(d["queries"], qvec[lib]):
            t0 = time.perf_counter()
            rows = conn.execute(sql, {"q": v, "lib": lib, "tq": " | ".join(words(q["text"]))}).fetchall()
            out[q["id"]] = ([r[0] for r in rows], time.perf_counter() - t0)
    return out


def opensearch(data, qvec, dvec):
    from opensearchpy import OpenSearch, helpers
    os_ = OpenSearch("http://localhost:9200", timeout=60)
    out = {}
    for lib, d in data.items():
        idx = f"specdrift-{lib}"
        os_.indices.delete(index=idx, ignore=[404])
        os_.indices.create(index=idx, body={"settings": {"index": {"knn": True}}, "mappings": {"properties": {
            "body": {"type": "text"}, "emb": {"type": "knn_vector", "dimension": 384,
                                              "method": {"name": "hnsw", "space_type": "cosinesimil", "engine": "lucene"}}}}})
        helpers.bulk(os_, ({"_index": idx, "_id": doc["id"], "body": " ".join(words(doc["text"], 10_000)), "emb": v.tolist()}
                           for doc, v in zip(d["docs"], dvec[lib])), refresh=True)
        for q, v in zip(d["queries"], qvec[lib]):
            t0 = time.perf_counter()
            bm = os_.search(index=idx, body={"size": 100, "query": {"match": {"body": " ".join(words(q["text"]))}}})
            kn = os_.search(index=idx, body={"size": 100, "query": {"knn": {"emb": {"vector": v.tolist(), "k": 100}}}})
            s = {}
            for hits in (bm, kn):
                for i, h in enumerate(hits["hits"]["hits"]):
                    s[h["_id"]] = s.get(h["_id"], 0) + 1 / (60 + i + 1)
            out[q["id"]] = (sorted(s, key=lambda x: -s[x])[:K], time.perf_counter() - t0)
    return out


def qdrant(data, qvec, dvec):
    from qdrant_client import QdrantClient, models
    qc = QdrantClient(":memory:")
    out = {}
    for lib, d in data.items():
        qc.create_collection(lib, vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE))
        qc.upload_points(lib, [models.PointStruct(id=i, vector=v.tolist(), payload={"id": doc["id"]})
                               for i, (doc, v) in enumerate(zip(d["docs"], dvec[lib]))])
        for q, v in zip(d["queries"], qvec[lib]):
            t0 = time.perf_counter()
            res = qc.query_points(lib, query=v.tolist(), limit=K).points
            out[q["id"]] = ([p.payload["id"] for p in res], time.perf_counter() - t0)
    return out


def main():
    data = json.loads((HERE / "dataset.json").read_text())["libraries"]
    emb = SentenceTransformer(EMB)
    dvec = {l: emb.encode([x["text"] for x in d["docs"]], normalize_embeddings=True, batch_size=64) for l, d in data.items()}
    qvec = {l: emb.encode([x["text"] for x in d["queries"]], normalize_embeddings=True) for l, d in data.items()}
    rel = {q["id"]: set(q["relevant"]) for d in data.values() for q in d["queries"]}
    res = {}
    for name, fn in [("pgvector_hybrid", pgvector), ("opensearch_hybrid", opensearch), ("qdrant_dense", qdrant)]:
        try:
            got = fn(data, qvec, dvec)
        except Exception as exc:
            res[name] = {"error": repr(exc)}
            print(name, "FAILED", exc)
            continue
        lat = [t for _, t in got.values()]
        res[name] = {"ndcg10": float(np.mean([ndcg(o, rel[q]) for q, (o, _) in got.items()])),
                     "recall10": float(np.mean([len(set(o[:K]) & rel[q]) / len(rel[q]) for q, (o, _) in got.items()])),
                     "p50_ms": float(np.percentile(lat, 50) * 1e3), "p95_ms": float(np.percentile(lat, 95) * 1e3),
                     "queries": len(got)}
        print(name, res[name])
    (HERE / "stores.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
