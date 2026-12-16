package dev.specdrift.service.worker;

import dev.specdrift.service.config.SpecDriftProperties;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.node.ObjectNode;

/**
 * Runs the Python engine as a child process using its JSON-lines worker protocol
 * ({@code specdrift worker}): one job on stdin, one event per stdout line.
 */
public class ProcessEngineClient implements EngineClient {
    private static final Logger log = LoggerFactory.getLogger(ProcessEngineClient.class);

    private final SpecDriftProperties.Engine cfg;
    private final ObjectMapper json;

    public ProcessEngineClient(SpecDriftProperties.Engine cfg, ObjectMapper json) {
        this.cfg = cfg;
        this.json = json;
    }

    @Override
    public EngineOutcome run(EngineJob job, Consumer<JsonNode> onEvent) throws EngineException {
        List<String> cmd = new ArrayList<>(cfg.command());
        cmd.add("worker");
        if (cfg.cacheDir() != null && !cfg.cacheDir().isBlank()) {
            cmd.add("--cache-dir");
            cmd.add(cfg.cacheDir());
        }
        ObjectNode request = json.createObjectNode();
        request.put("job_id", job.jobId());
        request.put("config_path", job.configPath());
        if (job.overrides() != null) {
            request.set("overrides", job.overrides());
        }
        if (job.ranker() != null) {
            request.put("ranker", job.ranker());
        }
        if (job.budgetSeconds() != null) {
            request.put("budget_s", job.budgetSeconds());
        }
        request.put("repair", job.repair());
        if (cfg.reportDir() != null && !cfg.reportDir().isBlank()) {
            request.put("report_path", Path.of(cfg.reportDir(), job.jobId() + ".json").toString());
        }

        Process process;
        try {
            process = new ProcessBuilder(cmd).redirectError(ProcessBuilder.Redirect.PIPE).start();
        } catch (IOException e) {
            throw new EngineException("could not start engine " + cmd + ": " + e.getMessage(), true);
        }
        Thread stderr = Thread.ofVirtual().start(() -> drain(process, job.jobId()));
        JsonNode summary = null;
        JsonNode apiChanges = null;
        String oldVersion = null;
        String newVersion = null;
        String docsRoot = null;
        JsonNode error = null;
        try (OutputStream in = process.getOutputStream()) {
            in.write(json.writeValueAsBytes(request));
        } catch (IOException e) {
            process.destroyForcibly();
            throw new EngineException("could not send job to engine: " + e.getMessage(), true);
        }

        // Watchdog: a hung engine is killed and the attempt counts as a retryable failure.
        Thread watchdog = Thread.ofVirtual().start(() -> {
            try {
                if (!process.waitFor(cfg.timeout().toMillis(), TimeUnit.MILLISECONDS)) {
                    log.warn("job {} exceeded engine timeout {}; killing", job.jobId(), cfg.timeout());
                    process.descendants().forEach(ProcessHandle::destroyForcibly);
                    process.destroyForcibly();
                }
            } catch (InterruptedException ignored) {
                Thread.currentThread().interrupt();
            }
        });

        try (BufferedReader out = new BufferedReader(new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8))) {
            String line;
            while ((line = out.readLine()) != null) {
                if (line.isBlank()) {
                    continue;
                }
                JsonNode event;
                try {
                    event = json.readTree(line);
                } catch (JacksonException e) {
                    log.warn("job {}: ignoring non-JSON engine output: {}", job.jobId(), line);
                    continue;
                }
                switch (event.path("type").asString("")) {
                    case "done" -> summary = event.path("summary");
                    case "report" -> {
                        apiChanges = event.path("api_changes");
                        oldVersion = event.path("old_version").asString(null);
                        newVersion = event.path("new_version").asString(null);
                        docsRoot = event.path("docs_root").asString(null);
                    }
                    case "error" -> error = event;
                    default -> { }
                }
                onEvent.accept(event);
            }
            int exit = process.waitFor();
            watchdog.interrupt();
            stderr.join(1000);
            if (error != null) {
                throw new EngineException(error.path("error").asString("engine error"),
                        error.path("retryable").asBoolean(true));
            }
            if (exit != 0 || summary == null) {
                boolean killed = exit == 137 || exit == 143 || exit < 0;
                throw new EngineException("engine exited with code " + exit
                        + (killed ? " (killed: timeout or crash)" : "") + " without a result", true);
            }
            return new EngineOutcome(summary, apiChanges, oldVersion, newVersion, docsRoot);
        } catch (IOException e) {
            process.destroyForcibly();
            throw new EngineException("engine I/O failed: " + e.getMessage(), true);
        } catch (InterruptedException e) {
            process.destroyForcibly();
            Thread.currentThread().interrupt();
            throw new EngineException("worker interrupted", true);
        }
    }

    private void drain(Process p, String jobId) {
        try (BufferedReader err = new BufferedReader(new InputStreamReader(p.getErrorStream(), StandardCharsets.UTF_8))) {
            String line;
            while ((line = err.readLine()) != null) {
                log.debug("engine[{}] {}", jobId, line);
            }
        } catch (IOException ignored) {
            // process ended
        }
    }
}
