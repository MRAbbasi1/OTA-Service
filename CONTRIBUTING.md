# Contributing to OTA-Service

Thank you for your interest in contributing to **OTA-Service**! This document provides guidelines for setting up your development environment, coding standards, running tests, and submitting contributions.

---

## Code of Conduct

We are committed to providing a welcoming, inclusive, and harassment-free environment for all contributors. Please treat everyone with respect and kindness.

---

## Development Setup

### Prerequisites

Use Python 3.13 and uv. Follow the [quick start](README.md#run-locally) in a fresh checkout or fork. The three selected test modules load configuration but do not need a running database or object store.

### Starting local services

1. Prepare a dedicated local PostgreSQL database and MinIO bucket. Configure the ignored `.env` using [the template](.env.example). Set `DATABASE_URL`, the MinIO endpoint, credentials and bucket, the two OTA base URLs and a local administrator JWT secret. Use development-only values.
2. Check the effective database and storage targets, including exported environment variables. The migration command changes the selected database. The [API test fixtures](tests/conftest.py) truncate tables, so use a separate disposable database for those tests.
3. From the repository root, apply migrations and start the API on loopback.

```sh
uv run --frozen alembic upgrade head
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Check process liveness with `curl -fsS http://127.0.0.1:8000/health/live`. Use `/health/ready` to check dependency readiness.

For the first administrator, supply `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` in the process environment for one invocation of `uv run --frozen ota-admin`. Remove both afterwards. The [bootstrap command](app/cli/bootstrap_admin.py) creates the first super administrator only when no account exists. Existing accounts are left unchanged.

**Compose alternative.** [compose.yaml](compose.yaml) starts the API and Nginx on port 8080 with external PostgreSQL and MinIO. It derives the database connection from the `POSTGRES_*` variables and reaches MinIO on the Docker host. The [production stack](compose.production.yaml) has a different topology. See the [deployment guide](docs/13-deployment.md).

---

## Quality Gates & Verification

Before submitting any Pull Request, ensure all local verification checks pass:

```bash
# 1. Format code check
uv run ruff format --check .

# 2. Linting check
uv run ruff check .

# 3. Static type analysis (strict mypy)
uv run mypy app

# 4. Run test suite
uv run pytest

# 5. Build Docker container locally
docker build -t ota-service:test .
```

---

## Branching & Commit Conventions

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```text
<type>(<scope>): <short imperative summary>

[optional body explaining why this change was made and any compatibility impacts]
```

### Allowed Types:
- `feat`: A new feature or endpoint
- `fix`: A bug fix
- `docs`: Documentation updates only
- `test`: Adding or correcting tests
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `perf`: Performance improvement
- `chore`: Maintenance tasks, dependency updates

---

## Non-Negotiable Architectural Rules

When making changes to the codebase, adhere strictly to these core rules:
1. **Never alter the device OTA wire protocol** (headers, status codes, exact `Content-Length`, no-redirect policy) without cross-hardware review.
2. **Never authenticate devices by network/Ethernet MAC**; raw eFuse MAC is the immutable silicon identity anchor.
3. **Never commit secrets, real IP addresses, or production credentials**.
4. **Never edit an existing Alembic migration**; always create a new incremental migration.
5. **Never mutate published firmware releases**; published binaries are strictly immutable.

---

## Submitting a Pull Request

1. Create a descriptive branch from `main` (`git checkout -b feat/your-feature-name`).
2. Implement your changes along with corresponding unit and integration tests.
3. Verify all quality gates pass locally (`ruff`, `mypy`, `pytest`).
4. Push your branch to GitHub and open a Pull Request using the provided PR template.
