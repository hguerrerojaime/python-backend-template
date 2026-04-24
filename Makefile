.DEFAULT_GOAL := help

.PHONY: help setup down docker-setup docker-down docker-test docker-run-api docker-run-workflows docker-run-outbox docker-start-runtime docker-stop-runtime docker-shell docker-db-revision docker-db-upgrade docker-db-downgrade test run-api run-workflows run-outbox db-revision db-upgrade db-downgrade

## help: Show this help message and dev environment overview
help:
	@echo ""
	@echo "Python Backend Template — Developer Guide"
	@echo "====================================="
	@echo ""
	@echo "Stack"
	@echo "  App   : Python 3.13 + uv (Dockerfile.dev)"
	@echo "  DB    : PostgreSQL 16 — host=db port=5432 db/user/pass=app"
	@echo ""
	@echo "Quick start (run on your host machine)"
	@echo "  1.  make setup                       build & start the dev stack"
	@echo "  2.  make docker-shell                open a shell inside the app container"
	@echo "  3.  make docker-test                 run tests inside the container"
	@echo "  4.  make docker-run-api              start the API runtime service"
	@echo "  5.  make docker-run-workflows        start the Temporal worker service"
	@echo "  6.  make docker-run-outbox           start the outbox runtime service"
	@echo "  7.  make docker-stop-runtime         stop all runtime services"

	@echo ""
	@echo "VS Code Dev Container"
	@echo "  Open this repo in VS Code and run:"
	@echo "    CMD+Shift+P → 'Dev Containers: Reopen in Container'"
	@echo "  The devcontainer uses docker-compose.yml so Postgres starts automatically."
	@echo ""
	@echo "Environment variables (set in docker-compose.yml)"
	@echo "  DATABASE__DSN         postgresql+asyncpg://app:app@db:5432/app"
	@echo "  INSIDE_DEV_CONTAINER  true — used by Makefile guards to detect the container"
	@echo ""
	@echo "Available targets"
	@echo ""
	@awk 'BEGIN{FS=": "} /^## [^@]/{line=substr($$0,4); n=split(line,p,": "); tgt=p[1]; desc=p[2]; for(i=3;i<=n;i++) desc=desc": "p[i]; printf "  \033[36m%-22s\033[0m %s\n", tgt, desc}' $(MAKEFILE_LIST)
	@echo ""

# Guard: verifies the target is being executed inside the dev container.
# Set HOST_ALT as a target-specific variable to surface the host alternative.
define REQUIRE_CONTAINER
@if [ "$(INSIDE_DEV_CONTAINER)" != "true" ]; then \
	printf '\nError: "%s" must be run inside the dev container.\n' "$@"; \
	if [ -n "$(HOST_ALT)" ]; then \
		printf '       From the host, run:  make %s\n' "$(HOST_ALT)"; \
	fi; \
	printf 'Tip:   Enter the container with: docker compose exec app bash\n\n'; \
	exit 1; \
fi
endef

## ── Dev environment ──────────────────────────────────────────────────────────

## setup [host]: Start the dev environment (Docker Compose)
setup: docker-setup
	@echo "Dev environment is up and running."

## down [host]: Stop the dev environment (Docker Compose)
down: docker-down
	@echo "Dev environment has been stopped."

## docker-setup [host]: Start the app container via Docker Compose
docker-setup:
	docker compose up -d app

## docker-down [host]: Stop all containers via Docker Compose
docker-down:
	docker compose down

## docker-test [host]: Run the test suite inside the app container
docker-test: docker-setup
	docker compose exec app make test

## docker-run-api [host]: Start the API runtime service via Docker Compose
docker-run-api: docker-setup
	docker compose --profile runtime up -d api

## docker-run-workflows [host]: Start the Temporal worker service via Docker Compose
docker-run-workflows: docker-setup
	docker compose --profile runtime up -d workflows

## docker-run-outbox [host]: Start the outbox worker service via Docker Compose
docker-run-outbox: docker-setup
	docker compose --profile runtime up -d outbox

## docker-start-runtime [host]: Start all runtime services via Docker Compose
docker-start-runtime: docker-setup
	docker compose --profile runtime up -d api workflows outbox

## docker-stop-runtime [host]: Stop all runtime services
docker-stop-runtime: docker-setup
	docker compose --profile runtime stop api workflows outbox

## docker-shell [host]: Open a shell inside the app container
docker-shell: docker-setup
	docker compose exec app zsh

## ── Database migrations (Alembic) ───────────────────────────────────────────

## docker-db-revision [host]: Create a migration (usage: make docker-db-revision MESSAGE="create users")
docker-db-revision: docker-setup
	docker compose exec app make db-revision MESSAGE="$(MESSAGE)"

## docker-db-upgrade [host]: Apply all migrations (head)
docker-db-upgrade: docker-setup
	docker compose exec app make db-upgrade

## docker-db-downgrade [host]: Roll back one migration
docker-db-downgrade: docker-setup
	docker compose exec app make db-downgrade

## ── Build & test (inside container) ─────────────────────────────────────────

## test [container]: Run the test suite
test:
	$(REQUIRE_CONTAINER)
	uv run pytest

## run-api [container]: Start the API process
run-api:
	$(REQUIRE_CONTAINER)
	uv run python -m python_backend_template.boot.api

## run-workflows [container]: Start the Temporal worker process
run-workflows:
	$(REQUIRE_CONTAINER)
	uv run python -m python_backend_template.boot.workflows

## run-outbox [container]: Start the outbox worker process
run-outbox:
	$(REQUIRE_CONTAINER)
	uv run python -m python_backend_template.boot.outbox

## db-revision [container]: Create an Alembic migration (MESSAGE required)
db-revision:
	$(REQUIRE_CONTAINER)
	@if [ -z "$(MESSAGE)" ]; then \
		echo "Error: MESSAGE is required. Example: make db-revision MESSAGE='create users table'"; \
		exit 1; \
	fi
	uv run alembic revision --autogenerate -m "$(MESSAGE)"

## db-upgrade [container]: Apply migrations to head
db-upgrade:
	$(REQUIRE_CONTAINER)
	uv run alembic upgrade head

## db-downgrade [container]: Roll back one migration step
db-downgrade:
	$(REQUIRE_CONTAINER)
	uv run alembic downgrade -1
