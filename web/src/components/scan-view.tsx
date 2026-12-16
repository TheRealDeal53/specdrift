"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, isActive, STAGES, type ApiChange, type Job, type Repair } from "@/lib/api";
import { ago, plural, seconds } from "@/lib/format";
import { usePolling, useReviewer, useTitle } from "@/lib/hooks";
import { StateBadge } from "./badges";
import { ExportPanel } from "./export-panel";
import { RepairCard } from "./repair-card";
import { Button, Card, Empty, ErrorNote, PageHeader, Pill, Skeleton, Spinner, Stat, Tabs, TimeAgo, type Tone } from "./ui";
import { VerdictList } from "./verdict-list";

type Tab = "results" | "fixes" | "api" | "export";

const STAGE_ORDER = ["starting", "environments", "api_surface", "extract", "executing", "repairing"];

function Progress({ job, checked }: { job: Job; checked: number }) {
  const current = job.state === "RUNNING" ? (job.stage ?? "starting") : null;
  const idx = current ? STAGE_ORDER.indexOf(current) : -1;
  return (
    <Card>
      <div className="p-5">
        {job.state === "QUEUED" && (
          <p className="mb-4 flex items-center gap-2 text-sm"><Spinner /> Waiting for a free worker…</p>
        )}
        {job.state === "RETRY_WAIT" && (
          <div className="mb-4 text-sm">
            <p className="font-medium text-amber">
              Attempt {job.attempts} of {job.maxAttempts} failed; retrying {job.nextAttemptAt ? ago(job.nextAttemptAt).replace(" ago", "") : "soon"}.
            </p>
            {job.lastError && <pre className="code mt-2 max-h-40 whitespace-pre-wrap">{job.lastError}</pre>}
          </div>
        )}
        <ol className="flex flex-col gap-2">
          {STAGE_ORDER.map((s, i) => {
            const done = idx > i;
            const now = idx === i;
            return (
              <li key={s} className={`flex items-center gap-3 text-sm ${done ? "text-muted" : now ? "font-medium" : "text-muted/60"}`}>
                <span className="grid size-5 place-items-center">
                  {done ? <span className="text-green">✓</span> : now ? <Spinner className="text-accent" /> : <span className="size-1.5 rounded-full bg-border" />}
                </span>
                {STAGES[s]}
                {now && s === "environments" && <span className="text-xs font-normal text-muted">first run of a version pair can take a minute or two</span>}
                {s === "executing" && checked > 0 && <span className="text-xs font-normal text-muted">{plural(checked, "example")} checked</span>}
              </li>
            );
          })}
        </ol>
      </div>
    </Card>
  );
}

