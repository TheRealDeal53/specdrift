package dev.specdrift.service.project;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import org.springframework.stereotype.Service;

/** Which Python interpreters the engine can build environments with on this host. */
@Service
public class RuntimeService {

    public record Runtime(String name, String version) {
    }

    private static final Duration TTL = Duration.ofMinutes(5);
    private final Clock clock;
    private volatile List<Runtime> cached;
    private volatile Instant cachedAt = Instant.EPOCH;

    public RuntimeService(Clock clock) {
        this.clock = clock;
    }

    public List<Runtime> available() {
        if (cached != null && clock.instant().isBefore(cachedAt.plus(TTL))) {
            return cached;
        }
        List<Runtime> found = new ArrayList<>();
        for (int minor = 8; minor <= 14; minor++) {
            String name = "python3." + minor;
            String version = probe(name);
            if (version != null) {
                found.add(new Runtime(name, version));
            }
        }
        cached = List.copyOf(found);
        cachedAt = clock.instant();
        return cached;
    }

    private static String probe(String executable) {
        try {
            Process p = new ProcessBuilder(executable, "-c", "import sys;print(sys.version.split()[0])")
                    .redirectErrorStream(true).start();
            if (!p.waitFor(5, TimeUnit.SECONDS)) {
                p.destroyForcibly();
                return null;
            }
            String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8).trim();
            return p.exitValue() == 0 && out.matches("3\\.\\d+\\.\\d+.*") ? out : null;
        } catch (IOException e) {
            return null;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return null;
        }
    }
}
