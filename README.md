# SpecDrift

**Find the documentation examples a library release breaks, prove it, and propose repairs that are verified, not just plausible.**

**Try it:** <https://specdrift-nine.vercel.app>: check your own code against the measured numpy 2, pandas 3 and networkx 3 API changes, or browse all 3,515 results. The site's source is in [`site/`](site/) and deploys on every push to `main`.

A library upgrade can break documentation and *silently* change output. Running every example on every release wastes compute, and an AI repair can run cleanly while changing what the example means. SpecDrift:

1. **diffs the API** of the old and new release (renames, keyword renames, removals, docstring changes);
2. **resolves which examples touch what** with a static symbol graph (imports, aliases, attribute chains, light type propagation);
3. **ranks examples** so likely regressions run first (exact-symbol, BM25, dense, RRF hybrid), under an optional time budget;
4. **executes each example in pinned old/new environments** inside a sandbox, repeating runs to separate **regressions** from **flakes** and **environment failures**;
5. **proposes repairs** (rules from the API diff, recorded/LLM candidates) and accepts one only if every `assert` is unchanged, it runs on the new release, and it reproduces the old release's output. A human still approves.

```
GitHub release webhook ─▶ Spring Boot job service ─▶ outbox ─▶ bounded worker pool
                                    │                                 │  JSON-lines protocol
                                    ▼                                 ▼
                      PostgreSQL/H2: jobs, verdicts,      Python engine: API diff ▸ symbol graph ▸ ranking
                      repairs, outbox, dead letters        ▸ sandboxed old/new runs ▸ verdicts ▸ verifier
                                    │
                                    ▼
              Next.js web app: projects, live scans, review, export fixed docs
```

The repair agent is an optional proposer. It is never the source of truth: the verifier is.

## Measured on real libraries

