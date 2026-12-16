export type Change = { s: string; k: string; d: string; to?: string; al?: string[]; rp?: string[]; pr?: Record<string, string> };
export type Run = { s: string; out: string; err: string };
export type Example = { id: string; h: string; code: string; v: string; r: string; o: Run; n: Run; fix?: string };
export type LibData = { lib: string; old: string; new: string; alias: string; changes: Change[]; examples: Example[] };
export const LIBS = [
  { id: "numpy", label: "numpy 1.26 → 2.0" },
  { id: "pandas", label: "pandas 2.3 → 3.0" },
  { id: "networkx", label: "networkx 2.8 → 3.0" },
] as const;
export type LibId = (typeof LIBS)[number]["id"];

const cache = new Map<string, Promise<LibData>>();
export function loadLib(id: string): Promise<LibData> {
  if (!cache.has(id)) cache.set(id, fetch(`/data/${id}.json`).then(r => { if (!r.ok) throw new Error(`could not load ${id} data`); return r.json(); }));
  return cache.get(id)!;
}
