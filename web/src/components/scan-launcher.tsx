"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api } from "@/lib/api";
import { Button, ErrorNote } from "./ui";

const RANKERS = [
  ["hybrid", "Hybrid (recommended)", "Lexical + semantic + changed-API signals, fused."],
  ["exact-symbol", "Changed API first", "Examples that call changed or removed functions first."],
  ["bm25", "Keyword match", "BM25 over the changelog and API diff."],
  ["dense", "Semantic match", "Embedding similarity to the changes."],
  ["random", "Random", "Baseline order."],
] as const;

/** Start a scan of a project; navigates to the live scan page. */
export function ScanLauncher({ project }: { project: string }) {
  const router = useRouter();
  const [ranker, setRanker] = useState("hybrid");
  const [budget, setBudget] = useState("");
  const [repair, setRepair] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  async function run() {
    setBusy(true);
    setError(null);
    try {
      const job = await api.submit({
        project,
        ranker,
        repair,
        budgetSeconds: budget ? Number(budget) : undefined,
      });
      router.push(`/scans/${job.id}`);
    } catch (e) {
      setError(e as Error);
      setBusy(false);
    }
  }

  return (
    <div className="rounded-lg border border-border bg-panel p-4">
      <div className="flex flex-wrap items-end gap-3">
        <label className="min-w-52 flex-1">
          <span className="label">Run order</span>
          <select className="field" value={ranker} onChange={(e) => setRanker(e.target.value)}>
            {RANKERS.map(([id, label]) => (
              <option key={id} value={id}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="w-40">
          <span className="label">Time budget</span>
          <select className="field" value={budget} onChange={(e) => setBudget(e.target.value)}>
            <option value="">Run everything</option>
            <option value="10">10 seconds</option>
            <option value="30">30 seconds</option>
            <option value="60">1 minute</option>
            <option value="300">5 minutes</option>
          </select>
        </label>
        <label className="flex h-9 items-center gap-2 text-sm">
          <input type="checkbox" checked={repair} onChange={(e) => setRepair(e.target.checked)} />
          Propose fixes
        </label>
        <Button variant="primary" onClick={run} busy={busy} className="ml-auto">
          Run scan
        </Button>
      </div>
      <p className="hint mt-2">
        {RANKERS.find((r) => r[0] === ranker)?.[2]} With a time budget, the most likely breakages run first and the rest are
        marked “Not run”.
      </p>
      <ErrorNote error={error} className="mt-3" />
    </div>
  );
}
