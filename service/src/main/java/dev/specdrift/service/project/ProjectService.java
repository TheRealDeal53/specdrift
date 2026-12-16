package dev.specdrift.service.project;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.JobService.NotFoundException;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Clock;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.databind.ObjectMapper;

/**
 * Projects and their on-disk workspace. A managed project's workspace is
 * {@code <workspace-dir>/<name>/} with {@code suite.toml}, {@code docs/} and an optional
 * {@code CHANGELOG.md}. Every user-supplied value that reaches the suite file or pip is
 * validated against a strict allow-list first: no URLs, options, paths or quotes.
 */
@Service
public class ProjectService {
    private static final Logger log = LoggerFactory.getLogger(ProjectService.class);

    static final Pattern NAME = Pattern.compile("[a-z0-9][a-z0-9-]{0,62}");
    static final Pattern PIP_NAME = Pattern.compile("[A-Za-z0-9]([A-Za-z0-9._-]{0,98}[A-Za-z0-9])?");
    static final Pattern IMPORT_NAME = Pattern.compile("[A-Za-z_][A-Za-z0-9_]{0,99}(\\.[A-Za-z_][A-Za-z0-9_]{0,99})*");
    static final Pattern VERSION = Pattern.compile("[0-9][0-9A-Za-z.+!-]{0,63}");
    static final Pattern PYTHON = Pattern.compile("python3(\\.[0-9]{1,2})?");
    static final Pattern REQUIREMENT = Pattern.compile(
            "[A-Za-z0-9][A-Za-z0-9._-]*(\\[[A-Za-z0-9._,-]+\\])?(\\s*(==|>=|<=|~=|!=|<|>)\\s*[0-9A-Za-z.*+!-]+\\s*,?)*");
    static final Pattern DOC_PATH = Pattern.compile("[A-Za-z0-9_][A-Za-z0-9_ .-]*(/[A-Za-z0-9_][A-Za-z0-9_ .-]*)*\\.(md|py)");
    static final int MAX_DOCS = 200;
    static final long MAX_DOC_BYTES = 2_000_000;

    public record DocFile(String path, String content) {
    }

    public record Spec(String pipPackage, String importName, String oldVersion, String newVersion, String oldPython,
                       String newPython, List<String> extraRequirements, String changelog, String repository) {
    }

    private final ProjectRepository projects;
    private final SpecDriftProperties props;
    private final TransactionTemplate tx;
    private final ObjectMapper json;
    private final Clock clock;

    public ProjectService(ProjectRepository projects, SpecDriftProperties props, TransactionTemplate tx,
                          ObjectMapper json, Clock clock) {
        this.projects = projects;
        this.props = props;
        this.tx = tx;
        this.json = json;
        this.clock = clock;
    }

    /** Projects declared in application.yml are inserted once; afterwards the database is the source of truth. */
    @EventListener(ApplicationReadyEvent.class)
    public void seedConfiguredProjects() {
        if (props.projects() == null) {
            return;
        }
        for (SpecDriftProperties.Project p : props.projects()) {
            tx.executeWithoutResult(s -> {
                if (projects.findByName(p.name()).isEmpty()) {
                    String tenant = p.tenant() != null ? p.tenant() : props.github().defaultTenant();
                    String cfg = Path.of(p.configPath()).toAbsolutePath().normalize().toString();
                    projects.save(Project.configured(p.name(), tenant, cfg, p.pipPackage(), p.repository(),
                            p.baselineRequirement(), clock.instant()));
                    log.info("seeded project {} from configuration", p.name());
                }
            });
        }
    }

    public List<Project> list() {
        return projects.findAllByOrderByUpdatedAtDesc();
    }

    public Project get(String name) {
        return projects.findByName(name).orElseThrow(() -> new NotFoundException("project " + name));
    }

    public Optional<Project> forRepository(String repository) {
        return projects.findFirstByRepositoryIgnoreCase(repository);
    }

