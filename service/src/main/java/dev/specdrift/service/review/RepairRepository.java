package dev.specdrift.service.review;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RepairRepository extends JpaRepository<RepairRecord, Long> {
    Optional<RepairRecord> findByJobIdAndExampleId(String jobId, String exampleId);

    List<RepairRecord> findByJobIdOrderByIdAsc(String jobId);
}
