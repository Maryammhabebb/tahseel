# Tahseel v1 — Design (repo copy)

Living version: https://claude.ai/artifact/GzGsVY7LdHVEoVxmUrpuT9 . This file is the snapshot the code is built from; update both when a decision changes.

## What v1 is

AI installment collections for Egyptian real estate developers, built as a showcase on synthetic data:

- Ledger of one developer's projects, units, contracts, installment schedules, post-dated cheques and payments.
- Payment matching and allocation to installments.
- Daily risk score per contract (probability of paying late, with reasons).
- LangGraph collections agent on WhatsApp in Egyptian Arabic; every outbound message approved by a human.
- CFO dashboard with a 90-day cash forecast.

Not in v1: real ERP connections, more than one developer, moving real money.

**Core rule:** the LLM handles language only. Code and the database decide every amount and every date.

## Stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.12 |
| API | FastAPI |
| Database | PostgreSQL 16 |
| ORM / migrations | SQLAlchemy 2.0 (sync, psycopg 3) + Alembic |
| Agent | LangGraph (M6) |
| LLM | Claude or GPT behind our own provider interface (M6) |
| Risk model | scikit-learn: logistic regression, then gradient boosting (M5) |
| Messaging | Meta WhatsApp Cloud API test number, webhooks via ngrok (M7) |
| Scheduling | APScheduler (M5) |
| Dashboard | React (Vite) + Tailwind + Recharts (M8) |
| Admin | SQLAdmin (M4) |
| Test data | Faker-based generator, about 2,000 contracts |
| Local / tests | Docker Compose for Postgres; pytest; uv; ruff |

## Data model (13 tables)

Property: `developer` → `project` (escrow_account) → `unit`. `buyer`.
Money: `contract` (unit, buyer, price, signed_on, status) → `installment` (seq_no, due_date, amount, kind), `cheque` (number, bank, cheque_date, amount, status), `payment` (amount, received_on, method, bank_ref unique), `allocation` (payment × installment, amount). `risk_score` (contract, scored_on, probability_late, top_reasons).
Conversation: `buyer` → `conversation` (state) → `message` (direction, body, approval_status), `promise_to_pay` (promised_date, amount, outcome).

Decisions:

1. Money is integer piasters (`bigint`), never floats.
2. Payments reach installments only through `allocation` (many-to-many).
3. A cheque is not a payment; only a cleared cheque creates one.
4. Installment status (paid / partial / overdue) is computed from allocations, never stored.
5. `payment.bank_ref` is unique, so a statement imported twice cannot double-count.
6. `project.escrow_account` exists for the draft escrow law.
7. Everything traces to `developer_id`, so multi-tenancy later is a filter.
8. Risk scores are daily history, not one overwritten value.
9. `message.approval_status` is the human approval queue.
10. `promise_to_pay.outcome` turns chat into risk-model data.

Left out on purpose: users/roles/audit log (build plan, M4), late fees (confirm with a real CFO).
