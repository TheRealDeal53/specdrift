package dev.specdrift.service.worker;

import dev.specdrift.service.config.SpecDriftProperties;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.stereotype.Component;

/**
 * Bounded pool: a fixed number of threads and a fixed-capacity queue. {@link #offer}
 * never blocks and never grows memory without bound; when full it returns false and the
 * work stays durable in the outbox until there is room.
 */
@Component
public class WorkerPool implements DisposableBean {
    private final ThreadPoolExecutor executor;
    private final JobRunner runner;

    public WorkerPool(SpecDriftProperties props, JobRunner runner) {
        this.runner = runner;
        AtomicInteger n = new AtomicInteger();
        int threads = props.worker().threads();
        this.executor = new ThreadPoolExecutor(threads, threads, 0, TimeUnit.MILLISECONDS,
                new ArrayBlockingQueue<>(props.worker().queueCapacity()),
                r -> Thread.ofPlatform().name("specdrift-worker-" + n.incrementAndGet()).unstarted(r),
                new ThreadPoolExecutor.AbortPolicy());
    }

    public boolean offer(String jobId) {
        try {
            executor.execute(() -> runner.run(jobId));
            return true;
        } catch (RejectedExecutionException e) {
            return false;
        }
    }

    public int active() {
        return executor.getActiveCount();
    }

    public int queued() {
        return executor.getQueue().size();
    }

    public int capacity() {
        return executor.getQueue().remainingCapacity() + executor.getQueue().size();
    }

    @Override
    public void destroy() throws InterruptedException {
        executor.shutdown();
        if (!executor.awaitTermination(10, TimeUnit.SECONDS)) {
            executor.shutdownNow();   // unfinished jobs are recovered by lease expiry on restart
        }
    }
}
