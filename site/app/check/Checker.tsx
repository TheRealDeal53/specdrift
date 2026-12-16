"use client";
import { useEffect, useMemo, useState } from "react";
import { applyFixes, check, type Finding } from "@/lib/check";
import { LIBS, loadLib, type LibData, type LibId } from "@/lib/types";

const SAMPLES: Record<LibId, string> = {
  numpy: `import numpy as np

data = np.array([1.0, 2.0, np.NaN, 4.0])
scores = data.astype(np.float_)

try:
    np.cumsum(data, axis=3)
except np.AxisError as err:
    print("bad axis:", err)

low, high = np.byte_bounds(data)
ordered = np.msort(scores)
print(np.nanmax(ordered), np.Inf)`,
  pandas: `import pandas as pd

df = pd.DataFrame({"city": ["a", "b", None], "temp": [20.5, None, 18.0]})
df = df.fillna(method="ffill")
labels = df.applymap(str)
monthly = df.groupby("city").fillna(0)
print(labels.head())`,
  networkx: `import networkx as nx
import numpy as np

A = np.array([[0, 1], [1, 0]])
G = nx.from_numpy_matrix(A)
M = nx.to_numpy_matrix(G)
print(nx.info(G))
paths = dict(nx.all_pairs_shortest_path_length(G))`,
};

const kindPill = (f: Finding) =>
  f.kind === "DEPRECATED" ? <span className="pill warn">deprecated</span>
  : !f.sure ? <span className="pill mute">possible</span>
  : f.kind === "SIGNATURE_CHANGED" ? <span className="pill no">keyword removed</span>
  : <span className="pill no">removed</span>;

export default function Checker() {
  const [lib, setLib] = useState<LibId>("numpy");
  const [code, setCode] = useState(SAMPLES.numpy);
  const [touched, setTouched] = useState(false);
  const [data, setData] = useState<LibData | null>(null);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    try {
      const saved = localStorage.getItem("sd-check");
      if (saved) { const s = JSON.parse(saved); if (s.lib in SAMPLES) setLib(s.lib); if (typeof s.code === "string" && s.code) { setCode(s.code); setTouched(true); } }
    } catch { /* storage unavailable */ }
  }, []);
  useEffect(() => {
    setData(null); setError("");
    loadLib(lib).then(setData).catch(e => setError(String(e.message ?? e)));
  }, [lib]);
  useEffect(() => {
    if (!touched) return;
    try { localStorage.setItem("sd-check", JSON.stringify({ lib, code })); } catch { /* ignore */ }
  }, [lib, code, touched]);

  const findings = useMemo(() => (data ? check(code, data) : []), [code, data]);
  const fixed = useMemo(() => applyFixes(code, findings), [code, findings]);
  const autoCount = findings.filter(f => f.sure && f.fix && f.kind === "REMOVED").length;
  const sure = findings.filter(f => f.sure).length;

  function pick(id: LibId) {
    setLib(id);
    if (!touched || code === SAMPLES[lib]) { setCode(SAMPLES[id]); setTouched(false); }
  }
  async function copy() {
    try { await navigator.clipboard.writeText(fixed); setCopied(true); setTimeout(() => setCopied(false), 1600); } catch { /* clipboard refused */ }
  }

  return (
    <>
      <div className="row" style={{ marginBottom: 16, justifyContent: "space-between" }}>
        <div className="seg" role="group" aria-label="Library upgrade">
          {LIBS.map(l => <button key={l.id} aria-pressed={lib === l.id} onClick={() => pick(l.id)}>{l.label}</button>)}
        </div>
        <div className="row">
          <button className="btn" onClick={() => { setCode(SAMPLES[lib]); setTouched(false); }}>Load example</button>
          <button className="btn" onClick={() => { setCode(""); setTouched(true); }}>Clear</button>
        </div>
      </div>
      <div className="tool">
        <div>
          <label htmlFor="code" className="label" style={{ display: "block" }}>Your code {touched ? "" : "(an example to start from)"}</label>
          <textarea id="code" spellCheck={false} value={code} onChange={e => { setCode(e.target.value); setTouched(true); }} placeholder="import numpy as np&#10;..." />
        </div>
        <div className="panel" aria-live="polite">
          <header>
            <b>{!data ? (error ? "Could not load the API changes" : "Loading API changes…")
              : findings.length === 0 ? "Nothing found" : `${sure} certain, ${findings.length - sure} possible`}</b>
            {data && <span className="soft small">{data.old} → {data.new} · {data.changes.length} changes</span>}
          </header>
          {error && <p className="empty err">{error}</p>}
          {data && findings.length === 0 && <p className="empty">None of the names this code uses were removed or lost a keyword in {data.new}. Behaviour changes, such as different printed output, can still happen: only running the code finds those.</p>}
          {findings.map((f, i) => (
            <div className="find" key={i}>
              <div className="top">{kindPill(f)}<code>line {f.line}: {f.spelled}</code>{f.fix && <code style={{ color: "var(--ok)" }}>→ {f.fix}</code>}</div>
              <p className="small">{f.why}</p>
              <p className="soft small">{f.detail}</p>
            </div>
          ))}
        </div>
      </div>
      {data && autoCount > 0 && (
        <div className="panel" style={{ marginTop: 20 }}>
          <header><b>Your code with {autoCount} direct replacement{autoCount > 1 ? "s" : ""} applied</b><button className="btn" onClick={copy}>{copied ? "Copied" : "Copy"}</button></header>
          <pre className="codebox" style={{ borderRadius: 0 }}>{fixed}</pre>
          <p className="soft small" style={{ padding: "10px 16px" }}>Only one-to-one renames are applied. Removed names with no replacement, removed keywords and possible matches need a person.</p>
        </div>
      )}
    </>
  );
}
