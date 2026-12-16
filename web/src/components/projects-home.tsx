"use client";

import Link from "next/link";
import { api, isActive, type Project } from "@/lib/api";
import { ago } from "@/lib/format";
import { usePolling } from "@/lib/hooks";
import { StateBadge } from "./badges";
import { ScanTable } from "./scan-table";
import { ButtonLink, Card, Empty, ErrorNote, PageHeader, Pill, Skeleton } from "./ui";

function ProjectCard({ p }: { p: Project }) {
  const s = p.lastJob?.summary;
  return (
    <Link
      href={`/projects/${p.name}`}
      className="group flex flex-col gap-3 rounded-lg border border-border bg-panel p-4 transition hover:border-accent/50 hover:shadow-sm"
    >
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <div className="truncate font-semibold group-hover:text-accent">{p.name}</div>
          <div className="truncate font-mono text-xs text-muted">
            {p.pipPackage ?? p.library ?? "configured suite"}
            {p.oldVersion && p.newVersion ? ` ${p.oldVersion} → ${p.newVersion}` : ""}
          </div>
        </div>
        {!p.managed && <Pill>config</Pill>}
      </div>
      <div className="flex items-center justify-between gap-2 text-xs">
        {p.lastJob ? (
          <>
            <div className="flex items-center gap-2">
              <StateBadge state={p.lastJob.state} />
              {s && (
                <span className={s.regressions ? "font-medium text-red" : "text-green"}>
                  {s.regressions ? `${s.regressions} regression${s.regressions === 1 ? "" : "s"}` : "no regressions"}
                </span>
              )}
            </div>
            <span className="text-muted">{ago(p.lastJob.createdAt)}</span>
          </>
        ) : (
          <span className="text-muted">Not scanned yet</span>
        )}
      </div>
    </Link>
  );
}

const STEPS = [
  ["Point it at a library", "Pick a PyPI package and the two releases to compare, e.g. the version your docs were written for and the latest."],
  ["Add your docs", "Upload Markdown or Python files. Every ```python block and >>> session becomes a test."],
  ["Review what broke", "Examples run in a sandbox on both releases. Breakages get a proposed fix that is re-run before you see it."],
];

export function ProjectsHome() {
  const projects = usePolling(() => api.projects(), 10000, "projects");
  const jobs = usePolling(
    () => api.jobs(undefined, 15),
    (data) => (data?.some((j) => isActive(j.state)) ? 2000 : 10000),
    "recent-jobs",
  );

  return (
    <>
      <PageHeader
        title="Projects"
        subtitle="Each project compares one library's documentation examples across two releases."
        actions={<ButtonLink href="/projects/new" variant="primary">New project</ButtonLink>}
      />
      <ErrorNote error={projects.error} className="mb-4" />

      {projects.loading ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : projects.data && projects.data.length > 0 ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {projects.data.map((p) => (
            <ProjectCard key={p.name} p={p} />
          ))}
        </div>
      ) : projects.data ? (
        <Card>
          <div className="grid gap-6 p-6 md:grid-cols-3">
            {STEPS.map(([t, d], i) => (
              <div key={t}>
                <div className="mb-2 grid size-6 place-items-center rounded-full bg-accent-soft text-xs font-semibold text-accent">
                  {i + 1}
                </div>
                <div className="text-sm font-medium">{t}</div>
                <p className="mt-1 text-sm text-muted">{d}</p>
              </div>
            ))}
          </div>
          <div className="border-t border-border px-6 py-4">
            <ButtonLink href="/projects/new" variant="primary">Create your first project</ButtonLink>
          </div>
        </Card>
      ) : null}

      <h2 className="mb-3 mt-10 text-sm font-semibold">Recent scans</h2>
      <Card>
        {jobs.data && jobs.data.length > 0 ? (
          <ScanTable jobs={jobs.data} />
        ) : jobs.loading ? (
          <div className="p-4">
            <Skeleton className="h-24" />
          </div>
        ) : (
          <Empty title="No scans yet">Open a project and press Run scan.</Empty>
        )}
      </Card>
    </>
  );
}
