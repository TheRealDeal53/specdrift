"use client";

import { cloneElement, isValidElement, useEffect, useId, useMemo, useState } from "react";
import { api, ApiError, type DocFile, type ProjectDetail, type ProjectInput, type PypiInfo } from "@/lib/api";
import { compareVersions, isPrerelease } from "@/lib/format";
import { usePolling } from "@/lib/hooks";
import { DocsPicker } from "./docs-picker";
import { Button, Card, ErrorNote, Spinner } from "./ui";

export interface ProjectFormResult {
  input: ProjectInput;
  runNow: boolean;
}

function slug(s: string) {
  return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 63);
}

/** Old default: newest release of the previous major (or minor) line, so the diff is meaningful. */
function defaultOld(versions: string[], latest: string): string {
  const finals = versions.filter((v) => !isPrerelease(v));
  const [maj, min] = latest.split(".").map(Number);
  return (
    finals.find((v) => Number(v.split(".")[0]) < maj) ??
    finals.find((v) => Number(v.split(".")[0]) === maj && Number(v.split(".")[1]) < min) ??
    finals[1] ??
    latest
  );
}

function Field({ label, error, hint, children, className = "" }: {
  label: string;
  error?: string;
  hint?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}) {
  const id = useId();
  const control = isValidElement<{ id?: string }>(children) ? cloneElement(children, { id }) : children;
  return (
    <div className={className}>
      <label className="label" htmlFor={id}>
        {label}
      </label>
      {control}
      {error ? <p className="mt-1 text-xs text-red">{error}</p> : hint ? <p className="hint">{hint}</p> : null}
    </div>
  );
}