    public Project create(String name, String tenant, Spec spec, List<DocFile> docs) {
        Map<String, String> errors = new LinkedHashMap<>();
        if (name == null || !NAME.matcher(name).matches()) {
            errors.put("name", "use 1-63 lowercase letters, digits and dashes, starting with a letter or digit");
        } else if (projects.findByName(name).isPresent()) {
            errors.put("name", "a project with this name already exists");
        }
        validateSpec(spec, errors);
        validateDocs(docs, errors, true);
        if (!errors.isEmpty()) {
            throw new InvalidRequestException("invalid project", errors);
        }
        Path dir = workspace(name);
        if (Files.exists(dir)) {
            deleteTree(dir);   // left over from a deleted project with the same name
        }
        try {
            writeDocs(dir, docs);
            writeSuite(dir, name, spec);
            return tx.execute(s -> {
                Project p = Project.managed(name, tenant, dir.resolve("suite.toml").toString(), clock.instant());
                applySpec(p, spec);
                return projects.saveAndFlush(p);
            });
        } catch (RuntimeException e) {
            deleteTree(dir);
            throw e;
        }
    }

    public Project update(String name, Spec spec, List<DocFile> docs) {
        Project p = get(name);
        requireManaged(p);
        Map<String, String> errors = new LinkedHashMap<>();
        validateSpec(spec, errors);
        if (docs != null) {
            validateDocs(docs, errors, true);
        }
        if (!errors.isEmpty()) {
            throw new InvalidRequestException("invalid project", errors);
        }
        Path dir = workspace(name);
        if (docs != null) {
            writeDocs(dir, docs);
        }
        writeSuite(dir, name, spec);
        return tx.execute(s -> {
            Project fresh = get(name);
            applySpec(fresh, spec);
            return projects.saveAndFlush(fresh);
        });
    }

    public void delete(String name) {
        Project p = get(name);
        requireManaged(p);
        tx.executeWithoutResult(s -> projects.delete(projects.findByName(name).orElseThrow()));
        deleteTree(workspace(name));
    }

