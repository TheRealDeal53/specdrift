"""OpenTelemetry tracing for checks: one trace per check, one span per sandbox phase.

The sandbox records when each phase of an execution started and ended (work-dir preparation,
interpreter startup, harness setup, importing the library, running the example), and this
module turns those timings into child spans, so a trace viewer such as Jaeger shows where a
check's wall time goes. Spans also go to a JSON-lines file for offline analysis.
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SpanExporter, SpanExportResult

PHASES = ("prepare_s", "startup_s", "harness_setup_s", "import_s", "run_s")


class JsonlExporter(SpanExporter):
    def __init__(self, path: Path):
        self.path, self.lock = Path(path), threading.Lock()

    def export(self, spans):
        with self.lock, self.path.open("a") as fh:
            for s in spans:
                fh.write(json.dumps({"name": s.name, "trace_id": f"{s.context.trace_id:032x}",
                                     "span_id": f"{s.context.span_id:016x}",
                                     "parent": f"{s.parent.span_id:016x}" if s.parent else None,
                                     "start": s.start_time, "end": s.end_time, "attrs": dict(s.attributes or {})}) + "\n")
        return SpanExportResult.SUCCESS


def setup(service: str, jsonl: Path | None = None, otlp_endpoint: str | None = None):
    provider = TracerProvider(resource=Resource.create({"service.name": service, "process.pid": os.getpid()}))
    if jsonl:
        provider.add_span_processor(BatchSpanProcessor(JsonlExporter(jsonl)))
    if otlp_endpoint:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint)))
    trace.set_tracer_provider(provider)
    return provider


def record_execution(tracer, res, label: str, end_ns: int | None = None) -> None:
    """Emit one span per sandbox phase of an ExecResult, laid end to end, under the current span."""
    t = res.timing or {}
    if not t:
        return
    end_ns = end_ns or time.time_ns()
    total = sum(t.get(p, 0.0) for p in PHASES)
    cursor = end_ns - int(total * 1e9)
    with tracer.start_as_current_span(f"execute {label}", start_time=cursor, end_on_exit=False) as ex:
        for p in PHASES:
            d = int(t.get(p, 0.0) * 1e9)
            s = tracer.start_span(p[:-2], start_time=cursor)
            s.end(end_time=cursor + d)
            cursor += d
        ex.set_attribute("status", res.status)
        ex.end(end_time=cursor)
