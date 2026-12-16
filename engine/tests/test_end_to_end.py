"""Slow tests: build real virtualenvs for tabula 1.0 / 2.0 and execute every example."""

from __future__ import annotations

import io
import json
import sys

import pytest

from specdrift.models import VerdictKind

from .conftest import FIXTURES, SUITE

pytestmark = pytest.mark.slow


def test_verdicts_match_hand_reviewed_labels(report):
    labels = {k: v for k, v in json.loads((FIXTURES / "labels" / "tabula.json").read_text()).items()
              if not k.startswith("_")}
    got = {v["example_id"]: v["kind"] for v in report["verdicts"]}
    assert got == labels


def test_api_surface_was_extracted_from_both_releases(report):
    assert report["old"]["version"] == "1.0.0" and report["new"]["version"] == "2.0.0"
    kinds = {(c["symbol"], c["kind"]) for c in report["api_changes"]}
    assert ("tabula.load_csv", "REMOVED") in kinds and ("tabula.Table.sort", "SIGNATURE_CHANGED") in kinds


def test_every_broken_example_gets_a_verified_repair_pending_review(report):
    broken = {v["example_id"] for v in report["verdicts"] if v["kind"] == "BROKEN"}
    repairs = {r["example_id"]: r for r in report["repairs"]}
    assert set(repairs) == broken
    assert all(r["status"] == "PENDING_REVIEW" for r in repairs.values())


def test_verifier_rejects_assertion_edits_and_semantics_changing_repairs(report):
    """The pandas append->concat trap: a repair that runs but drops ignore_index must be rejected."""
    r = next(r for r in report["repairs"] if r["example_id"] == "combining.md#L7")
    hack, naive, good = r["attempts"]
    assert not hack["accepted"] and "assertion" in hack["reasons"][0]
    assert not naive["accepted"] and "AssertionError" in naive["reasons"][0]
    assert good["accepted"] and "ignore_index=True" in good["code"]
    assert r["accepted"]["code"] == good["code"]


def test_regressions_are_ranked_ahead_of_most_passing_examples(report):
    order = [v["kind"] for v in report["verdicts"]]   # verdicts are reported in ranked order
    first_half = order[: len(order) // 2]
    assert sum(VerdictKind(k).is_regression for k in first_half) >= 6


def test_rerun_hits_the_execution_cache(pipeline, report):
    again = pipeline.scan(run_id="test-run-2", repair=False)
    assert again["summary"]["execution_seconds"] == 0.0   # every execution key was already stored
    assert [v["kind"] for v in again["verdicts"]] == [v["kind"] for v in report["verdicts"]]


def test_budget_stops_execution_and_marks_the_rest_not_run(pipeline):
    # Cached executions cost nothing, so use a cold evidence store (environments are reused).
    import copy

    from specdrift.pipeline import Pipeline
    from specdrift.store import Store

    cfg = copy.copy(pipeline.cfg)
    cfg.workers = 1
    cold = Pipeline(cfg, store=Store(":memory:"))
    rep = cold.scan(budget_s=1e-9, repair=False, ranker="exact-symbol")
    kinds = [v["kind"] for v in rep["verdicts"]]
    assert kinds[0] != "NOT_RUN" and kinds[1:] == ["NOT_RUN"] * (len(kinds) - 1)


def test_sandbox_blocks_network_and_enforces_timeout(pipeline):
    from specdrift.sandbox import Limits, Sandbox

    env = pipeline.prepare().envs["new"]
    net = pipeline.sandbox.run_code(env, "import socket\nsocket.create_connection(('example.com', 80), 1)\n")
    assert net.exc_type == "PermissionError"
    quick = Sandbox(Limits(timeout_s=1.0))
    slow = quick.run_code(env, "while True:\n    pass\n")
    assert slow.status == "timeout"
    cwd = quick.run_code(env, "import os\nos.getcwd()\n")
    assert "specdrift-" in cwd.observations[0][1] or cwd.observations[0][1] == "'<env>'"


def test_worker_protocol_streams_json_lines(cache_dir, monkeypatch, capsys):
    from specdrift import cli

    job = {"job_id": "job-1", "config_path": str(SUITE), "repair": False}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(job)))
    code = cli.main(["worker", "--cache-dir", str(cache_dir)])
    events = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert code == 0
    assert {e["job_id"] for e in events} == {"job-1"}
    assert sum(e["type"] == "verdict" for e in events) == 18
    assert events[-1]["type"] == "report" and events[-2]["type"] == "done"


def test_worker_reports_fatal_errors_as_events(monkeypatch, capsys):
    from specdrift import cli

    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"job_id": "j", "config_path": "/nope.toml"})))
    assert cli.main(["worker"]) == 2
    [ev] = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert ev["type"] == "error" and ev["retryable"] is False


def test_verdict_events_carry_the_example_source(report, pipeline):
    events = []
    pipeline.on_event = events.append
    try:
        pipeline.scan(run_id="events", repair=False)
    finally:
        pipeline.on_event = lambda e: None
    verdict = next(e["verdict"] for e in events if e["type"] == "verdict")
    assert {"source", "line", "code", "style"} <= set(verdict["example"])
    stages = [e["stage"] for e in events if e["type"] == "stage"]
    assert stages[:1] == ["executing"]   # prepare() was cached, so only the scan stages remain
    assert report["docs_root"].endswith("fixtures/docs/tabula")


def test_wrong_import_name_is_a_fatal_suite_error(cache_dir, tmp_path, monkeypatch, capsys):
    from specdrift import cli

    suite = SUITE.read_text().replace('library = "tabula"', 'library = "tabulaa"')
    cfg = tmp_path / "suite.toml"
    cfg.write_text(suite.replace('"../', f'"{SUITE.parent.parent}/'))
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"job_id": "j", "config_path": str(cfg)})))
    assert cli.main(["worker", "--cache-dir", str(cache_dir)]) == 2
    ev = [json.loads(line) for line in capsys.readouterr().out.splitlines()][-1]
    assert ev["type"] == "error" and ev["retryable"] is False
    assert "could not import 'tabulaa'" in ev["error"]


def test_permanent_pip_failures_are_not_retryable():
    from specdrift.envs import EnvError

    assert EnvError("ERROR: No matching distribution found for nope==9").retryable is False
    assert EnvError("Read timed out").retryable is True


def test_repair_of_an_example_with_nothing_observable_is_not_verified(pipeline):
    from specdrift.models import Example, ExecResult
    from specdrift.repair.verifier import RepairVerifier

    p = pipeline.prepare()
    v = RepairVerifier(pipeline.sandbox, p.envs["new"])
    ex = Example("x.md#L1", "x.md", 1, "import tabula\nt = tabula.load_csv\n")
    chk = v.check(ex, "import tabula\nt = tabula.read_csv\n", ExecResult("ok", 0.01, ""))
    assert not chk.accepted and "cannot be checked" in chk.reasons[-1]
