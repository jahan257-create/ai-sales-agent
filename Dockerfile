
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock README.md alembic.ini ./
COPY src/ ./src/
COPY alembic/ ./alembic/

RUN uv sync --frozen --no-dev

EXPOSE 8000


CMD ["sh", "-c", "echo 'Starting database migrations...' && uv run alembic upgrade head && echo 'Database migrations completed.' && echo 'Starting admin bootstrap...' && uv run python -m ai_sales_agent.scripts.seed_admin && echo 'Admin bootstrap completed.' && exec uv run uvicorn ai_sales_agent.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
