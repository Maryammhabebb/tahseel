# Tahseel

AI installment collections for Egyptian real estate developers.

## Prerequisites

Docker, [uv](https://docs.astral.sh/uv/), Python 3.12.

## Setup

```bash
cp .env.example .env
docker compose up -d      # Postgres on localhost:5433 (databases: tahseel, tahseel_test)
uv sync
uv run pytest
uv run fastapi dev app/main.py   # http://localhost:8000/docs
```
