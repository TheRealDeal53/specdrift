package dev.specdrift.service.project;

import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobService;
import dev.specdrift.service.job.JobState;
import dev.specdrift.service.review.RepairRecord;
import dev.specdrift.service.review.RepairRepository;
import dev.specdrift.service.review.VerdictRecord;
import dev.specdrift.service.review.VerdictRepository;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.stereotype.Service;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

/**
 * Turns APPROVED repairs into patched documentation. Each repair replaces the body of the
 * fenced block it came from, but only if that block still contains exactly the code that
 * was scanned; anything else is reported as skipped rather than guessed at.
 */
@Service
public class PatchService {

    public record Skipped(String exampleId, String reason) {
    }

    public record PatchedFile(String path, String original, String patched, List<String> applied, List<Skipped> skipped) {
    }

    public record PatchSet(String jobId, List<PatchedFile> files, int applied, int skipped, int approved) {
    }

    private static final Pattern FENCE = Pattern.compile("^(\\s*)(```|~~~)\\s*([\\w+-]*)\\s*$");

    private final JobService jobs;
    private final VerdictRepository verdicts;
    private final RepairRepository repairs;
    private final ProjectService projects;
    private final ObjectMapper json;

    public PatchService(JobService jobs, VerdictRepository verdicts, RepairRepository repairs, ProjectService projects,
                        ObjectMapper json) {
        this.jobs = jobs;
        this.verdicts = verdicts;
        this.repairs = repairs;
        this.projects = projects;
        this.json = json;
    }

    public PatchSet preview(String jobId) {
        Job job = jobs.get(jobId);
        if (job.getState() != JobState.SUCCEEDED || job.getDocsRoot() == null) {
            throw new IllegalStateException("patched docs are available once the scan has succeeded");
        }
        Path root = Path.of(job.getDocsRoot()).toAbsolutePath().normalize();
        Map<String, VerdictRecord> byExample = new LinkedHashMap<>();
        verdicts.findByJobIdOrderByRankAsc(jobId).forEach(v -> byExample.put(v.getExampleId(), v));

        record Fix(String exampleId, int line, String style, String scanned, String code) {
        }
        Map<String, List<Fix>> bySource = new LinkedHashMap<>();
        Map<String, List<Skipped>> unresolved = new LinkedHashMap<>();
        int approved = 0;
        for (RepairRecord r : repairs.findByJobIdOrderByIdAsc(jobId)) {
            if (!RepairRecord.Status.APPROVED.name().equals(r.getStatus())) {
                continue;
            }
            approved++;
            JsonNode accepted = json.readTree(r.getPayloadJson()).path("accepted");
            VerdictRecord v = byExample.get(r.getExampleId());
            JsonNode ex = v == null ? null : json.readTree(v.getPayloadJson()).path("example");
            String source = ex == null ? null : ex.path("source").asString(null);
            if (ex == null || source == null || accepted.isMissingNode() || accepted.isNull()) {
                unresolved.computeIfAbsent(r.getExampleId(), k -> new ArrayList<>())
                        .add(new Skipped(r.getExampleId(), "scan did not record the example's location"));
                continue;
            }
            bySource.computeIfAbsent(source, k -> new ArrayList<>()).add(new Fix(r.getExampleId(),
                    ex.path("line").asInt(), ex.path("style").asString("block"), ex.path("code").asString(""),
                    accepted.path("code").asString("")));
        }

        List<PatchedFile> files = new ArrayList<>();
        int applied = 0;
        int skipped = 0;
        for (var entry : bySource.entrySet()) {
            Path file = root.resolve(entry.getKey()).normalize();
            List<String> done = new ArrayList<>();
            List<Skipped> skip = new ArrayList<>();
            if (!file.startsWith(root) || !Files.isRegularFile(file)) {
                entry.getValue().forEach(f -> skip.add(new Skipped(f.exampleId(), "file no longer exists")));
                files.add(new PatchedFile(entry.getKey(), "", "", done, skip));
                skipped += skip.size();
                continue;
            }
            String original = read(file);
            String patched = original;
            List<Fix> fixes = new ArrayList<>(entry.getValue());
            fixes.sort(Comparator.comparingInt(Fix::line).reversed());   // bottom-up keeps line numbers valid
            for (Fix f : fixes) {
                if (!"block".equals(f.style())) {
                    skip.add(new Skipped(f.exampleId(), "interactive (>>>) session: apply the change by hand"));
                    continue;
                }
                String result = entry.getKey().endsWith(".py")
                        ? replaceWholeFile(patched, f.scanned(), f.code())
                        : replaceFence(patched, f.line(), f.scanned(), f.code());
                if (result == null) {
                    skip.add(new Skipped(f.exampleId(), "the example changed since the scan; rescan first"));
                } else {
                    patched = result;
                    done.add(f.exampleId());
                }
            }
            applied += done.size();
            skipped += skip.size();
            files.add(new PatchedFile(entry.getKey(), original, patched, done, skip));
        }
        for (List<Skipped> s : unresolved.values()) {
            skipped += s.size();
            files.add(new PatchedFile("(unknown)", "", "", List.of(), s));
        }
        return new PatchSet(jobId, files, applied, skipped, approved);
    }