function ApiChanges({ changes }: { changes: ApiChange[] }) {
  if (!changes.length) return <Card><Empty title="No public API changes detected" /></Card>;
  const tone = (k: string): Tone => (/REMOV|DELET/.test(k) ? "red" : /ADD/.test(k) ? "green" : /DOC/.test(k) ? "gray" : "amber");
  return (
    <Card>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted">
            <th className="px-4 py-2 font-medium">Symbol</th>
            <th className="px-4 py-2 font-medium">Change</th>
            <th className="px-4 py-2 font-medium">Detail</th>
          </tr>
        </thead>
        <tbody>
          {changes.map((c, i) => (
            <tr key={i} className="border-b border-border last:border-0 align-top">
              <td className="px-4 py-2 font-mono text-xs">{c.symbol}</td>
              <td className="px-4 py-2"><Pill tone={tone(c.kind)}>{c.kind.toLowerCase().replace(/_/g, " ")}</Pill></td>
              <td className="px-4 py-2 text-muted">{c.detail}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

export function ScanView({ id }: { id: string }) {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("results");
  const [overrides, setOverrides] = useState<Map<number, Repair>>(new Map());
  const [busy, setBusy] = useState<"cancel" | "rerun" | "bulk" | null>(null);
  const [actionError, setActionError] = useState<Error | null>(null);
  const [reviewer] = useReviewer();

  const job = usePolling(() => api.job(id), (j) => (!j || isActive(j.state) ? 1500 : null), `job:${id}`);
  const state = job.data?.state;
  const live = !state || isActive(state);
  const verdicts = usePolling(() => api.verdicts(id), live ? 2500 : null, `verdicts:${id}:${state}`);
  const repairsQ = usePolling(() => api.repairs(id), live ? 4000 : null, `repairs:${id}:${state}`);
  useTitle(job.data ? `Scan of ${job.data.project}` : null);
  const project = usePolling(() => (job.data ? api.project(job.data.project) : Promise.reject()), null, `proj:${job.data?.project ?? ""}`);

  if (job.error && !job.data) {
    return (
      <>
        <PageHeader back={{ href: "/", label: "Projects" }} title="Scan" />
        <ErrorNote error={job.error} />
      </>
    );
  }
  if (!job.data) return <Skeleton className="h-40" />;

  const j = job.data;
  const repairs = (repairsQ.data ?? []).map((r) => overrides.get(r.id) ?? r);
  const onRepair = (r: Repair) => setOverrides((m) => new Map(m).set(r.id, r));
  const pending = repairs.filter((r) => r.status === "PENDING_REVIEW");
  const approved = repairs.filter((r) => r.status === "APPROVED").length;
  const s = j.summary;
  const passing = s?.by_kind?.PASS ?? 0;

  async function rerun() {
    setBusy("rerun");
    setActionError(null);
    try {
      const next = await api.submit({ project: j.project, ranker: j.ranker ?? undefined, repair: true, budgetSeconds: j.budgetSeconds ?? undefined });
      router.push(`/scans/${next.id}`);
    } catch (e) {
      setActionError(e as Error);
      setBusy(null);
    }
  }

  async function approveAll() {
    if (!reviewer.trim()) {
      setActionError(new Error("Enter your name under “Reviewing as” first."));
      return;
    }
    if (!confirm(`Approve all ${pending.length} verified fixes as ${reviewer}?`)) return;
    setBusy("bulk");
    setActionError(null);
    try {
      for (const r of pending) onRepair(await api.review(r.id, "APPROVE", reviewer.trim(), "bulk approval"));
    } catch (e) {
      setActionError(e as Error);
    } finally {
      setBusy(null);
    }
  }

  return (
    <>
      <PageHeader
        back={{ href: `/projects/${j.project}`, label: j.project }}
        title={
          <span className="flex flex-wrap items-center gap-3">
            Scan of {j.project}
            <StateBadge state={j.state} stage={j.stage} />
          </span>
        }
        subtitle={
          <span>
            {j.oldVersion && j.newVersion ? <span className="font-mono text-xs">{j.oldVersion} → {j.newVersion} · </span> : null}
            started <TimeAgo iso={j.createdAt} /> · order: {j.ranker ?? "hybrid"}
            {j.budgetSeconds ? ` · budget ${j.budgetSeconds}s` : ""}
            {j.attempts > 1 ? ` · attempt ${j.attempts}` : ""}
          </span>
        }
        actions={
          live ? (
            <Button
              variant="danger"
              busy={busy === "cancel"}
              onClick={async () => {
                setBusy("cancel");
                try {
                  await api.cancel(j.id);
                  job.reload();
                } catch (e) {
                  setActionError(e as Error);
                } finally {
                  setBusy(null);
                }
              }}
            >
              Cancel
            </Button>
          ) : (
            <Button onClick={rerun} busy={busy === "rerun"}>Scan again</Button>
          )
        }
      />
      <ErrorNote error={actionError} className="mb-4" />

      {live && <Progress job={j} checked={verdicts.data?.length ?? 0} />}

      {(j.state === "DEAD_LETTERED" || j.state === "CANCELLED") && (
        <Card className="mb-6">
          <div className="p-5">
            <p className={`text-sm font-medium ${j.state === "CANCELLED" ? "" : "text-red"}`}>
              {j.state === "CANCELLED" ? "This scan was cancelled." : `The scan failed after ${plural(j.attempts, "attempt")}.`}
            </p>
            {j.lastError && <pre className="code mt-3 max-h-72 whitespace-pre-wrap">{j.lastError}</pre>}
            {j.state === "DEAD_LETTERED" && (
              <p className="mt-3 text-sm text-muted">
                Common causes: a version that does not exist or has no wheels for the chosen Python, the wrong import name, or a
                missing extra package.{" "}
                <Link className="text-accent hover:underline" href={`/projects/${j.project}`}>Edit the project</Link> and scan again.
              </p>
            )}
          </div>
        </Card>
      )}

      {s && (
        <div className="mb-6 grid grid-cols-2 gap-3 md:grid-cols-5">
          <Stat label="Examples" value={s.examples} sub={s.executed < s.examples ? `${s.executed} run within budget` : "all run"} />
          <Stat label="Regressions" value={s.regressions} tone={s.regressions ? "red" : "green"} sub={s.regressions ? "broke or changed" : "nothing broke"} />
          <Stat label="Fixes to review" value={pending.length} tone={pending.length ? "accent" : undefined} sub={`${approved} approved`} />
          <Stat label="Passing" value={passing} sub="same on both releases" />
          <Stat label="Took" value={seconds(s.wall_seconds)} sub={`${seconds(s.execution_seconds)} executing`} />
        </div>
      )}

      {(verdicts.data?.length || !live) && j.state !== "CANCELLED" && j.state !== "DEAD_LETTERED" ? (
        <>
          <Tabs<Tab>
            value={tab}
            onChange={setTab}
            tabs={[
              { id: "results", label: "Results", count: verdicts.data?.length },
              { id: "fixes", label: "Fixes", count: pending.length || undefined },
              { id: "api", label: "API changes", count: j.apiChanges?.length },
              { id: "export", label: "Export", count: approved || undefined },
            ]}
          />
          <div className="mt-4">
            {tab === "results" &&
              (verdicts.data ? <VerdictList verdicts={verdicts.data} repairs={repairs} onRepair={onRepair} /> : <Skeleton className="h-40" />)}
            {tab === "fixes" && (
              <div className="flex flex-col gap-3">
                {pending.length > 1 && (
                  <div className="flex items-center justify-between rounded-lg border border-border bg-panel px-4 py-3 text-sm">
                    <span>
                      {pending.length} verified fixes are waiting. Each one re-ran on the new release and reproduced the old output.
                    </span>
                    <Button size="sm" onClick={approveAll} busy={busy === "bulk"}>Approve all</Button>
                  </div>
                )}
                {repairs.length === 0 ? (
                  <Card>
                    <Empty title={live ? "No fixes yet" : "No fixes proposed"}>
                      {live ? "Fixes are proposed after all examples have run." : "Fixes are proposed for broken examples when “Propose fixes” is on."}
                    </Empty>
                  </Card>
                ) : (
                  [...repairs]
                    .sort((a, b) => Number(b.status === "PENDING_REVIEW") - Number(a.status === "PENDING_REVIEW"))
                    .map((r) => (
                      <Card key={r.id}>
                        <div className="p-4">
                          <RepairCard repair={r} onChange={onRepair} />
                        </div>
                      </Card>
                    ))
                )}
              </div>
            )}
            {tab === "api" && <ApiChanges changes={j.apiChanges ?? []} />}
            {tab === "export" &&
              (j.state === "SUCCEEDED" ? (
                <ExportPanel jobId={j.id} project={j.project} managed={project.data?.project.managed ?? false} approvedCount={approved} />
              ) : (
                <Card><Empty title="Available when the scan finishes" /></Card>
              ))}
          </div>
        </>
      ) : null}
    </>
  );
}
