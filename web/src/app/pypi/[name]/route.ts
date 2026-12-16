import { compareVersions, isPrerelease } from "@/lib/format";

const NAME = /^[A-Za-z0-9]([A-Za-z0-9._-]{0,98}[A-Za-z0-9])?$/;

interface PypiJson {
  info: { name: string; summary: string | null; version: string; requires_python: string | null };
  releases: Record<string, { yanked?: boolean }[]>;
}

/** Release list for a PyPI package, newest first, without yanked or file-less releases. */
export async function GET(_req: Request, ctx: RouteContext<"/pypi/[name]">) {
  const { name } = await ctx.params;
  if (!NAME.test(name)) {
    return Response.json({ title: "invalid package name" }, { status: 400 });
  }
  let res: Response;
  try {
    res = await fetch(`https://pypi.org/pypi/${encodeURIComponent(name)}/json`, {
      headers: { Accept: "application/json", "User-Agent": "specdrift-web" },
      signal: AbortSignal.timeout(8000),
    });
  } catch {
    return Response.json({ detail: "Could not reach PyPI" }, { status: 502 });
  }
  if (res.status === 404) {
    return Response.json({ detail: `No package named '${name}' on PyPI` }, { status: 404 });
  }
  if (!res.ok) {
    return Response.json({ detail: `PyPI answered ${res.status}` }, { status: 502 });
  }
  const body = (await res.json()) as PypiJson;
  const versions = Object.entries(body.releases)
    .filter(([, files]) => files.length > 0 && !files.every((f) => f.yanked))
    .map(([v]) => v)
    .sort((a, b) => compareVersions(b, a));
  return Response.json({
    name: body.info.name,
    summary: body.info.summary ?? "",
    latest: body.info.version,
    versions: versions.filter((v) => !isPrerelease(v)).concat(versions.filter(isPrerelease)),
    requiresPython: body.info.requires_python,
  });
}
