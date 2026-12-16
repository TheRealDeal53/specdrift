"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { api } from "@/lib/api";
import { usePolling, useReviewer } from "@/lib/hooks";

const LINKS = [
  { href: "/", label: "Projects", match: (p: string) => p === "/" || (p.startsWith("/projects/") && p !== "/projects/new") || p.startsWith("/scans/") },
  { href: "/projects/new", label: "New project", match: (p: string) => p === "/projects/new" },
  { href: "/system", label: "System", match: (p: string) => p === "/system" },
];

function Logo() {
  return (
    <Link href="/" className="flex items-center gap-2 px-2 text-[15px] font-semibold tracking-tight">
      <span className="grid size-6 place-items-center rounded-md bg-accent text-[11px] font-bold text-accent-fg">SD</span>
      SpecDrift
    </Link>
  );
}

/** Static fallback while the URL-aware nav hydrates. */
export function NavShell() {
  return (
    <aside className="flex shrink-0 flex-col gap-4 border-b border-border bg-panel px-3 py-4 md:sticky md:top-0 md:h-screen md:w-56 md:border-b-0 md:border-r">
      <Logo />
    </aside>
  );
}

export function Nav() {
  const pathname = usePathname();
  const [reviewer, setReviewer] = useReviewer();
  const workers = usePolling(() => api.workers(), 5000, "workers");
  const online = workers.data != null && !workers.error;

  return (
    <aside className="flex shrink-0 flex-col gap-4 border-b border-border bg-panel px-3 py-4 md:sticky md:top-0 md:h-screen md:w-56 md:border-b-0 md:border-r">
      <Logo />
      <nav className="flex gap-1 md:flex-col">
        {LINKS.map((l) => {
          const active = l.match(pathname);
          return (
            <Link
              key={l.href}
              href={l.href}
              aria-current={active ? "page" : undefined}
              className={`rounded-md px-2 py-1.5 text-sm transition ${
                active ? "bg-panel-2 font-medium text-fg" : "text-muted hover:bg-panel-2 hover:text-fg"
              }`}
            >
              {l.label}
            </Link>
          );
        })}
      </nav>
      <div className="mt-auto hidden flex-col gap-3 md:flex">
        <label className="block">
          <span className="mb-1 block text-xs text-muted">Reviewing as</span>
          <input
            className="field h-8! py-1! text-[13px]!"
            placeholder="Your name"
            value={reviewer}
            onChange={(e) => setReviewer(e.target.value)}
          />
        </label>
        <Link href="/system" className="flex items-center gap-2 px-1 text-xs text-muted hover:text-fg">
          <span className={`size-2 rounded-full ${online ? "bg-green" : workers.loading ? "bg-gray-soft" : "bg-red"}`} />
          {online
            ? `Service online · ${workers.data!.active}/${workers.data!.threads} busy`
            : workers.loading
              ? "Connecting…"
              : "Service offline"}
        </Link>
      </div>
    </aside>
  );
}
