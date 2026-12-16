package dev.specdrift.service.outbox;

import dev.specdrift.service.worker.WorkerPool;
import java.time.Clock;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.PageRequest;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

/**
 * Moves committed outbox events to the worker pool. Delivery is at-least-once: if the
 * process dies between handing a job to the pool and marking the event published, the
 * event is dispatched again, and the job's optimistic-lock claim makes the duplicate a
 * no-op. When the pool's queue is full the relay stops and leaves the rest for later,
 * which is the system's backpressure.
 */
@Component
public class OutboxRelay {
    private static final Logger log = LoggerFactory.getLogger(OutboxRelay.class);

    private final OutboxRepository outbox;
    private final WorkerPool pool;
    private final TransactionTemplate tx;
    private final Clock clock;

    public OutboxRelay(OutboxRepository outbox, WorkerPool pool, TransactionTemplate tx, Clock clock) {
        this.outbox = outbox;
        this.pool = pool;
        this.tx = tx;
        this.clock = clock;
    }

    @Scheduled(fixedDelayString = "${specdrift.worker.relay-interval}")
    public void relay() {
        int dispatched;
        do {
            dispatched = relayBatch(50);
        } while (dispatched == 50);
    }

    /** Returns how many events were dispatched. */
    public int relayBatch(int limit) {
        List<OutboxEvent> batch = outbox.findDispatchable(clock.instant(), PageRequest.of(0, limit));
        int n = 0;
        for (OutboxEvent event : batch) {
            if (!OutboxEvent.JOB_READY.equals(event.getEventType())) {
                markPublished(event.getId());   // unknown types are not retried forever
                continue;
            }
            if (!pool.offer(event.getAggregateId())) {
                log.debug("worker queue full; {} left in outbox", batch.size() - n);
                return n;
            }
            markPublished(event.getId());
            n++;
        }
        return n;
    }

    private void markPublished(Long id) {
        tx.executeWithoutResult(s -> outbox.findById(id).ifPresent(e -> e.markPublished(clock.instant())));
    }
}
