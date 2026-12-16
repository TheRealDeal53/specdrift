package dev.specdrift.service.review;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "dead_letters")
public class DeadLetter {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "job_id", nullable = false)
    private String jobId;

    @Column(nullable = false)
    private String reason;

    @Column(nullable = false)
    private int attempts;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "replayed_at")
    private Instant replayedAt;

    protected DeadLetter() {
    }

    public DeadLetter(String jobId, String reason, int attempts, Instant now) {
        this.jobId = jobId;
        this.reason = reason;
        this.attempts = attempts;
        this.createdAt = now;
    }

    public void markReplayed(Instant now) {
        if (replayedAt != null) {
            throw new IllegalStateException("dead letter " + id + " was already replayed");
        }
        this.replayedAt = now;
    }

    public Long getId() { return id; }
    public String getJobId() { return jobId; }
    public String getReason() { return reason; }
    public int getAttempts() { return attempts; }
    public Instant getCreatedAt() { return createdAt; }
    public Instant getReplayedAt() { return replayedAt; }
}
