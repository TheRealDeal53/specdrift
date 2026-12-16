// Static upgrade check: resolve the names a snippet uses (imports, aliases, attribute chains)
// and match them against the API changes SpecDrift measured between two releases.
// It reads code, it does not run it, so behaviour changes are out of its reach.
import type { Change, LibData } from "./types";

export type Finding = {
  line: number; col: number; spelled: string; symbol: string; kind: string; detail: string;
  sure: boolean; fix?: string; why: string;
};

type Index = { exact: Map<string, Change>; methods: Map<string, Change[]>; sigs: Map<string, Change[]>; root: string };

// Internal classes users never hold directly; their methods would only add noise.
const internal = (s: string) => /\.(core|internals|_libs|tests?|compat)\.|\._/.test(s);

function buildIndex(d: LibData): Index {
  const exact = new Map<string, Change>();
  const methods = new Map<string, Change[]>();
  const sigs = new Map<string, Change[]>();
  for (const c of d.changes) {
    exact.set(c.s, c);
    for (const a of c.al ?? []) if (!exact.has(a)) exact.set(a, c);
    // Methods on classes (pandas.DataFrame.append): an instance's type is unknown statically,
    // so these match by method name and are reported as "possible".
    const parts = c.s.split(".");
    const isMethod = parts.length >= 3 && /^[A-Z]/.test(parts[parts.length - 2]) && !internal(c.s);
    const m = parts[parts.length - 1];
    if (isMethod && !m.startsWith("_")) {
      if (c.k === "REMOVED") methods.set(m, [...(methods.get(m) ?? []), c]);
      if (c.k === "SIGNATURE_CHANGED" && c.rp) sigs.set(m, [...(sigs.get(m) ?? []), c]);
    }
  }
  return { exact, methods, sigs, root: d.lib };
}

const cache = new WeakMap<LibData, Index>();

// Blank out strings and comments so names inside them are ignored; keeps columns stable.
function mask(line: string): string {
  let out = "", q: string | null = null;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (q) { out += " "; if (ch === "\\") { out += " "; i++; } else if (ch === q) q = null; continue; }
    if (ch === "#") break;
    if (ch === "'" || ch === '"') { q = ch; out += " "; continue; }
    out += ch;
  }
  return out;
}

