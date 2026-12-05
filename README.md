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
| `POSTGRES_USER` | PostgreSQL user | `retailpilot` |
| `POSTGRES_DB` | PostgreSQL database | `retailpilot` |
| `POSTGRES_PASSWORD` | PostgreSQL password | None; fill it in before starting Compose or using the database |
| `POSTGRES_HOST` | PostgreSQL host for local Python processes | `localhost` |
| `POSTGRES_PORT` | Local PostgreSQL port and Compose's published database port | `5432` |

## Run with Docker Compose

Copy `.env.example` to `.env` if you have not already, and set a local `POSTGRES_PASSWORD`. Then run:

```sh
docker compose up --build -d
docker compose ps
docker compose exec app alembic upgrade head
docker compose down
```

The app waits for PostgreSQL's health check and uses `db:5432` inside Compose. The API and database ports are published only on localhost for development. The `postgres_data` volume survives `docker compose down`; `docker compose down -v` deletes the local database. PostgreSQL uses a pgvector-capable image, but the `vector` extension is not enabled by this milestone.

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