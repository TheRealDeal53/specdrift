"""Backfill SpecDrift release checks over a library's release history.

One mapped task chain per consecutive release pair: write the suite, build the docs corpus from
the older release's own docstring examples, scan (old vs new, repairs on), and finally summarize
every pair. The engine runs in its own virtualenv, so tasks call it as a subprocess.

    AIRFLOW_HOME=airflow airflow dags test specdrift_release_backfill
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pendulum
from airflow.sdk import dag, task

ROOT = Path(os.environ.get("SPECDRIFT_ROOT", Path(__file__).resolve().parents[2]))
ENGINE_PY = ROOT / "engine" / ".venv" / "bin" / "python"
OUT = ROOT / "eval" / "backfill"
LIBRARY, PRELUDE = "networkx", "import networkx as nx"
RELEASES = os.environ.get("SPECDRIFT_RELEASES", "3.0,3.1,3.2.1,3.3").split(",")
PINNED = ["numpy==1.26.4", "scipy==1.13.1"]   # only the library under test changes


def engine(*args: str) -> str:
    proc = subprocess.run([str(ENGINE_PY), "-m", "specdrift", *args], cwd=ROOT / "engine",
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"specdrift {' '.join(args)} failed:\n{proc.stderr[-3000:]}")
    return proc.stdout


@dag(dag_id="specdrift_release_backfill", schedule=None, start_date=pendulum.datetime(2026, 1, 1), catchup=False,
     tags=["specdrift"], default_args={"retries": 1})
def specdrift_release_backfill():
    @task
    def release_pairs() -> list[list[str]]:
        return [[a, b] for a, b in zip(RELEASES, RELEASES[1:])]

    @task(max_active_tis_per_dag=1)   # scans use every core; run pairs one after another
    def check_pair(pair: list[str]) -> dict:
        old, new = pair
        d = OUT / f"{LIBRARY}-{old}-{new}"
        d.mkdir(parents=True, exist_ok=True)
        suite = d / "suite.toml"
        suite.write_text(f'''[suite]
name = "{LIBRARY} {old} -> {new}"
library = "{LIBRARY}"
docs = ["docs"]

[corpus]
prelude = ["{PRELUDE}"]

[old]
python = "python3.12"
requirements = ["{LIBRARY}=={old}", {", ".join(f'"{p}"' for p in PINNED)}]

[new]
python = "python3.12"
requirements = ["{LIBRARY}=={new}", {", ".join(f'"{p}"' for p in PINNED)}]

[execution]
repeats = 2
timeout_s = 20
workers = 8
ranker = "hybrid"

[repair]
enabled = true
''')
        if not (d / "docs").exists():
            engine("corpus", "--config", str(suite))
        report = d / "report.json"
        engine("scan", "--config", str(suite), "--out", str(report))
        r = json.loads(report.read_text())
        return {"pair": f"{old} -> {new}", "summary": r["summary"],
                "api_changes": sum(1 for c in r["api_changes"] if c["kind"] != "ADDED")}

    @task
    def summarize(results: list[dict]) -> str:
        path = OUT / "summary.json"
        path.write_text(json.dumps(list(results), indent=1))
        return str(path)

    summarize(check_pair.expand(pair=release_pairs()))


specdrift_release_backfill()
