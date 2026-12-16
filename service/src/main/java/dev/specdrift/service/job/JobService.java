package dev.specdrift.service.job;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.outbox.OutboxEvent;
import dev.specdrift.service.outbox.OutboxRepository;
import dev.specdrift.service.review.DeadLetter;
import dev.specdrift.service.review.DeadLetterRepository;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public class JobService {

    /**
     * {@code inputs} fingerprints what the scan reads (suite file, docs). It is part of the
     * request's execution key, so the same request after the docs changed is new work.
     */
    public record SubmitRequest(String tenant, String project, String configPath, JsonNode overrides, String ranker,
                                Double budgetSeconds, Boolean repair, String inputs) {
        public SubmitRequest(String tenant, String project, String configPath, JsonNode overrides, String ranker,
                             Double budgetSeconds, Boolean repair) {
            this(tenant, project, configPath, overrides, ranker, budgetSeconds, repair, null);
        }
    }

    public record Submission(Job job, boolean created) {
    }

    public static class QuotaExceededException extends RuntimeException {
        public QuotaExceededException(String tenant, int limit) {
            super("tenant " + tenant + " exceeded its quota of " + limit + " jobs per 24 hours");
        }
    }

    public static class NotFoundException extends RuntimeException {
        public NotFoundException(String what) {
            super(what + " not found");
        }
    }

    private final JobRepository jobs;
    private final OutboxRepository outbox;
    private final DeadLetterRepository deadLetters;
    private final SpecDriftProperties props;
    private final TransactionTemplate tx;
    private final ObjectMapper json;
    private final Clock clock;

    public JobService(JobRepository jobs, OutboxRepository outbox, DeadLetterRepository deadLetters,
                      SpecDriftProperties props, TransactionTemplate tx, ObjectMapper json, Clock clock) {
        this.jobs = jobs;
        this.outbox = outbox;
        this.deadLetters = deadLetters;
        this.props = props;
        this.tx = tx;
        this.json = json;
        this.clock = clock;
    }

    /**
     * Idempotent submit. The job row and its outbox event commit together, so a job is never
     * created without being scheduled, nor scheduled without existing. A concurrent duplicate
     * loses on the unique execution key and gets the winner's job back.
     */
    public Submission submit(SubmitRequest req, String idempotencyKey) {
        boolean repair = req.repair() == null || req.repair();
        String overrides = req.overrides() == null || req.overrides().isNull() ? null : canonicalJson(req.overrides());
        String key = idempotencyKey != null && !idempotencyKey.isBlank()
                ? ExecutionKeys.forIdempotencyKey(req.tenant(), idempotencyKey)
                : ExecutionKeys.forRequest(req.tenant(), req.project(), req.configPath(), overrides, req.ranker(),
                        req.budgetSeconds(), repair, req.inputs());
        var existing = jobs.findByExecutionKey(key);
        if (existing.isPresent()) {
            return new Submission(existing.get(), false);
        }
        try {
            Job created = tx.execute(s -> {
                Instant now = clock.instant();
                int limit = props.quota().jobsPerDay();
                if (limit > 0 && jobs.countByTenantAndCreatedAtAfter(req.tenant(), now.minus(Duration.ofDays(1))) >= limit) {
                    throw new QuotaExceededException(req.tenant(), limit);
                }
                Job job = jobs.save(new Job(key, req.tenant(), req.project(), req.configPath(), overrides, req.ranker(),
                        req.budgetSeconds(), repair, props.retry().maxAttempts(), now));
                outbox.save(OutboxEvent.jobReady(job.getId(), now, now));
                return job;
            });
            return new Submission(created, true);
        } catch (DataIntegrityViolationException race) {
            return new Submission(jobs.findByExecutionKey(key).orElseThrow(() -> race), false);
        }
    }

    public Job get(String id) {
        return jobs.findById(id).orElseThrow(() -> new NotFoundException("job " + id));
    }

    public List<Job> list(JobState state, String project, int limit) {
        var page = PageRequest.of(0, Math.max(1, Math.min(limit, 500)));
        if (project != null && !project.isBlank()) {
            return jobs.findByProjectOrderByCreatedAtDesc(project, page);
        }
        return state == null ? jobs.findByOrderByCreatedAtDesc(page) : jobs.findByStateOrderByCreatedAtDesc(state, page);
    }

    public Job cancel(String id) {
        return tx.execute(s -> {
            Job job = get(id);
            job.cancel(clock.instant());
            return job;
        });
    }

    /** Operator action: put a dead-lettered job back in the queue with a fresh attempt budget. */
    public Job replay(long deadLetterId) {
        return tx.execute(s -> {
            DeadLetter dl = deadLetters.findById(deadLetterId)
                    .orElseThrow(() -> new NotFoundException("dead letter " + deadLetterId));
            Instant now = clock.instant();
            dl.markReplayed(now);
            Job job = get(dl.getJobId());
            job.replay(now);
            outbox.save(OutboxEvent.jobReady(job.getId(), now, now));
            return job;
        });
    }

    /** Key-sorted JSON so semantically equal overrides produce the same execution key. */
    String canonicalJson(JsonNode node) {
        return json.writeValueAsString(sortKeys(json.convertValue(node, Object.class)));
    }

    @SuppressWarnings("unchecked")
    private static Object sortKeys(Object v) {
        if (v instanceof Map<?, ?> m) {
            Map<String, Object> sorted = new TreeMap<>();
            m.forEach((k, val) -> sorted.put(String.valueOf(k), sortKeys(val)));
            return sorted;
        }
        if (v instanceof List<?> l) {
            List<Object> out = new ArrayList<>(l.size());
            l.forEach(x -> out.add(sortKeys(x)));
            return out;
        }
        return v;
    }
}
