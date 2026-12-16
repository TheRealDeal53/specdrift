import type { Metadata } from "next";
import Copy from "./Copy";

export const metadata: Metadata = { title: "Run it yourself", description: "Run the full SpecDrift engine on any Python library: diff two releases, execute the docs in sandboxes, get a report." };

const steps: { h: string; p: string; cmd?: string }[] = [
  { h: "Get the engine", p: "Python 3.11 or later. The engine needs no services: it runs on a laptop.",
    cmd: "git clone https://github.com/TheRealDeal53/specdrift\ncd specdrift/engine\npython3 -m venv .venv && source .venv/bin/activate\npip install -e ." },
  { h: "Describe the upgrade", p: "A suite file names the library, the two releases to compare and how to run the examples. This is the networkx suite behind the results on this site.",
    cmd: `# suite.toml
[suite]
name = "networkx 2.8.8 -> 3.0"
library = "networkx"
docs = ["docs"]

[corpus]
prelude = ["import networkx as nx"]

[old]
python = "python3.12"
requirements = ["networkx==2.8.8", "numpy==1.26.4", "scipy==1.13.1"]

[new]
python = "python3.12"
requirements = ["networkx==3.0", "numpy==1.26.4", "scipy==1.13.1"]

[execution]
repeats = 2
timeout_s = 20
workers = 8
ranker = "hybrid"

[repair]
enabled = true` },
  { h: "Collect the examples", p: "Write the old release's docstring examples into the suite's docs folder, or point docs at your own Markdown.",
    cmd: "specdrift corpus --config suite.toml" },
  { h: "Run the scan", p: "SpecDrift builds both environments, diffs the APIs, runs every example twice per release in a sandbox and proposes verified repairs.",
    cmd: "specdrift diff --config suite.toml          # API changes only\nspecdrift scan --config suite.toml --out report.json" },
  { h: "Read the report", p: "report.json holds every verdict, both releases' output and each accepted repair as a diff. The web app in the repository browses it the same way this site does." },
];

export default function Page() {
  return (
    <main className="band"><div className="wrap">
      <div className="head">
        <h1>Run it on any library</h1>
        <p className="lede">This site checks code against changes SpecDrift already measured. To test a library or release it hasn&apos;t seen, run the engine yourself: it executes untrusted documentation code, so it runs in sandboxes on your machine rather than on a public server.</p>
      </div>
      <ol className="ol" style={{ maxWidth: 820 }}>
        {steps.map(s => (
          <li key={s.h}><div style={{ display: "grid", gap: 10 }}>
            <h3>{s.h}</h3><p className="soft">{s.p}</p>
            {s.cmd && <Copy text={s.cmd} />}
          </div></li>
        ))}
      </ol>
    </div></main>
  );
}
