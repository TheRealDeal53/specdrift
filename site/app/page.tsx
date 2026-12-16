import Link from "next/link";

const steps: [string, string][] = [
  ["Diff the releases", "Import both versions and compare their public APIs: removals, renames, signature and return changes."],
  ["Link examples to APIs", "Parse each example's imports, aliases and attribute chains into a symbol graph."],
  ["Rank by risk", "Run first the examples that touch the most severe changes."],
  ["Run in a sandbox", "Execute each example twice on each release in a fresh, network-blocked process."],
  ["Classify", "Crash, changed output, formatting only, flaky, environment failure or already broken."],
  ["Repair and verify", "Propose fixes; accept only those that reproduce the old output on the new release."],
];

const rank: [string, number, boolean?][] = [
  ["Severity-weighted symbol graph", 34, true], ["Hybrid (graph + BM25 + embeddings)", 36], ["BM25 keyword search", 59],
  ["Embeddings", 61], ["Random order", 87],
];

function Hero() {
  return (
    <svg className="draw" viewBox="0 0 760 520" role="img" aria-label="One numpy documentation example runs on numpy 1.26.4 and prints nan; on numpy 2.0.2 it raises AttributeError because np.NaN was removed. SpecDrift marks it broken and proposes np.nan, verified to give the same output.">
      <defs><linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="var(--plane2)" /><stop offset="1" stopColor="var(--plane)" /></linearGradient></defs>
      <rect width="760" height="520" rx="6" fill="var(--plane)" />
      <path d="M0 440 L760 380 L760 520 L0 520 Z" fill="var(--plane2)" opacity=".6" />
      <rect x="42" y="72" width="250" height="300" rx="5" fill="var(--hair)" />
      <rect x="34" y="62" width="250" height="300" rx="5" fill="var(--bg)" stroke="var(--line)" strokeWidth="1.5" />
      <rect x="34" y="62" width="250" height="34" rx="5" fill="var(--plane2)" />
      <line x1="34" y1="96" x2="284" y2="96" stroke="var(--line)" />
      <text x="50" y="84" fontSize="13" className="t" fontWeight="600" fill="var(--ink)">numpy docs · numpy.min</text>
      <rect x="50" y="112" width="150" height="6" rx="3" fill="var(--plane)" />
      <rect x="50" y="126" width="200" height="6" rx="3" fill="var(--plane)" />
      <rect x="50" y="146" width="218" height="150" rx="3" fill="var(--plane2)" />
      <text fontSize="12" fill="var(--ink)">
        <tspan x="62" y="170">&gt;&gt;&gt; b = np.arange(5.)</tspan><tspan x="62" y="194" fill="var(--red)">&gt;&gt;&gt; b[2] = np.NaN</tspan>
        <tspan x="62" y="218">&gt;&gt;&gt; np.min(b)</tspan><tspan x="62" y="242" fill="var(--soft)">nan</tspan>
        <tspan x="62" y="266">&gt;&gt;&gt; np.nanmin(b)</tspan><tspan x="62" y="290" fill="var(--soft)">0.0</tspan>
      </text>
      <rect x="50" y="312" width="180" height="6" rx="3" fill="var(--plane)" />
      <rect x="50" y="326" width="120" height="6" rx="3" fill="var(--plane)" />
      <text x="34" y="392" fontSize="13" className="t" fill="var(--soft)">one of 3,515 documentation examples</text>
      <path d="M284 210 C 320 210, 320 140, 352 140" fill="none" stroke="var(--line)" strokeWidth="1.5" />
      <path d="M284 210 C 320 210, 320 290, 352 290" fill="none" stroke="var(--line)" strokeWidth="1.5" />
      <circle cx="284" cy="210" r="4" fill="var(--line)" />
      <rect x="358" y="104" width="176" height="92" rx="5" fill="var(--hair)" />
      <rect x="352" y="96" width="176" height="92" rx="5" fill="url(#glass)" stroke="var(--line)" strokeWidth="1.5" />
      <text x="366" y="118" fontSize="12.5" className="t" fontWeight="600" fill="var(--ink)">sandbox · numpy 1.26.4</text>
      <line x1="352" y1="128" x2="528" y2="128" stroke="var(--line)" />
      <text x="366" y="152" fontSize="12" fill="var(--ink)">nan, 0.0</text>
      <text x="366" y="174" fontSize="12" fill="var(--ok)">✓ ran twice, same</text>
      <rect x="358" y="254" width="176" height="92" rx="5" fill="var(--hair)" />
      <rect x="352" y="246" width="176" height="92" rx="5" fill="url(#glass)" stroke="var(--line)" strokeWidth="1.5" />
      <text x="366" y="268" fontSize="12.5" className="t" fontWeight="600" fill="var(--ink)">sandbox · numpy 2.0.2</text>
      <line x1="352" y1="278" x2="528" y2="278" stroke="var(--line)" />
      <text x="366" y="302" fontSize="12" fill="var(--red)">AttributeError:</text>
      <text x="366" y="322" fontSize="12" fill="var(--red)">np.NaN removed</text>
      <path d="M534 142 C 572 142, 572 214, 598 214" fill="none" stroke="var(--line)" strokeWidth="1.5" />
      <path d="M534 292 C 572 292, 572 214, 598 214" fill="none" stroke="var(--line)" strokeWidth="1.5" />
      <rect x="602" y="196" width="132" height="48" rx="24" fill="var(--hair)" />
      <rect x="598" y="190" width="132" height="48" rx="24" fill="#ffe600" stroke="#0b0b0b" strokeWidth="1.5" />
      <text x="664" y="220" fontSize="15" className="t" fontWeight="700" fill="#0b0b0b" textAnchor="middle">BROKEN</text>
      <text x="664" y="258" fontSize="12" className="t" fill="var(--soft)" textAnchor="middle">crash on new release</text>
      <path d="M664 270 L664 312" stroke="var(--line)" strokeWidth="1.5" strokeDasharray="3 4" />
      <rect x="482" y="328" width="262" height="140" rx="5" fill="var(--hair)" />
      <rect x="474" y="318" width="262" height="140" rx="5" fill="var(--bg)" stroke="var(--line)" strokeWidth="1.5" />
      <text x="490" y="342" fontSize="12.5" className="t" fontWeight="600" fill="var(--ink)">proposed repair</text>
      <line x1="474" y1="352" x2="736" y2="352" stroke="var(--line)" />
      <text fontSize="12.5"><tspan x="490" y="378" fill="var(--red)">- b[2] = np.NaN</tspan><tspan x="490" y="400" fill="var(--ok)">+ b[2] = np.nan</tspan></text>
      <line x1="490" y1="414" x2="720" y2="414" stroke="var(--hair)" />
      <text x="490" y="438" fontSize="12" fill="var(--ok)">✓ same output on 2.0.2</text>
    </svg>
  );
}

