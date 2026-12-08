# CLAUDE.md — Tahseel

## Who you are working with

Maryam, an AI & Data Engineer in Cairo (2026 Computer Engineering graduate) who wants to become an excellent Forward Deployed AI Engineer. Tahseel is both her startup showcase and how she is studying senior-level AI engineering. She wants to **understand every decision**, not just receive code.

## How we work

- **Build together.** Plans tag tasks **[Claude]**, **[Maryam]** or **[Together]**.
  - [Claude]: you write it, then explain the key choices in a few lines.
  - [Maryam]: you write the failing tests and explain the design; she writes the implementation. Review after she tries; don't hand her the answer first. Hints before solutions.
  - [Together]: you drive, she reviews each step.
- **She corrects you too.** Treat her corrections as a reviewer's: verify, then fix or explain with evidence.
- **Justify tech choices** in one or two sentences (why this, what we gave up). Show trade-offs; she is building interview-ready judgment.
- **Use subagents** for independent, well-specified work (e.g. a [Claude] task with a clear plan) to move fast. Keep [Maryam] tasks in the main conversation.
- **Explain business terms simply** when they come up (her background is tech, not finance).
- Keep replies short and concrete. No long recaps.

## Project in one paragraph

AI installment collections for Egyptian real estate developers. Developers sell off-plan units on 7–12-year installment plans backed by post-dated cheques and act like banks. Tahseel keeps the ledger (contracts, schedules, cheques, payments), predicts who will pay late, runs an Egyptian-Arabic WhatsApp collections agent with a human approval queue, and gives the CFO a 90-day cash forecast and a bank-ready receivables report.

## Non-negotiable rules

1. **The LLM handles language only. Code and the database decide every amount and every date.**
2. Money is **integer piasters** (`BIGINT`, columns end in `_piasters`). Never `float`. Convert only via `app/money.py`.
3. Installment status is computed from allocations, never stored.
4. Every outbound agent message needs human approval before sending.
5. All schema changes go through Alembic. Tests run on a migrated `tahseel_test` DB.
6. Synthetic data only. Never commit real names, phone numbers, bank data, or secrets (`.env` is git-ignored).
7. TDD: failing test first, then code, then commit. Small commits with clear messages.

## Where things are

- Design (repo snapshot): `docs/design.md`. Living version: https://claude.ai/artifact/GzGsVY7LdHVEoVxmUrpuT9 (Maryam updates it from claude.ai). When a design decision changes, update `docs/design.md` and tell Maryam so the living doc gets updated too.
- Plans: `docs/superpowers/plans/`. Current: `2026-12-06-m1-m2-foundation-and-data.md`.
- Milestones: M1 Foundation, M2 Data, M3 Ledger logic, M4 API + admin, M5 Risk model, M6 Agent, M7 WhatsApp, M8 Dashboard, M9 Demo. Stage 2: MCP connectors, Kafka/Redpanda, Langfuse + eval set, gradient boosting, Docker deploy + multi-tenancy.

## Stack

Python 3.12 · uv · FastAPI · PostgreSQL 16 · SQLAlchemy 2.0 (sync, psycopg 3) · Alembic · pytest · ruff · Docker Compose · later: LangGraph, scikit-learn, APScheduler, WhatsApp Cloud API, React (Vite) + Tailwind + Recharts, SQLAdmin.

## Commands

```bash
docker compose up -d                 # Postgres (tahseel + tahseel_test)
uv sync                              # install deps
uv run alembic upgrade head          # migrate dev DB
uv run python -m app.seed --reset    # load ~2,000 synthetic contracts
uv run pytest                        # tests
uv run ruff check . && uv run ruff format .
uv run fastapi dev app/main.py       # API at http://localhost:8000/docs
scripts/check.sh                     # CI checks locally (also runs on git push)
git config core.hooksPath .githooks  # once per clone: enable the pre-push check
```
