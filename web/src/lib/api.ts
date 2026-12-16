// Typed client for the SpecDrift job service. Every call goes to /api, which next.config.ts
// proxies to the service, so the browser never needs CORS or the service's address.

export type JobState = "QUEUED" | "RUNNING" | "RETRY_WAIT" | "SUCCEEDED" | "DEAD_LETTERED" | "CANCELLED";

export type VerdictKind =
  | "PASS" | "BROKEN" | "BEHAVIOR_CHANGE" | "COSMETIC_CHANGE" | "FLAKY" | "ENV_FAILURE"
  | "PREEXISTING_FAILURE" | "FIXED" | "TIMEOUT" | "NOT_RUN";

export interface Summary {
  examples: number;
  executed: number;
  regressions: number;
  by_kind: Partial<Record<VerdictKind, number>>;
  execution_seconds: number;
  budget_s: number;
  repairs_pending_review: number;
  repairs_rejected: number;
  wall_seconds: number;
}

export interface ApiChange {
  symbol: string;
  kind: string;
  detail: string;
  hints: Record<string, unknown>;
}

export interface Job {
  id: string;
  tenant: string;
  project: string;
  state: JobState;
  stage: string | null;
  attempts: number;
  maxAttempts: number;
  nextAttemptAt: string | null;
  leaseOwner: string | null;
  lastError: string | null;
  summary: Summary | null;
  apiChanges: ApiChange[] | null;
  oldVersion: string | null;
  newVersion: string | null;
  ranker: string | null;
  budgetSeconds: number | null;
  createdAt: string;
  updatedAt: string;
}

export interface ExecResult {
  status: string;
  duration_s: number;
  stdout: string;
  stderr: string;
  exc_type: string | null;
  exc_message: string | null;
  exc_line: number | null;
  observations: [number, string][];
  cached: boolean;
}

export interface ExampleRef {
  source: string;
  line: number;
  heading: string | null;
  style: "block" | "doctest" | string;
  code: string;
}

export interface Verdict {
  id: number;
  exampleId: string;
  kind: VerdictKind;
  rank: number | null;
  reason: string;
  detail: {
    matched_symbols?: string[];
    doc_mismatch?: boolean;
    old?: ExecResult[];
    new?: ExecResult[];
    example?: ExampleRef;
  };
}

export interface RepairAttempt {
  source: string;
  rationale: string;
  code: string;
  accepted: boolean;
  reasons: string[];
  diff: string;
}

export type RepairStatus = "PENDING_REVIEW" | "REJECTED_BY_VERIFIER" | "APPROVED" | "REJECTED";

export interface Repair {
  id: number;
  exampleId: string;
  status: RepairStatus;
  reviewer: string | null;
  reviewComment: string | null;
  reviewedAt: string | null;
  detail: { attempts?: RepairAttempt[]; accepted?: RepairAttempt | null };
}

export interface DocFile {
  path: string;
  content: string;
}

export interface Project {
  name: string;
  tenant: string;
  managed: boolean;
  library: string | null;
  pipPackage: string | null;
  oldPython: string | null;
  oldVersion: string | null;
  newPython: string | null;
  newVersion: string | null;
  extraRequirements: string[];
  repository: string | null;
  createdAt: string;
  updatedAt: string;
  lastJob: { id: string; state: JobState; summary: Summary | null; createdAt: string } | null;
}

export interface ProjectDetail {
  project: Project;
  docs: DocFile[];
  changelog: string;
}

export interface ProjectInput {
  name?: string;
  pipPackage: string;
  importName?: string;
  oldVersion: string;
  newVersion: string;
  oldPython: string;
  newPython: string;
  extraRequirements: string[];
  changelog?: string;
  repository?: string;
  docs?: DocFile[];
}

export interface PatchedFile {
  path: string;
  original: string;
  patched: string;
  applied: string[];
  skipped: { exampleId: string; reason: string }[];
}

export interface PatchSet {
  jobId: string;
  files: PatchedFile[];
  applied: number;
  skipped: number;
  approved: number;
}

export interface Runtime {
  name: string;
  version: string;
}

export interface DeadLetter {
  id: number;
  jobId: string;
  reason: string;
  attempts: number;
  createdAt: string;
}

export interface Workers {
  active: number;
  queued: number;
  capacity: number;
  threads: number;
}

export interface PypiInfo {
  name: string;
  summary: string;
  latest: string;
  versions: string[];
  requiresPython: string | null;
}

export class ApiError extends Error {
  readonly status: number;
  readonly fields: Record<string, string>;
  constructor(status: number, message: string, fields: Record<string, string> = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      cache: "no-store",
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiError(0, "Cannot reach the SpecDrift service. Is it running?");
  }
  if (res.status === 204) return undefined as T;
  if (!res.ok) {
    let detail = res.statusText;
    let fields: Record<string, string> = {};
    try {
      const body = await res.json();
      detail = body.detail ?? body.title ?? detail;
      fields = body.fields ?? {};
    } catch {
      if (res.status >= 500) detail = "The SpecDrift service is not responding (is it running on :8080?)";
    }
    throw new ApiError(res.status, detail, fields);
  }
  return res.json() as Promise<T>;
}

