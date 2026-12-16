# Tier 1/2 measured results (2026-12-14)

Retrieval, 38 queries from real crash messages (eval/retrieval/):
- Fine-tuned cross-encoder over the BM25+embedding hybrid: NDCG@10 0.83 -> 0.92; over BM25 alone: 0.91 -> 0.92, Recall@10 0.95 -> 0.97 (leave-one-library-out; about 0.01 run-to-run noise). +270 ms p50 per query (50 candidates).
- LoRA: 98% of full fine-tune NDCG@10, training 74K of 22.7M weights (0.3%).
- Backends, NDCG@10 / p50: pgvector hybrid 0.61 / 10 ms, OpenSearch BM25+kNN 0.76 / 31 ms, Qdrant dense 0.62 / <1 ms.
- Redis cache: p95 355 ms -> 0.27 ms on repeat lookups (180 lookups).
- MCP server: 4 tools, verified with a real stdio MCP client (eval/retrieval/mcp_check.log).
Tree-sitter fallback: 3,028 cut-off snippets, symbols from intact lines recovered 100% vs 0.6% for the old text fallback; 100% agreement with ast on intact code; 0.07 ms vs 0.07 ms per example.
Kafka: at-least-once + Redis SET NX idempotency; injected duplicates all skipped, 240/240 jobs done once.
Kubernetes (kind, Go workers, lag-based autoscaler): 1 -> 8 pods in ~20 s, 600 checks drained in ~175 s, back to 1; verdicts match the Python scan on 592/600 (rest: Linux vs macOS flaky/formatting); p95 queue wait 138 s (single 600-job burst).
Go vs Python worker (4 each, numpy): same throughput (~160-166 s per 240 checks); worker memory ~15 MB vs ~57-61 MB.
Local-model agent (qwen2.5 7B via Ollama + LangChain, coder-1.5B fallback): 56 crashes the rules missed; 10 passed the verifier, 7 correct on review (3 wrong: invented warning filter, rewritten example, hard-coded answers); text fallback rescued 16 of 28 runs with no usable tool call; $0 (eval/results/agent.json).
OpenTelemetry (240 checks, 6,960 spans): 76% of check wall time is environment setup (49% library import, 24% interpreter startup), 3.7% running the example (eval/results/otel.json).
Airflow (3.4.1, mapped tasks): backfilled networkx 3.0->3.1->3.2.1->3.3, 1,879 examples in ~15 min, 5 regressions (eval/backfill/summary.json).
Not built: gRPC, AWS (skipped by choice), vLLM (macOS; Ollama used instead), Claude API agent run.
