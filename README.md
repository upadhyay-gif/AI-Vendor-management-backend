# AI Vendor Assessment Platform — Backend

Automated evaluation, governance checks, and ongoing risk monitoring for AI vendors,
targeting the Hong Kong EDB schools cohort and regulated financial institutions.

A vendor's documents are scored against a configurable **8-dimension rubric** (1–5 per
dimension). A weighted score produces a verdict — **Approve** (≥4.5), **Approve with
Conditions** (3.0–4.4), or **Reject** (<3.0) — with **score capping** when a critical
domain (Privacy, Security, Data Residency) fails. Every score must cite evidence; humans
review and can override before a verdict is final.

## Stack

- **FastAPI** (REST API, OpenAPI docs at `/docs`)
- **PostgreSQL** + **SQLAlchemy 2.0** (sync) + **Alembic**
- **FastAPI `BackgroundTasks`** (in-process async assessment pipeline)
- **Anthropic Claude** (evidence extraction & per-dimension scoring)

## Quick start

### Option A — fully containerized (recommended)

Requires Docker Desktop running. One command builds and starts everything
(Postgres + API):

```bash
copy .env.example .env          # then edit SECRET_KEY, ANTHROPIC_API_KEY
docker compose up --build       # add -d to run in the background
```

The `api` container automatically creates the tables and seeds the default rubric on
startup, then serves on http://localhost:8000/docs. Stop with `docker compose down`
(add `-v` to also drop the database volume).

### Option B — run the app on the host (infra in Docker)

```bash
# 1. Python env + deps
python -m venv .venv && .venv\Scripts\activate    # Windows
pip install -r requirements.txt

# 2. Config
copy .env.example .env                            # then edit SECRET_KEY, ANTHROPIC_API_KEY

# 3. Infra only (Postgres)
docker compose up -d db

# 4. Create schema + seed default rubric (dev shortcut)
python -m scripts.bootstrap_dev
#    ...or, for real migrations:
#    alembic revision --autogenerate -m "init"
#    alembic upgrade head

# 5. Run the API (the assessment pipeline runs in a background task)
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs.

> Without `ANTHROPIC_API_KEY`, the LLM scorer returns conservative stub scores so the
> pipeline still runs end-to-end. Without a reachable Celery broker, assessments fall
> back to a FastAPI background task.

## Typical flow

1. `POST /api/v1/auth/register` then `POST /api/v1/auth/login` → bearer token.
2. `POST /api/v1/organisations` (also seeds that org's rubric).
3. `POST /api/v1/vendors?org_id=...`.
4. `POST /api/v1/vendors/{id}/documents` with extracted `ocr_text`.
5. `POST /api/v1/assessments` → runs the pipeline, returns `202`.
6. `GET /api/v1/assessments/{id}` → scores, evidence, verdict.
7. Override a dimension, then `POST /api/v1/assessments/{id}/review` to finalize.

## Tests

```bash
pytest
```

See `CLAUDE.md` for architecture details.
