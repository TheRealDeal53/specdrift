"""Command line interface.

  specdrift scan    --config suite.toml [--ranker hybrid] [--budget 30] [--out report.json]
  specdrift diff    --config suite.toml
  specdrift rank    --config suite.toml [--ranker bm25]
  specdrift bench   --config suite.toml [--out bench/results]
  specdrift worker  < job.json          # JSON-lines protocol used by the Java job service
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

from .config import SuiteConfig
from .pipeline import Pipeline, write_report

_ICONS = {"PASS": "ok ", "BROKEN": "BRK", "BEHAVIOR_CHANGE": "CHG", "COSMETIC_CHANGE": "COS", "FLAKY": "FLK", "ENV_FAILURE": "ENV",
          "PREEXISTING_FAILURE": "PRE", "FIXED": "FIX", "TIMEOUT": "TMO", "NOT_RUN": "-- "}


def _pipeline(args, on_event=None) -> Pipeline:
    overrides = {}
    if getattr(args, "cache_dir", None):
        overrides.setdefault("suite", {})["cache_dir"] = str(Path(args.cache_dir).resolve())
    cfg = SuiteConfig.load(args.config, overrides)
    return Pipeline(cfg, on_event=on_event)


def cmd_scan(args) -> int:
    def show(ev):
        if ev["type"] == "stage":
            print(f"... {ev['stage']}", file=sys.stderr)
        elif ev["type"] == "verdict":
            v = ev["verdict"]
            print(f"[{_ICONS.get(v['kind'], '?')}] #{v['rank']:<3} {v['example_id']:<32} {v['reason']}")
        elif ev["type"] == "repair":
            r = ev["repair"]
            src = r["accepted"]["source"] if r["accepted"] else "-"
            print(f"      repair {r['example_id']}: {r['status']} (accepted from: {src}, "
                  f"{len(r['attempts'])} candidate(s))")
        elif ev["type"] == "warning":
            print(f"warning: {ev['message']}", file=sys.stderr)

    pipe = _pipeline(args, show)
    report = pipe.scan(ranker=args.ranker, budget_s=args.budget, repair=not args.no_repair)
    s = report["summary"]
    print(f"\n{s['executed']}/{s['examples']} examples executed in {s['execution_seconds']}s; "
          f"{s['regressions']} regressions; {s['repairs_pending_review']} verified repairs pending review; "
          f"by kind: {s['by_kind']}")
    if args.out:
        write_report(report, Path(args.out))
        print(f"report written to {args.out}")
    return 1 if (args.fail_on_regression and s["regressions"]) else 0


def cmd_diff(args) -> int:
    p = _pipeline(args).prepare()
    for c in p.changes:
        hint = f"  hints={c.hints}" if c.hints else ""
        print(f"{c.kind:<18} {c.symbol:<28} {c.detail}{hint}")
    return 0


def cmd_rank(args) -> int:
    pipe = _pipeline(args)
    r = pipe.rank(args.ranker)
    for i, eid in enumerate(r.order, 1):
        why = "; ".join(r.explanations.get(eid, [])[:4])
        print(f"{i:>3}. {r.scores.get(eid, 0):8.4f}  {eid:<32} {why}")
    return 0


def cmd_bench(args) -> int:
    from .bench import bench_markdown, run_bench, write_bench

    pipe = _pipeline(args)
    b = run_bench(pipe, random_seeds=args.seeds)
    print(bench_markdown(b))
    if args.out:
        write_bench(b, Path(args.out))
    return 0


def cmd_ltr(args) -> int:
    from . import ltr_eval

    r = ltr_eval.run([Path(c) for c in args.configs], seeds=args.seeds)
    print(ltr_eval.to_markdown(r))
    if args.out:
        ltr_eval.write(r, Path(args.out))
    return 0


def cmd_corpus(args) -> int:
    from .corpus import build_corpus

    summary = build_corpus(_pipeline(args))
    print(json.dumps(summary, indent=1))
    return 0


def cmd_worker(args) -> int:
    """Read one job from stdin; stream JSON lines to stdout; exit 0 on success.

    Job: {"job_id": str, "config_path": str, "overrides": {...}, "ranker": str?, "budget_s": float?,
          "repair": bool?}
    Events: {"type": "stage"|"ranking"|"verdict"|"repair"|"warning"|"done"|"error", ...}
    """
    job = json.loads(sys.stdin.read())

    def emit(ev):
        sys.stdout.write(json.dumps({"job_id": job.get("job_id"), **ev}, default=str) + "\n")
        sys.stdout.flush()

    try:
        cfg = SuiteConfig.load(job["config_path"], job.get("overrides") or {})
        if args.cache_dir:
            cfg.cache_dir = Path(args.cache_dir).resolve()
        pipe = Pipeline(cfg, on_event=emit)
        report = pipe.scan(ranker=job.get("ranker"), budget_s=job.get("budget_s"), repair=job.get("repair"),
                           run_id=job.get("job_id"))
        if job.get("report_path"):
            write_report(report, Path(job["report_path"]))
        emit({"type": "report", "api_changes": report["api_changes"], "docs_root": report["docs_root"],
              "old_version": report["old"]["version"], "new_version": report["new"]["version"]})
        return 0
    except Exception as exc:  # the service classifies retryable vs fatal from this event
        from .envs import EnvError
        from .pipeline import SuiteError
        message = str(exc) if isinstance(exc, (SuiteError, EnvError)) else f"{type(exc).__name__}: {exc}"
        emit({"type": "error", "error": message, "traceback": traceback.format_exc()[-4000:],
              "retryable": getattr(exc, "retryable",
                                   not isinstance(exc, (KeyError, ValueError, FileNotFoundError)))})
        return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="specdrift", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp, config=True):
        if config:
            sp.add_argument("--config", required=True, help="suite TOML file")
        sp.add_argument("--cache-dir", help="override cache directory (envs, evidence db, audit log)")

    s = sub.add_parser("scan", help="find, verify and repair regressions")
    common(s)
    s.add_argument("--ranker", choices=["random", "exact-symbol", "bm25", "dense", "dense-st", "hybrid"])
    s.add_argument("--budget", type=float, help="execution-time budget in seconds (0 = unlimited)")
    s.add_argument("--out", help="write the full JSON report here")
    s.add_argument("--no-repair", action="store_true")
    s.add_argument("--fail-on-regression", action="store_true", help="exit 1 if any regression is found (CI)")
    s.set_defaults(fn=cmd_scan)

    d = sub.add_parser("diff", help="print API changes between releases")
    common(d)
    d.set_defaults(fn=cmd_diff)

    r = sub.add_parser("rank", help="print the execution order a ranker would use")
    common(r)
    r.add_argument("--ranker", default="hybrid")
    r.set_defaults(fn=cmd_rank)

    b = sub.add_parser("bench", help="compare rankers under fixed execution budgets")
    common(b)
    b.add_argument("--out", help="directory for bench.json and bench.md")
    b.add_argument("--seeds", type=int, default=50, help="random-ranker seeds to average")
    b.set_defaults(fn=cmd_bench)

    lt = sub.add_parser("ltr", help="leave-one-suite-out evaluation of all rankers incl. the learned one")
    lt.add_argument("--configs", nargs="+", required=True)
    lt.add_argument("--out", help="directory for ltr.json and ltr.md")
    lt.add_argument("--seeds", type=int, default=20)
    lt.set_defaults(fn=cmd_ltr)

    c = sub.add_parser("corpus", help="write the old release's docstring examples into the suite's docs dir")
    common(c)
    c.set_defaults(fn=cmd_corpus)

    w = sub.add_parser("worker", help="run one job from stdin (service protocol)")
    common(w, config=False)
    w.set_defaults(fn=cmd_worker)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
