package dev.specdrift.service.config;

import java.time.Duration;
import java.util.List;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "specdrift")
public record SpecDriftProperties(
        Engine engine,
        Worker worker,
        Retry retry,
        Quota quota,
        GitHub github,
        String workspaceDir,
        List<Project> projects) {

    /** How to start the Python engine: {@code <command...> worker}, reading the job on stdin. */
    public record Engine(List<String> command, String cacheDir, Duration timeout, String reportDir) {
    }

    /** Bounded pool: at most {@code threads} jobs run, at most {@code queueCapacity} wait in memory. */
    public record Worker(int threads, int queueCapacity, Duration lease, Duration relayInterval,
                         Duration sweepInterval, String id) {
    }

    public record Retry(int maxAttempts, Duration baseDelay, Duration maxDelay) {
    }

    /** Jobs each tenant may submit per rolling 24 hours. */
    public record Quota(int jobsPerDay) {
    }

    public record GitHub(String webhookSecret, String defaultTenant) {
    }

    /**
     * A documentation project defined in configuration (seeded into the projects table at startup). A release of {@code repository} creates a job
     * comparing {@code baselineRequirement} against {@code package==<release version>}.
     */
    public record Project(String name, String tenant, String repository, String configPath, String pipPackage,
                          String baselineRequirement) {
    }
}
