package dev.specdrift.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.worker.EngineClient;
import dev.specdrift.service.worker.ProcessEngineClient;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIf;
import org.junit.jupiter.api.io.TempDir;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** Drives the real Python engine through the worker protocol. Needs ../engine/.venv (see README). */
@EnabledIf("engineInstalled")
class RealEngineTest {
    private static final Path PYTHON = Path.of("../engine/.venv/bin/python").toAbsolutePath().normalize();
    private static final Path SUITE = Path.of("../suites/tabula.toml").toAbsolutePath().normalize();

    static boolean engineInstalled() {
        return Files.isExecutable(PYTHON) && Files.exists(SUITE);
    }

    private final JsonMapper json = JsonMapper.builder().build();

    private ProcessEngineClient client(Path cache, Duration timeout) {
        return new ProcessEngineClient(new SpecDriftProperties.Engine(
                List.of(PYTHON.toString(), "-m", "specdrift"), cache.toString(), timeout, null), json);
    }

    @Test
    void scansTheFixtureSuiteEndToEnd(@TempDir Path cache) throws Exception {
        List<JsonNode> events = new ArrayList<>();
        var out = client(cache, Duration.ofMinutes(5)).run(
                new EngineClient.EngineJob("it-1", SUITE.toString(), null, "hybrid", null, true), events::add);
        assertThat(out.summary().path("examples").asInt()).isEqualTo(18);
        assertThat(out.summary().path("regressions").asInt()).isEqualTo(9);
        assertThat(out.oldVersion()).isEqualTo("1.0.0");
        assertThat(out.newVersion()).isEqualTo("2.0.0");
        assertThat(events.stream().filter(e -> e.path("type").asString().equals("verdict"))).hasSize(18);
        assertThat(events.stream().filter(e -> e.path("type").asString().equals("repair"))
                .filter(e -> e.path("repair").path("status").asString().equals("PENDING_REVIEW"))).hasSize(7);
    }

    @Test
    void badConfigIsAFatalError(@TempDir Path cache) {
        assertThatThrownBy(() -> client(cache, Duration.ofMinutes(1)).run(
                new EngineClient.EngineJob("it-2", "/does/not/exist.toml", null, null, null, false), e -> { }))
                .isInstanceOfSatisfying(EngineClient.EngineException.class, e -> assertThat(e.isRetryable()).isFalse());
    }
}