Every docstring example in three libraries was run against their last major releases. That is 3,515 upstream examples and 19,364 statements, with no hand-picked cases. Full method and caveats: [eval/RESULTS.md](eval/RESULTS.md). The [results explorer](https://specdrift-nine.vercel.app/explore/) lets you browse every example with its code, both releases' output and every repair diff. Its data files are `eval/evidence/*.json`, built by `eval/build_evidence.py` from the scan reports.

| | networkx 2.8.8→3.0 | numpy 1.26→2.0 | pandas 2.3→3.0 |
|---|---|---|---|
| examples | 597 | 1,062 | 1,856 |
| crashes on new release | 13 | 45 | 13 |
| real output changes | 1 | 14 | 304 |
| formatting-only changes (kept separate) | 0 | 194 | 3 |
| flaky | 0 | 60 | 0 |
| verified repairs | 3 | 12 | 0 |
| cold scan, 8 workers | 190 s | 240 s | 400 s |

- **Precision:** a seeded sample of 40 regressions was audited, and all 40 were genuine. The audit was done by Claude, not by an independent reviewer.
- **Prioritization:** across held-out libraries, the severity-weighted symbol ranker finds 90% of crashing examples after 34% of executions, against 87% for random order.
- **Repairs:** 15 of 71 crashes received a verified repair, and all 15 diffs were checked by hand.

## What it finds (bundled fixture, offline)

`fixtures/libs/tabula-{1.0,2.0}` is a tiny library whose 2.0 release renames `load_csv → read_csv`, renames `sort(by, reverse) → sort(key, descending)`, removes `Table.append` in favour of `concat`, and stops rounding in `mean`. Its docs hold 18 examples.

```
$ specdrift scan --config suites/tabula.toml
[BRK] #1   combining.md#L7         ran on old release, fails on new: AttributeError at line 4: 'Table' object has no attribute 'append'
[BRK] #2   getting-started.md#L66  ran on old release, fails on new: TypeError at line 4: Table.sort() got an unexpected keyword argument 'by'
...
[CHG] #9   statistics.md#L15       runs on both releases but printed 'average score: 84.33' became 'average score: 84.33333333333333'
[ENV] #16  statistics.md#L54       fails on both releases for environmental reasons: ModuleNotFoundError: No module named 'matplotlib'
[FLK] #18  statistics.md#L34       output varies between identical runs on the old release (...)
      repair combining.md#L7: PENDING_REVIEW (accepted from: replay, 3 candidate(s))
      repair getting-started.md#L66: PENDING_REVIEW (accepted from: rules, 1 candidate(s))
...
18/18 examples executed in 2.3s; 9 regressions; 7 verified repairs pending review
```

Every verdict matches the hand-reviewed labels in `fixtures/labels/tabula.json` (checked by tests).

**The append → concat trap.** This mirrors pandas' `DataFrame.append` removal. For `combining.md#L7` the verifier sees three candidates:

| candidate | outcome |
|---|---|
| switch to `concat` and change `assert t.index == [0, 1, 2]` to `[0, 1, 0]` | rejected: *assertion rewritten* (never executed) |
| `tabula.concat([t, Table.from_records([row])])` | rejected: runs, but `AssertionError`, because it loses `ignore_index` semantics |
| `tabula.concat([...], ignore_index=True)` | **accepted**: assertions unchanged, output identical to the old release |

### Ranking benchmark

`specdrift bench` executes everything once (the oracle), then replays the measured per-example cost in each ranker's order under fixed time budgets. Relevance is the *actual* verdict, not retrieval similarity.

| ranker | NDCG@10 | recall @ 25% time | recall @ 50% time | time to 100% recall |
|---|---|---|---|---|
| random (mean of 50 seeds) | 0.520 | 0.22 | 0.47 | 95% |
| exact-symbol | **1.000** | 0.44 | **0.89** | **53%** |
| bm25 | 0.845 | 0.44 | 0.67 | 75% |
| dense (hashing n-gram) | 0.767 | 0.44 | 0.67 | 90% |
| hybrid (RRF) | 0.926 | 0.44 | 0.78 | 75% |

On this suite the dependency-only ranker wins, and hybrid fusion does **not** beat it. The two behaviour-change regressions are reachable through docstring-change signals the symbol graph already uses. This is one 18-example suite, so it is not evidence either way about larger corpora. That evaluation is the open question below. Raw output is in `bench/results/`.

## Quick start

Requirements: Python 3.12, JDK 21+, Node 22.

```bash
python3.12 -m venv engine/.venv && engine/.venv/bin/pip install -e "engine[dev]"
```

```bash
engine/.venv/bin/specdrift scan --config suites/tabula.toml --out report.json
```

Other engine commands: `specdrift diff`, `specdrift rank --ranker bm25`, `specdrift bench --out bench/results`, `specdrift scan --budget 1.0 --ranker hybrid`, `specdrift scan --fail-on-regression` (CI gate).

Full stack (job service on :8080, web app on :3000):

```bash
cd service && ./mvnw spring-boot:run
```

```bash
cd web && npm install && npm run dev
```

Then open http://localhost:3000, or use the API:

```bash
curl -s localhost:8080/api/jobs -H 'Content-Type: application/json' -d '{"project":"tabula"}'
```

## Using the web app

1. **New project.** Type a PyPI package name. The release pickers fill from PyPI, defaulting to the latest release and the newest release of the previous major line. Choose a Python for each side from the interpreters found on the server. Then drop a docs folder, pick `.md`/`.py` files, or paste Markdown. Fenced `python` blocks and `>>>` sessions become tests.
2. **Run scan.** The scan page shows each stage live: installing both releases, diffing the API, running examples, proposing repairs. The first scan of a version pair spends most of its time in `pip install`; later scans reuse the cached environments.
3. **Review.** **Results** lists what broke first. Expand a row to see the example with the failing line marked, old vs new output, and the proposed fix. **Fixes** shows every verified candidate and the ones the verifier rejected, with reasons. Approve or reject under your name.
4. **Export.** Approved fixes are applied to the exact fenced block they came from, but only if that block still contains the code that was scanned. Download a `.patch`, download the fixed files as a zip, or write them back to the project's stored docs and scan again.

Failed scans (for example a release that does not exist, or one with no wheels for the chosen Python) show pip's error. They are not retried when retrying cannot help.

A measured run on a real library, from this repository's own session (networkx 2.8.8 → 3.7, five examples, two of them calling `to_numpy_matrix` / `from_numpy_matrix`, which 3.0 removed):

| step | result |
|---|---|
| first scan (cold environments) | 12.9 s; 2 broken, 3 pass |
| repairs | `to_numpy_matrix → to_numpy_array`, `from_numpy_matrix → from_numpy_array`, both from the API diff (an existing function in the same module accepts every call the removed one did), both re-run and verified |
| approve, write to docs, scan again | 1.5 s; 0 regressions, 5 pass |

### Tests

```bash
cd engine && .venv/bin/python -m pytest -q        # 37 tests: static units + real-venv end-to-end
```

```bash
cd service && ./mvnw test                         # 28 tests: domain, job flow, projects, patch export, real engine
```

```bash
cd web && npm run lint && npm run build
```

### Real libraries

A suite is a TOML file; `requirements` pins pip packages per side and `python` picks the interpreter, so old releases that need an older Python work too:

```toml
[suite]
name = "pandas 1.5 -> 2.2"
library = "pandas"
docs = ["docs/pandas-examples"]

[old]
python = "python3.9"
requirements = ["pandas==1.5.3"]

[new]
python = "python3.12"
requirements = ["pandas==2.2.3"]
```

Set `[repair] llm = true` to add Claude as a repair proposer (`pip install "engine[llm]"`, then `ant auth login` or set `ANTHROPIC_API_KEY`). It runs a bounded manual tool-use loop over typed tools (`list_api_changes`, `get_signature`, `search_examples`, `propose_patch`), and `propose_patch` returns the verifier's verdict to the model.

## Components

| Path | What | Key ideas |
|---|---|---|
| `engine/specdrift/symbols.py` | AST symbol resolver and example↔symbol graph | aliases, `from x import y as z`, return-annotation type propagation, canonical public paths |
| `engine/specdrift/apidiff.py` | API surface diff | rename detection by signature/doc/name similarity; keyword-rename hints |
| `engine/specdrift/_target/` | scripts run *inside* target envs (Py ≥3.8) | API-surface dump; REPL-style harness recording top-level values |
| `engine/specdrift/sandbox.py` | isolated execution | scrubbed env, rlimits, process-group kill on timeout, socket guard, audit log; `docker` backend |
| `engine/specdrift/verdict.py` | old/new/repeat → verdict | flake check *before* cross-release comparison; env vs pre-existing failures; scalar-repr/float-noise differences classed as cosmetic |
| `engine/specdrift/ranking/` | random, exact-symbol (severity-weighted), BM25, dense, RRF, logistic LTR | dense defaults to a dependency-free hashing encoder; `dense-st` uses sentence-transformers |
| `engine/specdrift/repair/` | rules, replay, Claude proposers + verifier | assertions compared as ASTs; behaviour must match the old release |
| `engine/specdrift/store.py` | SQLite evidence store | content-addressed execution keys → idempotent, cacheable runs |
| `service/` | Spring Boot 4 job service | state machine, idempotency keys, transactional outbox, bounded pool, leases + sweeper, retries with jitter, DLQ + replay, GitHub webhook HMAC, quotas |
| `service/…/project/` | projects, runtimes, patch export | strict allow-list validation before anything reaches pip or the suite file; docs swapped atomically; scan inputs fingerprinted into the idempotency key; fixes applied only to unchanged blocks |
| `web/` | Next.js 16 (App Router) + Tailwind UI | PyPI version lookup, folder drag-and-drop, live scan progress, review, `.patch`/zip export, write-back |

See [docs/architecture.md](docs/architecture.md) for the reliability design and [docs/security.md](docs/security.md) for the sandbox threat model.

## Scope: what is and isn't built

Built and tested: everything in the table above.

Not built yet (planned extensions from the project plan):
- Multi-tenant auth (OAuth/RBAC). Tenants are a field and quotas are enforced per tenant, but the API and web app are unauthenticated. The reviewer name is self-declared. Run it only on a trusted network.
- A GitHub App installation flow. The webhook receiver exists; posting review comments back to GitHub does not.
- MCP server exposure of the repair tools, plus a cross-encoder reranker.
- pgvector storage for embeddings.
- AWS/Terraform deployment.
- A Tree-sitter front end for non-Python docs (`ast` is used for Python).
- The LLM repair proposer has never been run against the API (no credentials here), so it has no measured acceptance rate or cost.
- The repair rules were improved while looking at the real-library crashes, so the 15/71 repair rate is a development-set figure.
- The Docker sandbox backend, `docker-compose.yml` and the Dockerfiles (including `docker/web.Dockerfile`) are written but were not exercised in this environment.

Existing API-diff tools (e.g. Griffe) and `doctest` are baselines, not claims of novelty. The evaluation question is how many verified regressions you find per unit of execution time, without accepting incorrect repairs.

## Extensions: retrieval, agents and infrastructure

All measured; numbers and how to reproduce them are in `eval/results/TIER_RESULTS.md`.

| Piece | Where | Reproduce |
|---|---|---|
| Cross-encoder reranker, full fine-tune and LoRA | `eval/retrieval/rerank.py` | `engine/.venv/bin/python eval/retrieval/rerank.py` |
| pgvector / OpenSearch / Qdrant comparison | `eval/retrieval/stores.py` | needs Postgres+pgvector on :55432, OpenSearch on :9200 |
| Redis-cached retrieval | `engine/specdrift/retrieval.py` | `eval/retrieval/cache_bench.py` (Redis on :56379) |
| MCP server (4 tools) | `engine/specdrift/mcp_server.py` | `eval/retrieval/mcp_check.py` |
| Local-model repair agent (Ollama + LangChain, retries, model and text fallbacks) | `engine/specdrift/repair/local_llm.py` | `eval/agent_run.py` |
| Tree-sitter parse fallback for broken snippets | `engine/specdrift/tsresolve.py` | `eval/treesitter_eval.py` |
| Kafka work queue, idempotent consumers, OpenTelemetry spans | `engine/specdrift/kqueue.py`, `tracing.py` | `python -m specdrift.kqueue enqueue … / work …`; `eval/otel_analyze.py` |
| Go verification worker | `worker-go/` | `go build`; reads `specdrift.jobs`, writes `specdrift.executions` |
| Kubernetes deployment + lag-based autoscaler | `deploy/k8s/worker.yaml`, `deploy/autoscaler.py` | kind cluster; `eval/k8s_analyze.py` |
| Airflow backfill over release history | `airflow/dags/specdrift_backfill.py` | `AIRFLOW_HOME=airflow airflow dags test specdrift_release_backfill` |

Not built: AWS deployment, gRPC, vLLM (does not run on macOS; the local model is served by Ollama instead), and a Claude API run of the repair agent (code in `repair/llm.py`, never run).
