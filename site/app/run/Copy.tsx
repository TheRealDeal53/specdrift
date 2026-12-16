"use client";
import { useState } from "react";

export default function Copy({ text }: { text: string }) {
  const [done, setDone] = useState(false);
  return (
    <div className="cmd">
      <pre>{text}</pre>
      <button onClick={async () => { try { await navigator.clipboard.writeText(text); setDone(true); setTimeout(() => setDone(false), 1500); } catch { /* refused */ } }}>{done ? "Copied" : "Copy"}</button>
    </div>
  );
}
