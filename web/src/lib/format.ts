export function ago(iso: string | null | undefined): string {
  if (!iso) return "";
  const s = Math.round((Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 5) return "just now";
  if (s < 60) return `${s}s ago`;
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return new Date(iso).toLocaleDateString();
}

export const capitalize = (s: string) => (s ? s[0].toUpperCase() + s.slice(1) : s);

export function seconds(s: number | null | undefined): string {
  if (s == null) return "–";
  if (s < 1) return `${Math.round(s * 1000)} ms`;
  if (s < 90) return `${s.toFixed(1)} s`;
  return `${Math.floor(s / 60)}m ${Math.round(s % 60)}s`;
}

export function plural(n: number, word: string, many = `${word}s`) {
  return `${n} ${n === 1 ? word : many}`;
}

/** "guide/intro.md#L12" -> ["guide/intro.md", 12] */
export function splitExampleId(id: string): [string, number | null] {
  const m = /^(.*)#L(\d+)$/.exec(id);
  return m ? [m[1], Number(m[2])] : [id, null];
}

/** PEP 440-ish ordering, good enough for sorting release lists newest first. */
export function compareVersions(a: string, b: string): number {
  const parse = (v: string) => {
    const m = /^(\d+(?:\.\d+)*)(.*)$/.exec(v) ?? [v, "0", v];
    return { nums: m[1].split(".").map(Number), rest: m[2] };
  };
  const pa = parse(a);
  const pb = parse(b);
  for (let i = 0; i < Math.max(pa.nums.length, pb.nums.length); i++) {
    const d = (pa.nums[i] ?? 0) - (pb.nums[i] ?? 0);
    if (d) return d;
  }
  if (!pa.rest && pb.rest) return 1;
  if (pa.rest && !pb.rest) return -1;
  return pa.rest.localeCompare(pb.rest);
}

export const isPrerelease = (v: string) => /(a|b|rc|dev|alpha|beta|pre)\d*/i.test(v.replace(/^\d+(\.\d+)*/, ""));
