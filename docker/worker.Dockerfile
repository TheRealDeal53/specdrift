# Image for the "docker" sandbox backend and for running the engine in a container.
# Target environments are built inside the container, at the same paths the engine uses,
# so the sandboxed interpreter can be mounted read-only into each throwaway container.
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 specdrift
WORKDIR /app
COPY engine /app/engine
RUN pip install --no-cache-dir /app/engine
COPY suites /app/suites
COPY fixtures /app/fixtures
ENV SPECDRIFT_HOME=/home/specdrift/.specdrift
USER specdrift
ENTRYPOINT ["specdrift"]
