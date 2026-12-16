# Architecture

## Engine pipeline

```
EnvSpec(old) ─▶ venv + lock ─▶ apisurface.py ─┐
                                              ├─▶ diff_surfaces ─▶ ApiChange[] (+ hints)
EnvSpec(new) ─▶ venv + lock ─▶ apisurface.py ─┘                         │
docs/*.md ─▶ extract ─▶ Example[] ─▶ SymbolResolver ─▶ SymbolGraph ───────┤
                                                                        ▼
                                            Ranker(examples, changes, graph, changelog)
                                                                        │ ranked order, budget
                                                                        ▼
                              Sandbox.run_code × repeats × {old,new}  (cached by execution key)
                                                                        ▼
                                                    classify ─▶ Verdict ─▶ RepairAgent ─▶ verifier
```

* **Environments** are content-addressed by `(python, requirements, paths)` and published atomically (built in `*.tmp`, then renamed). Each records a lock: interpreter version, `pip freeze`, and hashes of local source trees.
* **API surfaces** are produced by running `_target/apisurface.py` *inside* each environment. Objects are canonicalised to their shortest public path, and other paths become aliases.
* **Execution keys** are `sha256(env lock, example content, side, repeat index, sandbox limits)`. `INSERT OR IGNORE` makes writes idempotent: a worker that stored a result and crashed before reporting can be re-run without creating a second, different record.

### Verdicts

| verdict | rule (in order) |
|---|---|
| TIMEOUT | any run timed out |
| FLAKY | repeated runs within *one* release differ, so old/new differences prove nothing |
| ENV_FAILURE | old fails with ModuleNotFoundError/ImportError/PermissionError/…, and new fails the same way |
| FIXED / PREEXISTING_FAILURE | old fails; new passes / also fails |
| BROKEN | old passes, new raises |
| BEHAVIOR_CHANGE | both pass; printed output or top-level values differ |
| PASS | identical observable behaviour |

"Observable behaviour" means stdout plus the `repr` of every top-level expression statement, recorded REPL-style by the harness. Memory addresses and environment paths are normalised away.

## Job service reliability

| concern | mechanism | test |
|---|---|---|
| duplicate submissions | unique `execution_key` (request hash, or tenant-scoped `Idempotency-Key`); a race loses on the constraint and returns the winner | `submitIsIdempotent…`, `explicitIdempotencyKey…` |
| job created but never scheduled | job row and `JOB_READY` outbox event commit in one transaction | n/a (by construction) |
| relay crash mid-dispatch | at-least-once outbox; duplicate dispatch loses the `@Version` claim | n/a (by construction) |
| overload | fixed threads + bounded queue; `offer` fails fast and work stays in the outbox | n/a |
| worker crash | lease + heartbeat; `LeaseSweeper` turns expired leases into retryable failures | `expiredLeaseIsRecoveredByTheSweeper` |
| stale worker after recovery | completion/failure fenced on lease owner | same test (stale `succeed` returns false) |
| crash after saving results | verdict/repair rows unique on `(job, example)` and upserted | `crashAfterSavingResultsDoesNotDuplicateVerdicts` |
| transient failures | exponential backoff with full jitter, retry via delayed outbox event | `retryableFailuresAreRetriedWithBackoff` |
| poison jobs | non-retryable or exhausted → `DEAD_LETTERED` + dead-letter row; operator replay | `exhaustedRetries…`, `fatalErrorsSkipRetries` |
| human decisions | a reviewed repair is never overwritten by engine re-delivery | `DomainTest.humanReviewIsFinal…` |
| webhook spoofing/replay | HMAC-SHA256 over raw body, constant-time compare; delivery id = idempotency key | `githubReleaseWebhook…` |

### Worker protocol

The service starts `python -m specdrift worker`, writes one job as JSON on stdin and reads JSON lines:

```json
{"job_id": "…", "type": "stage",   "stage": "environments"}
{"job_id": "…", "type": "ranking", "order": ["combining.md#L7", "…"]}
{"job_id": "…", "type": "verdict", "verdict": {"example_id": "…", "kind": "BROKEN", "rank": 1, "…": "…"}}
{"job_id": "…", "type": "repair",  "repair": {"example_id": "…", "status": "PENDING_REVIEW", "attempts": ["…"]}}
{"job_id": "…", "type": "done",    "summary": {"examples": 18, "regressions": 9, "…": "…"}}
{"job_id": "…", "type": "report",  "api_changes": ["…"], "old_version": "1.0.0", "new_version": "2.0.0"}
{"job_id": "…", "type": "error",   "error": "…", "retryable": false}
```

Verdicts are persisted as they stream in, so a long scan's progress survives a crash.
