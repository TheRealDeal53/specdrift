package dev.specdrift.service.job;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/**
 * Job lifecycle. Every transition goes through {@link #canTransitionTo}; anything not
 * listed here is a bug and is rejected.
 *
 * <pre>
 * QUEUED ──claim──▶ RUNNING ──ok──▶ SUCCEEDED
 *   ▲                 │  │
 *   │                 │  └─retryable failure / lease expired─▶ RETRY_WAIT ──due──▶ RUNNING
 *   │                 └─fatal failure or attempts exhausted─▶ DEAD_LETTERED
 *   └────────────────────────────── replay ◀────────────────────┘
 * QUEUED | RETRY_WAIT ──cancel──▶ CANCELLED
 * </pre>
 */
public enum JobState {
    QUEUED, RUNNING, RETRY_WAIT, SUCCEEDED, DEAD_LETTERED, CANCELLED;

    private static final Map<JobState, Set<JobState>> ALLOWED = Map.of(
            QUEUED, EnumSet.of(RUNNING, CANCELLED),
            RUNNING, EnumSet.of(SUCCEEDED, RETRY_WAIT, DEAD_LETTERED),
            RETRY_WAIT, EnumSet.of(RUNNING, CANCELLED, DEAD_LETTERED),
            SUCCEEDED, EnumSet.noneOf(JobState.class),
            DEAD_LETTERED, EnumSet.of(QUEUED),
            CANCELLED, EnumSet.noneOf(JobState.class));

    public boolean canTransitionTo(JobState next) {
        return ALLOWED.get(this).contains(next);
    }

    public boolean isTerminal() {
        return ALLOWED.get(this).isEmpty() || this == DEAD_LETTERED;
    }

    public boolean isClaimable() {
        return this == QUEUED || this == RETRY_WAIT;
    }
}
