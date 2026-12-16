"use client";

import { useRef, useState } from "react";
import type { DocFile } from "@/lib/api";
import { countExamples, fromDrop, fromInput, mergeDocs, readPicked, sanitize } from "@/lib/files";
import { Button } from "./ui";

/** Collects the documentation to scan: drop files or folders, pick them, or paste Markdown. */
export function DocsPicker({ value, onChange, error }: {
  value: DocFile[];
  onChange: (docs: DocFile[]) => void;
  error?: string;
}) {
  const filesRef = useRef<HTMLInputElement>(null);
  const folderRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [ignored, setIgnored] = useState<string[]>([]);
  const [paste, setPaste] = useState<{ path: string; content: string } | null>(null);
  const [preview, setPreview] = useState<string | null>(null);

  const add = async (picked: Promise<Parameters<typeof readPicked>[0]> | Parameters<typeof readPicked>[0]) => {
    const result = await readPicked(await picked);
    setIgnored(result.ignored);
    onChange(mergeDocs(value, result.files));
  };

  const total = value.reduce((n, f) => n + countExamples(f), 0);
  const shown = value.find((f) => f.path === preview);

  return (
    <div>
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          add(fromDrop(e.dataTransfer));
        }}
        className={`rounded-lg border-2 border-dashed px-4 py-6 text-center transition ${
          dragging ? "border-accent bg-accent-soft" : error ? "border-red/50" : "border-border"
        }`}
      >
        <p className="text-sm">
          Drop your <span className="font-medium">docs folder</span> or <span className="font-medium">.md / .py files</span> here
        </p>
        <p className="mt-1 text-xs text-muted">
          Every <code className="font-mono">```python</code> block and <code className="font-mono">&gt;&gt;&gt;</code> session becomes a test.
          Other file types are skipped.
        </p>
        <div className="mt-3 flex flex-wrap justify-center gap-2">
          <Button type="button" size="sm" onClick={() => filesRef.current?.click()}>
            Choose files
          </Button>
          <Button type="button" size="sm" onClick={() => folderRef.current?.click()}>
            Choose folder
          </Button>
          <Button type="button" size="sm" onClick={() => setPaste({ path: value.length ? "notes.md" : "README.md", content: "" })}>
            Paste Markdown
          </Button>
        </div>
        <input
          ref={filesRef}
          type="file"
          multiple
          accept=".md,.py,text/markdown,text/x-python"
          className="hidden"
          onChange={(e) => {
            if (e.target.files) add(fromInput(e.target.files));
            e.target.value = "";
          }}
        />
        <input
          ref={folderRef}
          type="file"
          className="hidden"
          {...{ webkitdirectory: "", directory: "" }}
          onChange={(e) => {
            if (e.target.files) add(fromInput(e.target.files));
            e.target.value = "";
          }}
        />
      </div>
      {error && <p className="mt-1 text-xs text-red">{error}</p>}

      {paste && (
        <div className="mt-3 rounded-lg border border-border p-3">
          <div className="mb-2 flex gap-2">
            <input
              className="field font-mono text-xs!"
              value={paste.path}
              onChange={(e) => setPaste({ ...paste, path: e.target.value })}
              aria-label="File name"
            />
          </div>
          <textarea
            className="field h-48 font-mono text-xs!"
            placeholder={"# Quickstart\n\n```python\nimport mylib\nprint(mylib.hello())\n```"}
            value={paste.content}
            onChange={(e) => setPaste({ ...paste, content: e.target.value })}
          />
          <div className="mt-2 flex justify-end gap-2">
            <Button type="button" size="sm" variant="ghost" onClick={() => setPaste(null)}>
              Cancel
            </Button>
            <Button
              type="button"
              size="sm"
              variant="primary"
              disabled={!paste.content.trim()}
              onClick={() => {
                let path = sanitize(paste.path) || "README.md";
                if (!/\.(md|py)$/i.test(path)) path += ".md";
                onChange(mergeDocs(value, [{ path, content: paste.content }]));
                setPaste(null);
              }}
            >
              Add file
            </Button>
          </div>
        </div>
      )}

      {value.length > 0 && (
        <div className="mt-3 rounded-lg border border-border">
          <div className="flex items-center justify-between border-b border-border px-3 py-2 text-xs text-muted">
            <span>
              {value.length} file{value.length === 1 ? "" : "s"} · about {total} runnable example{total === 1 ? "" : "s"}
            </span>
            <button type="button" className="hover:text-red" onClick={() => onChange([])}>
              Remove all
            </button>
          </div>
          <ul className="max-h-64 overflow-y-auto">
            {value.map((f) => {
              const n = countExamples(f);
              return (
                <li key={f.path} className="flex items-center justify-between gap-3 px-3 py-1.5 text-sm hover:bg-panel-2">
                  <button
                    type="button"
                    className="min-w-0 truncate text-left font-mono text-xs hover:text-accent"
                    onClick={() => setPreview(preview === f.path ? null : f.path)}
                  >
                    {f.path}
                  </button>
                  <span className="flex shrink-0 items-center gap-3 text-xs text-muted">
                    <span className={n === 0 ? "text-amber" : ""}>{n === 0 ? "no examples" : `${n} example${n === 1 ? "" : "s"}`}</span>
                    <button
                      type="button"
                      aria-label={`Remove ${f.path}`}
                      className="hover:text-red"
                      onClick={() => onChange(value.filter((x) => x.path !== f.path))}
                    >
                      ✕
                    </button>
                  </span>
                </li>
              );
            })}
          </ul>
          {shown && <pre className="code m-3 max-h-72">{shown.content}</pre>}
        </div>
      )}
      {ignored.length > 0 && (
        <p className="mt-2 text-xs text-muted">
          Skipped {ignored.length} file{ignored.length === 1 ? "" : "s"} that are not .md or .py
          {ignored.length <= 4 ? `: ${ignored.join(", ")}` : ""}.
        </p>
      )}
    </div>
  );
}
