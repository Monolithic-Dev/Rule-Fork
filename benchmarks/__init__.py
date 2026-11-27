"""RF-PolicyBench v1 — reproducible evaluation suite (Phase 07).

Canonical entry points::

    uv run --project apps/backend python -m benchmarks.run --split dev --dry-run --config benchmarks/config/v1.json
    uv run --project apps/backend python -m benchmarks.score --run-id <run_id>

No live provider calls are made unless ``--allow-live-provider`` is supplied with
an owner-approved budget configuration.
"""
