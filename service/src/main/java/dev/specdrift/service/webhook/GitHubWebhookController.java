package dev.specdrift.service.webhook;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.JobService;
import dev.specdrift.service.project.Project;
import dev.specdrift.service.project.ProjectService;
import dev.specdrift.service.web.ApiExceptionHandler.WebhookSignatureException;
import java.nio.charset.StandardCharsets;
import java.security.InvalidKeyException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.node.ObjectNode;

/**
 * GitHub release webhook: a published release of a watched repository becomes a scan job
 * comparing the project's baseline against the released version.
 *
 * <p>The HMAC-SHA256 signature is verified over the raw body with a constant-time compare.
 * GitHub's delivery id is the idempotency key, so redelivered webhooks never start a second job.
 */
@RestController
@RequestMapping("/api/webhooks")
public class GitHubWebhookController {

    private final SpecDriftProperties props;
    private final ProjectService projects;
    private final JobService jobs;
    private final ObjectMapper json;

    public GitHubWebhookController(SpecDriftProperties props, ProjectService projects, JobService jobs, ObjectMapper json) {
        this.props = props;
        this.projects = projects;
        this.jobs = jobs;
        this.json = json;
    }

    @PostMapping("/github")
    public ResponseEntity<Map<String, Object>> receive(
            @RequestHeader(value = "X-Hub-Signature-256", required = false) String signature,
            @RequestHeader(value = "X-GitHub-Event", required = false) String event,
            @RequestHeader(value = "X-GitHub-Delivery", required = false) String delivery,
            @RequestBody byte[] body) {
        verify(signature, body);
        if ("ping".equals(event)) {
            return ResponseEntity.ok(Map.of("status", "pong"));
        }
        if (!"release".equals(event)) {
            return ResponseEntity.accepted().body(Map.of("status", "ignored", "reason", "event " + event));
        }
        JsonNode payload = json.readTree(body);
        String action = payload.path("action").asString("");
        if (!"published".equals(action)) {
            return ResponseEntity.accepted().body(Map.of("status", "ignored", "reason", "action " + action));
        }
        String repo = payload.path("repository").path("full_name").asString("");
        Project project = projects.forRepository(repo).orElse(null);
        if (project == null) {
            return ResponseEntity.accepted().body(Map.of("status", "ignored", "reason", "repository not watched"));
        }
        String tag = payload.path("release").path("tag_name").asString("");
        String version = tag.startsWith("v") ? tag.substring(1) : tag;
        if (!version.matches("[0-9A-Za-z.+!-]{1,64}")) {
            return ResponseEntity.badRequest().body(Map.of("status", "rejected", "reason", "unsupported tag " + tag));
        }

        ObjectNode overrides = json.createObjectNode();
        String pip = project.getPipPackage();
        if (pip == null) {
            return ResponseEntity.accepted().body(Map.of("status", "ignored", "reason", "project has no pip package"));
        }
        List<String> extra = projects.extraRequirements(project);
        String baseline = project.getBaselineRequirement() != null ? project.getBaselineRequirement()
                : project.getOldVersion() != null ? pip + "==" + project.getOldVersion() : null;
        if (baseline != null) {
            overrides.putObject("old").set("requirements", json.valueToTree(concat(baseline, extra)));
        }
        overrides.putObject("new").set("requirements", json.valueToTree(concat(pip + "==" + version, extra)));
        var sub = jobs.submit(new JobService.SubmitRequest(project.getTenant(), project.getName(), project.getConfigPath(), overrides,
                null, null, true, projects.fingerprint(project)), delivery == null ? null : "github-delivery:" + delivery);
        return ResponseEntity.status(sub.created() ? HttpStatus.CREATED : HttpStatus.OK)
                .body(Map.of("status", sub.created() ? "created" : "duplicate", "jobId", sub.job().getId()));
    }

    private static List<String> concat(String first, List<String> rest) {
        List<String> out = new java.util.ArrayList<>();
        out.add(first);
        out.addAll(rest);
        return out;
    }

    private void verify(String header, byte[] body) {
        String secret = props.github().webhookSecret();
        if (secret == null || secret.isBlank()) {
            throw new WebhookSignatureException("webhook secret is not configured; refusing unsigned deliveries");
        }
        if (header == null || !header.startsWith("sha256=")) {
            throw new WebhookSignatureException("missing X-Hub-Signature-256");
        }
        byte[] expected = hmac(secret, body);
        byte[] given;
        try {
            given = HexFormat.of().parseHex(header.substring("sha256=".length()));
        } catch (IllegalArgumentException e) {
            throw new WebhookSignatureException("malformed signature");
        }
        if (!MessageDigest.isEqual(expected, given)) {
            throw new WebhookSignatureException("signature mismatch");
        }
    }

    public static byte[] hmac(String secret, byte[] body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            return mac.doFinal(body);
        } catch (NoSuchAlgorithmException | InvalidKeyException e) {
            throw new IllegalStateException(e);
        }
    }
}
