"use client";

import { useMemo, useState } from "react";
import { ATTENTION, KIND_INFO, KIND_ORDER, type ExecResult, type Repair, type Verdict, type VerdictKind } from "@/lib/api";
import { capitalize, seconds, splitExampleId } from "@/lib/format";
import { KIND_TONE, KindBadge, RepairBadge } from "./badges";
import { CodeBlock } from "./diff";
import { RepairCard } from "./repair-card";
import { Empty } from "./ui";

function Outcome({ title, runs }: { title: string; runs: ExecResult[] }) {
  const r = runs[0];
  if (!r) return <div className="text-xs text-muted">{title}: not run</div>;
  const varies = new Set(runs.map((x) => JSON.stringify([x.stdout, x.observations, x.exc_type]))).size > 1;
  const total = runs.reduce((s, x) => s + x.duration_s, 0);
  return (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2 text-xs">
        <span className="font-medium">{title}</span>
        <span className="text-muted">
          {r.status.toLowerCase()} · {seconds(total)} over {runs.length} run{runs.length === 1 ? "" : "s"}
          {r.cached ? " · cached" : ""}
        </span>
      </div>
      {r.exc_type && (
        <pre className="code mb-2 border-red/30! bg-red-soft! whitespace-pre-wrap! text-red">
          {r.exc_type}
          {r.exc_line ? ` (line ${r.exc_line})` : ""}: {r.exc_message}
        </pre>
      )}
      {r.stdout && <pre className="code mb-2 max-h-48">{r.stdout}</pre>}
      {r.observations.length > 0 && (
        <pre className="code mb-2 max-h-48">{r.observations.map(([line, v]) => `line ${line} → ${v}`).join("\n")}</pre>
      )}
      {!r.exc_type && !r.stdout && r.observations.length === 0 && <p className="text-xs text-muted">No output.</p>}
      {varies && <p className="text-xs text-amber">Repeated runs on this release disagreed.</p>}
    </div>
  );
}

