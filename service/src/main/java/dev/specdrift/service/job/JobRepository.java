package dev.specdrift.service.job;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface JobRepository extends JpaRepository<Job, String> {

    Optional<Job> findByExecutionKey(String executionKey);

    List<Job> findByOrderByCreatedAtDesc(Pageable page);

    List<Job> findByStateOrderByCreatedAtDesc(JobState state, Pageable page);

    List<Job> findByProjectOrderByCreatedAtDesc(String project, Pageable page);

    long countByTenantAndCreatedAtAfter(String tenant, Instant after);

    @Query("select j.id from Job j where j.state = dev.specdrift.service.job.JobState.RUNNING and j.leaseExpiresAt < :now")
    List<String> findExpiredLeases(Instant now);
}
