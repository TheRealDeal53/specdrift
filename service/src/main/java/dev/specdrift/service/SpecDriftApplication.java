package dev.specdrift.service;

import dev.specdrift.service.config.SpecDriftProperties;
import dev.specdrift.service.job.RetryPolicy;
import dev.specdrift.service.worker.EngineClient;
import dev.specdrift.service.worker.ProcessEngineClient;
import java.time.Clock;
import java.util.random.RandomGenerator;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import tools.jackson.databind.ObjectMapper;

@SpringBootApplication
@EnableScheduling
@EnableConfigurationProperties(SpecDriftProperties.class)
public class SpecDriftApplication {

    public static void main(String[] args) {
        SpringApplication.run(SpecDriftApplication.class, args);
    }

    @Bean
    Clock clock() {
        return Clock.systemUTC();
    }

    @Bean
    RetryPolicy retryPolicy(SpecDriftProperties props) {
        return new RetryPolicy(props.retry().baseDelay(), props.retry().maxDelay(), RandomGenerator.getDefault());
    }

    @Bean
    EngineClient engineClient(SpecDriftProperties props, ObjectMapper json) {
        return new ProcessEngineClient(props.engine(), json);
    }

    /** The web UI proxies /api itself; this only matters for direct browser calls from its dev origin. */
    @Bean
    WebMvcConfigurer cors() {
        return new WebMvcConfigurer() {
            @Override
            public void addCorsMappings(CorsRegistry registry) {
                registry.addMapping("/api/**").allowedOrigins("http://localhost:3000").allowedMethods("GET", "POST", "PUT", "DELETE");
            }
        };
    }
}
