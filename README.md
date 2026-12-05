# RetailPilot AI

RetailPilot AI is a learning-oriented portfolio project for an AI operations copilot aimed at small retailers and e-commerce businesses. Future milestones will cover product and inventory search, answers from business documents, controlled order and stock lookups, human-approved support workflows, and classifier evaluation. This milestone contains only the backend foundation: no RAG, LLM integrations, agents, fine-tuning, or frontend.

## Run locally

From the repository root, using Python 3.11 or later:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

Visit [Swagger UI](http://127.0.0.1:8000/docs) or the [OpenAPI schema](http://127.0.0.1:8000/openapi.json). `GET /` returns a welcome message. `GET /health` and `GET /api/v1/health` both return `{"status":"ok"}`. These are liveness checks, not database readiness checks; PostgreSQL and a password are not needed to run the API locally or run its tests.

## Environment configuration

Settings read from `.env` in the repository root when commands run there. Exported environment variables take precedence. Keep `.env` untracked.

| Variable | Purpose | Default |
| --- | --- | --- |
| `APP_NAME` | Welcome message and API documentation title | `RetailPilot AI` |
| `ENVIRONMENT` | Application environment name | `development` |
| `DATABASE_URL` | PostgreSQL connection URL for local Python processes | None; required for database access and migrations |
| `DOCKER_DATABASE_URL` | Connection URL supplied as `DATABASE_URL` to the Compose app container | None; required for container database access and migrations |
| `POSTGRES_USER` | Compose PostgreSQL user | `retailpilot` |
| `POSTGRES_DB` | Compose PostgreSQL database | `retailpilot` |
| `POSTGRES_PASSWORD` | Compose PostgreSQL password | None; required before starting Compose |
| `POSTGRES_PORT` | Compose's published PostgreSQL port | `5432` |

Set `POSTGRES_PASSWORD` in `.env`, then construct both URLs by joining `postgresql+psycopg://`, the username, `:`, the password, `@`, the host, `:`, the port, `/`, and the database name. Use the same user, password, and database as the Compose PostgreSQL settings. For host commands use `localhost` and the published `POSTGRES_PORT`; for `DOCKER_DATABASE_URL` use `db` and port `5432`. Percent-encode special characters in the URL username and password. Never commit your filled-in `.env`. Changing PostgreSQL credentials after the volume is initialized does not update the existing database user.

## Run with Docker Compose

Copy `.env.example` to `.env` if you have not already, and configure the password and URLs as described above. Then run:

```sh
docker compose up --build -d
docker compose ps
docker compose exec app alembic upgrade head
docker compose down
```

The app waits for PostgreSQL's health check and uses the separately configured container URL. The API and database ports are published only on localhost for development. The `postgres_data` volume survives `docker compose down`; `docker compose down -v` deletes the local database. PostgreSQL 16 uses a pgvector-capable image, but the `vector` extension is not enabled by this milestone.

For a local Uvicorn process with a containerized database, start only PostgreSQL with `docker compose up -d db`, then run `alembic upgrade head` from the activated virtual environment once the database is healthy.

## Code layout and migrations

- `app/main.py` composes the FastAPI app; `app/api/routes/` defines endpoints and `app/core/` owns environment settings.
- `app/db/` owns the SQLAlchemy declarative `Base` and the `get_db` dependency. Future routes can use `Depends(get_db)` for a session that closes after the request. The dependency does not automatically commit writes.
- `alembic/` contains the migration environment and revision template. There are no domain models or revisions yet. When adding a model, import it in `alembic/env.py` so it registers with `Base.metadata`, generate a revision with `alembic revision --autogenerate -m "Describe the change"`, review it, then run `alembic upgrade head`. The API never creates tables on startup.
- `app/models/`, `app/schemas/`, `app/services/`, `training/`, and `evaluations/` reserve space for later milestones; `tests/` contains the API tests.

## Tests

With the virtual environment activated and development dependencies installed:

```sh
python -m pytest
```