"""Tier 1 retrieval: BM25 + embedding hybrid, a cross-encoder reranker, and fine-tuning it
(full and LoRA) on historical verdicts. Leave-one-library-out: the reranker that scores a
library's queries was trained only on the other two libraries' crashes.

    engine/.venv/bin/python eval/retrieval/rerank.py     # writes eval/retrieval/rerank.json
"""
from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForSequenceClassification, AutoTokenizer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "engine"))
from specdrift.ranking.text import BM25, tokenize  # noqa: E402

EMB = "sentence-transformers/all-MiniLM-L6-v2"
CE = "cross-encoder/ms-marco-MiniLM-L-6-v2"
POOL, K = 50, 10
DEV = "mps" if torch.backends.mps.is_available() else "cpu"
torch.manual_seed(0); random.seed(0); np.random.seed(0)


def ndcg(order, rel, k=K):
    dcg = sum(1 / math.log2(i + 2) for i, d in enumerate(order[:k]) if d in rel)
    idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), k)))
    return dcg / idcg


def recall(order, rel, k=K):
    return len(set(order[:k]) & rel) / len(rel)


def rrf(*orders, k=60):
    s = {}
    for o in orders:
        for i, d in enumerate(o):
            s[d] = s.get(d, 0) + 1 / (k + i + 1)
    return sorted(s, key=lambda d: -s[d])


class Lib:
    def __init__(self, name, data, emb):
        self.name, self.queries, self.docs = name, data["queries"], data["docs"]
        self.ids = [d["id"] for d in self.docs]
        self.text = {d["id"]: d["text"] for d in self.docs}
        self.bm25 = BM25([tokenize(d["text"]) for d in self.docs])
        self.dvec = emb.encode([d["text"] for d in self.docs], batch_size=64, normalize_embeddings=True,
                               convert_to_numpy=True)

    def bm25_order(self, q):
        s = self.bm25.score(tokenize(q["text"]))
        return [self.ids[i] for i in np.argsort(-np.asarray(s), kind="stable")]

    def dense_order(self, q, emb):
        qv = emb.encode([q["text"]], normalize_embeddings=True, convert_to_numpy=True)[0]
        return [self.ids[i] for i in np.argsort(-(self.dvec @ qv), kind="stable")]

    def hybrid(self, q, emb):
        return rrf(self.bm25_order(q), self.dense_order(q, emb))


class Reranker:
    def __init__(self, lora=False):
        self.tok = AutoTokenizer.from_pretrained(CE)
        self.model = AutoModelForSequenceClassification.from_pretrained(CE)
        self.lora = lora
        if lora:
            from peft import LoraConfig, get_peft_model
            self.model = get_peft_model(self.model, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.1,
                                                               target_modules=["query", "value"],
                                                               modules_to_save=["classifier"]))
        self.model.to(DEV)

    def params(self):
        total = sum(p.numel() for p in self.model.parameters())
        train = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
        return train, total

    @torch.no_grad()
    def score(self, query, texts, bs=32):
        self.model.eval()
        out = []
        for i in range(0, len(texts), bs):
            enc = self.tok([query] * len(texts[i:i + bs]), texts[i:i + bs], truncation=True, max_length=384,
                           padding=True, return_tensors="pt").to(DEV)
            out.extend(self.model(**enc).logits.squeeze(-1).float().cpu().tolist())
        return out

    def rerank(self, q, pool, lib):
        s = self.score(q["text"], [lib.text[d] for d in pool])
        return [pool[i] for i in np.argsort(-np.asarray(s), kind="stable")]

    def fit(self, pairs, epochs=3, lr=2e-5, bs=16):
        opt = torch.optim.AdamW([p for p in self.model.parameters() if p.requires_grad], lr=lr)
        lossf = torch.nn.BCEWithLogitsLoss()
        self.model.train()
        for _ in range(epochs):
            random.shuffle(pairs)
            for i in range(0, len(pairs), bs):
                b = pairs[i:i + bs]
                enc = self.tok([x[0] for x in b], [x[1] for x in b], truncation=True, max_length=384,
                               padding=True, return_tensors="pt").to(DEV)
                y = torch.tensor([x[2] for x in b], dtype=torch.float32, device=DEV)
                loss = lossf(self.model(**enc).logits.squeeze(-1), y)
                opt.zero_grad(); loss.backward(); opt.step()


