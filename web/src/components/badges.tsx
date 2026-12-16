"use client";

import { KIND_INFO, STAGES, type JobState, type RepairStatus, type VerdictKind } from "@/lib/api";
import { Pill, Spinner, type Tone } from "./ui";

export const KIND_TONE: Record<VerdictKind, Tone> = {
  BROKEN: "red",
  BEHAVIOR_CHANGE: "amber",
  COSMETIC_CHANGE: "gray",
  TIMEOUT: "red",
  FLAKY: "amber",
  ENV_FAILURE: "gray",
  PREEXISTING_FAILURE: "gray",
  FIXED: "blue",
  NOT_RUN: "gray",
  PASS: "green",
};

export function KindBadge({ kind }: { kind: VerdictKind }) {
  const info = KIND_INFO[kind] ?? { label: kind, help: "" };
  return (
    <Pill tone={KIND_TONE[kind] ?? "gray"} title={info.help}>
      {info.label}
    </Pill>
  );
}

const STATE: Record<JobState, { tone: Tone; label: string }> = {
  QUEUED: { tone: "gray", label: "Queued" },
  RUNNING: { tone: "accent", label: "Running" },
  RETRY_WAIT: { tone: "amber", label: "Retrying" },
  SUCCEEDED: { tone: "green", label: "Done" },
  DEAD_LETTERED: { tone: "red", label: "Failed" },
  CANCELLED: { tone: "gray", label: "Cancelled" },
};

export function StateBadge({ state, stage }: { state: JobState; stage?: string | null }) {
  const s = STATE[state];
  const live = state === "RUNNING" || state === "QUEUED";
  return (
    <Pill tone={s.tone}>
      {live && <Spinner className="size-2.5! border-[1.5px]!" />}
      {state === "RUNNING" && stage ? (STAGES[stage] ?? stage) : s.label}
    </Pill>
  );
}

const REPAIR: Record<RepairStatus, { tone: Tone; label: string }> = {
  PENDING_REVIEW: { tone: "accent", label: "Needs review" },
  REJECTED_BY_VERIFIER: { tone: "gray", label: "No verified fix" },
  APPROVED: { tone: "green", label: "Approved" },
  REJECTED: { tone: "red", label: "Rejected" },
};

export function RepairBadge({ status }: { status: RepairStatus }) {
  const r = REPAIR[status];
  return <Pill tone={r.tone}>{r.label}</Pill>;
}
