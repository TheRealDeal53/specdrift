# Go verification worker plus the two numpy releases it compares.
FROM python:3.12-slim
RUN python -m venv /envs/old && /envs/old/bin/pip install --no-cache-dir numpy==1.26.4 \
 && python -m venv /envs/new && /envs/new/bin/pip install --no-cache-dir numpy==2.0.2 \
 && useradd -u 10001 -m worker
COPY specdrift-worker-linux /usr/local/bin/specdrift-worker
COPY harness.py /opt/specdrift/harness.py
USER worker
ENTRYPOINT ["/usr/local/bin/specdrift-worker", "-harness", "/opt/specdrift/harness.py", \
            "-python-old", "/envs/old/bin/python", "-python-new", "/envs/new/bin/python", "-idle-exit", "0"]
