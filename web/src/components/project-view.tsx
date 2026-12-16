"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, isActive } from "@/lib/api";
import { countExamples } from "@/lib/files";
import { usePolling, useTitle } from "@/lib/hooks";
import { ProjectForm } from "./project-form";
import { ScanLauncher } from "./scan-launcher";
import { ScanTable } from "./scan-table";
import { Button, ButtonLink, Card, Empty, ErrorNote, PageHeader, Pill, Skeleton, Tabs } from "./ui";

type Tab = "scans" | "docs" | "settings";

export function ProjectView({ name }: { name: string }) {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("scans");
  const [openDoc, setOpenDoc] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);
  const detail = usePolling(() => api.project(name), null, `project:${name}`);
  const jobs = usePolling(
    () => api.jobs(name, 50),
    (d) => (d?.some((j) => isActive(j.state)) ? 2000 : 15000),
    `jobs:${name}`,
  );

  useTitle(name);

  if (detail.error && !detail.data) {
    return (
      <>
        <PageHeader back={{ href: "/", label: "Projects" }} title={name} />
        <ErrorNote error={detail.error} />
      </>
    );
  }
  if (!detail.data) return <Skeleton className="h-40" />;

  const { project: p, docs } = detail.data;
  const examples = docs.reduce((n, f) => n + countExamples(f), 0);

  return (
    <>
      <PageHeader
        back={{ href: "/", label: "Projects" }}
        title={
          <span className="flex items-center gap-2">
            {p.name} {!p.managed && <Pill>defined in config</Pill>}
          </span>
        }
        subtitle={
          <span className="font-mono text-xs">
            {p.pipPackage ?? p.library}
            {p.oldVersion && p.newVersion && (
              <>
                {" "}
                {p.oldVersion} <span className="text-muted">({p.oldPython})</span> → {p.newVersion}{" "}
                <span className="text-muted">({p.newPython})</span>
              </>
            )}
          </span>
        }
      />

      <ScanLauncher project={p.name} />

      <div className="mt-6">
        <Tabs<Tab>
          value={tab}
          onChange={setTab}
          tabs={[
            { id: "scans", label: "Scans", count: jobs.data?.length },
            { id: "docs", label: "Docs", count: p.managed ? docs.length : undefined },
            { id: "settings", label: "Settings" },
          ]}
        />
      </div>

      <div className="mt-4">
        {tab === "scans" && (
          <Card>
            {jobs.data?.length ? (
              <ScanTable jobs={jobs.data} showProject={false} />
            ) : jobs.loading ? (
              <div className="p-4"><Skeleton className="h-16" /></div>
            ) : (
              <Empty title="No scans yet">Press Run scan above. The first scan installs both releases, which can take a minute.</Empty>
            )}
          </Card>
        )}

        {tab === "docs" &&
          (p.managed ? (
            <Card title={`${docs.length} files · about ${examples} examples`} actions={<Button size="sm" onClick={() => setTab("settings")}>Replace docs</Button>}>
              <ul>
                {docs.map((f) => (
                  <li key={f.path} className="border-b border-border last:border-0">
                    <button
                      className="flex w-full items-center justify-between px-4 py-2 text-left hover:bg-panel-2"
                      onClick={() => setOpenDoc(openDoc === f.path ? null : f.path)}
                    >
                      <span className="font-mono text-xs">{f.path}</span>
                      <span className="text-xs text-muted">{countExamples(f)} examples</span>
                    </button>
                    {openDoc === f.path && <pre className="code mx-4 mb-3 max-h-[28rem]">{f.content}</pre>}
                  </li>
                ))}
              </ul>
            </Card>
          ) : (
            <Card>
              <Empty title="Docs come from the suite file">
                This project is defined in the service configuration, so its docs live on the server. Create a project here to
                upload docs from the browser.
              </Empty>
            </Card>
          ))}

        {tab === "settings" &&
          (p.managed ? (
            <div className="flex flex-col gap-6">
              <ProjectForm
                initial={detail.data}
                submitLabel="Save changes"
                onSubmit={async ({ input }) => {
                  await api.updateProject(p.name, input);
                  detail.reload();
                  setTab("scans");
                }}
              />
              <Card title="Delete project">
                <div className="flex items-center justify-between gap-4 p-4">
                  <p className="text-sm text-muted">Removes the project and its stored docs. Past scans stay in the history.</p>
                  <Button
                    variant="danger"
                    busy={deleting}
                    onClick={async () => {
                      if (!confirm(`Delete ${p.name} and its uploaded docs?`)) return;
                      setDeleting(true);
                      try {
                        await api.deleteProject(p.name);
                        router.push("/");
                      } catch (e) {
                        alert((e as Error).message);
                        setDeleting(false);
                      }
                    }}
                  >
                    Delete
                  </Button>
                </div>
              </Card>
            </div>
          ) : (
            <Card>
              <Empty title="Read-only project" action={<ButtonLink href="/projects/new">Create an editable project</ButtonLink>}>
                Edit <code className="font-mono">service/src/main/resources/application.yml</code> to change it.
              </Empty>
            </Card>
          ))}
      </div>
    </>
  );
}
