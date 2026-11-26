FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 AS builder
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /repo/apps/backend
RUN python -m pip install --no-cache-dir uv==0.11.2
COPY apps/backend/pyproject.toml apps/backend/uv.lock ./
COPY apps/backend/src ./src
RUN uv sync --locked --no-dev

FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /repo/apps/backend
RUN apk upgrade --no-cache
COPY --from=builder /repo/apps/backend/.venv ./.venv
COPY apps/backend/src ./src
COPY contracts /repo/contracts
COPY benchmarks/data/dev/phase00 /repo/benchmarks/data/dev/phase00
RUN addgroup -g 10001 rulefork && adduser -D -u 10001 -G rulefork rulefork && chown -R rulefork:rulefork /repo
USER 10001:10001
ENV PATH="/repo/apps/backend/.venv/bin:$PATH"
EXPOSE 8000
CMD ["uvicorn", "rulefork.api:app", "--host", "0.0.0.0", "--port", "8000"]
