FROM python:3.12-slim@sha256:191083cdf6c7bda8c76158983163ead5d5cf7b77cf3033e805bb0f5296f51b4b AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /repo/apps/backend
RUN python -m pip install --no-cache-dir uv==0.11.2
COPY apps/backend/pyproject.toml apps/backend/uv.lock ./
COPY apps/backend/src ./src
COPY contracts /repo/contracts
COPY benchmarks/data/dev/phase00 /repo/benchmarks/data/dev/phase00
RUN uv sync --locked --no-dev
RUN useradd --create-home --uid 10001 rulefork && chown -R rulefork:rulefork /repo
USER rulefork
ENV PATH="/repo/apps/backend/.venv/bin:$PATH"
EXPOSE 8000
CMD ["uvicorn", "rulefork.api:app", "--host", "0.0.0.0", "--port", "8000"]
