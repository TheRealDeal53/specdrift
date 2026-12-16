package dev.specdrift.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import dev.specdrift.service.job.Job;
import dev.specdrift.service.job.JobRepository;
import dev.specdrift.service.review.RepairRepository;
import dev.specdrift.service.worker.JobTransitions;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.node.ObjectNode;

@SpringBootTest(properties = {
        "spring.datasource.url=jdbc:h2:mem:projects;MODE=PostgreSQL;DATABASE_TO_LOWER=TRUE;DB_CLOSE_DELAY=-1",
        "specdrift.workspace-dir=target/test-workspace-projects",
        "specdrift.worker.relay-interval=1h",
})
@AutoConfigureMockMvc
class ProjectFlowTest {

    @TestConfiguration
    static class Config {
        @Bean
        @Primary
        FakeEngine fakeEngine(ObjectMapper json) {
            return new FakeEngine(json);
        }
    }

    @Autowired MockMvc mvc;
    @Autowired ObjectMapper json;
    @Autowired JobRepository jobs;
    @Autowired RepairRepository repairs;
    @Autowired JobTransitions transitions;

    private static final String DOC = "# Guide\\n\\n```python\\nimport tabula\\ntabula.load_csv('a')\\n```\\n";

    private String body(String name) {
        return """
                {"name":"%s","pipPackage":"tabula","oldVersion":"1.0.0","newVersion":"2.0.0",
                 "oldPython":"python3.12","newPython":"python3.12","extraRequirements":["numpy<2"],
                 "changelog":"load_csv renamed","docs":[{"path":"guide/intro.md","content":"%s"}]}
                """.formatted(name, DOC);
    }

