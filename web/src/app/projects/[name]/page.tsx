import { Suspense } from "react";
import { ProjectView } from "@/components/project-view";
import { Skeleton } from "@/components/ui";

export default function Page({ params }: PageProps<"/projects/[name]">) {
  return (
    <Suspense fallback={<Skeleton className="h-40" />}>
      {params.then(({ name }) => (
        <ProjectView name={decodeURIComponent(name)} />
      ))}
    </Suspense>
  );
}
