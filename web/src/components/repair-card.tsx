"use client";

import { useState } from "react";
import { api, type Repair } from "@/lib/api";
import { ago } from "@/lib/format";
import { useReviewer } from "@/lib/hooks";
import { RepairBadge } from "./badges";
import { Diff } from "./diff";
import { Button, ErrorNote } from "./ui";

const SOURCE: Record<string, string> = {
  rules: "API-diff rules",
  replay: "recorded candidate",
  llm: "Claude",
};

export function RepairCard({ repair, onChange, compact = false }: {
  repair: Repair;
  onChange: (r: Repair) => void;
  compact?: boolean;
}) {
  const [reviewer, setReviewer] = useReviewer();
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState<"APPROVE" | "REJECT" | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const accepted = repair.detail.accepted ?? null;
  const rejected = (repair.detail.attempts ?? []).filter((a) => !a.accepted);

  async function review(decision: "APPROVE" | "REJECT") {
    setBusy(decision);
    setError(null);
    try {
      onChange(await api.review(repair.id, decision, reviewer.trim(), comment.trim()));
    } catch (e) {
      setError(e as Error);
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="flex flex-col gap-3">
      {!compact && (
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="font-mono text-xs">{repair.exampleId}</span>
          <RepairBadge status={repair.status} />
        </div>
      )}
      {accepted ? (
        <>
          <p className="text-sm">
            {accepted.rationale.replace(/\.$/, "")}.{" "}
            <span className="text-muted">
              From {SOURCE[accepted.source] ?? accepted.source}; re-run on the new release with the same output as the old one and
              unchanged assertions.
            </span>
          </p>
          <Diff text={accepted.diff} />
        </>
      ) : (
        <p className="text-sm text-muted">
          No candidate passed verification, so there is nothing to approve. Fix this example by hand.
        </p>
      )}

      {rejected.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer text-xs text-muted hover:text-fg">
            {rejected.length} candidate{rejected.length === 1 ? "" : "s"} rejected by the verifier
          </summary>
          <div className="mt-2 flex flex-col gap-3">
            {rejected.map((a, i) => (
              <div key={i} className="rounded-md border border-border p-3">
                <p className="mb-1 text-xs">
                  <span className="font-medium">{SOURCE[a.source] ?? a.source}:</span> {a.rationale}
                </p>
                <ul className="mb-2 list-disc pl-5 text-xs text-red">
                  {a.reasons.map((r, j) => (
                    <li key={j}>{r}</li>
                  ))}
                </ul>
                {a.diff && <Diff text={a.diff} className="text-[11.5px]!" />}
              </div>
            ))}
          </div>
        </details>
      )}

      {repair.status === "PENDING_REVIEW" ? (
        <div className="flex flex-wrap items-center gap-2 border-t border-border pt-3">
          {!reviewer.trim() && (
            <input className="field h-8! w-36! py-1! text-xs!" placeholder="Your name" value={reviewer} onChange={(e) => setReviewer(e.target.value)} />
          )}
          <input
            className="field h-8! min-w-40 flex-1 py-1! text-xs!"
            placeholder="Comment (optional)"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
          />
          <Button size="sm" variant="danger" busy={busy === "REJECT"} disabled={!reviewer.trim() || !!busy} onClick={() => review("REJECT")}>
            Reject
          </Button>
          <Button size="sm" variant="primary" busy={busy === "APPROVE"} disabled={!reviewer.trim() || !!busy} onClick={() => review("APPROVE")}>
            Approve fix
          </Button>
        </div>
      ) : repair.reviewer ? (
        <p className="text-xs text-muted">
          {repair.status === "APPROVED" ? "Approved" : "Rejected"} by {repair.reviewer} {ago(repair.reviewedAt)}
          {repair.reviewComment ? ` · “${repair.reviewComment}”` : ""}
        </p>
      ) : null}
      <ErrorNote error={error} />
    </div>
  );
}
