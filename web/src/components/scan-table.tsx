"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import type { Job } from "@/lib/api";
import { seconds } from "@/lib/format";
import { StateBadge } from "./badges";
import { TimeAgo } from "./ui";

export function ScanTable({ jobs, showProject = true }: { jobs: Job[]; showProject?: boolean }) {
  const router = useRouter();
  return (
    <div className="overflow-x-auto">
      <table className="w-full whitespace-nowrap text-sm">
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted">
            {showProject && <th className="px-4 py-2 font-medium">Project</th>}
            <th className="px-4 py-2 font-medium">Releases</th>
            <th className="px-4 py-2 font-medium">Status</th>
            <th className="px-4 py-2 text-right font-medium">Examples</th>
            <th className="px-4 py-2 text-right font-medium">Regressions</th>
            <th className="px-4 py-2 text-right font-medium">To review</th>
            <th className="px-4 py-2 text-right font-medium">Took</th>
            <th className="px-4 py-2 text-right font-medium">Started</th>
          </tr>
        </thead>
        <tbody>
          {jobs.map((j) => (
            <tr
              key={j.id}
              onClick={() => router.push(`/scans/${j.id}`)}
              className="cursor-pointer border-b border-border last:border-0 hover:bg-panel-2"
            >
              {showProject && (
                <td className="px-4 py-2.5 font-medium">
                  <Link href={`/scans/${j.id}`} onClick={(e) => e.stopPropagation()}>
                    {j.project}
                  </Link>
                </td>
              )}
              <td className="px-4 py-2.5 font-mono text-xs text-muted">
                {j.oldVersion && j.newVersion ? `${j.oldVersion} → ${j.newVersion}` : "–"}
              </td>
              <td className="px-4 py-2.5">
                <StateBadge state={j.state} stage={j.stage} />
              </td>
              <td className="px-4 py-2.5 text-right tabular-nums">{j.summary?.examples ?? "–"}</td>
              <td className={`px-4 py-2.5 text-right tabular-nums ${j.summary?.regressions ? "font-medium text-red" : ""}`}>
                {j.summary?.regressions ?? "–"}
              </td>
              <td className="px-4 py-2.5 text-right tabular-nums">{j.summary?.repairs_pending_review ?? "–"}</td>
              <td className="px-4 py-2.5 text-right tabular-nums text-muted">{seconds(j.summary?.wall_seconds)}</td>
              <td className="px-4 py-2.5 text-right text-muted">
                <TimeAgo iso={j.createdAt} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
