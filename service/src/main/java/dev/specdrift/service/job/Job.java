package dev.specdrift.service.job;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;

/** A scan job. State changes only through the methods below, which enforce {@link JobState}. */
@Entity
@Table(name = "jobs")
public class Job {

    @Id
    private String id;

    @Column(name = "execution_key", nullable = false, unique = true, updatable = false)
    private String executionKey;

    @Column(nullable = false, updatable = false)
    private String tenant;

    @Column(nullable = false, updatable = false)
    private String project;

    @Column(name = "config_path", nullable = false, updatable = false)
    private String configPath;

    @Column(name = "overrides_json", updatable = false)
    private String overridesJson;

    private String ranker;

    @Column(name = "budget_seconds")
    private Double budgetSeconds;

    @Column(nullable = false)
    private boolean repair;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private JobState state;

    @Column(nullable = false)
    private int attempts;

    @Column(name = "max_attempts", nullable = false)
    private int maxAttempts;

    @Column(name = "next_attempt_at")
    private Instant nextAttemptAt;

    @Column(name = "lease_owner")
    private String leaseOwner;

    @Column(name = "lease_expires_at")
    private Instant leaseExpiresAt;

    @Column(name = "last_error")
    private String lastError;

    @Column(name = "summary_json")
    private String summaryJson;

    @Column(name = "api_changes_json")
    private String apiChangesJson;

    @Column(name = "old_version")
    private String oldVersion;

    @Column(name = "new_version")
    private String newVersion;

    private String stage;

    @Column(name = "docs_root")
    private String docsRoot;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @Version
    private long version;

    protected Job() {
        // JPA
    }

    public Job(String executionKey, String tenant, String project, String configPath, String overridesJson,
               String ranker, Double budgetSeconds, boolean repair, int maxAttempts, Instant now) {
        this.id = UUID.randomUUID().toString();
        this.executionKey = executionKey;
        this.tenant = tenant;
        this.project = project;
        this.configPath = configPath;
        this.overridesJson = overridesJson;
        this.ranker = ranker;
        this.budgetSeconds = budgetSeconds;
        this.repair = repair;
        this.maxAttempts = maxAttempts;
        this.state = JobState.QUEUED;
        this.createdAt = now;
        this.updatedAt = now;
    }

    private void moveTo(JobState next, Instant now) {
        if (!state.canTransitionTo(next)) {
            throw new IllegalTransitionException(state, next);
        }
        state = next;
        updatedAt = now;
    }

    public boolean isDue(Instant now) {
        return state == JobState.QUEUED || (state == JobState.RETRY_WAIT && (nextAttemptAt == null || !nextAttemptAt.isAfter(now)));
    }

    /** Take ownership for one attempt. The caller must persist with optimistic locking. */
    public void claim(String owner, Duration lease, Instant now) {
        if (!isDue(now)) {
            throw new IllegalStateException("job " + id + " is not due (" + state + ")");
        }
        moveTo(JobState.RUNNING, now);
        attempts++;
        leaseOwner = owner;
        leaseExpiresAt = now.plus(lease);
        nextAttemptAt = null;
        stage = "starting";
    }

    public boolean isLeasedBy(String owner) {
        return state == JobState.RUNNING && owner.equals(leaseOwner);
    }

    public void heartbeat(Duration lease, Instant now) {
        leaseExpiresAt = now.plus(lease);
        updatedAt = now;
    }

    /** Progress hint from the engine (environments, api_surface, executing, ...). */
    public void recordStage(String stage, Instant now) {
        if (state == JobState.RUNNING) {
            this.stage = stage;
            this.updatedAt = now;
        }
    }

    public void succeed(String summaryJson, String apiChangesJson, String oldVersion, String newVersion,
                        String docsRoot, Instant now) {
        moveTo(JobState.SUCCEEDED, now);
        this.stage = null;
        this.docsRoot = docsRoot;
        this.summaryJson = summaryJson;
        this.apiChangesJson = apiChangesJson;
        this.oldVersion = oldVersion;
        this.newVersion = newVersion;
        this.lastError = null;
        releaseLease();
    }

    /** Record a failed attempt; returns the delay before the next one, or null if dead-lettered. */
    public Duration fail(String error, boolean retryable, RetryPolicy policy, Instant now) {
        lastError = error;
        stage = null;
        releaseLease();
        if (!retryable || attempts >= maxAttempts) {
            moveTo(JobState.DEAD_LETTERED, now);
            return null;
        }
        Duration delay = policy.delayFor(attempts);
        moveTo(JobState.RETRY_WAIT, now);
        nextAttemptAt = now.plus(delay);
        return delay;
    }

    public void cancel(Instant now) {
        moveTo(JobState.CANCELLED, now);
        releaseLease();
    }

    /** Operator replay from the dead-letter queue: a fresh set of attempts. */
    public void replay(Instant now) {
        moveTo(JobState.QUEUED, now);
        attempts = 0;
        nextAttemptAt = null;
    }

    private void releaseLease() {
        leaseOwner = null;
        leaseExpiresAt = null;
    }

    public String getId() { return id; }
    public String getExecutionKey() { return executionKey; }
    public String getTenant() { return tenant; }
    public String getProject() { return project; }
    public String getConfigPath() { return configPath; }
    public String getOverridesJson() { return overridesJson; }
    public String getRanker() { return ranker; }
    public Double getBudgetSeconds() { return budgetSeconds; }
    public boolean isRepair() { return repair; }
    public JobState getState() { return state; }
    public int getAttempts() { return attempts; }
    public int getMaxAttempts() { return maxAttempts; }
    public Instant getNextAttemptAt() { return nextAttemptAt; }
    public String getLeaseOwner() { return leaseOwner; }
    public Instant getLeaseExpiresAt() { return leaseExpiresAt; }
    public String getLastError() { return lastError; }
    public String getSummaryJson() { return summaryJson; }
    public String getApiChangesJson() { return apiChangesJson; }
    public String getOldVersion() { return oldVersion; }
    public String getNewVersion() { return newVersion; }
    public String getStage() { return stage; }
    public String getDocsRoot() { return docsRoot; }
    public Instant getCreatedAt() { return createdAt; }
    public Instant getUpdatedAt() { return updatedAt; }
    public long getVersion() { return version; }
}
