"""Local evidence store (SQLite).

Executions are keyed by a content-addressed *execution key*:
``sha256(env lock hash, example content hash, side, repeat index, limits)``. Writing the
same key twice is a no-op, so a worker that crashes after saving but before reporting
can be re-run safely and never produces a second, different record.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

from .models import ExecResult, sha256

SCHEMA = """
CREATE TABLE IF NOT EXISTS executions (
    execution_key TEXT PRIMARY KEY,
    example_id    TEXT NOT NULL,
    side          TEXT NOT NULL,
    repeat_idx    INTEGER NOT NULL,
    result_json   TEXT NOT NULL,
    created_at    REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    run_id      TEXT PRIMARY KEY,
    suite       TEXT NOT NULL,
    created_at  REAL NOT NULL,
    report_json TEXT
);
CREATE TABLE IF NOT EXISTS verdicts (
    run_id       TEXT NOT NULL,
    example_id   TEXT NOT NULL,
    kind         TEXT NOT NULL,
    verdict_json TEXT NOT NULL,
    PRIMARY KEY (run_id, example_id)
);
"""


def execution_key(lock_hash: str, content_hash: str, side: str, repeat_idx: int, limits_sig: str) -> str:
    return sha256(lock_hash, content_hash, side, str(repeat_idx), limits_sig)


class Store:
    def __init__(self, path: Path | str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.executescript(SCHEMA)
        self._lock = threading.Lock()

    def get_execution(self, key: str) -> ExecResult | None:
        with self._lock:
            row = self._db.execute("SELECT result_json FROM executions WHERE execution_key=?", (key,)).fetchone()
        if not row:
            return None
        res = ExecResult.from_dict(json.loads(row[0]))
        res.cached = True
        return res

    def put_execution(self, key: str, example_id: str, side: str, repeat_idx: int, result: ExecResult) -> bool:
        """Returns True if this call stored the record, False if it already existed."""
        data = result.to_dict()
        data["execution_key"] = key
        data["cached"] = False
        with self._lock:
            cur = self._db.execute(
                "INSERT OR IGNORE INTO executions VALUES (?,?,?,?,?,?)",
                (key, example_id, side, repeat_idx, json.dumps(data), time.time()))
        return cur.rowcount == 1

    def count_executions(self) -> int:
        with self._lock:
            return self._db.execute("SELECT COUNT(*) FROM executions").fetchone()[0]

    def start_run(self, run_id: str, suite: str) -> None:
        with self._lock:
            self._db.execute("INSERT OR IGNORE INTO runs(run_id, suite, created_at) VALUES (?,?,?)",
                             (run_id, suite, time.time()))

    def put_verdict(self, run_id: str, verdict: dict) -> None:
        with self._lock:
            self._db.execute(
                "INSERT INTO verdicts VALUES (?,?,?,?) ON CONFLICT(run_id, example_id) "
                "DO UPDATE SET kind=excluded.kind, verdict_json=excluded.verdict_json",
                (run_id, verdict["example_id"], verdict["kind"], json.dumps(verdict)))

    def finish_run(self, run_id: str, report: dict) -> None:
        with self._lock:
            self._db.execute("UPDATE runs SET report_json=? WHERE run_id=?", (json.dumps(report), run_id))

    def verdicts(self, run_id: str) -> list[dict]:
        with self._lock:
            rows = self._db.execute("SELECT verdict_json FROM verdicts WHERE run_id=? ORDER BY example_id",
                                    (run_id,)).fetchall()
        return [json.loads(r[0]) for r in rows]
