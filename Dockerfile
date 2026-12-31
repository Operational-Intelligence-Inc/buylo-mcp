FROM ghcr.io/astral-sh/uv:0.9.17-python3.12-bookworm-slim AS builder
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src src
RUN uv sync --locked --no-dev

FROM python:3.12-slim AS runtime
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser
COPY --from=builder /app/.venv /app/.venv
COPY src src
COPY scripts scripts
COPY migrations migrations
COPY fixtures fixtures
COPY config config
COPY docs docs
COPY README.md TECH_DESIGN.md LICENSE ./
COPY start.sh start.sh
RUN chmod +x start.sh
USER appuser
EXPOSE 8000
CMD ["./start.sh"]
