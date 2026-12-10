# TITAN — Autonomous Operations Command Center

A supervisor-led team of 9 AI agents that manages a smartphone maker's supply chain:
detect disruptions, investigate, compare recovery options, and execute actions only
after human approval.

Goal: move a problem from detection to resolution. Reference scenario: a supplier
cannot deliver 20,000 displays and only 4 days of stock remain. TITAN quantifies the
impact, finds alternative suppliers and shipping options with costs, and proposes
ranked recovery plans for a human manager to approve.

## Stack
- Python 3.12, managed with uv. FastAPI, LangGraph, Pydantic v2, SQLAlchemy 2 + psycopg 3,
  Alembic, PostgreSQL 16, Docker Compose, pytest, ruff, mypy.
- Later: Next.js dashboard, OpenTelemetry / LangSmith.
- Deferred to v2 (do not add): Qdrant, Celery, ML forecasting.

## Agents
Supervisor + Monitoring, Investigation, Logistics, Procurement, Financial, Planning,
Risk, Review, Execution. The supervisor delegates dynamically: only the agents a
disruption needs are run. Agents exchange Pydantic schemas (`titan.domain.messages`),
never free text.

## Non-negotiable rules
1. The LLM never does math or business rules. Calculations, policy checks and plan
   comparison live in `titan.calc` / `titan.policy` as plain Python or SQL and are
   exposed to agents as tools.
2. Execution only after explicit human approval (LangGraph `interrupt`). No agent
   commits purchases or supplier changes on its own.
3. Every workflow has budgets: tokens, cost, agent calls, retries, wall-clock timeout.
4. Every decision is written to the audit log: who recommended it, what data was used,
   what changed.
5. Workflows are resumable after a crash (LangGraph Postgres checkpointer).
6. Review can send work back to an agent with a structured reason, capped by a retry limit.
7. Agent conflicts are resolved by explicit rules plus evidence, never by confidence.
8. Tests use a fake LLM. No real API calls in tests, ever.

## Build order
M0 setup · M1 data + deterministic core · M2 supervisor + Monitoring, Investigation,
Procurement, Planning · M3 Logistics, Financial, Risk, Review, Execution ·
M4 persistence, human approval, budgets, audit · M5 API + dashboard (Ops, Agent
activity, Supplier intelligence, Approval center) · M6 eval suite (50–100 scenarios),
observability, deployment.

Eval metrics (M6): detection accuracy, root-cause accuracy, plan quality, cost per
incident, resolution time, approval compliance, workflow completion rate. Include
cases where the correct behavior is to escalate to a human.

## Commands
    uv sync                                   # install deps
    docker compose up -d db                   # start Postgres
    uv run alembic upgrade head               # apply migrations
    uv run titan db-check                     # verify DB connection
    uv run titan seed --seed 42               # load synthetic data (M1)
    uv run titan inject display_shortfall     # inject a disruption (M1)
    uv run pytest -m "not integration"        # unit tests (no DB)
    uv run pytest                             # all tests (needs DB)
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy src

## Conventions
- Code lives in `src/titan`; tests mirror it under `tests/`.
- Type hints everywhere; mypy strict on `src/`. Pydantic v2 models for all
  cross-boundary data; `model_config = ConfigDict(frozen=True, extra="forbid")`.
- Money is `Decimal` (Postgres `NUMERIC(14,2)`), never float. Quantities are `int`.
  Dates are `date`; timestamps are timezone-aware UTC.
- Calculators in `titan.calc` are pure: no I/O, no DB, no clock, no randomness.
  They take Pydantic inputs and return Pydantic results that include the inputs used
  (for the audit log).
- All randomness goes through an explicit seeded `random.Random`. Same seed, same data.
- DB access only through `titan.db` repositories; no SQL in agents.
- Schema changes only through Alembic migrations.
- Tests: unit tests need no DB; DB tests are marked `@pytest.mark.integration`.
  Every calculator has hand-computed example tests plus edge cases.
- Ruff with line length 100. No print in library code; use `logging`.
- Small PRs, one milestone step per PR. Conventional commit prefixes (feat, fix, test, chore).
