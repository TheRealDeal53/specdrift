package dev.specdrift.service.worker;

import java.util.function.Consumer;
import tools.jackson.databind.JsonNode;

/** Runs one scan job on the verification engine, streaming its events as they happen. */
public interface EngineClient {

    record EngineJob(String jobId, String configPath, JsonNode overrides, String ranker, Double budgetSeconds,
                     boolean repair) {
    }

    record EngineOutcome(JsonNode summary, JsonNode apiChanges, String oldVersion, String newVersion, String docsRoot) {
    }

    /** Thrown when a run fails; {@code retryable} decides between RETRY_WAIT and the dead-letter queue. */
    class EngineException extends Exception {
        private final boolean retryable;

        public EngineException(String message, boolean retryable) {
            super(message);
            this.retryable = retryable;
        }

        public boolean isRetryable() {
            return retryable;
        }
    }

    EngineOutcome run(EngineJob job, Consumer<JsonNode> onEvent) throws EngineException;
}
