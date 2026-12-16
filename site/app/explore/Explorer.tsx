"use client";
import { useEffect, useMemo, useState } from "react";
import { LIBS, loadLib, type Example, type LibData, type LibId, type Run } from "@/lib/types";

const VERDICTS: [string, string][] = [
  ["BROKEN", "Crashes"], ["BEHAVIOR_CHANGE", "Output changed"], ["COSMETIC_CHANGE", "Formatting only"], ["FLAKY", "Flaky"],
  ["FIXED", "Fixed by upgrade"], ["PREEXISTING_FAILURE", "Already failing"], ["ENV_FAILURE", "Environment"], ["PASS", "Unchanged"],
];
const label = Object.fromEntries(VERDICTS);
const PAGE = 60;

function RunBox({ title, r }: { title: string; r: Run }) {
  return (
    <div>
      <p className="label">{title}</p>
      <pre className="codebox">{r.err ? <span className="err">{r.err}{r.out ? "\n" : ""}</span> : null}{r.out || (r.err ? "" : "(no output)")}</pre>
    </div>
  );
}

function Diff({ text }: { text: string }) {
  const lines = text.split("\n").filter(l => !l.startsWith("---") && !l.startsWith("+++") && !l.startsWith("@@"));
  return <pre className="codebox diffl">{lines.map((l, i) => <span key={i} className={l.startsWith("-") ? "m" : l.startsWith("+") ? "p" : "c"}>{l || " "}</span>)}</pre>;
}

export default function Explorer() {
  const [lib, setLib] = useState<LibId>("numpy");
  const [data, setData] = useState<LibData | null>(null);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("BROKEN");
  const [q, setQ] = useState("");
  const [sel, setSel] = useState<string | null>(null);
  const [limit, setLimit] = useState(PAGE);

  useEffect(() => {
    setData(null); setError(""); setSel(null);
    loadLib(lib).then(setData).catch(e => setError(String(e.message ?? e)));
  }, [lib]);

  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const e of data?.examples ?? []) c[e.v] = (c[e.v] ?? 0) + 1;
    return c;
  }, [data]);

  const rows = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return (data?.examples ?? []).filter(e => (filter === "ALL" || e.v === filter) &&
      (!needle || e.id.toLowerCase().includes(needle) || e.h.toLowerCase().includes(needle) || e.code.toLowerCase().includes(needle) || e.r.toLowerCase().includes(needle)));
  }, [data, filter, q]);

  useEffect(() => { setLimit(PAGE); }, [filter, q, lib]);
  useEffect(() => { if (rows.length && !rows.some(r => r.id === sel)) setSel(rows[0].id); }, [rows, sel]);
  const cur: Example | undefined = rows.find(r => r.id === sel);
  const repaired = (data?.examples ?? []).filter(e => e.fix).length;

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between", marginBottom: 14 }}>
        <div className="seg" role="group" aria-label="Library upgrade">
          {LIBS.map(l => <button key={l.id} aria-pressed={lib === l.id} onClick={() => setLib(l.id)}>{l.label}</button>)}
        </div>
        <div style={{ flex: "1 1 260px", maxWidth: 420 }}>
          <input type="search" id="q" aria-label="Search examples" placeholder="Search code, function or error…" value={q} onChange={e => setQ(e.target.value)} />
        </div>
      </div>
      <div className="chips" role="group" aria-label="Verdict" style={{ marginBottom: 18 }}>
        <button aria-pressed={filter === "ALL"} onClick={() => setFilter("ALL")}>All {data ? data.examples.length.toLocaleString("en-US") : ""}</button>
        {VERDICTS.filter(([k]) => counts[k]).map(([k, l]) => <button key={k} aria-pressed={filter === k} onClick={() => setFilter(k)}>{l} {counts[k].toLocaleString("en-US")}</button>)}
      </div>
      {error && <p className="err">{error}</p>}
      {!data && !error && <p className="soft">Loading results…</p>}
      {data && (
        <div className="tool" style={{ gridTemplateColumns: "minmax(0,5fr) minmax(0,7fr)" }}>
          <div className="panel">
            <header><b>{rows.length.toLocaleString("en-US")} examples</b><span className="soft small">{repaired} repaired in {data.lib}</span></header>
            <div className="list">
              {rows.length === 0 && <p className="empty">No examples match. Try another verdict or a shorter search.</p>}
              {rows.slice(0, limit).map(e => (
                <button key={e.id} className="item" aria-current={e.id === sel} onClick={() => setSel(e.id)}>
                  <span style={{ fontWeight: 600, fontSize: 15 }}>{e.h || e.id}</span>
                  <span className="meta"><span className={`verdict ${e.v}`}>{label[e.v] ?? e.v}</span>{e.fix && <span className="pill ok">repaired</span>}<code>{e.id}</code></span>
                </button>
              ))}
              {rows.length > limit && <div style={{ padding: 12 }}><button className="btn" onClick={() => setLimit(limit + PAGE)}>Show {Math.min(PAGE, rows.length - limit)} more</button></div>}
            </div>
          </div>
          <div className="panel" aria-live="polite">
            {!cur ? <p className="empty">Pick an example.</p> : (
              <>
                <header><b style={{ overflowWrap: "anywhere" }}>{cur.h || cur.id}</b><span className={`verdict ${cur.v}`}>{label[cur.v] ?? cur.v}</span></header>
                <div style={{ padding: 16, display: "grid", gap: 16 }}>
                  <p className="small">{cur.r}</p>
                  <div><p className="label">Example from the {data.old} documentation</p><pre className="codebox">{cur.code}</pre></div>
                  <div className="sides"><RunBox title={`On ${data.old}`} r={cur.o} /><RunBox title={`On ${data.new}`} r={cur.n} /></div>
                  {cur.fix && <div><p className="label">Repair, verified to print the same output on {data.new}</p><Diff text={cur.fix} /></div>}
                  <p className="soft small"><code>{cur.id}</code></p>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}
