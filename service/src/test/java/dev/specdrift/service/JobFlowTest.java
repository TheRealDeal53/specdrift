package dev.specdrift.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobRepository;
import dev.specdrift.service.job.JobState;
import dev.specdrift.service.review.DeadLetterRepository;
import dev.specdrift.service.review.RepairRepository;
import dev.specdrift.service.review.VerdictRepository;
import dev.specdrift.service.webhook.GitHubWebhookController;
import dev.specdrift.service.worker.EngineClient;
import dev.specdrift.service.worker.JobTransitions;
import dev.specdrift.service.worker.LeaseSweeper;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.HexFormat;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@SpringBootTest(properties = {
        "spring.datasource.url=jdbc:h2:mem:flow;MODE=PostgreSQL;DATABASE_TO_LOWER=TRUE;DB_CLOSE_DELAY=-1",
        "specdrift.worker.relay-interval=25ms",
        "specdrift.worker.sweep-interval=1h",
        "specdrift.worker.lease=5s",
        "specdrift.retry.base-delay=10ms",
        "specdrift.retry.max-delay=40ms",
        "specdrift.github.webhook-secret=test-secret",
        "specdrift.workspace-dir=target/test-workspace",
})
@AutoConfigureMockMvc
class JobFlowTest {

    @TestConfiguration
    static class Config {
        @Bean
        @Primary
        FakeEngine fakeEngine(ObjectMapper json) {
            return new FakeEngine(json);
        }
    }

    @Autowired MockMvc mvc;
    @Autowired ObjectMapper json;
    @Autowired JobRepository jobs;
    @Autowired VerdictRepository verdicts;
    @Autowired RepairRepository repairs;
    @Autowired DeadLetterRepository deadLetters;
    @Autowired JobTransitions transitions;
    @Autowired LeaseSweeper sweeper;
    @Autowired EngineClient engine;

    private String submit(String body, int expectStatus, String idemKey) throws Exception {
        var req = post("/api/jobs").contentType(MediaType.APPLICATION_JSON).content(body);
        if (idemKey != null) {
            req.header("Idempotency-Key", idemKey);
        }
        String resp = mvc.perform(req).andExpect(status().is(expectStatus)).andReturn().getResponse().getContentAsString();
        return json.readTree(resp).path("id").asString();
    }

    private static String body(String fake) {
        return "{\"tenant\":\"acme\",\"project\":\"tabula\",\"overrides\":{\"nonce\":\"" + UUID.randomUUID()
                + "\",\"fake\":" + fake + "}}";
    }

    private Job awaitState(String id, JobState state) throws InterruptedException {
        await(() -> jobs.findById(id).map(j -> j.getState() == state).orElse(false), "job " + id + " -> " + state);
        return jobs.findById(id).orElseThrow();
    }

    private static void await(BooleanSupplier cond, String what) throws InterruptedException {
        long deadline = System.nanoTime() + Duration.ofSeconds(10).toNanos();
        while (!cond.getAsBoolean()) {
            if (System.nanoTime() > deadline) {
                throw new AssertionError("timed out waiting for " + what);
            }
            Thread.sleep(20);
        }
    }

