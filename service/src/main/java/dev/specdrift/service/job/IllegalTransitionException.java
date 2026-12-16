package dev.specdrift.service.job;

public class IllegalTransitionException extends RuntimeException {
    public IllegalTransitionException(JobState from, JobState to) {
        super("illegal job state transition " + from + " -> " + to);
    }
}