    /** The docs of a managed project, or an empty list for configured projects. */
    public List<DocFile> docs(String name) {
        Project p = get(name);
        if (!p.isManaged()) {
            return List.of();
        }
        Path docsDir = workspace(name).resolve("docs");
        if (!Files.isDirectory(docsDir)) {
            return List.of();
        }
        try (Stream<Path> files = Files.walk(docsDir)) {
            List<DocFile> out = new ArrayList<>();
            for (Path f : files.filter(Files::isRegularFile).sorted().toList()) {
                out.add(new DocFile(docsDir.relativize(f).toString().replace('\\', '/'),
                        Files.readString(f, StandardCharsets.UTF_8)));
            }
            return out;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public String changelog(String name) {
        Path f = workspace(name).resolve("CHANGELOG.md");
        try {
            return Files.exists(f) ? Files.readString(f, StandardCharsets.UTF_8) : "";
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public Path docsDir(Project p) {
        requireManaged(p);
        return workspace(p.getName()).resolve("docs");
    }

    /**
     * Content hash of what a scan of {@code p} reads: its suite file and, for managed
     * projects, every docs file and the changelog. Missing files hash as absent.
     */
    public String fingerprint(Project p) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
            Path suite = Path.of(p.getConfigPath());
            md.update(Files.exists(suite) ? Files.readAllBytes(suite) : new byte[0]);
            if (p.isManaged()) {
                Path dir = workspace(p.getName());
                for (DocFile d : docs(p.getName())) {
                    md.update(("\u0000" + d.path() + "\u0000").getBytes(StandardCharsets.UTF_8));
                    md.update(d.content().getBytes(StandardCharsets.UTF_8));
                }
                Path changelog = dir.resolve("CHANGELOG.md");
                if (Files.exists(changelog)) {
                    md.update(Files.readAllBytes(changelog));
                }
            }
            return java.util.HexFormat.of().formatHex(md.digest());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    public List<String> extraRequirements(Project p) {
        if (p.getExtraRequirements() == null) {
            return List.of();
        }
        return List.of(json.readValue(p.getExtraRequirements(), String[].class));
    }

    // -- internals ---------------------------------------------------------------------

    private void requireManaged(Project p) {
        if (!p.isManaged()) {
            throw new IllegalStateException("project " + p.getName() + " is defined in configuration and is read-only here");
        }
    }

    private Path workspace(String name) {
        if (!NAME.matcher(name).matches()) {
            throw new InvalidRequestException("name", "invalid project name");
        }
        return Path.of(props.workspaceDir()).toAbsolutePath().normalize().resolve(name);
    }

    private void applySpec(Project p, Spec spec) {
        String importName = blankToNull(spec.importName()) != null ? spec.importName()
                : spec.pipPackage().replace('-', '_').toLowerCase();
        p.updateSpec(importName, spec.pipPackage(), spec.oldPython(), spec.oldVersion(), spec.newPython(),
                spec.newVersion(), json.writeValueAsString(nonNull(spec.extraRequirements())),
                blankToNull(spec.repository()), clock.instant());
    }

    static void validateSpec(Spec s, Map<String, String> errors) {
        if (s == null) {
            errors.put("spec", "missing");
            return;
        }
        check(errors, "pipPackage", s.pipPackage(), PIP_NAME, "a PyPI package name such as pandas or scikit-learn");
        if (blankToNull(s.importName()) != null) {
            check(errors, "importName", s.importName(), IMPORT_NAME, "a Python module name such as sklearn");
        }
        check(errors, "oldVersion", s.oldVersion(), VERSION, "a version such as 1.5.3");
        check(errors, "newVersion", s.newVersion(), VERSION, "a version such as 2.2.3");
        check(errors, "oldPython", s.oldPython(), PYTHON, "an interpreter such as python3.12");
        check(errors, "newPython", s.newPython(), PYTHON, "an interpreter such as python3.12");
        if (s.oldVersion() != null && s.oldVersion().equals(s.newVersion()) && s.oldPython() != null
                && s.oldPython().equals(s.newPython())) {
            errors.put("newVersion", "the new release must differ from the old one");
        }
        List<String> extra = nonNull(s.extraRequirements());
        if (extra.size() > 20) {
            errors.put("extraRequirements", "at most 20 extra requirements");
        }
        for (String r : extra) {
            if (!REQUIREMENT.matcher(r.trim()).matches()) {
                errors.put("extraRequirements", "'" + r + "' is not a plain requirement like numpy<2 (no URLs or options)");
                break;
            }
        }
        if (s.changelog() != null && s.changelog().length() > 200_000) {
            errors.put("changelog", "changelog is too long (max 200k characters)");
        }
        if (blankToNull(s.repository()) != null && !s.repository().matches("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")) {
            errors.put("repository", "use owner/name");
        }
    }

    static void validateDocs(List<DocFile> docs, Map<String, String> errors, boolean required) {
        if (docs == null || docs.isEmpty()) {
            if (required) {
                errors.put("docs", "add at least one Markdown (.md) or Python (.py) file");
            }
            return;
        }
        if (docs.size() > MAX_DOCS) {
            errors.put("docs", "at most " + MAX_DOCS + " files");
            return;
        }
        long total = 0;
        java.util.Set<String> seen = new java.util.HashSet<>();
        for (DocFile d : docs) {
            String path = d.path() == null ? "" : d.path().trim();
            if (!DOC_PATH.matcher(path).matches() || path.contains("..") || path.length() > 300) {
                errors.put("docs", "'" + path + "' must be a relative .md or .py path without '..'");
                return;
            }
            if (!seen.add(path)) {
                errors.put("docs", "duplicate file " + path);
                return;
            }
            total += d.content() == null ? 0 : d.content().getBytes(StandardCharsets.UTF_8).length;
        }
        if (total > MAX_DOC_BYTES) {
            errors.put("docs", "documentation is larger than 2 MB");
        }
    }

    private static void check(Map<String, String> errors, String field, String value, Pattern p, String hint) {
        if (value == null || !p.matcher(value.trim()).matches() || !value.equals(value.trim())) {
            errors.put(field, "expected " + hint);
        }
    }

    /** Replace the docs directory atomically: write a sibling, then swap. */
    private void writeDocs(Path dir, List<DocFile> docs) {
        try {
            Files.createDirectories(dir);
            Path staging = Files.createTempDirectory(dir, "docs-");
            for (DocFile d : docs) {
                Path target = staging.resolve(d.path().trim()).normalize();
                if (!target.startsWith(staging)) {
                    throw new InvalidRequestException("docs", "invalid path " + d.path());
                }
                Files.createDirectories(target.getParent());
                Files.writeString(target, d.content() == null ? "" : d.content(), StandardCharsets.UTF_8);
            }
            Path live = dir.resolve("docs");
            Path old = dir.resolve("docs.old");
            deleteTree(old);
            if (Files.exists(live)) {
                Files.move(live, old, StandardCopyOption.ATOMIC_MOVE);
            }
            Files.move(staging, live, StandardCopyOption.ATOMIC_MOVE);
            deleteTree(old);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private void writeSuite(Path dir, String name, Spec spec) {
        String importName = blankToNull(spec.importName()) != null ? spec.importName()
                : spec.pipPackage().replace('-', '_').toLowerCase();
        List<String> extra = nonNull(spec.extraRequirements()).stream().map(String::trim).filter(r -> !r.isEmpty()).toList();
        StringBuilder toml = new StringBuilder()
                .append("# Generated by the SpecDrift service. Edit the project in the UI instead.\n")
                .append("[suite]\n")
                .append("name = \"").append(name).append("\"\n")
                .append("library = \"").append(importName).append("\"\n")
                .append("docs = [\"docs\"]\n");
        boolean hasChangelog = spec.changelog() != null && !spec.changelog().isBlank();
        if (hasChangelog) {
            toml.append("changelog = \"CHANGELOG.md\"\n");
        }
        for (String side : List.of("old", "new")) {
            String python = side.equals("old") ? spec.oldPython() : spec.newPython();
            String version = side.equals("old") ? spec.oldVersion() : spec.newVersion();
            List<String> reqs = new ArrayList<>();
            reqs.add(spec.pipPackage() + "==" + version);
            reqs.addAll(extra);
            toml.append("\n[").append(side).append("]\n")
                    .append("python = \"").append(python).append("\"\n")
                    .append("requirements = [")
                    .append(String.join(", ", reqs.stream().map(r -> "\"" + r + "\"").toList()))
                    .append("]\n");
        }
        toml.append("\n[execution]\nrepeats = 2\ntimeout_s = 30\nworkers = 4\nranker = \"hybrid\"\n")
                .append("\n[repair]\nenabled = true\n");
        try {
            Files.createDirectories(dir);
            Files.writeString(dir.resolve("suite.toml"), toml.toString(), StandardCharsets.UTF_8);
            Path changelog = dir.resolve("CHANGELOG.md");
            if (hasChangelog) {
                Files.writeString(changelog, spec.changelog(), StandardCharsets.UTF_8);
            } else {
                Files.deleteIfExists(changelog);
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static void deleteTree(Path dir) {
        if (!Files.exists(dir)) {
            return;
        }
        try (Stream<Path> walk = Files.walk(dir)) {
            for (Path p : walk.sorted(Comparator.reverseOrder()).toList()) {
                Files.deleteIfExists(p);
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static String blankToNull(String s) {
        return s == null || s.isBlank() ? null : s;
    }

    private static List<String> nonNull(List<String> l) {
        return l == null ? List.of() : l;
    }
}