    @Test
    void submitIsIdempotentAndJobRunsToCompletion() throws Exception {
        String b = body("{}");
        String id = submit(b, 201, null);
        assertThat(submit(b, 200, null)).isEqualTo(id);
        Job done = awaitState(id, JobState.SUCCEEDED);
        assertThat(done.getAttempts()).isEqualTo(1);
        assertThat(done.getNewVersion()).isEqualTo("2.0.0");

        mvc.perform(get("/api/jobs/" + id + "/verdicts"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.length()").value(3))
                .andExpect(jsonPath("$[0].exampleId").value("a.md#L1"))
                .andExpect(jsonPath("$[0].kind").value("BROKEN"));
        assertThat(((FakeEngine) engine).runs.get(id).get()).isEqualTo(1);
    }

    @Test
    void explicitIdempotencyKeyDeduplicatesDifferentBodies() throws Exception {
        String id = submit(body("{}"), 201, "client-key-1");
        assertThat(submit(body("{}"), 200, "client-key-1")).isEqualTo(id);
    }

    @Test
    void repairsNeedHumanReviewExactlyOnce() throws Exception {
        String id = submit(body("{}"), 201, null);
        awaitState(id, JobState.SUCCEEDED);
        long repairId = repairs.findByJobIdOrderByIdAsc(id).getFirst().getId();
        String review = "{\"decision\":\"APPROVE\",\"reviewer\":\"alice\",\"comment\":\"looks right\"}";
        mvc.perform(post("/api/repairs/" + repairId + "/review").contentType(MediaType.APPLICATION_JSON).content(review))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("APPROVED"))
                .andExpect(jsonPath("$.reviewer").value("alice"));
        mvc.perform(post("/api/repairs/" + repairId + "/review").contentType(MediaType.APPLICATION_JSON).content(review))
                .andExpect(status().isConflict());
    }

    @Test
    void retryableFailuresAreRetriedWithBackoff() throws Exception {
        String id = submit(body("{\"failTimes\":2}"), 201, null);
        Job done = awaitState(id, JobState.SUCCEEDED);
        assertThat(done.getAttempts()).isEqualTo(3);
        assertThat(deadLetters.findByJobId(id)).isEmpty();
    }

    @Test
    void crashAfterSavingResultsDoesNotDuplicateVerdicts() throws Exception {
        String id = submit(body("{\"failTimes\":1,\"failAfterEvents\":true}"), 201, null);
        Job done = awaitState(id, JobState.SUCCEEDED);
        assertThat(done.getAttempts()).isEqualTo(2);
        assertThat(verdicts.countByJobId(id)).isEqualTo(3);
        assertThat(verdicts.findByJobIdOrderByRankAsc(id)).allMatch(v -> v.getReason().equals("attempt 2"));
        assertThat(repairs.findByJobIdOrderByIdAsc(id)).hasSize(1);
    }

    @Test
    void exhaustedRetriesGoToDeadLetterQueueAndCanBeReplayed() throws Exception {
        String id = submit(body("{\"failTimes\":3}"), 201, null);
        Job dead = awaitState(id, JobState.DEAD_LETTERED);
        assertThat(dead.getAttempts()).isEqualTo(3);
        var dl = deadLetters.findByJobId(id);
        assertThat(dl).hasSize(1);
        assertThat(dl.getFirst().getReason()).contains("simulated failure 3");

        mvc.perform(post("/api/dead-letters/" + dl.getFirst().getId() + "/replay")).andExpect(status().isOk());
        assertThat(awaitState(id, JobState.SUCCEEDED).getAttempts()).isEqualTo(1);
        mvc.perform(post("/api/dead-letters/" + dl.getFirst().getId() + "/replay")).andExpect(status().isConflict());
    }

    @Test
    void fatalErrorsSkipRetries() throws Exception {
        String id = submit(body("{\"failTimes\":5,\"retryable\":false}"), 201, null);
        assertThat(awaitState(id, JobState.DEAD_LETTERED).getAttempts()).isEqualTo(1);
    }

    @Test
    void expiredLeaseIsRecoveredByTheSweeper() throws Exception {
        // Simulate a worker that claimed a job and died: claim it directly, with no engine running.
        String id = submit(body("{\"hangMillis\":1}"), 201, null);
        awaitState(id, JobState.SUCCEEDED);
        Job orphan = jobs.save(new Job("orphan-" + UUID.randomUUID(), "acme", "tabula", "cfg", null, null, null,
                true, 3, Instant.now()));
        assertThat(transitions.claim(orphan.getId(), "dead-worker")).isPresent();
        jobs.findById(orphan.getId()).ifPresent(j -> {
            j.heartbeat(Duration.ofMillis(-1), Instant.now());
            jobs.saveAndFlush(j);
        });
        assertThat(sweeper.sweep()).isEqualTo(1);
        Job recovered = awaitState(orphan.getId(), JobState.SUCCEEDED);
        assertThat(recovered.getAttempts()).isEqualTo(2);
        assertThat(transitions.succeed(orphan.getId(), "dead-worker",
                new EngineClient.EngineOutcome(null, null, null, null, null))).isFalse();   // stale worker is fenced off
    }

    @Test
    void unknownProjectAndInvalidBodiesAreRejected() throws Exception {
        mvc.perform(post("/api/jobs").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"tenant\":\"acme\",\"project\":\"nope\"}"))
                .andExpect(status().isNotFound());
        mvc.perform(post("/api/jobs").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"tenant\":\"has spaces\",\"project\":\"tabula\"}"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void githubReleaseWebhookIsVerifiedAndDeduplicatedByDeliveryId() throws Exception {
        byte[] payload = ("{\"action\":\"published\",\"release\":{\"tag_name\":\"v2.0.0\"},"
                + "\"repository\":{\"full_name\":\"example/tabula\"}}").getBytes(StandardCharsets.UTF_8);
        String sig = "sha256=" + HexFormat.of().formatHex(GitHubWebhookController.hmac("test-secret", payload));
        String delivery = UUID.randomUUID().toString();

        mvc.perform(post("/api/webhooks/github").header("X-GitHub-Event", "release")
                        .header("X-GitHub-Delivery", delivery).header("X-Hub-Signature-256", "sha256=00")
                        .contentType(MediaType.APPLICATION_JSON).content(payload))
                .andExpect(status().isUnauthorized());

        String created = mvc.perform(post("/api/webhooks/github").header("X-GitHub-Event", "release")
                        .header("X-GitHub-Delivery", delivery).header("X-Hub-Signature-256", sig)
                        .contentType(MediaType.APPLICATION_JSON).content(payload))
                .andExpect(status().isCreated()).andReturn().getResponse().getContentAsString();
        String jobId = json.readTree(created).path("jobId").asString();
        JsonNode overrides = json.readTree(jobs.findById(jobId).orElseThrow().getOverridesJson());
        assertThat(overrides.path("new").path("requirements").get(0).asString()).isEqualTo("tabula==2.0.0");

        mvc.perform(post("/api/webhooks/github").header("X-GitHub-Event", "release")
                        .header("X-GitHub-Delivery", delivery).header("X-Hub-Signature-256", sig)
                        .contentType(MediaType.APPLICATION_JSON).content(payload))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("duplicate"))
                .andExpect(jsonPath("$.jobId").value(jobId));
    }
}
