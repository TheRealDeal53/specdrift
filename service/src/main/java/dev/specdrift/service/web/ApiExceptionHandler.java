package dev.specdrift.service.web;

import dev.specdrift.service.job.IllegalTransitionException;
import dev.specdrift.service.job.JobService;
import dev.specdrift.service.project.InvalidRequestException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** RFC 9457 problem responses for domain errors. */
@RestControllerAdvice
public class ApiExceptionHandler {

    @ExceptionHandler(JobService.NotFoundException.class)
    ProblemDetail notFound(JobService.NotFoundException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());
    }

    @ExceptionHandler({IllegalTransitionException.class, IllegalStateException.class})
    ProblemDetail conflict(RuntimeException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
    }

    @ExceptionHandler(ObjectOptimisticLockingFailureException.class)
    ProblemDetail concurrent(ObjectOptimisticLockingFailureException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, "modified concurrently; reload and retry");
    }

    @ExceptionHandler(InvalidRequestException.class)
    ProblemDetail invalid(InvalidRequestException e) {
        ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, e.getMessage());
        pd.setProperty("fields", e.getFields());
        return pd;
    }

    @ExceptionHandler(JobService.QuotaExceededException.class)
    ProblemDetail quota(JobService.QuotaExceededException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.TOO_MANY_REQUESTS, e.getMessage());
    }

    @ExceptionHandler(WebhookSignatureException.class)
    ProblemDetail signature(WebhookSignatureException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.UNAUTHORIZED, e.getMessage());
    }

    public static class WebhookSignatureException extends RuntimeException {
        public WebhookSignatureException(String message) {
            super(message);
        }
    }
}
