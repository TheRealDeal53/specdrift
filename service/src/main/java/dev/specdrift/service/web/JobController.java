package dev.specdrift.service.web;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobService;
import dev.specdrift.service.job.JobState;
import dev.specdrift.service.project.PatchService;
import dev.specdrift.service.project.Project;
import dev.specdrift.service.project.ProjectService;
import dev.specdrift.service.review.DeadLetter;
import dev.specdrift.service.review.DeadLetterRepository;
import dev.specdrift.service.review.RepairRecord;
import dev.specdrift.service.review.RepairRepository;
import dev.specdrift.service.review.VerdictRecord;
import dev.specdrift.service.review.VerdictRepository;
import dev.specdrift.service.worker.WorkerPool;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;
import java.time.Clock;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/api")
public class JobController {

    public record CreateJob(
            @Size(max = 64) @Pattern(regexp = "[A-Za-z0-9_.-]+") String tenant,
            @NotBlank @Size(max = 128) String project,
            JsonNode overrides,
            @Pattern(regexp = "random|exact-symbol|bm25|dense|hybrid") String ranker,
            @PositiveOrZero Double budgetSeconds,
            Boolean repair) {
    }

    public record JobView(String id, String tenant, String project, JobState state, String stage, int attempts, int maxAttempts,
                          Instant nextAttemptAt, String leaseOwner, String lastError, JsonNode summary,
                          JsonNode apiChanges, String oldVersion, String newVersion, String ranker,
                          Double budgetSeconds, Instant createdAt, Instant updatedAt) {
    }

    public record VerdictView(long id, String exampleId, String kind, Integer rank, String reason, JsonNode detail) {
    }

    public record RepairView(long id, String exampleId, String status, String reviewer, String reviewComment,
                             Instant reviewedAt, JsonNode detail) {
    }

    public record ReviewRequest(@Pattern(regexp = "APPROVE|REJECT") @NotBlank String decision,
                                @NotBlank @Size(max = 128) String reviewer, @Size(max = 4000) String comment) {
    }

    private final JobService jobs;
    private final ProjectService projects;
    private final PatchService patches;
    private final VerdictRepository verdicts;
    private final RepairRepository repairs;
    private final DeadLetterRepository deadLetters;
    private final SpecDriftProperties props;
    private final WorkerPool pool;
    private final ObjectMapper json;
    private final TransactionTemplate tx;
    private final Clock clock;

    public JobController(JobService jobs, ProjectService projects, PatchService patches, VerdictRepository verdicts, RepairRepository repairs,
                         DeadLetterRepository deadLetters, SpecDriftProperties props, WorkerPool pool,
                         ObjectMapper json, TransactionTemplate tx, Clock clock) {
        this.jobs = jobs;
        this.projects = projects;
        this.patches = patches;
        this.verdicts = verdicts;
        this.repairs = repairs;
        this.deadLetters = deadLetters;
        this.props = props;
        this.pool = pool;
        this.json = json;
        this.tx = tx;
        this.clock = clock;
    }

    /** 201 for a new job, 200 with the existing job when the same work was already submitted. */
    @PostMapping("/jobs")
    public ResponseEntity<JobView> create(@Valid @RequestBody CreateJob body,
                                         @RequestHeader(value = "Idempotency-Key", required = false) String idemKey) {
        Project project = projects.get(body.project());
        String tenant = body.tenant() == null || body.tenant().isBlank() ? project.getTenant() : body.tenant();
        var sub = jobs.submit(new JobService.SubmitRequest(tenant, project.getName(), project.getConfigPath(),
                body.overrides(), body.ranker(), body.budgetSeconds(), body.repair(), projects.fingerprint(project)), idemKey);
        return ResponseEntity.status(sub.created() ? HttpStatus.CREATED : HttpStatus.OK).body(view(sub.job()));
    }

    @GetMapping("/jobs")
    public List<JobView> list(@RequestParam(required = false) JobState state,
                              @RequestParam(required = false) String project,
                              @RequestParam(defaultValue = "100") int limit) {
        return jobs.list(state, project, limit).stream().map(this::view).toList();
    }

    /** Documentation with every APPROVED repair applied (not written anywhere). */
    @GetMapping("/jobs/{id}/patched-docs")
    public PatchService.PatchSet patchedDocs(@PathVariable String id) {
        return patches.preview(id);
    }

    /** Write approved repairs into a managed project's docs. */
    @PostMapping("/jobs/{id}/apply-repairs")
    public PatchService.PatchSet applyRepairs(@PathVariable String id) {
        return patches.apply(id);
    }

    @GetMapping("/jobs/{id}")
    public JobView get(@PathVariable String id) {
        return view(jobs.get(id));
    }

    @PostMapping("/jobs/{id}/cancel")
    public JobView cancel(@PathVariable String id) {
        return view(jobs.cancel(id));
    }

    @GetMapping("/jobs/{id}/verdicts")
    public List<VerdictView> verdicts(@PathVariable String id) {
        jobs.get(id);
        return verdicts.findByJobIdOrderByRankAsc(id).stream().map(this::view).toList();
    }

    @GetMapping("/jobs/{id}/repairs")
    public List<RepairView> repairs(@PathVariable String id) {
        jobs.get(id);
        return repairs.findByJobIdOrderByIdAsc(id).stream().map(this::view).toList();
    }

    @PostMapping("/repairs/{id}/review")
    public RepairView review(@PathVariable long id, @Valid @RequestBody ReviewRequest body) {
        return tx.execute(s -> {
            RepairRecord r = repairs.findById(id).orElseThrow(() -> new JobService.NotFoundException("repair " + id));
            r.review("APPROVE".equals(body.decision()), body.reviewer(), body.comment(), clock.instant());
            return view(repairs.saveAndFlush(r));
        });
    }

    @GetMapping("/dead-letters")
    public List<DeadLetter> deadLetters() {
        return deadLetters.findByReplayedAtIsNullOrderByCreatedAtDesc();
    }

    @PostMapping("/dead-letters/{id}/replay")
    public JobView replay(@PathVariable long id) {
        return view(jobs.replay(id));
    }

    @GetMapping("/workers")
    public Map<String, Integer> workers() {
        return Map.of("active", pool.active(), "queued", pool.queued(), "capacity", pool.capacity(),
                "threads", props.worker().threads());
    }

    private JsonNode parse(String s) {
        return s == null ? null : json.readTree(s);
    }

    private JobView view(Job j) {
        return new JobView(j.getId(), j.getTenant(), j.getProject(), j.getState(), j.getStage(), j.getAttempts(), j.getMaxAttempts(),
                j.getNextAttemptAt(), j.getLeaseOwner(), j.getLastError(), parse(j.getSummaryJson()),
                parse(j.getApiChangesJson()), j.getOldVersion(), j.getNewVersion(), j.getRanker(),
                j.getBudgetSeconds(), j.getCreatedAt(), j.getUpdatedAt());
    }

    private VerdictView view(VerdictRecord v) {
        return new VerdictView(v.getId(), v.getExampleId(), v.getKind(), v.getRank(), v.getReason(),
                parse(v.getPayloadJson()));
    }

    private RepairView view(RepairRecord r) {
        return new RepairView(r.getId(), r.getExampleId(), r.getStatus(), r.getReviewer(), r.getReviewComment(),
                r.getReviewedAt(), parse(r.getPayloadJson()));
    }
}
