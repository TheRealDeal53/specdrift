package dev.specdrift.service;

import dev.specdrift.service.worker.EngineClient;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.node.ObjectNode;

/**
 * Scriptable engine. Behaviour comes from the job's overrides:
 * {"fake": {"failTimes": n, "retryable": bool, "failAfterEvents": bool, "hangMillis": ms}}.
 * Each run emits three verdicts and one repair, like a tiny real scan.
 */
class FakeEngine implements EngineClient {
    final Map<String, AtomicInteger> runs = new ConcurrentHashMap<>();
    private final ObjectMapper json;

    FakeEngine(ObjectMapper json) {
        this.json = json;
    }

    @Override
    public EngineOutcome run(EngineJob job, Consumer<JsonNode> onEvent) throws EngineException {
        int attempt = runs.computeIfAbsent(job.jobId(), k -> new AtomicInteger()).incrementAndGet();
        JsonNode fake = job.overrides() == null ? json.createObjectNode() : job.overrides().path("fake");
        int failTimes = fake.path("failTimes").asInt(0);
        boolean failing = attempt <= failTimes;
        if (fake.path("hangMillis").asInt(0) > 0 && failing) {
            try {
                Thread.sleep(fake.path("hangMillis").asInt());
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
        if (failing && !fake.path("failAfterEvents").asBoolean(false)) {
            throw new EngineException("simulated failure " + attempt, fake.path("retryable").asBoolean(true));
        }
        String[][] verdicts = {{"a.md#L1", "BROKEN"}, {"a.md#L9", "PASS"}, {"b.md#L3", "BEHAVIOR_CHANGE"}};
        for (int i = 0; i < verdicts.length; i++) {
            ObjectNode v = json.createObjectNode();
            v.put("example_id", verdicts[i][0]);
            v.put("kind", verdicts[i][1]);
            v.put("rank", i + 1);
            v.put("reason", "attempt " + attempt);
            ObjectNode ev = json.createObjectNode();
            ev.put("type", "verdict");
            ev.set("verdict", v);
            onEvent.accept(ev);
        }
        ObjectNode repair = json.createObjectNode();
        repair.put("example_id", "a.md#L1");
        repair.put("status", "PENDING_REVIEW");
        ObjectNode ev = json.createObjectNode();
        ev.put("type", "repair");
        ev.set("repair", repair);
        onEvent.accept(ev);
        if (failing) {
            // Results were saved, then the attempt died before acknowledging success.
            throw new EngineException("simulated crash after saving results " + attempt, true);
        }
        ObjectNode summary = json.createObjectNode();
        summary.put("examples", 3);
        summary.put("regressions", 2);
        return new EngineOutcome(summary, json.createArrayNode(), "1.0.0", "2.0.0", null);
    }
}
