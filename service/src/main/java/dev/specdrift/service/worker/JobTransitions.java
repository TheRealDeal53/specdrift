package dev.specdrift.service.worker;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobRepository;
import dev.specdrift.service.job.JobState;
import dev.specdrift.service.job.RetryPolicy;
import dev.specdrift.service.outbox.OutboxEvent;
import dev.specdrift.service.outbox.OutboxRepository;
import dev.specdrift.service.review.DeadLetter;
import dev.specdrift.service.review.DeadLetterRepository;
import dev.specdrift.service.review.RepairRecord;
import dev.specdrift.service.review.RepairRepository;
import dev.specdrift.service.review.VerdictRecord;
import dev.specdrift.service.review.VerdictRepository;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;

/**
 * Every state change a worker makes, each in its own short transaction. Completion and
 * failure are fenced by the lease: a worker whose lease expired (and whose job was retried
 * elsewhere) cannot overwrite the newer attempt's outcome.
 */
@Service
public class JobTransitions {
    private static final Logger log = LoggerFactory.getLogger(JobTransitions.class);

    private final JobRepository jobs;
    private final VerdictRepository verdicts;
    private final RepairRepository repairs;
    private final OutboxRepository outbox;
    private final DeadLetterRepository deadLetters;
    private final RetryPolicy retryPolicy;
    private final SpecDriftProperties props;
    private final Clock clock;

    public JobTransitions(JobRepository jobs, VerdictRepository verdicts, RepairRepository repairs,
                          OutboxRepository outbox, DeadLetterRepository deadLetters, RetryPolicy retryPolicy,
                          SpecDriftProperties props, Clock clock) {
        this.jobs = jobs;
        this.verdicts = verdicts;
        this.repairs = repairs;
        this.outbox = outbox;
        this.deadLetters = deadLetters;
        this.retryPolicy = retryPolicy;
        this.props = props;
        this.clock = clock;
    }

    /** Claims the job if it is due. Concurrent claimers lose on the @Version check. */
    @Transactional
    public Optional<Job> claim(String jobId, String owner) {
        Instant now = clock.instant();
        Job job = jobs.findById(jobId).orElse(null);
        if (job == null || !job.isDue(now)) {
            return Optional.empty();
        }
        job.claim(owner, props.worker().lease(), now);
        return Optional.of(jobs.saveAndFlush(job));
    }

    @Transactional
    public boolean heartbeat(String jobId, String owner) {
        Job job = jobs.findById(jobId).orElse(null);
        if (job == null || !job.isLeasedBy(owner)) {
            return false;
        }
        job.heartbeat(props.worker().lease(), clock.instant());
        return true;
    }

    @Transactional
    public void recordStage(String jobId, String owner, String stage) {
        jobs.findById(jobId).filter(j -> j.isLeasedBy(owner)).ifPresent(j -> j.recordStage(stage, clock.instant()));
    }

    @Transactional
    public void recordVerdict(String jobId, JsonNode v) {
        String exampleId = v.path("example_id").asString();
        VerdictRecord rec = verdicts.findByJobIdAndExampleId(jobId, exampleId)
                .orElseGet(() -> new VerdictRecord(jobId, exampleId));
        Integer rank = v.path("rank").isNumber() ? v.path("rank").asInt() : null;
        rec.update(v.path("kind").asString(), rank, v.path("reason").asString(null), v.toString());
        verdicts.save(rec);
    }

    @Transactional
    public void recordRepair(String jobId, JsonNode r) {
        String exampleId = r.path("example_id").asString();
        RepairRecord rec = repairs.findByJobIdAndExampleId(jobId, exampleId)
                .orElseGet(() -> new RepairRecord(jobId, exampleId));
        rec.updateFromEngine(r.path("status").asString(), r.toString());
        repairs.save(rec);
    }

    @Transactional
    public boolean succeed(String jobId, String owner, EngineClient.EngineOutcome out) {
        Job job = jobs.findById(jobId).orElseThrow();
        if (!job.isLeasedBy(owner)) {
            log.warn("job {}: lost lease before completion; discarding stale result", jobId);
            return false;
        }
        job.succeed(String.valueOf(out.summary()), out.apiChanges() == null ? null : out.apiChanges().toString(),
                out.oldVersion(), out.newVersion(), out.docsRoot(), clock.instant());
        return true;
    }

    @Transactional
    public void fail(String jobId, String owner, String error, boolean retryable) {
        Job job = jobs.findById(jobId).orElseThrow();
        if (owner != null && !job.isLeasedBy(owner)) {
            log.warn("job {}: lost lease before failure was recorded; ignoring", jobId);
            return;
        }
        recordFailure(job, error, retryable);
    }

    /** Called by the sweeper for workers that died without reporting. */
    @Transactional
    public void expireLease(String jobId) {
        Job job = jobs.findById(jobId).orElse(null);
        Instant now = clock.instant();
        if (job == null || job.getState() != JobState.RUNNING || job.getLeaseExpiresAt() == null
                || job.getLeaseExpiresAt().isAfter(now)) {
            return;
        }
        log.warn("job {}: lease held by {} expired; recovering", jobId, job.getLeaseOwner());
        recordFailure(job, "worker lease expired (worker crashed or stalled)", true);
    }

    private void recordFailure(Job job, String error, boolean retryable) {
        Instant now = clock.instant();
        Duration delay = job.fail(error, retryable, retryPolicy, now);
        if (delay != null) {
            outbox.save(OutboxEvent.jobReady(job.getId(), now.plus(delay), now));
            log.info("job {}: attempt {}/{} failed, retrying in {} ms: {}", job.getId(), job.getAttempts(),
                    job.getMaxAttempts(), delay.toMillis(), error);
        } else {
            deadLetters.save(new DeadLetter(job.getId(), error, job.getAttempts(), now));
            log.warn("job {}: dead-lettered after {} attempt(s): {}", job.getId(), job.getAttempts(), error);
        }
    }
}
