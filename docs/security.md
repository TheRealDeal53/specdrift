# Sandbox threat model

Documentation examples, and the libraries they import, are **untrusted code**.

## `local` backend (default; development and CI on trusted inputs)

Per execution:
- a fresh temporary working directory, with `HOME` and `TMPDIR` pointed inside it;
- a scrubbed environment (`PATH=/usr/bin:/bin`, no proxies or credentials inherited), `python -I` (isolated mode);
- `RLIMIT_CPU`, `RLIMIT_FSIZE`, `RLIMIT_NOFILE`, and `RLIMIT_AS` on Linux (macOS does not enforce it);
- a wall-clock timeout that kills the whole process group;
- an in-process guard that makes `socket.connect`/`getaddrinfo` raise `PermissionError`;
- an audit record per run (`~/.specdrift/audit.jsonl`): environment, lock hash, limits, exit status, duration.

This is **not a security boundary**. Code can still read files the user can read, and native extensions can bypass the socket guard. Use it for your own docs, or in throwaway CI runners.

## `docker` backend (untrusted inputs)

Each run is a throwaway container: `--network none`, `--read-only` root, a tmpfs `/tmp`, `--memory`, `--cpus 1`, `--pids-limit 128`, `--cap-drop ALL`, `no-new-privileges`, and a nobody user. The target environment and sources are mounted read-only. Environments must be built inside the worker image (`docker/worker.Dockerfile`) so interpreter paths match.

Status: implemented, but **not exercised** in the environment this was developed in (no Docker daemon). Treat it as unverified until `tests` have run against it.

## Service

- GitHub webhooks: an HMAC-SHA256 signature over the raw body is required, and deliveries are refused when no secret is configured.
- The REST API and the web app have **no authentication** yet. Both listen on `127.0.0.1` by default (`SERVER_ADDRESS`, `next dev --hostname`). Expose them only on a private network. Tenancy is a data field with per-tenant quotas, not an access-control boundary.
- **Installing packages runs their code outside the sandbox.** Anyone who can create a project can make the server `pip install` any PyPI release. Building an sdist executes its build backend, and an installed `.pth` file runs at interpreter start. Examples and the API-surface dump run in the sandbox, but environment builds do not. Treat a service that accepts projects from others as running untrusted code: give it its own VM or container, and no credentials it does not need.
- Project input is validated against allow-lists before it reaches pip or the generated suite file: PyPI names, PEP 440-style versions, `python3.X` interpreters, plain requirements (no URLs, paths or `--options`), and docs paths that are relative, `.md`/`.py` only, without `..`. Docs are written to a staging directory and swapped in.
- Writing approved fixes back only touches the project's own docs directory, and only blocks whose current text equals what was scanned.
- Repairs are never applied automatically. Approval is recorded with reviewer and timestamp.
