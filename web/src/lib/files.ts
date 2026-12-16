import type { DocFile } from "./api";

const DOC_EXT = /\.(md|py)$/i;
const SKIP_DIR = /(^|\/)(\.[^/]+|node_modules|__pycache__|venv|\.venv|site-packages|build|dist)\//;

export interface PickResult {
  files: DocFile[];
  ignored: string[];
}

export interface PickedFile {
  file: File;
  path: string;
}

/** Files from an <input type=file> (single files, or a whole folder with webkitdirectory). */
export function fromInput(list: FileList): PickedFile[] {
  return Array.from(list).map((file) => ({
    file,
    path: (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name,
  }));
}

/** Files and folders dropped on the page, walking into directories. */
export async function fromDrop(dt: DataTransfer): Promise<PickedFile[]> {
  const entries = Array.from(dt.items)
    .map((i) => i.webkitGetAsEntry())
    .filter((e): e is FileSystemEntry => !!e);
  if (entries.length === 0) {
    return Array.from(dt.files).map((file) => ({ file, path: file.name }));
  }
  const out: PickedFile[] = [];
  const walk = async (e: FileSystemEntry): Promise<void> => {
    if (e.isFile) {
      const file = await new Promise<File>((ok, err) => (e as FileSystemFileEntry).file(ok, err));
      out.push({ file, path: e.fullPath.replace(/^\//, "") });
    } else if (e.isDirectory) {
      const reader = (e as FileSystemDirectoryEntry).createReader();
      for (;;) {
        const batch = await new Promise<FileSystemEntry[]>((ok, err) => reader.readEntries(ok, err));
        if (batch.length === 0) break;
        for (const child of batch) await walk(child);
      }
    }
  };
  for (const e of entries) await walk(e);
  return out;
}

/**
 * Keep Markdown and Python files, skip vendored/hidden folders, and strip the picked
 * folder's own name from the paths when everything sits inside one folder.
 */
export async function readPicked(picked: PickedFile[]): Promise<PickResult> {
  const files: DocFile[] = [];
  const ignored: string[] = [];
  const roots = new Set(picked.map((p) => p.path.split("/")[0]));
  const stripRoot = roots.size === 1 && picked.every((p) => p.path.includes("/"));
  for (const { file, path: raw } of picked) {
    let path = raw.replace(/\\/g, "/");
    if (stripRoot) path = path.split("/").slice(1).join("/");
    if (!DOC_EXT.test(path) || SKIP_DIR.test(path)) {
      ignored.push(path);
      continue;
    }
    if (file.size > 1_000_000) {
      ignored.push(`${path} (over 1 MB)`);
      continue;
    }
    files.push({ path: sanitize(path), content: await file.text() });
  }
  files.sort((a, b) => a.path.localeCompare(b.path));
  return { files, ignored };
}

/** Make a path the service accepts: relative, no "..", only safe characters. */
export function sanitize(path: string): string {
  return path
    .split("/")
    .filter((p) => p && p !== "." && p !== "..")
    .map((p) => p.replace(/[^A-Za-z0-9_ .-]/g, "_").replace(/^[ .-]+/, ""))
    .filter(Boolean)
    .join("/");
}

export function mergeDocs(existing: DocFile[], incoming: DocFile[]): DocFile[] {
  const byPath = new Map(existing.map((f) => [f.path, f]));
  for (const f of incoming) byPath.set(f.path, f);
  return [...byPath.values()].sort((a, b) => a.path.localeCompare(b.path));
}

/** How many runnable examples a doc probably holds (fenced python blocks + doctest sessions). */
export function countExamples(f: DocFile): number {
  if (f.path.endsWith(".py")) return 1;
  const fences = f.content.match(/^\s*(```|~~~)\s*(python|py|python3)\s*$/gim)?.length ?? 0;
  // A doctest session starts at a ">>>" line that does not continue a previous one.
  let sessions = 0;
  let inSession = false;
  for (const line of f.content.split("\n")) {
    const t = line.trim();
    if (t.startsWith(">>>")) {
      if (!inSession) sessions++;
      inSession = true;
    } else if (t === "") {
      inSession = false;
    }
  }
  return fences + sessions;
}
