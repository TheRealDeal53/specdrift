import type { Metadata } from "next";
import Checker from "./Checker";

export const metadata: Metadata = { title: "Check your code", description: "Paste Python code and see which numpy 2, pandas 3 or networkx 3 API changes it hits, with suggested fixes." };

export default function Page() {
  return (
    <main className="band"><div className="wrap">
      <div className="head">
        <h1>Check your code</h1>
        <p className="lede">Paste a script or notebook cell. SpecDrift resolves every name through your imports and checks it against the API changes it measured between the two releases, then suggests fixes. It reads your code but does not run it, so behaviour changes are out of its reach.</p>
      </div>
      <Checker />
    </div></main>
  );
}
