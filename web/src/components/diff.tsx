"use client";

/** Renders a unified diff; added/removed lines are also announced to screen readers. */
export function Diff({ text, className = "" }: { text: string; className?: string }) {
  const lines = text.replace(/\n$/, "").split("\n").filter((l) => !/^=+$/.test(l) && !l.startsWith("Index: "));
  return (
    <pre className={`code p-0! ${className}`} aria-label="Proposed change">
      <div className="py-2">
        {lines.map((line, i) => {
          let cls = "";
          let sr = "";
          if (line.startsWith("+++") || line.startsWith("---")) cls = "text-muted";
          else if (line.startsWith("@@")) cls = "text-blue";
          else if (line.startsWith("+")) {
            cls = "diff-add";
            sr = "added: ";
          } else if (line.startsWith("-")) {
            cls = "diff-del";
            sr = "removed: ";
          } else if (line.startsWith("\\")) cls = "text-muted";
          return (
            <div key={i} className={`px-3 ${cls}`}>
              {sr && <span className="sr-only">{sr}</span>}
              {line || " "}
            </div>
          );
        })}
      </div>
    </pre>
  );
}

/** Example source with an optional highlighted line (1-based, relative to the example). */
export function CodeBlock({ code, highlight, className = "" }: { code: string; highlight?: number | null; className?: string }) {
  const lines = code.replace(/\n$/, "").split("\n");
  return (
    <pre className={`code p-0! ${className}`}>
      <div className="py-2">
        {lines.map((l, i) => (
          <div key={i} className={`flex ${highlight === i + 1 ? "diff-del" : ""}`}>
            <span className="w-10 shrink-0 select-none pr-3 text-right text-muted/60">{i + 1}</span>
            <span className="pr-3">{l || " "}</span>
          </div>
        ))}
      </div>
    </pre>
  );
}
