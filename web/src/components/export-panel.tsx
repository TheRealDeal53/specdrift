"use client";

import { createTwoFilesPatch } from "diff";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, type PatchSet } from "@/lib/api";
import { usePolling } from "@/lib/hooks";
import { download, zip } from "@/lib/zip";
import { Diff } from "./diff";
import { Button, Card, Empty, ErrorNote, Skeleton } from "./ui";

function patchText(set: PatchSet) {
  return set.files
    .filter((f) => f.applied.length > 0)
    .map((f) => createTwoFilesPatch(`a/${f.path}`, `b/${f.path}`, f.original, f.patched, "", "", { context: 3 }))
    .join("");
}

/** Approved fixes applied to the docs: preview, download, or write back to the project. */
export function ExportPanel({ jobId, project, managed, approvedCount }: {
  jobId: string;
  project: string;
  managed: boolean;
  approvedCount: number;
}) {
  const router = useRouter();
  const set = usePolling(() => api.patchedDocs(jobId), null, `patch:${jobId}:${approvedCount}`);
  const [applying, setApplying] = useState(false);
  const [applied, setApplied] = useState<PatchSet | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [rerunning, setRerunning] = useState(false);

  if (set.error) return <ErrorNote error={set.error} />;
  if (!set.data) return <Skeleton className="h-40" />;
  const s = set.data;
  const changed = s.files.filter((f) => f.applied.length > 0);
  const skipped = s.files.flatMap((f) => f.skipped.map((k) => ({ ...k, path: f.path })));

  if (s.approved === 0) {
    return (
      <Card>
        <Empty title="No approved fixes yet">
          Approve fixes in the Fixes tab. Approved fixes show up here as a patch you can download or write back to the docs.
        </Empty>
      </Card>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <Card>
        <div className="flex flex-wrap items-center justify-between gap-4 p-4">
          <div className="text-sm">
            <div className="font-medium">
              {s.applied} of {s.approved} approved fix{s.approved === 1 ? "" : "es"} apply cleanly to {changed.length} file
              {changed.length === 1 ? "" : "s"}
            </div>
            <div className="text-muted">
              {skipped.length > 0 ? `${skipped.length} need manual attention (listed below).` : "Nothing needs manual attention."}
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button
              disabled={changed.length === 0}
              onClick={() => download(new Blob([patchText(s)], { type: "text/x-diff" }), `${project}-docs.patch`)}
            >
              Download .patch
            </Button>
            <Button
              disabled={changed.length === 0}
              onClick={() => download(zip(changed.map((f) => ({ path: f.path, content: f.patched }))), `${project}-fixed-docs.zip`)}
            >
              Download fixed files
            </Button>
            {managed && (
              <Button
                variant="primary"
                busy={applying}
                disabled={changed.length === 0 || !!applied}
                onClick={async () => {
                  if (!confirm(`Write ${s.applied} fix${s.applied === 1 ? "" : "es"} into ${changed.length} stored doc file(s) of ${project}?`)) return;
                  setApplying(true);
                  setError(null);
                  try {
                    setApplied(await api.applyRepairs(jobId));
                  } catch (e) {
                    setError(e as Error);
                  } finally {
                    setApplying(false);
                  }
                }}
              >
                {applied ? "Written to docs" : "Write to project docs"}
              </Button>
            )}
          </div>
        </div>
        {applied && (
          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border bg-green-soft px-4 py-3 text-sm text-green">
            <span>Updated {applied.files.filter((f) => f.applied.length).length} file(s). Scan again to confirm the docs now pass.</span>
            <Button
              size="sm"
              variant="primary"
              busy={rerunning}
              onClick={async () => {
                setRerunning(true);
                const job = await api.submit({ project, repair: true });
                router.push(`/scans/${job.id}`);
              }}
            >
              Scan again
            </Button>
          </div>
        )}
        <ErrorNote error={error} className="m-4 mt-0" />
      </Card>

      {skipped.length > 0 && (
        <Card title="Needs manual attention">
          <ul className="divide-y divide-border">
            {skipped.map((k) => (
              <li key={`${k.exampleId}-${k.reason}`} className="flex flex-wrap justify-between gap-2 px-4 py-2 text-sm">
                <span className="font-mono text-xs">{k.exampleId}</span>
                <span className="text-muted">{k.reason}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {changed.map((f) => (
        <Card key={f.path} title={<span className="font-mono text-xs">{f.path}</span>} actions={<span className="text-xs text-muted">{f.applied.length} fix{f.applied.length === 1 ? "" : "es"}</span>}>
          <div className="p-3">
            <Diff text={createTwoFilesPatch(f.path, f.path, f.original, f.patched, "", "", { context: 3 })} className="max-h-[32rem]" />
          </div>
        </Card>
      ))}
    </div>
  );
}
