FROM ghcr.io/astral-sh/uv:0.9.17-python3.12-bookworm-slim AS builder
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

FROM python:3.12-slim AS runtime
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /app/.venv /app/.venv
COPY src src
COPY migrations migrations
COPY docs docs
COPY README.md TECH_DESIGN.md ./
USER appuser
EXPOSE 8000
CMD ["python", "-m", "savings.cli", "serve"]