export function check(code: string, d: LibData): Finding[] {
  const idx = cache.get(d) ?? buildIndex(d); cache.set(d, idx);
  const alias = new Map<string, string>([[d.alias, d.lib]]);   // assume the usual "import numpy as np"
  const lines = code.replace(/\r\n?/g, "\n").split("\n").map(l => l.replace(/^\s*(>>>|\.\.\.) ?/, ""));
  const out: Finding[] = [];
  const seen = new Set<string>();
  const push = (f: Finding) => { const k = `${f.line}:${f.col}:${f.symbol}`; if (!seen.has(k)) { seen.add(k); out.push(f); } };

  lines.forEach((raw, i) => {
    const line = mask(raw);
    const imp = line.match(/^\s*import\s+(.+)$/);
    const frm = line.match(/^\s*from\s+([\w.]+)\s+import\s+\(?([^)]+)\)?/);
    if (imp) {
      for (const part of imp[1].split(",")) {
        const m = part.trim().match(/^([\w.]+)(?:\s+as\s+(\w+))?$/);
        if (!m) continue;
        if (m[2]) alias.set(m[2], m[1]); else alias.set(m[1].split(".")[0], m[1].split(".")[0]);
        flag(m[1], i, raw.indexOf(m[1]), m[1], "import");
      }
      return;
    }
    if (frm) {
      for (const part of frm[2].split(",")) {
        const m = part.trim().match(/^(\w+)(?:\s+as\s+(\w+))?$/);
        if (!m) continue;
        const full = `${frm[1]}.${m[1]}`;
        alias.set(m[2] ?? m[1], full);
        flag(full, i, raw.indexOf(m[1], raw.indexOf("import")), m[1], "from");
      }
      return;
    }
    // Dotted names and the keywords of the call they head.
    const re = /(?<![\w.])([A-Za-z_]\w*(?:\s*\.\s*[A-Za-z_]\w*)*)(\s*\()?/g;
    let m: RegExpExecArray | null;
    while ((m = re.exec(line))) {
      const spelled = m[1].replace(/\s+/g, "");
      const [head, ...rest] = spelled.split(".");
      const base = alias.get(head);
      if (base) {
        const full = [base, ...rest].join(".");
        const hit = flag(full, i, m.index, spelled, "name");
        if (m[2] && !hit) keywords(full, line, m.index + m[0].length, i);
      } else if (rest.length && m[2]) {
        // obj.method(...) on an object we cannot type
        const meth = rest[rest.length - 1];
        const col = m.index + spelled.lastIndexOf(meth);
        const gone = idx.methods.get(meth) ?? [];
        if (gone.length) {
          const owners = gone.map(c => c.s.split(".").slice(-2, -1)[0]);
          push({ line: i + 1, col, spelled: `.${meth}(`, symbol: gone.map(c => c.s).join(", "), kind: "REMOVED", detail: gone[0].d,
            sure: false, why: `Only if this object is one of ${owners.join(", ")}: ${meth}() no longer exists there.` });
        }
        // Keywords removed from the method's signature, e.g. df.fillna(method="ffill")
        const sig = idx.sigs.get(meth) ?? [];
        if (sig.length) {
          let depth = 1, j = m.index + m[0].length, args = "";
          for (; j < line.length && depth > 0; j++) { const ch = line[j]; if (ch === "(") depth++; if (ch === ")") depth--; if (depth > 0) args += ch; }
          const hits = new Map<string, string[]>();
          for (const c of sig) for (const p of c.rp ?? []) if (new RegExp(`(?<![\\w.])${p}\\s*=(?!=)`).test(args)) hits.set(p, [...(hits.get(p) ?? []), c.s.split(".").slice(-2, -1)[0]]);
          for (const [p, owners] of hits) push({ line: i + 1, col: line.indexOf(p + "=", col) >= 0 ? line.indexOf(p + "=", col) : col, spelled: `${p}=`,
            symbol: `${meth}(${p}=)`, kind: "SIGNATURE_CHANGED", detail: `${p}= was removed from ${owners.join(", ")}.${meth}`, sure: false,
            why: `Only if this object is one of ${[...new Set(owners)].join(", ")}: ${meth}() no longer accepts ${p}=.` });
        }
      }
    }
  });

  function flag(full: string, i: number, col: number, spelled: string, how: "import" | "from" | "name"): boolean {
    if (!full.startsWith(idx.root + ".") && full !== idx.root) return false;
    const parts = full.split(".");
    for (let n = parts.length; n >= 2; n--) {
      const c = idx.exact.get(parts.slice(0, n).join("."));
      if (!c || c.k === "SIGNATURE_CHANGED") continue;
      const tail = parts.slice(n).join(".");
      let fix: string | undefined;
      let why = c.k === "DEPRECATED" ? "Deprecated: still works, but warns and will be removed."
        : c.to ? "Removed; there is a direct replacement." : "Removed, with no one-to-one replacement.";
      if (c.to) {
        const target = c.to + (tail ? "." + tail : "");
        const parent = (s: string) => s.slice(0, s.lastIndexOf("."));
        if (how === "name") {
          const head = spelled.split(".")[0];
          const base = alias.get(head)!;
          if (!spelled.includes(".")) {
            // a name brought in by `from x import y`: rename it only if the import is renamed too
            fix = parent(target) === parent(base) ? target.split(".").pop() : undefined;
          } else {
            fix = target.startsWith(base + ".") ? head + target.slice(base.length) : target;
          }
        } else if (how === "from" && parent(target) === parent(full)) {
          fix = target.split(".").pop();
        } else {
          why += ` Import ${target} instead.`;
        }
      }
      push({ line: i + 1, col: Math.max(col, 0), spelled, symbol: c.s, kind: c.k, detail: c.d, sure: true, fix, why });
      return true;
    }
    return false;
  }

  function keywords(full: string, line: string, from: number, i: number) {
    const c = idx.exact.get(full);
    if (!c || c.k !== "SIGNATURE_CHANGED" || !c.rp) return;
    let depth = 1, j = from, args = "";
    for (; j < line.length && depth > 0; j++) { const ch = line[j]; if (ch === "(") depth++; if (ch === ")") depth--; if (depth > 0) args += ch; }
    for (const p of c.rp) {
      const km = new RegExp(`(?<![\\w.])${p}\\s*=(?!=)`).exec(args);
      if (km) push({ line: i + 1, col: from + km.index, spelled: `${p}=`, symbol: c.s, kind: c.k, detail: c.d, sure: true,
        fix: c.pr?.[p] ? `${c.pr[p]}=` : undefined,
        why: c.pr?.[p] ? `The keyword was renamed to ${c.pr[p]}.` : `This keyword argument no longer exists.` });
    }
  }

  return out.sort((a, b) => a.line - b.line || a.col - b.col);
}

// Apply only the confident one-to-one renames; everything else needs a human.
export function applyFixes(code: string, findings: Finding[]): string {
  const lines = code.replace(/\r\n?/g, "\n").split("\n");
  const byLine = new Map<number, Finding[]>();
  for (const f of findings) if (f.sure && f.fix && f.kind === "REMOVED") byLine.set(f.line, [...(byLine.get(f.line) ?? []), f]);
  for (const [ln, fs] of byLine) {
    let s = lines[ln - 1];
    for (const f of fs.sort((a, b) => b.col - a.col)) {
      const at = s.indexOf(f.spelled, Math.max(0, f.col - 4));
      if (at >= 0) s = s.slice(0, at) + f.fix + s.slice(at + f.spelled.length);
    }
    lines[ln - 1] = s;
  }
  return lines.join("\n");
}
