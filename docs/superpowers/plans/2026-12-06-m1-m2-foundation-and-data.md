# Tahseel M1 + M2: Foundation and Data Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> **Collaboration mode:** each task is tagged **[Claude]**, **[Maryam]** or **[Together]**. For **[Maryam]** tasks, write the failing tests and explain the design, then let Maryam write the implementation; review her code and correct it only after she has tried. She may also correct your code: treat her corrections as a reviewer's.

**Goal:** A running FastAPI + Postgres project with all 13 tables migrated and a deterministic generator that loads about 2,000 realistic synthetic contracts.

**Architecture:** One Python package `app/` with a sync SQLAlchemy 2.0 layer on PostgreSQL 16, schema owned by Alembic. Models split by area (property, ledger, collections). A seed package builds payment schedules and simulates buyer behaviour (punctual, late, defaulter) to fill the ledger.

**Tech Stack:** Python 3.12, uv, FastAPI, SQLAlchemy 2.0 + psycopg 3, Alembic, pydantic-settings, Faker (`ar_EG`), pytest, ruff, Docker Compose, GitHub Actions.

**Spec:** `docs/design.md` (snapshot of https://claude.ai/artifact/GzGsVY7LdHVEoVxmUrpuT9)

## Global Constraints

- Every money column is `BIGINT` piasters with a column name ending `_piasters`. No `float`/`Numeric` for money anywhere.
- Python never receives a money value as `float`; conversions go through `app/money.py`.
- Primary keys are UUIDs (`uuid4`) except `allocation` (composite) and `risk_score` (composite).
- Every table traces to `developer` through foreign keys.
- Installment status is never stored.
- All schema changes go through Alembic; tests run against a migrated `tahseel_test` database, never `create_all`.
- Seed data is synthetic only. No real names, phone numbers or bank references.
- Python 3.12, PostgreSQL 16, SQLAlchemy >= 2.0, FastAPI >= 0.115.

## Review Focus

1. A split payment (one transfer covering 1.5 installments) must produce two allocation rows that sum exactly to the payment amount. Test in Task 7.
2. Schedule rounding: a price that does not divide evenly across installments must still sum exactly to the contract price. Test in Task 6.
3. A cheque that bounced must never have a payment; a cleared cheque must have exactly one. Test in Task 7.
4. Re-running the seed must not double the data (it refuses on a non-empty database unless `--reset`). Test in Task 7.
5. A second active contract on the same unit must be rejected by the database. Test in Task 4.

---

## File structure

```
pyproject.toml  uv.lock  docker-compose.yml  .env.example  .gitignore  README.md  alembic.ini
.github/workflows/ci.yml
app/__init__.py  main.py  config.py  db.py  money.py
app/models/__init__.py  base.py  property.py  ledger.py  collections.py
app/seed/__init__.py  __main__.py  schedule.py  generator.py
migrations/env.py  migrations/versions/
tests/conftest.py  test_health.py  test_money.py  test_migrations.py
tests/models/test_property.py  test_ledger.py  test_collections.py
tests/seed/test_schedule.py  test_generator.py
```

---

### Task 1: Project skeleton, Postgres, health endpoint, CI [Claude]

**Files:** create `pyproject.toml`, `docker-compose.yml`, `.env.example`, `.gitignore`, `README.md`, `app/__init__.py`, `app/config.py`, `app/db.py`, `app/main.py`, `tests/conftest.py`, `tests/test_health.py`, `.github/workflows/ci.yml`

**Interfaces:**
- Produces: `app.config.Settings` with `database_url: str`, `test_database_url: str`; `app.config.get_settings() -> Settings` (cached).
- Produces: `app.db.engine`, `app.db.SessionLocal`, `app.db.get_session() -> Iterator[Session]` (FastAPI dependency).
- Produces: `app.main.app` (FastAPI) with `GET /health`.

- [ ] **Step 1:** `docker-compose.yml` runs `postgres:16` on port 5432, user/password `tahseel`, creates databases `tahseel` and `tahseel_test` (init script), named volume. `.env.example` holds `DATABASE_URL=postgresql+psycopg://tahseel:tahseel@localhost:5432/tahseel` and `TEST_DATABASE_URL=...tahseel_test`.
- [ ] **Step 2:** Write the failing test `tests/test_health.py::test_health_reports_db_ok`: `GET /health` returns 200 and JSON `{"status": "ok", "db": "ok"}`.
- [ ] **Step 3:** Run `docker compose up -d && uv run pytest tests/test_health.py -v`. Expected: FAIL (no app).
- [ ] **Step 4:** Implement settings, engine/session, and `/health` that runs `SELECT 1` through `get_session`.
- [ ] **Step 5:** Run the test. Expected: PASS. Run `uv run ruff check .`. Expected: no errors.
- [ ] **Step 6:** CI workflow: on push/PR, Postgres 16 service, `uv sync`, `ruff check`, `pytest`.
- [ ] **Step 7:** Commit `chore: project skeleton, postgres, health endpoint, CI`.

### Task 2: Money helpers [Maryam]

**Files:** create `app/money.py`, `tests/test_money.py`

**Interfaces:**
- Produces: `to_piasters(egp: str | int | Decimal) -> int`, `format_egp(piasters: int) -> str`.

- [x] **Step 1 [Claude writes tests]:**

```python
def test_to_piasters_exact():
    assert to_piasters("1250000.50") == 125000050


def test_to_piasters_int():
    assert to_piasters(4_000_000) == 400_000_000


def test_to_piasters_decimal():
    assert to_piasters(Decimal("0.01")) == 1


def test_rejects_float():
    pytest.raises(TypeError, to_piasters, 10.5)


def test_rejects_bool():
    pytest.raises(TypeError, to_piasters, True)


def test_rejects_sub_piaster():
    pytest.raises(ValueError, to_piasters, "1.005")


def test_rejects_negative():
    pytest.raises(ValueError, to_piasters, "-1")


def test_format():
    assert format_egp(125000050) == "EGP 1,250,000.50"


def test_format_zero():
    assert format_egp(0) == "EGP 0.00"
```

- [x] **Step 2:** Run `uv run pytest tests/test_money.py -v`. Expected: FAIL.
- [x] **Step 3 [Maryam]:** Implement with `decimal.Decimal` only. Reject `float` and `bool`. (Written by Claude at Maryam's request, with a walkthrough.)
- [x] **Step 4:** Run. Expected: PASS. Claude reviews.
- [x] **Step 5:** Commit `feat: money helpers in integer piasters`.

### Task 3: Base model, Alembic, property models [Together]

**Files:** create `app/models/base.py`, `app/models/property.py`, `app/models/__init__.py`, `alembic.ini`, `migrations/env.py`, `tests/models/test_property.py`; modify `tests/conftest.py`

**Interfaces:**
- Produces: `Base` (DeclarativeBase), `UUIDPk` mixin (`id: Mapped[uuid.UUID]`, default `uuid4`), `Timestamps` mixin (`created_at`, server default `now()`).
- Produces: `Developer(name)`, `Project(developer_id, name, escrow_account: str | None)`, `Unit(project_id, code)` with unique `(project_id, code)`, `Buyer(developer_id, full_name, phone, whatsapp_opt_in: bool = False)`.
- Produces fixture `db_session` in `tests/conftest.py`: runs `alembic upgrade head` on `tahseel_test` once per session; each test runs in a transaction rolled back at the end.

- [x] **Step 1 [Claude]:** Alembic configured from `Settings`, `target_metadata = Base.metadata`, naming convention set on `Base.metadata` (pk/fk/uq/ck/ix) so constraint names are stable.
- [x] **Step 2 [Claude writes tests]:** `test_create_property_chain` (developer → project → unit persists and relationships load); `test_unit_code_unique_per_project` (same code twice in one project raises `IntegrityError`; same code in another project is fine); `test_buyer_belongs_to_developer`.
- [x] **Step 3 [Maryam]:** Write the four models in `property.py` with `Mapped[...]` typing and relationships. (Written by Claude at Maryam's request.)
- [x] **Step 4 [Together]:** `uv run alembic revision --autogenerate -m "property tables"`, read the generated file line by line, then `uv run pytest tests/models/test_property.py -v`. Expected: PASS.
- [x] **Step 5:** Commit `feat: property models and first migration`.

### Task 4: Ledger models [Maryam, Claude reviews]

**Files:** create `app/models/ledger.py`, `tests/models/test_ledger.py`, new migration

**Interfaces:**
- Produces enums (Python `StrEnum`, stored as `VARCHAR` + `CHECK`): `ContractStatus{active,cancelled,completed}`, `InstallmentKind{down_payment,installment,maintenance}`, `ChequeStatus{pending,deposited,cleared,bounced}`, `PaymentMethod{transfer,cash,cheque,fawry}`.
- Produces: `Contract(unit_id, buyer_id, price_piasters, signed_on, status)`, `Installment(contract_id, seq_no, due_date, amount_piasters, kind)` unique `(contract_id, seq_no)`, `Cheque(contract_id, number, bank, cheque_date, amount_piasters, status)`, `Payment(contract_id, amount_piasters, received_on, method, bank_ref: str | None unique, cheque_id: UUID | None unique FK)`, `Allocation(payment_id, installment_id, amount_piasters)` PK `(payment_id, installment_id)`.
- Constraints: all `*_piasters > 0` (CHECK); partial unique index on `contract(unit_id) WHERE status = 'active'`.

- [ ] **Step 1 [Claude writes tests]:** `test_duplicate_bank_ref_rejected`; `test_second_active_contract_on_unit_rejected` (a cancelled one plus a new active one is allowed); `test_zero_allocation_rejected`; `test_installment_seq_unique`; `test_payment_links_to_cheque_once`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3 [Maryam]:** Models + migration (`--autogenerate`, then hand-add the partial index if autogenerate misses it).
- [ ] **Step 4:** Run. Expected: PASS. Claude reviews for: money types, CHECKs present in the migration, index names.
- [ ] **Step 5:** Commit `feat: ledger models (contract, installment, cheque, payment, allocation)`.

### Task 5: Collections models + migration check [Claude]

**Files:** create `app/models/collections.py`, `tests/models/test_collections.py`, `tests/test_migrations.py`, new migration

**Interfaces:**
- Produces: `RiskScore(contract_id, scored_on, probability_late: float CHECK 0..1, top_reasons: JSONB list[str])` PK `(contract_id, scored_on)`; `Conversation(buyer_id unique, state: str = "idle")`; `Message(conversation_id, direction: in|out, body, approval_status: not_required|pending|approved|rejected|sent, created_at)` with CHECK `direction = 'in'` ⇔ `approval_status = 'not_required'`; `PromiseToPay(conversation_id, promised_date, amount_piasters > 0, outcome: pending|kept|broken = pending)`.

- [ ] **Step 1:** Tests: `test_risk_score_bounds` (1.2 rejected); `test_one_score_per_contract_per_day`; `test_outbound_message_needs_approval_status`; `test_promise_defaults_pending`.
- [ ] **Step 2:** `tests/test_migrations.py::test_models_match_migrations` runs `alembic check` (no pending autogenerate diff).
- [ ] **Step 3:** Implement, migrate, run full suite. Expected: PASS.
- [ ] **Step 4:** Commit `feat: collections models (risk score, conversation, message, promise)`.

### Task 6: Schedule builder [Maryam]

**Files:** create `app/seed/schedule.py`, `tests/seed/test_schedule.py`

**Interfaces:**
- Produces: `@dataclass(frozen=True) PaymentPlan(down_payment_pct: int, years: int, frequency_months: int = 3, maintenance_pct: int = 8, handover_year: int = 4)`.
- Produces: `@dataclass(frozen=True) InstallmentSpec(seq_no: int, due_date: date, amount_piasters: int, kind: InstallmentKind)`.
- Produces: `build_schedule(price_piasters: int, signed_on: date, plan: PaymentPlan) -> list[InstallmentSpec]`.

Rules: down payment due on `signed_on`; regular installments every `frequency_months` starting one period after signing, `years * 12 / frequency_months` of them, sharing `price - down payment`; maintenance (`maintenance_pct` of price, on top of price) due on the `handover_year` anniversary. Integer division; the remainder goes to the last regular installment.

- [ ] **Step 1 [Claude writes tests]:** `test_regular_installments_sum_to_price` (price 7,000,000.01 EGP, 10% down, 7 years quarterly: down + regular == price exactly); `test_count_quarterly_seven_years == 28 regular`; `test_first_due_one_quarter_after_signing`; `test_maintenance_on_handover_anniversary`; `test_seq_no_is_contiguous_from_1`; `test_month_end_signing` (signed 31 Jan → due 30 Apr, not an error).
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3 [Maryam]:** Implement (use `dateutil.relativedelta` for month arithmetic).
- [ ] **Step 4:** Run. Expected: PASS. Review.
- [ ] **Step 5:** Commit `feat: installment schedule builder`.

### Task 7: Synthetic data generator + CLI [Claude, subagent-friendly]

**Files:** create `app/seed/generator.py`, `app/seed/__main__.py`, `tests/seed/test_generator.py`; modify `README.md`

**Interfaces:**
- Consumes: `build_schedule`, `PaymentPlan`, all models.
- Produces: `generate(session: Session, *, seed: int = 42, n_contracts: int = 2000, today: date) -> SeedSummary`; `SeedSummary(contracts, installments, cheques, payments, bounced_cheques)`; CLI `uv run python -m app.seed [--n 2000] [--seed 42] [--reset]`.

Data rules:
- 1 developer, 4 projects with Egyptian names (New Cairo, Sheikh Zayed, New Capital, North Coast), units = contracts × 1.15 (some unsold).
- Price EGP 4M–25M, rounded to EGP 1,000; plans drawn from {10% / 7y, 15% / 8y, 5% / 10y}, quarterly.
- `signed_on` uniform between 2021-01-01 and `today - 30 days`.
- Buyers: Faker `ar_EG` names; phones `+2010/11/12/15` + 8 digits; 80% WhatsApp opt-in.
- Each regular installment has a matching cheque (same amount and date, bank drawn from a list of Egyptian banks).
- Behaviour profile per contract: 70% punctual (pays 0–5 days late), 20% late (15–90 days late; 30% of their cheques bounce and are later paid by transfer), 10% defaulter (stops at a random installment; every later due cheque bounces, no payment).
- Only installments with `due_date <= today` get cheque outcomes and payments; future cheques stay `pending`.
- 5% of payments are split: one transfer covers part of two consecutive installments, giving two allocations.
- `bank_ref` unique (`TXN` + 12 random digits, from the seeded RNG). Payments never before `signed_on`.
- Refuses to run when `contract` has rows unless `--reset` (which truncates all 13 tables).
- No conversations, messages, promises or risk scores (later milestones create them).

- [ ] **Step 1:** Tests (with `n_contracts=200`, fixed `today=date(2026, 12, 1)`): `test_deterministic` (same seed → same summary); `test_installments_sum_to_price_per_contract`; `test_allocations_sum_to_payment_amount`; `test_split_payments_exist`; `test_bounced_cheques_have_no_payment` and `test_cleared_cheques_have_exactly_one_payment`; `test_no_payment_before_signing`; `test_future_cheques_pending`; `test_profile_mix_within_5_points`; `test_refuses_non_empty_db`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. Insert with `session.add_all` in batches; a single `random.Random(seed)` and `Faker.seed_instance(seed)` drive everything.
- [ ] **Step 4:** Run tests, then `uv run python -m app.seed --reset` on the dev database. Expected: prints a summary with 2,000 contracts in under 60 s.
- [ ] **Step 5:** README: setup, `docker compose up -d`, `uv run alembic upgrade head`, `uv run python -m app.seed`, `uv run pytest`.
- [ ] **Step 6:** Commit `feat: synthetic data generator and seed CLI`.
