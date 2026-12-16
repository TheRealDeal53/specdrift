package dev.specdrift.service.job;

import java.time.Duration;
import java.util.random.RandomGenerator;

/**
 * Exponential backoff with "full jitter": delay = random(0, min(cap, base * 2^(attempt-1))).
 * Jitter keeps many failed jobs from retrying in lock-step against a recovering dependency.
 */
public final class RetryPolicy {
    private final Duration base;
    private final Duration cap;
    private final RandomGenerator random;

    public RetryPolicy(Duration base, Duration cap, RandomGenerator random) {
        if (base.isNegative() || base.isZero() || cap.compareTo(base) < 0) {
            throw new IllegalArgumentException("require 0 < base <= cap");
        }
        this.base = base;
        this.cap = cap;
        this.random = random;
    }

    public Duration ceilingFor(int attempt) {
        int exp = Math.max(0, Math.min(attempt - 1, 30));
        long millis = base.toMillis() * (1L << exp);
        return millis >= cap.toMillis() || millis < 0 ? cap : Duration.ofMillis(millis);
    }

    public Duration delayFor(int attempt) {
        long ceiling = ceilingFor(attempt).toMillis();
        return Duration.ofMillis(ceiling <= 1 ? ceiling : 1 + random.nextLong(ceiling));
    }
}
