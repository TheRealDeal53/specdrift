import { Suspense } from "react";
import { ScanView } from "@/components/scan-view";
import { Skeleton } from "@/components/ui";

export default function Page({ params }: PageProps<"/scans/[id]">) {
  return (
    <Suspense fallback={<Skeleton className="h-40" />}>
      {params.then(({ id }) => (
        <ScanView id={id} />
      ))}
    </Suspense>
  );
}
