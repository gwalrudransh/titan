# TITAN

Autonomous operations command center: a supervisor-led team of AI agents that detects
supply-chain disruptions for a smartphone maker, investigates them, compares recovery
options, and executes actions only after human approval.

See [CLAUDE.md](CLAUDE.md) for the architecture rules, build order and conventions.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
uv sync
cp .env.example .env            # Windows: copy .env.example .env
docker compose up -d db
uv run alembic upgrade head
uv run titan db-check
uv run pytest
```

Unit tests only (no database): `uv run pytest -m "not integration"`.

## Status

- [x] M0 setup
- [ ] M1 data and deterministic core
- [ ] M2 supervisor + 4 agents
- [ ] M3 remaining 5 agents
- [ ] M4 persistence, human approval, budgets, audit
- [ ] M5 API and dashboard
- [ ] M6 eval suite, observability, deployment