    /** Write patched docs back into a managed project's workspace. */
    public PatchSet apply(String jobId) {
        Job job = jobs.get(jobId);
        Project project = projects.get(job.getProject());
        Path docsDir = projects.docsDir(project).toAbsolutePath().normalize();
        if (job.getDocsRoot() == null || !Path.of(job.getDocsRoot()).toAbsolutePath().normalize().equals(docsDir)) {
            throw new IllegalStateException("this scan did not read the project's current docs directory");
        }
        PatchSet set = preview(jobId);
        for (PatchedFile f : set.files()) {
            if (!f.applied().isEmpty()) {
                Path target = docsDir.resolve(f.path()).normalize();
                if (!target.startsWith(docsDir)) {
                    throw new IllegalStateException("refusing to write outside the docs directory");
                }
                try {
                    Files.writeString(target, f.patched(), StandardCharsets.UTF_8);
                } catch (IOException e) {
                    throw new UncheckedIOException(e);
                }
            }
        }
        return set;
    }

    // -- text surgery (package-private for tests) -----------------------------------------

    /** Replace the body of the fence opening at 1-based {@code fenceLine}, if it still equals {@code expected}. */
    static String replaceFence(String text, int fenceLine, String expected, String replacement) {
        boolean crlf = text.contains("\r\n");
        String[] lines = text.split("\r?\n", -1);
        int open = fenceLine - 1;
        if (open < 0 || open >= lines.length) {
            return null;
        }
        Matcher m = FENCE.matcher(lines[open]);
        if (!m.matches()) {
            return null;
        }
        String indent = m.group(1);
        String fence = m.group(2);
        int close = open + 1;
        while (close < lines.length && !lines[close].strip().startsWith(fence)) {
            close++;
        }
        if (close >= lines.length) {
            return null;
        }
        List<String> body = new ArrayList<>();
        for (int i = open + 1; i < close; i++) {
            body.add(lines[i].startsWith(indent) ? lines[i].substring(indent.length()) : lines[i]);
        }
        if (!stripTrailing(String.join("\n", body)).equals(stripTrailing(expected))) {
            return null;
        }
        List<String> out = new ArrayList<>(List.of(lines).subList(0, open + 1));
        for (String l : stripTrailing(replacement).split("\n", -1)) {
            out.add(l.isEmpty() ? l : indent + l);
        }
        out.addAll(List.of(lines).subList(close, lines.length));
        return String.join(crlf ? "\r\n" : "\n", out);
    }

    static String replaceWholeFile(String text, String expected, String replacement) {
        if (!stripTrailing(text.replace("\r\n", "\n")).equals(stripTrailing(expected))) {
            return null;
        }
        return stripTrailing(replacement) + "\n";
    }

    private static String stripTrailing(String s) {
        return s.replaceAll("\\s+$", "");
    }

    private static String read(Path f) {
        try {
            return Files.readString(f, StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