    @Test
    void createReadUpdateDeleteAManagedProject() throws Exception {
        String name = "p-" + UUID.randomUUID().toString().substring(0, 8);
        mvc.perform(post("/api/projects").contentType(MediaType.APPLICATION_JSON).content(body(name)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.managed").value(true))
                .andExpect(jsonPath("$.library").value("tabula"));
        Path suite = Path.of("target/test-workspace-projects", name, "suite.toml");
        assertThat(Files.readString(suite)).contains("requirements = [\"tabula==1.0.0\", \"numpy<2\"]")
                .contains("changelog = \"CHANGELOG.md\"");
        mvc.perform(post("/api/projects").contentType(MediaType.APPLICATION_JSON).content(body(name)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.name").exists());

        mvc.perform(get("/api/projects/" + name))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.docs[0].path").value("guide/intro.md"))
                .andExpect(jsonPath("$.changelog").value("load_csv renamed"));

        String update = body(name).replace("\"newVersion\":\"2.0.0\"", "\"newVersion\":\"2.1.0\"");
        mvc.perform(put("/api/projects/" + name).contentType(MediaType.APPLICATION_JSON).content(update))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.newVersion").value("2.1.0"));
        assertThat(Files.readString(suite)).contains("tabula==2.1.0");

        mvc.perform(delete("/api/projects/" + name)).andExpect(status().isNoContent());
        assertThat(Files.exists(suite)).isFalse();
        mvc.perform(get("/api/projects/" + name)).andExpect(status().isNotFound());
    }

    @Test
    void rejectsUnsafeInputWithFieldErrors() throws Exception {
        String bad = body("ok-name").replace("guide/intro.md", "../escape.md").replace("numpy<2", "--pre");
        mvc.perform(post("/api/projects").contentType(MediaType.APPLICATION_JSON).content(bad))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.docs").exists())
                .andExpect(jsonPath("$.fields.extraRequirements").exists());
        mvc.perform(put("/api/projects/tabula").contentType(MediaType.APPLICATION_JSON).content(body("tabula")))
                .andExpect(status().isConflict());   // configured projects are read-only
    }

    @Test
    void approvedRepairsCanBePreviewedAndAppliedToTheDocs() throws Exception {
        String name = "patch-" + UUID.randomUUID().toString().substring(0, 8);
        mvc.perform(post("/api/projects").contentType(MediaType.APPLICATION_JSON).content(body(name)))
                .andExpect(status().isCreated());
        Path docs = Path.of("target/test-workspace-projects", name, "docs").toAbsolutePath().normalize();

        // A finished scan of that project with one approved repair.
        Job job = new Job("k-" + name, "default", name, "cfg", null, null, null, true, 3, Instant.now());
        job.claim("w", Duration.ofMinutes(1), Instant.now());
        job.succeed("{}", "[]", "1.0.0", "2.0.0", docs.toString(), Instant.now());
        jobs.saveAndFlush(job);
        ObjectNode verdict = json.createObjectNode().put("example_id", "guide/intro.md#L3").put("kind", "BROKEN");
        verdict.putObject("example").put("source", "guide/intro.md").put("line", 3).put("style", "block")
                .put("code", "import tabula\ntabula.load_csv('a')\n");
        transitions.recordVerdict(job.getId(), verdict);
        ObjectNode repair = json.createObjectNode().put("example_id", "guide/intro.md#L3").put("status", "PENDING_REVIEW");
        repair.putObject("accepted").put("code", "import tabula\ntabula.read_csv('a')\n");
        transitions.recordRepair(job.getId(), repair);

        mvc.perform(get("/api/jobs/" + job.getId() + "/patched-docs"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.applied").value(0))
                .andExpect(jsonPath("$.approved").value(0));   // not approved yet

        long repairId = repairs.findByJobIdOrderByIdAsc(job.getId()).getFirst().getId();
        mvc.perform(post("/api/repairs/" + repairId + "/review").contentType(MediaType.APPLICATION_JSON)
                .content("{\"decision\":\"APPROVE\",\"reviewer\":\"me\"}")).andExpect(status().isOk());

        mvc.perform(get("/api/jobs/" + job.getId() + "/patched-docs"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.applied").value(1))
                .andExpect(jsonPath("$.files[0].patched").value(org.hamcrest.Matchers.containsString("read_csv")));
        assertThat(Files.readString(docs.resolve("guide/intro.md"))).contains("load_csv");

        mvc.perform(post("/api/jobs/" + job.getId() + "/apply-repairs")).andExpect(status().isOk());
        assertThat(Files.readString(docs.resolve("guide/intro.md"))).contains("read_csv").doesNotContain("load_csv");

        // Applying again finds the block changed and skips instead of corrupting it.
        mvc.perform(get("/api/jobs/" + job.getId() + "/patched-docs"))
                .andExpect(jsonPath("$.applied").value(0))
                .andExpect(jsonPath("$.skipped").value(1));
    }

    @Test
    void sameScanRequestIsDeduplicatedUntilTheDocsChange() throws Exception {
        String name = "dedupe-" + UUID.randomUUID().toString().substring(0, 8);
        mvc.perform(post("/api/projects").contentType(MediaType.APPLICATION_JSON).content(body(name)))
                .andExpect(status().isCreated());
        String scan = "{\"project\":\"" + name + "\"}";
        String first = mvc.perform(post("/api/jobs").contentType(MediaType.APPLICATION_JSON).content(scan))
                .andExpect(status().isCreated()).andReturn().getResponse().getContentAsString();
        String firstId = json.readTree(first).path("id").asString();
        mvc.perform(post("/api/jobs").contentType(MediaType.APPLICATION_JSON).content(scan))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(firstId));

        mvc.perform(put("/api/projects/" + name).contentType(MediaType.APPLICATION_JSON)
                        .content(body(name).replace("load_csv('a')", "read_csv('a')")))
                .andExpect(status().isOk());
        mvc.perform(post("/api/jobs").contentType(MediaType.APPLICATION_JSON).content(scan))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").value(org.hamcrest.Matchers.not(firstId)));
    }

    @Test
    void listsInterpretersAndJobsPerProject() throws Exception {
        mvc.perform(get("/api/runtimes")).andExpect(status().isOk());
        mvc.perform(get("/api/jobs?project=tabula")).andExpect(status().isOk());
        mvc.perform(get("/api/projects")).andExpect(status().isOk())
                .andExpect(jsonPath("$[?(@.name=='tabula')].managed").value(false));
    }
}