export function ProjectForm({ initial, submitLabel, onSubmit, onCancel }: {
  initial?: ProjectDetail;
  submitLabel: string;
  onSubmit: (r: ProjectFormResult) => Promise<void>;
  onCancel?: () => void;
}) {
  const editing = !!initial;
  const p = initial?.project;
  const [pkg, setPkg] = useState(p?.pipPackage ?? "");
  const [name, setName] = useState(p?.name ?? "");
  const [nameTouched, setNameTouched] = useState(editing);
  const [importName, setImportName] = useState(p && p.library !== p.pipPackage?.replace(/-/g, "_").toLowerCase() ? (p.library ?? "") : "");
  const [oldVersion, setOldVersion] = useState(p?.oldVersion ?? "");
  const [newVersion, setNewVersion] = useState(p?.newVersion ?? "");
  const [oldPython, setOldPython] = useState(p?.oldPython ?? "");
  const [newPython, setNewPython] = useState(p?.newPython ?? "");
  const [extra, setExtra] = useState((p?.extraRequirements ?? []).join("\n"));
  const [changelog, setChangelog] = useState(initial?.changelog ?? "");
  const [repository, setRepository] = useState(p?.repository ?? "");
  const [docs, setDocs] = useState<DocFile[]>(initial?.docs ?? []);
  const [docsDirty, setDocsDirty] = useState(false);
  const [advanced, setAdvanced] = useState(!!(initial?.changelog || p?.repository || p?.extraRequirements.length));
  const [showPre, setShowPre] = useState(false);
  const [busy, setBusy] = useState<"save" | "run" | null>(null);
  const [error, setError] = useState<ApiError | Error | null>(null);

  const runtimes = usePolling(() => api.runtimes(), null, "runtimes");
  const pythons = runtimes.data ?? [];

  // PyPI lookup, debounced. `lookup.for` tells whether the result matches what is typed now.
  const [lookup, setLookup] = useState<{ for: string; info?: PypiInfo; error?: string }>({ for: "" });
  const pkgTrimmed = pkg.trim();
  useEffect(() => {
    if (!pkgTrimmed) return;
    const t = setTimeout(async () => {
      try {
        const info = await api.pypi(pkgTrimmed);
        setLookup({ for: pkgTrimmed, info });
        if (!editing || !oldVersion) {
          setNewVersion((v) => (v && info.versions.includes(v) ? v : info.latest));
          setOldVersion((v) => (v && info.versions.includes(v) ? v : defaultOld(info.versions, info.latest)));
        }
      } catch (e) {
        setLookup({ for: pkgTrimmed, error: (e as Error).message });
      }
    }, 400);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pkgTrimmed]);
  const looking = !!pkgTrimmed && lookup.for !== pkgTrimmed;
  const info = lookup.for === pkgTrimmed ? lookup.info : undefined;
  const versions = useMemo(
    () => (info?.versions ?? []).filter((v) => showPre || !isPrerelease(v) || v === oldVersion || v === newVersion),
    [info, showPre, oldVersion, newVersion],
  );

  // Python defaults once runtimes arrive: the newest interpreter for both sides.
  const newestPython = pythons.length ? pythons[pythons.length - 1].name : "";
  const effOldPython = oldPython || newestPython;
  const effNewPython = newPython || newestPython;
  const effName = nameTouched ? name : slug(pkg);

  const fields = error instanceof ApiError ? error.fields : {};
  const versionsBackwards = oldVersion && newVersion && compareVersions(oldVersion, newVersion) > 0;

  async function submit(runNow: boolean) {
    setError(null);
    setBusy(runNow ? "run" : "save");
    try {
      await onSubmit({
        runNow,
        input: {
          name: editing ? undefined : effName,
          pipPackage: pkgTrimmed,
          importName: importName.trim() || undefined,
          oldVersion: oldVersion.trim(),
          newVersion: newVersion.trim(),
          oldPython: effOldPython,
          newPython: effNewPython,
          extraRequirements: extra.split("\n").map((l) => l.trim()).filter(Boolean),
          changelog: changelog || undefined,
          repository: repository.trim() || undefined,
          docs: !editing || docsDirty ? docs : undefined,
        },
      });
    } catch (e) {
      setError(e as Error);
    } finally {
      setBusy(null);
    }
  }

  const versionInput = (value: string, set: (v: string) => void, label: string) =>
    versions.length > 0 ? (
      <select className="field font-mono" value={value} onChange={(e) => set(e.target.value)} aria-label={label}>
        {!versions.includes(value) && value && <option value={value}>{value}</option>}
        {versions.map((v) => (
          <option key={v} value={v}>
            {v}
            {v === info?.latest ? "  (latest)" : ""}
          </option>
        ))}
      </select>
    ) : (
      <input className="field font-mono" value={value} onChange={(e) => set(e.target.value)} placeholder="1.0.0" aria-label={label} />
    );

  const pythonSelect = (value: string, set: (v: string) => void, label: string) => (
    <select className="field" value={value} onChange={(e) => set(e.target.value)} aria-label={label} disabled={!pythons.length}>
      {!pythons.length && <option value="">{runtimes.loading ? "Detecting…" : "No Python 3 found"}</option>}
      {value && !pythons.some((r) => r.name === value) && <option value={value}>{value} (not installed)</option>}
      {pythons.map((r) => (
        <option key={r.name} value={r.name}>
          Python {r.version}
        </option>
      ))}
    </select>
  );

  const canSubmit = pkgTrimmed && oldVersion && newVersion && effOldPython && effNewPython && docs.length > 0 && (editing || effName);

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        submit(!editing);
      }}
      className="flex flex-col gap-5"
    >
      <Card title="Library">
        <div className="grid gap-4 p-4 md:grid-cols-2">
          <Field
            label="PyPI package"
            error={fields.pipPackage ?? (lookup.for === pkgTrimmed ? lookup.error : undefined)}
            hint={
              looking ? (
                <span className="inline-flex items-center gap-1.5"><Spinner /> Looking up on PyPI…</span>
              ) : info ? (
                <span><span className="font-medium text-fg">{info.name}</span> · {info.summary || "no description"} · {info.versions.length} releases</span>
              ) : (
                "The name you would pip install, e.g. pandas, requests, scikit-learn."
              )
            }
          >
            <input
              className="field font-mono"
              value={pkg}
              onChange={(e) => setPkg(e.target.value)}
              placeholder="requests"
              autoFocus={!editing}
              disabled={editing}
              spellCheck={false}
            />
          </Field>
          {!editing ? (
            <Field label="Project name" error={fields.name} hint="Lowercase letters, digits and dashes.">
              <input
                className="field font-mono"
                value={effName}
                onChange={(e) => {
                  setNameTouched(true);
                  setName(e.target.value);
                }}
                placeholder="requests-docs"
                spellCheck={false}
              />
            </Field>
          ) : (
            <div />
          )}
          <Field label="Old release" error={fields.oldVersion} hint="The version the docs were written for.">
            {versionInput(oldVersion, setOldVersion, "Old release")}
          </Field>
          <Field
            label="New release"
            error={fields.newVersion ?? (versionsBackwards ? "This is older than the old release." : undefined)}
            hint={
              info ? (
                <label className="inline-flex items-center gap-1.5">
                  <input type="checkbox" checked={showPre} onChange={(e) => setShowPre(e.target.checked)} />
                  Show pre-releases
                </label>
              ) : (
                "The version to check the docs against."
              )
            }
          >
            {versionInput(newVersion, setNewVersion, "New release")}
          </Field>
          <Field label="Python for the old release" error={fields.oldPython} hint="Old releases may lack wheels for new Pythons.">
            {pythonSelect(effOldPython, setOldPython, "Python for the old release")}
          </Field>
          <Field
            label="Python for the new release"
            error={fields.newPython}
            hint={info?.requiresPython ? `Latest release requires Python ${info.requiresPython}.` : undefined}
          >
            {pythonSelect(effNewPython, setNewPython, "Python for the new release")}
          </Field>
        </div>
        <div className="border-t border-border px-4 py-3">
          <button type="button" className="text-xs font-medium text-muted hover:text-fg" onClick={() => setAdvanced(!advanced)}>
            {advanced ? "▾" : "▸"} Advanced: import name, extra packages, changelog, GitHub repository
          </button>
          {advanced && (
            <div className="mt-4 grid gap-4 md:grid-cols-2">
              <Field
                label="Import name"
                error={fields.importName}
                hint={`Only if it differs from the package, e.g. sklearn for scikit-learn. Default: ${pkgTrimmed ? pkgTrimmed.replace(/-/g, "_").toLowerCase() : "derived"}.`}
              >
                <input className="field font-mono" value={importName} onChange={(e) => setImportName(e.target.value)} spellCheck={false} />
              </Field>
              <Field label="GitHub repository" error={fields.repository} hint="owner/name. New releases there start a scan via the webhook.">
                <input className="field font-mono" value={repository} onChange={(e) => setRepository(e.target.value)} placeholder="psf/requests" spellCheck={false} />
              </Field>
              <Field
                label="Extra packages (one per line)"
                error={fields.extraRequirements}
                hint="Installed next to the library on both sides, e.g. numpy<2 or pyarrow."
              >
                <textarea className="field h-24 font-mono text-xs!" value={extra} onChange={(e) => setExtra(e.target.value)} spellCheck={false} />
              </Field>
              <Field label="Changelog (optional)" error={fields.changelog} hint="Paste release notes; repairs use them as hints.">
                <textarea className="field h-24 font-mono text-xs!" value={changelog} onChange={(e) => setChangelog(e.target.value)} />
              </Field>
            </div>
          )}
        </div>
      </Card>

      <Card
        title="Documentation"
        actions={editing && !docsDirty ? <span className="text-xs text-muted">Changes replace the stored docs</span> : null}
      >
        <div className="p-4">
          <DocsPicker
            value={docs}
            onChange={(d) => {
              setDocs(d);
              setDocsDirty(true);
            }}
            error={fields.docs}
          />
        </div>
      </Card>

      <ErrorNote error={error && !(error instanceof ApiError && Object.keys(error.fields).length) ? error : null} />
      {error instanceof ApiError && Object.keys(error.fields).length > 0 && (
        <ErrorNote error="Some fields need attention (marked above)." />
      )}

      <div className="flex flex-wrap items-center justify-end gap-2">
        {onCancel && (
          <Button type="button" variant="ghost" onClick={onCancel}>
            Cancel
          </Button>
        )}
        {!editing && (
          <Button type="button" onClick={() => submit(false)} busy={busy === "save"} disabled={!canSubmit || !!busy}>
            Create only
          </Button>
        )}
        <Button type="submit" variant="primary" busy={busy === (editing ? "save" : "run")} disabled={!canSubmit || !!busy || !!versionsBackwards}>
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}
