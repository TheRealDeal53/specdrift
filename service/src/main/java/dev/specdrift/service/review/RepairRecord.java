package dev.specdrift.service.review;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;
import java.time.Instant;

/**
 * A repair proposal. The engine marks verified proposals PENDING_REVIEW; only a human moves
 * them to APPROVED or REJECTED. Engine re-delivery never overwrites a human decision.
 */
@Entity
@Table(name = "repairs")
public class RepairRecord {

    public enum Status { PENDING_REVIEW, REJECTED_BY_VERIFIER, APPROVED, REJECTED }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "job_id", nullable = false)
    private String jobId;

    @Column(name = "example_id", nullable = false)
    private String exampleId;

    @Column(nullable = false)
    private String status;

    @Column(name = "payload_json", nullable = false)
    private String payloadJson;

    private String reviewer;

    @Column(name = "review_comment")
    private String reviewComment;

    @Column(name = "reviewed_at")
    private Instant reviewedAt;

    @Version
    private long version;

    protected RepairRecord() {
    }

    public RepairRecord(String jobId, String exampleId) {
        this.jobId = jobId;
        this.exampleId = exampleId;
    }

    public boolean isReviewed() {
        return reviewedAt != null;
    }

    public void updateFromEngine(String engineStatus, String payloadJson) {
        if (isReviewed()) {
            return;
        }
        this.status = "PENDING_REVIEW".equals(engineStatus) ? Status.PENDING_REVIEW.name()
                : Status.REJECTED_BY_VERIFIER.name();
        this.payloadJson = payloadJson;
    }

    public void review(boolean approve, String reviewer, String comment, Instant now) {
        if (!Status.PENDING_REVIEW.name().equals(status)) {
            throw new IllegalStateException("only PENDING_REVIEW repairs can be reviewed (is " + status + ")");
        }
        this.status = approve ? Status.APPROVED.name() : Status.REJECTED.name();
        this.reviewer = reviewer;
        this.reviewComment = comment;
        this.reviewedAt = now;
    }

    public Long getId() { return id; }
    public String getJobId() { return jobId; }
    public String getExampleId() { return exampleId; }
    public String getStatus() { return status; }
    public String getPayloadJson() { return payloadJson; }
    public String getReviewer() { return reviewer; }
    public String getReviewComment() { return reviewComment; }
    public Instant getReviewedAt() { return reviewedAt; }
}
