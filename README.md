# python-backend-template

Python backend template with FastAPI, PostgreSQL, Temporal, and a transactional outbox worker.

## Quickstart

From your host machine:

```bash
make setup
make docker-test
make docker-start-runtime
curl http://localhost:8080/health
```

To stop
```bash
make docker-stop-runtime
```

## What runs

- API: `http://localhost:8080`
- Temporal UI: `http://localhost:9000`
- Runtime processes: API, Temporal worker, and outbox worker

## Boot Modes

This template ships three long-running boot modes that share the same DI container and configuration, but each one has a different responsibility:

- `api`: serves the HTTP application, exposes routes, and handles incoming client requests
- `workflows`: runs the Temporal worker that executes registered workflows and activities in the background
- `outbox`: runs the outbox dispatcher that polls pending messages from the database and delivers them reliably

In practice, the API handles synchronous request/response work, while `workflows` and `outbox` handle asynchronous background processing.

## Dev Container

If you work inside the VS Code dev container, use the in-container targets instead:

```bash
make test
make run-api
make run-workflows
make run-outbox
```

For the full command list, run `make help`.