// randomUUID needs a secure context; plain-http LAN access falls back to a random string.
const newKey = () =>
  globalThis.crypto?.randomUUID?.() ?? `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;

const json = (method: string, body?: unknown): RequestInit => ({
  method,
  body: body === undefined ? undefined : JSON.stringify(body),
});

export const api = {
  projects: () => request<Project[]>("/api/projects"),
  project: (name: string) => request<ProjectDetail>(`/api/projects/${encodeURIComponent(name)}`),
  createProject: (input: ProjectInput) => request<Project>("/api/projects", json("POST", input)),
  updateProject: (name: string, input: ProjectInput) =>
    request<Project>(`/api/projects/${encodeURIComponent(name)}`, json("PUT", input)),
  deleteProject: (name: string) => request<void>(`/api/projects/${encodeURIComponent(name)}`, json("DELETE")),
  runtimes: () => request<Runtime[]>("/api/runtimes"),

  jobs: (project?: string, limit = 50) =>
    request<Job[]>(`/api/jobs?limit=${limit}${project ? `&project=${encodeURIComponent(project)}` : ""}`),
  job: (id: string) => request<Job>(`/api/jobs/${id}`),
  verdicts: (id: string) => request<Verdict[]>(`/api/jobs/${id}/verdicts`),
  repairs: (id: string) => request<Repair[]>(`/api/jobs/${id}/repairs`),
  /** Each call is a deliberate new scan; the key only collapses retries of this one request. */
  submit: (body: { project: string; ranker?: string; budgetSeconds?: number; repair: boolean }) =>
    request<Job>("/api/jobs", {
      ...json("POST", body),
      headers: { "Idempotency-Key": newKey() },
    }),
  cancel: (id: string) => request<Job>(`/api/jobs/${id}/cancel`, json("POST")),
  review: (repairId: number, decision: "APPROVE" | "REJECT", reviewer: string, comment: string) =>
    request<Repair>(`/api/repairs/${repairId}/review`, json("POST", { decision, reviewer, comment })),
  patchedDocs: (id: string) => request<PatchSet>(`/api/jobs/${id}/patched-docs`),
  applyRepairs: (id: string) => request<PatchSet>(`/api/jobs/${id}/apply-repairs`, json("POST")),

  workers: () => request<Workers>("/api/workers"),
  deadLetters: () => request<DeadLetter[]>("/api/dead-letters"),
  replay: (id: number) => request<Job>(`/api/dead-letters/${id}/replay`, json("POST")),

  pypi: (pkg: string) => request<PypiInfo>(`/pypi/${encodeURIComponent(pkg)}`),
};

export const ACTIVE_STATES: JobState[] = ["QUEUED", "RUNNING", "RETRY_WAIT"];
export const isActive = (s: JobState) => ACTIVE_STATES.includes(s);

/** Regressions first, then the informational kinds. */
export const KIND_ORDER: VerdictKind[] = [
  "BROKEN", "BEHAVIOR_CHANGE", "TIMEOUT", "FLAKY", "ENV_FAILURE",
  "COSMETIC_CHANGE", "PREEXISTING_FAILURE", "FIXED", "NOT_RUN", "PASS",
];
export const ATTENTION: VerdictKind[] = ["BROKEN", "BEHAVIOR_CHANGE", "TIMEOUT", "FLAKY", "ENV_FAILURE"];

export const KIND_INFO: Record<VerdictKind, { label: string; help: string }> = {
  BROKEN: { label: "Broken", help: "Worked on the old release, raises on the new one." },
  BEHAVIOR_CHANGE: { label: "Output changed", help: "Runs on both, but prints or returns something different." },
  COSMETIC_CHANGE: { label: "Formatting only", help: "Output differs only in scalar repr (e.g. np.float64(1.0) vs 1.0) or float rounding noise." },
  TIMEOUT: { label: "Timeout", help: "Finished on the old release, hangs on the new one." },
  FLAKY: { label: "Flaky", help: "Repeated runs on the same release disagree." },
  ENV_FAILURE: { label: "Environment", help: "Needs network, files or packages the sandbox does not provide." },
  PREEXISTING_FAILURE: { label: "Already broken", help: "Fails on the old release too." },
  FIXED: { label: "Fixed", help: "Failed on the old release, works on the new one." },
  NOT_RUN: { label: "Not run", help: "Skipped by the time budget or a skip marker." },
  PASS: { label: "Pass", help: "Same behavior on both releases." },
};

export const STAGES: Record<string, string> = {
  starting: "Starting",
  environments: "Installing both releases",
  api_surface: "Comparing API surfaces",
  extract: "Extracting examples",
  executing: "Running examples",
  repairing: "Proposing and verifying repairs",
};
