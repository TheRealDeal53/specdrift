package dev.specdrift.service.project;

import java.util.Map;

/** A request that is well-formed JSON but not acceptable; carries per-field messages for the UI. */
public class InvalidRequestException extends RuntimeException {
    private final Map<String, String> fields;

    public InvalidRequestException(String message, Map<String, String> fields) {
        super(message);
        this.fields = fields;
    }

    public InvalidRequestException(String field, String message) {
        this(message, Map.of(field, message));
    }

    public Map<String, String> getFields() {
        return fields;
    }
}
