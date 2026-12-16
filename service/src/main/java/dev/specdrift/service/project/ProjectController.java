package dev.specdrift.service.project;

import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobRepository;
import java.time.Instant;
import java.util.List;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/api")
public class ProjectController {

    public record ProjectRequest(String name, String tenant, String pipPackage, String importName, String oldVersion,
                                 String newVersion, String oldPython, String newPython, List<String> extraRequirements,
                                 String changelog, String repository, List<ProjectService.DocFile> docs) {
        ProjectService.Spec spec() {
            return new ProjectService.Spec(pipPackage, importName, oldVersion, newVersion, oldPython, newPython,
                    extraRequirements, changelog, repository);
        }
    }

    public record LastJob(String id, String state, JsonNode summary, Instant createdAt) {
    }

    public record ProjectView(String name, String tenant, boolean managed, String library, String pipPackage,
                              String oldPython, String oldVersion, String newPython, String newVersion,
                              List<String> extraRequirements, String repository, Instant createdAt, Instant updatedAt,
                              LastJob lastJob) {
    }

    public record ProjectDetail(ProjectView project, List<ProjectService.DocFile> docs, String changelog) {
    }

    private final ProjectService projects;
    private final RuntimeService runtimes;
    private final JobRepository jobs;
    private final ObjectMapper json;

    public ProjectController(ProjectService projects, RuntimeService runtimes, JobRepository jobs, ObjectMapper json) {
        this.projects = projects;
        this.runtimes = runtimes;
        this.jobs = jobs;
        this.json = json;
    }

    @GetMapping("/projects")
    public List<ProjectView> list() {
        return projects.list().stream().map(this::view).toList();
    }

    @PostMapping("/projects")
    public ResponseEntity<ProjectView> create(@RequestBody ProjectRequest body) {
        String tenant = body.tenant() == null || body.tenant().isBlank() ? "default" : body.tenant();
        if (!tenant.matches("[A-Za-z0-9_.-]{1,64}")) {
            throw new InvalidRequestException("tenant", "use letters, digits, '.', '_' or '-'");
        }
        Project p = projects.create(body.name(), tenant, body.spec(), body.docs());
        return ResponseEntity.status(HttpStatus.CREATED).body(view(p));
    }

    @GetMapping("/projects/{name}")
    public ProjectDetail get(@PathVariable String name) {
        Project p = projects.get(name);
        return new ProjectDetail(view(p), projects.docs(name), p.isManaged() ? projects.changelog(name) : "");
    }

    /** Update versions/interpreters; replaces the docs too when {@code docs} is present. */
    @PutMapping("/projects/{name}")
    public ProjectView update(@PathVariable String name, @RequestBody ProjectRequest body) {
        return view(projects.update(name, body.spec(), body.docs()));
    }

    @DeleteMapping("/projects/{name}")
    public ResponseEntity<Void> delete(@PathVariable String name) {
        projects.delete(name);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/runtimes")
    public List<RuntimeService.Runtime> runtimes() {
        return runtimes.available();
    }

    private ProjectView view(Project p) {
        LastJob last = jobs.findByProjectOrderByCreatedAtDesc(p.getName(), PageRequest.of(0, 1)).stream().findFirst()
                .map(this::last).orElse(null);
        return new ProjectView(p.getName(), p.getTenant(), p.isManaged(), p.getLibrary(), p.getPipPackage(),
                p.getOldPython(), p.getOldVersion(), p.getNewPython(), p.getNewVersion(), projects.extraRequirements(p),
                p.getRepository(), p.getCreatedAt(), p.getUpdatedAt(), last);
    }

    private LastJob last(Job j) {
        return new LastJob(j.getId(), j.getState().name(),
                j.getSummaryJson() == null ? null : json.readTree(j.getSummaryJson()), j.getCreatedAt());
    }
}
