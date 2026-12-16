FROM eclipse-temurin:21-jdk AS build
WORKDIR /src
COPY service/.mvn .mvn
COPY service/mvnw service/pom.xml ./
RUN ./mvnw -B -ntp dependency:go-offline
COPY service/src src
RUN ./mvnw -B -ntp -DskipTests package

FROM eclipse-temurin:21-jre
# The service starts the engine as a child process, so the runtime image carries both.
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 specdrift
WORKDIR /app
COPY engine /app/engine
RUN python3 -m venv /app/engine/.venv && /app/engine/.venv/bin/pip install --no-cache-dir /app/engine
COPY suites /app/suites
COPY fixtures /app/fixtures
COPY --from=build /src/target/specdrift-service-*.jar /app/service/app.jar
RUN mkdir -p /app/service/data && chown -R specdrift /app/service/data
USER specdrift
WORKDIR /app/service
ENV SPECDRIFT_HOME=/home/specdrift/.specdrift
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
