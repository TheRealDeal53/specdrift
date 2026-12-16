package dev.specdrift.service.project;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class PatchTextTest {

    private static final String DOC = """
            # Title

            ```python
            import tabula
            t = tabula.load_csv("a")
            ```

              ```py
              x = old()
              ```
            """;

    @Test
    void replacesOnlyTheTargetFenceBody() {
        String out = PatchService.replaceFence(DOC, 3, "import tabula\nt = tabula.load_csv(\"a\")\n",
                "import tabula\nt = tabula.read_csv(\"a\")\n");
        assertThat(out).contains("tabula.read_csv(\"a\")").doesNotContain("load_csv").contains("x = old()");
        assertThat(out.lines().count()).isEqualTo(DOC.lines().count());
    }

    @Test
    void keepsIndentationOfIndentedFences() {
        String out = PatchService.replaceFence(DOC, 8, "x = old()\n", "x = new()\n");
        assertThat(out).contains("  x = new()\n  ```");
    }

    @Test
    void refusesWhenTheBlockChangedOrTheLineIsNotAFence() {
        assertThat(PatchService.replaceFence(DOC, 3, "something else\n", "y\n")).isNull();
        assertThat(PatchService.replaceFence(DOC, 2, "", "y\n")).isNull();
        assertThat(PatchService.replaceFence(DOC, 99, "", "y\n")).isNull();
    }

    @Test
    void validatesUntrustedInput() {
        var errors = new java.util.LinkedHashMap<String, String>();
        ProjectService.validateSpec(new ProjectService.Spec("pandas", null, "1.5.3", "2.2.3", "python3.12",
                "python3.12", java.util.List.of("--index-url https://evil", "numpy<2"), null, null), errors);
        assertThat(errors).containsKey("extraRequirements");
        errors.clear();
        ProjectService.validateSpec(new ProjectService.Spec("pandas; rm -rf /", null, "1.5\"", "2", "bash",
                "python3.12", null, null, null), errors);
        assertThat(errors).containsKeys("pipPackage", "oldVersion", "oldPython");
        errors.clear();
        ProjectService.validateDocs(java.util.List.of(new ProjectService.DocFile("../../etc/passwd.md", "x")), errors, true);
        assertThat(errors).containsKey("docs");
        errors.clear();
        ProjectService.validateDocs(java.util.List.of(new ProjectService.DocFile("guide/intro.md", "x")), errors, true);
        assertThat(errors).isEmpty();
    }
}
