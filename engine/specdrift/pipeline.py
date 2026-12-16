"""End-to-end scan: environments -> API diff -> symbol graph -> ranking -> budgeted
execution -> verdicts -> verified repairs."""

from __future__ import annotations

import json
import time
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .apidiff import ApiChange, diff_surfaces
from .config import SuiteConfig
from .envs import Env, EnvManager
from .extract import extract_examples
from .models import Example, ExecResult, Side, Verdict, VerdictKind
from .ranking import RankingInput, build_ranker
from .ranking.rankers import Ranked
from .repair import RepairAgent, RepairVerifier
from .sandbox import APISURFACE, Limits, Sandbox
from .store import Store, execution_key
from .symbols import ApiIndex, SymbolGraph, SymbolResolver
from .verdict import classify

EventSink = Callable[[dict], None]


class SuiteError(Exception):
    """The suite itself is wrong (e.g. the library cannot be imported). Retrying will not help."""

    retryable = False


@dataclass
class Prepared:
    envs: dict[str, Env]
    surfaces: dict[str, dict]
    changes: list[ApiChange]
    examples: list[Example]
    index: ApiIndex
    graph: SymbolGraph


class Pipeline:
    def __init__(self, cfg: SuiteConfig, on_event: EventSink | None = None, store: Store | None = None):
        self.cfg = cfg
        self.on_event = on_event or (lambda e: None)
        self.limits = Limits(timeout_s=cfg.timeout_s, cpu_s=int(cfg.timeout_s) + 5)
        self.sandbox = Sandbox(self.limits, cfg.sandbox, audit_log=cfg.cache_dir / "audit.jsonl")
        self.envs = EnvManager(cfg.cache_dir / "envs")
        self.store = store or Store(cfg.cache_dir / "specdrift.db")
        self._prepared: Prepared | None = None

    # -- preparation -----------------------------------------------------------------
    def prepare(self) -> Prepared:
        if self._prepared:
            return self._prepared
        self._emit("stage", stage="environments")
        envs = {Side.OLD.value: self.envs.get(self.cfg.old), Side.NEW.value: self.envs.get(self.cfg.new)}
        self._emit("stage", stage="api_surface")
        surfaces = {side: self._surface(env) for side, env in envs.items()}
        changes = diff_surfaces(surfaces["old"], surfaces["new"])
        self._emit("stage", stage="extract")
        examples = extract_examples(self.cfg.docs, self._docs_root())
        index = ApiIndex.from_surfaces(surfaces["old"], surfaces["new"])
        resolver = SymbolResolver(index)
        graph = SymbolGraph()
        for e in examples:
            graph.add(resolver.resolve(e))
        if not examples:
            raise SuiteError("no runnable Python examples were found in the documentation "
                             "(looking for ```python fenced blocks, >>> sessions and .py files)")
        self._prepared = Prepared(envs, surfaces, changes, examples, index, graph)
        return self._prepared

    def _docs_root(self) -> Path:
        first = self.cfg.docs[0]
        return first if first.is_dir() else first.parent

    def _surface(self, env: Env) -> dict:
        cache = self.cfg.cache_dir / "surfaces" / f"{self.cfg.library}-{env.lock_hash}.json"
        if cache.exists():
            return json.loads(cache.read_text())
        code, _, err, work = self.sandbox.run_script(env, APISURFACE, [self.cfg.library, "surface.json"],
                                                     label=f"apisurface:{self.cfg.library}")
        if code != 0:
            last = (err.strip().splitlines() or ["unknown error"])[-1]
            raise SuiteError(f"could not import '{self.cfg.library}' in the environment built from "
                             f"{list(env.spec.requirements) or list(env.spec.paths)}: {last}. "
                             f"Check the import name and the package version.")
        data = json.loads((work / "surface.json").read_text())
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(data))
        return data

    # -- ranking -----------------------------------------------------------------------
    def rank(self, ranker: str | None = None, seed: int = 0) -> Ranked:
        p = self.prepare()
        inp = RankingInput(p.examples, p.changes, p.graph, self.cfg.changelog)
        return build_ranker(ranker or self.cfg.ranker, seed).rank(inp)

    # -- execution ---------------------------------------------------------------------
    def _limits_sig(self) -> str:
        return f"{self.sandbox.backend}:{self.limits.timeout_s}:{self.limits.allow_network}"

    def execute(self, example: Example, side: str) -> list[ExecResult]:
        env = self.prepare().envs[side]
        runs = []
        for i in range(self.cfg.repeats):
            key = execution_key(env.lock_hash, example.content_hash, side, i, self._limits_sig())
            cached = self.store.get_execution(key)
            if cached is not None:
                runs.append(cached)
                continue
            res = self.sandbox.run_code(env, example.code, label=f"{side}:{example.id}#{i}")
            res.execution_key = key
            self.store.put_execution(key, example.id, side, i, res)
            runs.append(res)
        return runs

    def verify_example(self, example: Example) -> Verdict:
        old = self.execute(example, Side.OLD.value)
        new = self.execute(example, Side.NEW.value)
        return classify(example, old, new)

    # -- full scan ---------------------------------------------------------------------
    def scan(self, ranker: str | None = None, budget_s: float | None = None, repair: bool | None = None,
             run_id: str | None = None) -> dict:
        started = time.time()
        p = self.prepare()
        run_id = run_id or uuid.uuid4().hex[:12]
        self.store.start_run(run_id, self.cfg.name)
        ranked = self.rank(ranker)
        budget = self.cfg.budget_s if budget_s is None else budget_s
        by_id = {e.id: e for e in p.examples}
        changed = [c.symbol for c in p.changes if c.kind != "ADDED"]
        self._emit("ranking", ranker=ranker or self.cfg.ranker, order=ranked.order)
        self._emit("stage", stage="executing", examples=len(p.examples))

        verdicts: dict[str, Verdict] = {}
        spent = 0.0
        stop = False
        with ThreadPoolExecutor(max_workers=max(1, self.cfg.workers)) as pool:
            pending = []
            for rank_pos, eid in enumerate(ranked.order, 1):
                if budget and spent >= budget:
                    stop = True
                if stop:
                    v = Verdict(eid, VerdictKind.NOT_RUN, f"skipped: execution budget of {budget}s exhausted")
                    v.rank = rank_pos
                    verdicts[eid] = v
                    continue
                pending.append((rank_pos, eid, pool.submit(self.verify_example, by_id[eid])))
                # Budget accounting needs finished work, so drain once a worker-sized batch is queued.
                if len(pending) >= max(1, self.cfg.workers):
                    spent += self._drain(run_id, pending, verdicts, p, changed, ranked)
            spent += self._drain(run_id, pending, verdicts, p, changed, ranked)

        repairs = []
        if self.cfg.repair if repair is None else repair:
            self._emit("stage", stage="repairing")
            repairs = self._repairs(p, verdicts)

        ordered = [verdicts[e].to_dict() for e in ranked.order]
        counts = Counter(v["kind"] for v in ordered)
        report = {
            "run_id": run_id,
            "suite": self.cfg.name,
            "library": self.cfg.library,
            "docs_root": str(self._docs_root()),
            "old": {"spec": self.cfg.old.__dict__, "lock": p.envs["old"].lock, "version": p.surfaces["old"].get("version")},
            "new": {"spec": self.cfg.new.__dict__, "lock": p.envs["new"].lock, "version": p.surfaces["new"].get("version")},
            "api_changes": [c.to_dict() for c in p.changes],
            "ranking": {"ranker": ranker or self.cfg.ranker, "order": ranked.order,
                        "scores": ranked.scores, "explanations": ranked.explanations},
            "examples": [e.to_dict() for e in p.examples],
            "verdicts": ordered,
            "repairs": repairs,
            "summary": {
                "examples": len(p.examples),
                "executed": sum(1 for v in ordered if v["kind"] != "NOT_RUN"),
                "regressions": sum(1 for v in ordered if VerdictKind(v["kind"]).is_regression),
                "by_kind": dict(counts),
                "execution_seconds": round(spent, 3),
                "budget_s": budget,
                "repairs_pending_review": sum(1 for r in repairs if r["status"] == "PENDING_REVIEW"),
                "repairs_rejected": sum(1 for r in repairs if r["status"] == "REJECTED"),
                "wall_seconds": round(time.time() - started, 3),
            },
            "symbol_graph": p.graph.to_dict(),
        }
        self.store.finish_run(run_id, report["summary"])
        self._emit("done", run_id=run_id, summary=report["summary"])
        return report

    def _drain(self, run_id: str, pending, verdicts, p: Prepared, changed, ranked: Ranked) -> float:
        spent = 0.0
        for rank_pos, eid, fut in pending:
            v = fut.result()
            v.rank = rank_pos
            v.matched_symbols = sorted({m.symbol for m in p.graph.matches(eid, changed) if m.weight >= 1.0})
            verdicts[eid] = v
            spent += sum(r.duration_s for r in v.old + v.new if not r.cached)
            payload = v.to_dict()
            ex = p_examples_by_id(p)[eid]
            payload["example"] = {"source": ex.source, "line": ex.line, "heading": ex.heading,
                                  "style": ex.style, "code": ex.code}
            self.store.put_verdict(run_id, payload)
            self._emit("verdict", verdict=payload)
        pending.clear()
        return spent

    def _repairs(self, p: Prepared, verdicts: dict[str, Verdict]) -> list[dict]:
        llm = None
        if self.cfg.llm:
            from .repair.llm import LLMProposer
            if LLMProposer.available():
                llm = LLMProposer(model=self.cfg.llm_model)
            else:
                self._emit("warning", message="LLM repair requested but no anthropic SDK/credentials; skipped")
        agent = RepairAgent(RepairVerifier(self.sandbox, p.envs["new"]), p.changes, p.index, p.surfaces,
                            p.examples, replay=self.cfg.replay, llm=llm)
        out = []
        for eid, v in verdicts.items():
            if v.kind != VerdictKind.BROKEN:
                continue
            ex = next(e for e in p.examples if e.id == eid)
            r = agent.repair(ex, v).to_dict()
            out.append(r)
            self._emit("repair", repair=r)
        return out

    def _emit(self, type_: str, **payload) -> None:
        self.on_event({"type": type_, **payload})


def p_examples_by_id(p: Prepared) -> dict[str, Example]:
    cache = getattr(p, "_by_id", None)
    if cache is None:
        cache = {e.id: e for e in p.examples}
        p._by_id = cache  # type: ignore[attr-defined]
    return cache


def write_report(report: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=1, default=str))
