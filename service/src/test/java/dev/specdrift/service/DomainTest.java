package dev.specdrift.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import dev.specdrift.service.job.ExecutionKeys;
import dev.specdrift.service.job.IllegalTransitionException;
import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobState;
import dev.specdrift.service.job.RetryPolicy;
import dev.specdrift.service.review.RepairRecord;
import java.time.Duration;
import java.time.Instant;
import java.util.random.RandomGenerator;
import org.junit.jupiter.api.Test;

class DomainTest {

    private static final Instant T0 = Instant.parse("2026-12-13T10:00:00Z");
    private final RetryPolicy policy = new RetryPolicy(Duration.ofSeconds(1), Duration.ofSeconds(30),
            RandomGenerator.of("L64X128MixRandom"));

    private Job newJob(int maxAttempts) {
        return new Job("key", "t", "p", "cfg", null, null, null, true, maxAttempts, T0);
    }

    @Test
    void stateMachineAllowsOnlyDocumentedTransitions() {
        assertThat(JobState.QUEUED.canTransitionTo(JobState.RUNNING)).isTrue();
        assertThat(JobState.RUNNING.canTransitionTo(JobState.RETRY_WAIT)).isTrue();
        assertThat(JobState.DEAD_LETTERED.canTransitionTo(JobState.QUEUED)).isTrue();
        assertThat(JobState.SUCCEEDED.canTransitionTo(JobState.RUNNING)).isFalse();
        assertThat(JobState.QUEUED.canTransitionTo(JobState.SUCCEEDED)).isFalse();
        assertThat(JobState.CANCELLED.canTransitionTo(JobState.QUEUED)).isFalse();
    }

    @Test
    void claimSucceedAndIllegalMoves() {
        Job job = newJob(3);
        job.claim("w1", Duration.ofSeconds(60), T0);
        assertThat(job.getState()).isEqualTo(JobState.RUNNING);
        assertThat(job.getAttempts()).isEqualTo(1);
        assertThat(job.isLeasedBy("w1")).isTrue();
        assertThat(job.isLeasedBy("w2")).isFalse();
        assertThatThrownBy(() -> job.cancel(T0)).isInstanceOf(IllegalTransitionException.class);
        job.succeed("{}", null, "1", "2", null, T0);
        assertThat(job.getState()).isEqualTo(JobState.SUCCEEDED);
        assertThat(job.getLeaseOwner()).isNull();
        assertThatThrownBy(() -> job.claim("w1", Duration.ofSeconds(1), T0)).isInstanceOf(IllegalStateException.class);
    }

    @Test
    void retryableFailuresWaitThenDeadLetterWhenAttemptsAreExhausted() {
        Job job = newJob(2);
        job.claim("w", Duration.ofSeconds(60), T0);
        Duration delay = job.fail("boom", true, policy, T0);
        assertThat(delay).isNotNull();
        assertThat(job.getState()).isEqualTo(JobState.RETRY_WAIT);
        assertThat(job.isDue(T0)).isFalse();
        assertThat(job.isDue(T0.plus(delay))).isTrue();
        job.claim("w", Duration.ofSeconds(60), T0.plus(delay));
        assertThat(job.fail("boom again", true, policy, T0)).isNull();
        assertThat(job.getState()).isEqualTo(JobState.DEAD_LETTERED);
        job.replay(T0);
        assertThat(job.getState()).isEqualTo(JobState.QUEUED);
        assertThat(job.getAttempts()).isZero();
    }

    @Test
    void fatalFailureDeadLettersImmediately() {
        Job job = newJob(5);
        job.claim("w", Duration.ofSeconds(60), T0);
        assertThat(job.fail("bad config", false, policy, T0)).isNull();
        assertThat(job.getState()).isEqualTo(JobState.DEAD_LETTERED);
    }

    @Test
    void backoffIsExponentialCappedAndJittered() {
        assertThat(policy.ceilingFor(1)).isEqualTo(Duration.ofSeconds(1));
        assertThat(policy.ceilingFor(4)).isEqualTo(Duration.ofSeconds(8));
        assertThat(policy.ceilingFor(50)).isEqualTo(Duration.ofSeconds(30));
        for (int attempt = 1; attempt < 10; attempt++) {
            Duration d = policy.delayFor(attempt);
            assertThat(d).isPositive().isLessThanOrEqualTo(policy.ceilingFor(attempt));
        }
    }

    @Test
    void executionKeysAreStableAndTenantScoped() {
        String a = ExecutionKeys.forRequest("t", "p", "c", "{\"a\":1}", "hybrid", null, true, "docs-v1");
        assertThat(a).isEqualTo(ExecutionKeys.forRequest("t", "p", "c", "{\"a\":1}", "hybrid", null, true, "docs-v1"));
        assertThat(a).isNotEqualTo(ExecutionKeys.forRequest("t", "p", "c", "{\"a\":2}", "hybrid", null, true, "docs-v1"));
        assertThat(a).isNotEqualTo(ExecutionKeys.forRequest("t", "p", "c", "{\"a\":1}", "hybrid", null, true, "docs-v2"));
        assertThat(ExecutionKeys.forIdempotencyKey("t1", "k")).isNotEqualTo(ExecutionKeys.forIdempotencyKey("t2", "k"));
    }

    @Test
    void humanReviewIsFinalAndNotOverwrittenByEngineRedelivery() {
        RepairRecord r = new RepairRecord("job", "ex");
        r.updateFromEngine("PENDING_REVIEW", "{\"v\":1}");
        r.review(false, "alice", "changes meaning", T0);
        r.updateFromEngine("PENDING_REVIEW", "{\"v\":2}");
        assertThat(r.getStatus()).isEqualTo("REJECTED");
        assertThat(r.getPayloadJson()).isEqualTo("{\"v\":1}");
        assertThatThrownBy(() -> r.review(true, "bob", null, T0)).isInstanceOf(IllegalStateException.class);
    }
}
