# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Backend for an **AI Vendor Risk Assessment Platform** (Hong Kong EDB schools + regulated
financial institutions). It scores AI vendors against a configurable 8-dimension rubric,
producing an evidence-backed verdict with a human-in-the-loop review gate.
FastAPI + PostgreSQL + Anthropic Claude. The assessment pipeline runs in-process via
FastAPI `BackgroundTasks` (no external broker).

## Commands

```bash
# Dev DB schema + seed default rubric (no Alembic needed)
python -m scripts.bootstrap_dev

# Migrations (production path)
alembic revision --autogenerate -m "<msg>"
alembic upgrade head

# Run API
uvicorn app.main:app --reload                 # http://localhost:8000/docs

# Tests
pytest                                        # all
pytest tests/test_scoring.py::test_critical_domain_caps_overall_score   # single test

# Infra
docker compose up -d db                        # Postgres :5432
docker compose up --build                      # full stack (Postgres + API) in containers
```

## Architecture (the parts that span files)

**Three-layer assessment flow** (mirrors the product design): intake/triage →
governance-check + scoring engine → human review gate. Concretely:

An assessment endpoint creates an `Assessment` row and schedules
**`app/services/pipeline.py::run_assessment`** via FastAPI `BackgroundTasks` (in-process,
no external broker). That pipeline:
1. concatenates each vendor document's `ocr_text`,
2. calls **`app/services/llm.py::score_dimension_with_llm`** once per rubric dimension
   (Claude tool-use → `{raw_score, rationale, evidence_snippet, is_unattested}`),
3. feeds raw scores into **`app/services/scoring.py::score_assessment`**,
4. persists `DimensionScore` + `AssessmentEvidence` rows and the verdict.

Each background run must open its own `SessionLocal` (the request's `get_db` session is
closed once the response is sent). If `ANTHROPIC_API_KEY` is unset, the LLM returns a
conservative stub so the whole pipeline still runs locally — keep that fallback working.

Note: the API surface is currently trimmed to **auth + health**; the vendor/assessment/
rubric/monitoring routers were removed but their models, schemas, and services remain.
Re-add a route file under `app/api/routes/` and one `include_router` line in
`app/api/router.py` to re-expose any of them.

**Scoring engine is pure & DB-free** (`app/services/scoring.py`). It takes a
`RubricProfile` (with `.dimensions` loaded) plus `{dimension_id: raw_score}` and returns
the weighted score, verdict, and cap status. Business rules encoded here:
- Weights are **always normalized** to sum to 1.0 (`normalize_weights`), so profile
  weights need not be pre-balanced.
- **Score capping**: if any dimension with `score_cap_trigger > 0` scores at or below
  that trigger, the overall score is clamped to `CAP_CEILING` (2.0). The three critical
  domains — `security_compliance`, `privacy_data`, `data_residency` — carry the trigger.
- **Verdict bands**: `≥ approve_threshold` (4.5) Approve; `≥ conditional_threshold` (3.0)
  Approve-with-Conditions; else Reject.
Test scoring changes against `tests/test_scoring.py` — it uses `SimpleNamespace` stand-ins,
no DB.

**Configurable rubric** (`app/models/rubric.py`, `app/services/default_rubric.py`). The
rubric is data, not code: an org can re-weight or re-define dimensions without code
changes. `RubricProfile` has many `RubricDimension`s (`scoring_criteria`, `weight`,
`score_cap_trigger`, `guidance_prompt`). The canonical 8 dimensions live in
`default_rubric.py`; `services/seed.py::ensure_default_rubric` seeds them idempotently —
once globally (`org_id=None`) and once per organisation at org-create time. When changing
the default dimensions, also update the LLM guidance text there.

**Evidence integrity.** Every dimension score carries its proof inline on
`DimensionScore.evidence` (a JSONB list of `{quote, page, document_id, unproven,
llm_verified, human_verified}`) — the former `assessment_evidence` table was merged in.
A claim with no supporting artifact has `unproven=True` (drives point deductions /
review). Verdicts that are capped or non-Approve set assessment status to
`AWAITING_REVIEW` rather than `COMPLETED`; only `POST /assessments/{id}/review`
(`pipeline.finalize_review`) completes them and propagates the verdict to the vendor's
`status`. Reviewers can override a single dimension via
`PATCH /assessments/{id}/scores/{score_id}` (sets `human_override`).

**Audit trail.** Mutating endpoints call `app/services/audit.py::record_audit` to append
an immutable `AuditLog` row (public-fund accountability is a core requirement). When you
add a state-changing endpoint, add an audit call too.

## Conventions

- **Models**: SQLAlchemy 2.0 typed `Mapped[...]`. All tables use `UUIDMixin` (uuid4 PK);
  some add `CreatedAtMixin`. Enums live in `app/models/enums.py` as `StrEnum` and are
  stored as plain `String` columns (no native PG enum types) — add new states there.
- **Schemas**: Pydantic v2 in `app/schemas/`; response models inherit `ORMModel`
  (`from_attributes=True`). Keep request/response schemas separate from ORM models.
- **DB sessions**: sync `SessionLocal`. API routes use the `get_db` dependency (run in a
  threadpool); background tasks must open their own `SessionLocal` and close it. Don't
  introduce async sessions without converting all call sites.
- **Auth/deps**: use the `DbSession`, `CurrentUser`, `OrgStaff` annotated dependencies
  from `app/core/deps.py`. `OrgStaff` excludes vendor accounts.
- **DB URL** uses the psycopg v3 driver: `postgresql+psycopg://...`.
- Alembic reads the URL and `Base.metadata` from app settings (`alembic/env.py`); models
  are registered by importing `app.models` (its `__init__` imports every model — add new
  models there or autogenerate will miss them).

## LLM usage

`app/services/llm.py` is the only place that calls Anthropic. It uses forced tool-use for
schema-valid output and reads `LLM_MODEL` from settings (default `claude-sonnet-4-6`).
Use the latest Claude models; consult the `claude-api` skill before changing model IDs or
the Messages/tool-use call shape.
