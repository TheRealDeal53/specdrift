package dev.specdrift.service.project;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProjectRepository extends JpaRepository<Project, Long> {
    Optional<Project> findByName(String name);

    Optional<Project> findFirstByRepositoryIgnoreCase(String repository);

    List<Project> findAllByOrderByUpdatedAtDesc();
}
