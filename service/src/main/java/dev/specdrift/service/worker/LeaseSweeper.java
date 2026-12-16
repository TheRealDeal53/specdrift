package dev.specdrift.service.worker;

import dev.specdrift.service.job.JobRepository;
import java.time.Clock;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Recovers jobs whose worker died mid-run: an expired lease counts as a retryable failure. */
@Component
public class LeaseSweeper {
    private final JobRepository jobs;
    private final JobTransitions transitions;
    private final Clock clock;

    public LeaseSweeper(JobRepository jobs, JobTransitions transitions, Clock clock) {
        this.jobs = jobs;
        this.transitions = transitions;
        this.clock = clock;
    }

    @Scheduled(fixedDelayString = "${specdrift.worker.sweep-interval}")
    public int sweep() {
        var expired = jobs.findExpiredLeases(clock.instant());
        expired.forEach(transitions::expireLease);
        return expired.size();
    }
}
