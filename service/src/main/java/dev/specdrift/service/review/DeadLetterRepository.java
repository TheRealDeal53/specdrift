package dev.specdrift.service.review;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface DeadLetterRepository extends JpaRepository<DeadLetter, Long> {
    List<DeadLetter> findByReplayedAtIsNullOrderByCreatedAtDesc();

    List<DeadLetter> findByJobId(String jobId);
}
