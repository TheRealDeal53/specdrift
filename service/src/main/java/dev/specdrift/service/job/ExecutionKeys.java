package dev.specdrift.service.job;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/**
 * A job's execution key identifies "the same work". Submitting the same work twice returns
 * the existing job instead of running it again. Clients (or GitHub delivery ids) can supply
 * an explicit idempotency key, which is namespaced by tenant so tenants cannot collide.
 */
public final class ExecutionKeys {
    private ExecutionKeys() {
    }

    public static String forRequest(String tenant, String project, String configPath, String canonicalOverrides,
                                    String ranker, Double budgetSeconds, boolean repair, String inputs) {
        return sha256(String.join("\u0000", tenant, project, configPath, nullToEmpty(canonicalOverrides),
                nullToEmpty(ranker), budgetSeconds == null ? "" : budgetSeconds.toString(), Boolean.toString(repair),
                nullToEmpty(inputs)));
    }

    public static String forIdempotencyKey(String tenant, String key) {
        return sha256("idem\u0000" + tenant + "\u0000" + key);
    }

    static String sha256(String s) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(md.digest(s.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private static String nullToEmpty(String s) {
        return s == null ? "" : s;
    }
}