function VerdictBody({ v, repair, onRepair }: { v: Verdict; repair?: Repair; onRepair: (r: Repair) => void }) {
  const d = v.detail;
  const failing = d.new?.[0]?.exc_line ?? null;
  return (
    <div className="flex flex-col gap-4 border-t border-border bg-panel-2/50 px-4 py-4">
      <p className="text-sm">
        {capitalize(v.reason)}
        {d.doc_mismatch && <span className="text-amber"> The documented output already disagreed with the old release.</span>}
      </p>
      {d.matched_symbols && d.matched_symbols.length > 0 && (
        <p className="text-xs text-muted">
          Uses changed API: <code className="font-mono text-fg">{d.matched_symbols.join(", ")}</code>
        </p>
      )}
      {d.example?.code && (
        <div>
          <div className="mb-1.5 text-xs font-medium">Example</div>
          <CodeBlock code={d.example.code} highlight={v.kind === "BROKEN" ? failing : null} />
        </div>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        <Outcome title="Old release" runs={d.old ?? []} />
        <Outcome title="New release" runs={d.new ?? []} />
      </div>
      {repair && (
        <div className="rounded-lg border border-border bg-panel p-4">
          <div className="mb-3 flex items-center gap-2 text-sm font-medium">
            Proposed fix <RepairBadge status={repair.status} />
          </div>
          <RepairCard repair={repair} onChange={onRepair} compact />
        </div>
      )}
    </div>
  );
}

type Filter = "attention" | "all" | VerdictKind;

export function VerdictList({ verdicts, repairs, onRepair }: {
  verdicts: Verdict[];
  repairs: Repair[];
  onRepair: (r: Repair) => void;
}) {
  const counts = useMemo(() => {
    const c: Partial<Record<VerdictKind, number>> = {};
    for (const v of verdicts) c[v.kind] = (c[v.kind] ?? 0) + 1;
    return c;
  }, [verdicts]);
  const attention = verdicts.filter((v) => ATTENTION.includes(v.kind)).length;
  const [chosen, setChosen] = useState<Filter | null>(null);
  const filter: Filter = chosen ?? (attention > 0 ? "attention" : "all");
  const [open, setOpen] = useState<Set<string>>(new Set());
  const [query, setQuery] = useState("");
  const repairBy = useMemo(() => new Map(repairs.map((r) => [r.exampleId, r])), [repairs]);

  const shown = verdicts
    .filter((v) => (filter === "all" ? true : filter === "attention" ? ATTENTION.includes(v.kind) : v.kind === filter))
    .filter((v) => !query || `${v.exampleId} ${v.detail.example?.heading ?? ""} ${v.reason}`.toLowerCase().includes(query.toLowerCase()))
    .sort((a, b) => KIND_ORDER.indexOf(a.kind) - KIND_ORDER.indexOf(b.kind) || (a.rank ?? 1e9) - (b.rank ?? 1e9));

  const chip = (id: Filter, label: string, n: number, tone?: string) => (
    <button
      key={id}
      onClick={() => setChosen(id)}
      className={`rounded-full border px-2.5 py-1 text-xs transition ${
        filter === id ? "border-accent bg-accent-soft text-accent" : "border-border text-muted hover:text-fg"
      }`}
    >
      {label} <span className={`tabular-nums ${filter === id ? "" : tone ?? ""}`}>{n}</span>
    </button>
  );

  const toggle = (id: string) =>
    setOpen((s) => {
      const n = new Set(s);
      if (n.has(id)) n.delete(id);
      else n.add(id);
      return n;
    });

  return (
    <div>
      <div className="mb-3 flex flex-wrap items-center gap-2">
        {chip("attention", "Needs attention", attention)}
        {chip("all", "All", verdicts.length)}
        {KIND_ORDER.filter((k) => counts[k]).map((k) =>
          chip(k, KIND_INFO[k].label, counts[k]!, KIND_TONE[k] === "red" ? "text-red" : KIND_TONE[k] === "amber" ? "text-amber" : ""),
        )}
        <input className="field h-8! py-1! text-xs! sm:ml-auto sm:w-56!" placeholder="Filter by file or text" value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>
      <div className="overflow-hidden rounded-lg border border-border bg-panel">
        {shown.length === 0 ? (
          <Empty title={filter === "attention" ? "Nothing needs attention" : "No examples match"}>
            {filter === "attention" ? "Every example behaves the same on both releases." : undefined}
          </Empty>
        ) : (
          shown.map((v) => {
            const [file, line] = splitExampleId(v.exampleId);
            const repair = repairBy.get(v.exampleId);
            const isOpen = open.has(v.exampleId);
            return (
              <div key={v.id} className="border-b border-border last:border-0">
                <button
                  onClick={() => toggle(v.exampleId)}
                  aria-expanded={isOpen}
                  className="flex w-full items-center gap-3 px-4 py-2.5 text-left hover:bg-panel-2"
                >
                  <span className="w-3 text-xs text-muted">{isOpen ? "▾" : "▸"}</span>
                  <span className="shrink-0 sm:w-28">
                    <KindBadge kind={v.kind} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm">
                      <span className="font-mono text-xs">{file}</span>
                      {line && <span className="font-mono text-xs text-muted">:{line}</span>}
                      {v.detail.example?.heading && <span className="ml-2 text-muted">{v.detail.example.heading}</span>}
                    </span>
                    {v.kind !== "PASS" && <span className="block truncate text-xs text-muted">{capitalize(v.reason)}</span>}
                  </span>
                  {repair && (
                    <span className="hidden shrink-0 sm:inline">
                      <RepairBadge status={repair.status} />
                    </span>
                  )}
                </button>
                {isOpen && <VerdictBody v={v} repair={repair} onRepair={onRepair} />}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
