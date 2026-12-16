"use client";

import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { ProjectForm } from "./project-form";
import { PageHeader } from "./ui";

export function NewProject() {
  const router = useRouter();
  return (
    <>
      <PageHeader
        back={{ href: "/", label: "Projects" }}
        title="New project"
        subtitle="Choose a library and two of its releases, then add the docs whose examples should keep working."
      />
      <ProjectForm
        submitLabel="Create and run first scan"
        onCancel={() => router.push("/")}
        onSubmit={async ({ input, runNow }) => {
          const project = await api.createProject(input);
          if (runNow) {
            const job = await api.submit({ project: project.name, repair: true });
            router.push(`/scans/${job.id}`);
          } else {
            router.push(`/projects/${project.name}`);
          }
        }}
      />
    </>
  );
}
