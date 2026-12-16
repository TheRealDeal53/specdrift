package dev.specdrift.service.review;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

/** One example's verdict within a job. Unique per (job, example), so re-delivery updates in place. */
@Entity
@Table(name = "verdicts")
public class VerdictRecord {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "job_id", nullable = false)
    private String jobId;

    @Column(name = "example_id", nullable = false)
    private String exampleId;

    @Column(nullable = false)
    private String kind;

    @Column(name = "rank_pos")
    private Integer rank;

    private String reason;

    @Column(name = "payload_json", nullable = false)
    private String payloadJson;

    protected VerdictRecord() {
    }

    public VerdictRecord(String jobId, String exampleId) {
        this.jobId = jobId;
        this.exampleId = exampleId;
    }

    public void update(String kind, Integer rank, String reason, String payloadJson) {
        this.kind = kind;
        this.rank = rank;
        this.reason = reason;
        this.payloadJson = payloadJson;
    }

    public Long getId() { return id; }
    public String getJobId() { return jobId; }
    public String getExampleId() { return exampleId; }
    public String getKind() { return kind; }
    public Integer getRank() { return rank; }
    public String getReason() { return reason; }
    public String getPayloadJson() { return payloadJson; }
}