def training_pairs(libs, emb, neg_per_q=15):
    pairs = []
    for lib in libs:
        for q in lib.queries:
            rel = set(q["relevant"])
            for d in rel:
                pairs += [(q["text"], lib.text[d], 1.0)] * 3        # upweight the rare positives
            negs = [d for d in lib.hybrid(q, emb)[:POOL] if d not in rel][:neg_per_q]
            pairs += [(q["text"], lib.text[d], 0.0) for d in negs]
    return pairs


def main():
    data = json.loads((HERE / "dataset.json").read_text())["libraries"]
    emb = SentenceTransformer(EMB, device=DEV)
    libs = {n: Lib(n, d, emb) for n, d in data.items()}
    rows = {m: [] for m in ["bm25", "dense", "hybrid", "ce_zero_shot", "ce_full_ft", "ce_lora", "bm25_ce_full_ft", "bm25_ce_lora"]}
    lat = {"ce": []}
    params = {}
    zero = Reranker()
    for held, lib in libs.items():
        train = [l for n, l in libs.items() if n != held]
        pairs = training_pairs(train, emb)
        full = Reranker(); t0 = time.time(); full.fit(list(pairs)); t_full = time.time() - t0
        lora = Reranker(lora=True); t0 = time.time(); lora.fit(list(pairs), lr=3e-4); t_lora = time.time() - t0
        params = {"full": full.params(), "lora": lora.params()}
        print(f"held-out {held}: {len(pairs)} training pairs, full {t_full:.0f}s, lora {t_lora:.0f}s", flush=True)
        for q in lib.queries:
            rel = set(q["relevant"])
            hyb = lib.hybrid(q, emb)
            pool = hyb[:POOL]
            t0 = time.perf_counter(); zs = zero.rerank(q, pool, lib); lat["ce"].append(time.perf_counter() - t0)
            orders = {"bm25": lib.bm25_order(q), "dense": lib.dense_order(q, emb), "hybrid": hyb,
                      "ce_zero_shot": zs + hyb[POOL:], "ce_full_ft": full.rerank(q, pool, lib) + hyb[POOL:],
                      "ce_lora": lora.rerank(q, pool, lib) + hyb[POOL:]}
            bm = orders["bm25"]
            orders["bm25_ce_full_ft"] = full.rerank(q, bm[:POOL], lib) + bm[POOL:]
            orders["bm25_ce_lora"] = lora.rerank(q, bm[:POOL], lib) + bm[POOL:]
            for m, o in orders.items():
                rows[m].append({"lib": held, "q": q["id"], "ndcg10": ndcg(o, rel), "recall10": recall(o, rel)})
    summary = {}
    for m, r in rows.items():
        summary[m] = {"ndcg10": float(np.mean([x["ndcg10"] for x in r])),
                      "recall10": float(np.mean([x["recall10"] for x in r])),
                      "by_lib": {l: float(np.mean([x["ndcg10"] for x in r if x["lib"] == l])) for l in libs}}
    res = {"queries": len(rows["hybrid"]), "pool": POOL, "device": DEV, "summary": summary,
           "rerank_latency_ms": {"p50": float(np.percentile(lat["ce"], 50) * 1e3),
                                 "p95": float(np.percentile(lat["ce"], 95) * 1e3)},
           "params": {k: {"trainable": v[0], "total": v[1]} for k, v in params.items()},
           "lora_vs_full_ndcg": summary["ce_lora"]["ndcg10"] / max(summary["ce_full_ft"]["ndcg10"], 1e-9),
           "rows": rows}
    (HERE / "rerank.json").write_text(json.dumps(res, indent=1))
    for m, s in summary.items():
        print(f"{m:14s} NDCG@10 {s['ndcg10']:.3f}  Recall@10 {s['recall10']:.3f}  {s['by_lib']}")
    print("latency", res["rerank_latency_ms"], "params", res["params"], "lora/full", res["lora_vs_full_ndcg"])


if __name__ == "__main__":
    main()