export default function Home() {
  return (
    <main>
      <header className="band"><div className="wrap hero">
        <div>
          <h1>Will your code survive the upgrade?</h1>
          <p className="lede">SpecDrift ran every documentation example of numpy, pandas and networkx against their next major release and recorded exactly what broke. Paste your code to check it against those changes, or explore all 3,515 results.</p>
          <div className="row" style={{ marginTop: 28 }}>
            <Link className="btn solid" href="/check/">Check your code</Link>
            <Link className="btn" href="/explore/">Explore the results</Link>
          </div>
          <p className="soft small" style={{ marginTop: 22 }}>Free, runs in your browser, nothing you paste leaves the page.</p>
        </div>
        <Hero />
      </div></header>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="figs">
          <div><b>3,515</b><span>documentation examples run on both releases</span></div>
          <div><b>71</b><span>crash after the upgrade</span></div>
          <div><b>319</b><span>print something different</span></div>
          <div><b>1,607</b><span>measured API changes your code is checked against</span></div>
          <div><b>15 / 15</b><span>automatic repairs verified and correct</span></div>
        </div>
      </div></section>

      <section className="band plane"><div className="wrap">
        <div className="head"><h2>Three ways to use it</h2><p className="lede">Two run right here. The full engine, which executes code in sandboxes, runs on your own machine.</p></div>
        <div className="tri">
          <Link className="card link" href="/check/">
            <h3>Check your code</h3>
            <p className="soft">Paste a script or notebook cell. Every name you use is resolved through your imports and checked against the measured changes, with a suggested fix and a corrected copy.</p>
            <span className="go">Open the checker →</span>
          </Link>
          <Link className="card link" href="/explore/">
            <h3>Explore the results</h3>
            <p className="soft">Search every example SpecDrift ran. See the code, what each release printed, the verdict, and the repair it proved.</p>
            <span className="go">Browse 3,515 examples →</span>
          </Link>
          <Link className="card link" href="/run/">
            <h3>Run it on any library</h3>
            <p className="soft">The engine diffs two releases you name, runs their docs in sandboxes and writes a report, from one command.</p>
            <span className="go">Set it up →</span>
          </Link>
        </div>
      </div></section>

      <section className="band"><div className="wrap">
        <div className="head"><h2>How SpecDrift decides something broke</h2><p className="lede">Nothing is flagged from reading code alone: every verdict comes from running the example on both releases.</p></div>
        <ol className="steps">{steps.map(([h, p]) => <li key={h}><h3>{h}</h3><p>{p}</p></li>)}</ol>
      </div></section>

      <section className="band plane"><div className="wrap two">
        <div>
          <h2 style={{ marginBottom: 24 }}>Run a third of the examples, catch 90% of the crashes</h2>
          <div className="bars">{rank.map(([l, v, top]) => (
            <div key={l} className={`bar${top ? " top" : ""}`}><span className="lbl">{l}</span><div className="track"><div className="fill" style={{ width: `${v}%` }} /></div><span className="v">{v}%</span></div>
          ))}</div>
          <p className="soft small" style={{ marginTop: 14 }}>Share of examples run before 90% of crashes are found, averaged over the three libraries; lower is better. On pandas no ordering beats random.</p>
        </div>
        <div className="card">
          <p className="soft small">NumPy 2 changed how numbers print</p>
          <p className="big" style={{ marginTop: 10 }}>208 → 14</p>
          <p style={{ marginTop: 12 }}>“Output changed” reports after separating real changes from formatting such as <code>np.float64(1.5)</code> versus <code>1.5</code>. A local language model then fixed 7 of the 56 crashes the rules missed, checked by hand.</p>
        </div>
      </div></section>
    </main>
  );
}
