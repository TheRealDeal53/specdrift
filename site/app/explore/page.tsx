import type { Metadata } from "next";
import Explorer from "./Explorer";

export const metadata: Metadata = { title: "Explore the results", description: "Every documentation example SpecDrift ran on numpy, pandas and networkx, with both releases' output, the verdict and verified repairs." };

export default function Page() {
  return (
    <main className="band"><div className="wrap">
      <div className="head">
        <h1>Explore the results</h1>
        <p className="lede">Every documentation example SpecDrift ran, twice on each release. Open one to see the code, what each release printed, the verdict and, where it found one, the repair it proved.</p>
      </div>
      <Explorer />
    </div></main>
  );
}
