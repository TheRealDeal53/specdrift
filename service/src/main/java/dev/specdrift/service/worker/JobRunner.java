package dev.specdrift.service.worker;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.Job;
import java.util.Optional;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

/** Executes one attempt of one job: claim, run the engine with lease heartbeats, record the outcome. */
@Component
public class JobRunner {
    private static final Logger log = LoggerFactory.getLogger(JobRunner.class);

    private final JobTransitions transitions;
    private final EngineClient engine;
    private final ObjectMapper json;
    private final SpecDriftProperties props;
    private final ScheduledExecutorService heartbeats = Executors.newSingleThreadScheduledExecutor(
            Thread.ofPlatform().name("lease-heartbeat").daemon().factory());

    public JobRunner(JobTransitions transitions, EngineClient engine, ObjectMapper json, SpecDriftProperties props) {
        this.transitions = transitions;
        this.engine = engine;
        this.json = json;
        this.props = props;
    }

    public void run(String jobId) {
        String owner = props.worker().id() + "/" + Thread.currentThread().getName();
        Optional<Job> claimed;
        try {
            claimed = transitions.claim(jobId, owner);
        } catch (ObjectOptimisticLockingFailureException e) {
            log.debug("job {} was claimed concurrently by another worker", jobId);
            return;
        }
        if (claimed.isEmpty()) {
            return;   // duplicate delivery, cancelled, or not yet due
        }
        Job job = claimed.get();
        long period = Math.max(50, props.worker().lease().toMillis() / 3);
        ScheduledFuture<?> beat = heartbeats.scheduleAtFixedRate(() -> {
            try {
                transitions.heartbeat(jobId, owner);
            } catch (RuntimeException e) {
                log.warn("job {}: heartbeat failed: {}", jobId, e.toString());
            }
        }, period, period, TimeUnit.MILLISECONDS);
        try {
            EngineClient.EngineOutcome outcome = engine.run(toEngineJob(job), event -> onEvent(jobId, owner, event));
            transitions.succeed(jobId, owner, outcome);
        } catch (EngineClient.EngineException e) {
            transitions.fail(jobId, owner, e.getMessage(), e.isRetryable());
        } catch (RuntimeException e) {
            log.error("job {}: unexpected worker error", jobId, e);
            transitions.fail(jobId, owner, e.getClass().getSimpleName() + ": " + e.getMessage(), true);
        } finally {
            beat.cancel(false);
        }
    }

    private void onEvent(String jobId, String owner, JsonNode event) {
        switch (event.path("type").asString("")) {
            case "stage" -> transitions.recordStage(jobId, owner, event.path("stage").asString("working"));
            case "verdict" -> transitions.recordVerdict(jobId, event.path("verdict"));
            case "repair" -> transitions.recordRepair(jobId, event.path("repair"));
            default -> { }
        }
    }

    private EngineClient.EngineJob toEngineJob(Job job) {
        JsonNode overrides = null;
        if (job.getOverridesJson() != null) {
            try {
                overrides = json.readTree(job.getOverridesJson());
            } catch (JacksonException e) {
                throw new IllegalStateException("stored overrides are not valid JSON", e);
            }
        }
        return new EngineClient.EngineJob(job.getId(), job.getConfigPath(), overrides, job.getRanker(),
                job.getBudgetSeconds(), job.isRepair());
    }
}
