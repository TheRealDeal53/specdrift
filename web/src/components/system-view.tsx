"use client";

import Link from "next/link";
import { useState } from "react";
import { api } from "@/lib/api";
import { ago } from "@/lib/format";
import { usePolling } from "@/lib/hooks";
import { Button, Card, Empty, ErrorNote, PageHeader, Stat } from "./ui";

export function SystemView() {
  const workers = usePolling(() => api.workers(), 3000, "sys-workers");
  const runtimes = usePolling(() => api.runtimes(), null, "sys-runtimes");
  const dead = usePolling(() => api.deadLetters(), 10000, "sys-dead");
  const [replaying, setReplaying] = useState<number | null>(null);
  const [error, setError] = useState<Error | null>(null);

  return (
    <>
      <PageHeader title="System" subtitle="Worker pool, Python interpreters and scans that ran out of retries." />
      <ErrorNote error={workers.error ?? error} className="mb-4" />
      <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Running" value={workers.data ? `${workers.data.active}/${workers.data.threads}` : "–"} />
        <Stat label="Queued in memory" value={workers.data ? `${workers.data.queued}/${workers.data.capacity}` : "–"} />
        <Stat label="Python interpreters" value={runtimes.data?.length ?? "–"} sub={runtimes.data?.map((r) => r.version).join(", ")} />
        <Stat label="Failed scans" value={dead.data?.length ?? "–"} tone={dead.data?.length ? "red" : undefined} />
      </div>
      <Card title="Failed scans (dead-letter queue)">
        {dead.data && dead.data.length > 0 ? (
          <ul className="divide-y divide-border">
            {dead.data.map((d) => (
              <li key={d.id} className="flex flex-wrap items-start justify-between gap-3 px-4 py-3">
                <div className="min-w-0 flex-1">
                  <Link href={`/scans/${d.jobId}`} className="font-mono text-xs hover:text-accent">{d.jobId}</Link>
                  <p className="mt-1 line-clamp-2 text-sm text-muted">{d.reason}</p>
                  <p className="mt-1 text-xs text-muted">{d.attempts} attempts · {ago(d.createdAt)}</p>
                </div>
                <Button
                  size="sm"
                  busy={replaying === d.id}
                  onClick={async () => {
                    setReplaying(d.id);
                    setError(null);
                    try {
                      await api.replay(d.id);
                      dead.reload();
                    } catch (e) {
                      setError(e as Error);
                    } finally {
                      setReplaying(null);
                    }
                  }}
                >
                  Retry
                </Button>
              </li>
            ))}
          </ul>
        ) : (
          <Empty title="No failed scans">Scans that fail permanently, or exhaust their retries, land here.</Empty>
        )}
      </Card>
    </>
  );
}
