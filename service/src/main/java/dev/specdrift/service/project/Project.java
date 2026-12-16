package dev.specdrift.service.project;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;
import java.time.Instant;

@Entity
@Table(name = "projects")
public class Project {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, updatable = false)
    private String name;

    @Column(nullable = false)
    private String tenant;

    /** True when the service owns the docs directory and generates the suite file. */
    @Column(nullable = false)
    private boolean managed;

    @Column(name = "config_path", nullable = false)
    private String configPath;

    private String library;

    @Column(name = "pip_package")
    private String pipPackage;

    @Column(name = "old_python")
    private String oldPython;

    @Column(name = "old_version")
    private String oldVersion;

    @Column(name = "new_python")
    private String newPython;

    @Column(name = "new_version")
    private String newVersion;

    /** JSON array of additional pip requirements installed on both sides. */
    @Column(name = "extra_requirements")
    private String extraRequirements;

    private String repository;

    @Column(name = "baseline_requirement")
    private String baselineRequirement;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @Version
    private long version;

    protected Project() {
    }

    public static Project configured(String name, String tenant, String configPath, String pipPackage,
                                     String repository, String baselineRequirement, Instant now) {
        Project p = new Project();
        p.name = name;
        p.tenant = tenant;
        p.managed = false;
        p.configPath = configPath;
        p.library = pipPackage;
        p.pipPackage = pipPackage;
        p.repository = repository;
        p.baselineRequirement = baselineRequirement;
        p.createdAt = now;
        p.updatedAt = now;
        return p;
    }

    public static Project managed(String name, String tenant, String configPath, Instant now) {
        Project p = new Project();
        p.name = name;
        p.tenant = tenant;
        p.managed = true;
        p.configPath = configPath;
        p.createdAt = now;
        p.updatedAt = now;
        return p;
    }

    public void updateSpec(String library, String pipPackage, String oldPython, String oldVersion, String newPython,
                           String newVersion, String extraRequirementsJson, String repository, Instant now) {
        this.library = library;
        this.pipPackage = pipPackage;
        this.oldPython = oldPython;
        this.oldVersion = oldVersion;
        this.newPython = newPython;
        this.newVersion = newVersion;
        this.extraRequirements = extraRequirementsJson;
        this.repository = repository;
        this.updatedAt = now;
    }

    public void touch(Instant now) {
        this.updatedAt = now;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getTenant() { return tenant; }
    public boolean isManaged() { return managed; }
    public String getConfigPath() { return configPath; }
    public String getLibrary() { return library; }
    public String getPipPackage() { return pipPackage; }
    public String getOldPython() { return oldPython; }
    public String getOldVersion() { return oldVersion; }
    public String getNewPython() { return newPython; }
    public String getNewVersion() { return newVersion; }
    public String getExtraRequirements() { return extraRequirements; }
    public String getRepository() { return repository; }
    public String getBaselineRequirement() { return baselineRequirement; }
    public Instant getCreatedAt() { return createdAt; }
    public Instant getUpdatedAt() { return updatedAt; }
}
