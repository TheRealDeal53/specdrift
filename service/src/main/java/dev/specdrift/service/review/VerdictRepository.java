package dev.specdrift.service.review;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface VerdictRepository extends JpaRepository<VerdictRecord, Long> {
    Optional<VerdictRecord> findByJobIdAndExampleId(String jobId, String exampleId);

    List<VerdictRecord> findByJobIdOrderByRankAsc(String jobId);

    long countByJobId(String jobId);
}
