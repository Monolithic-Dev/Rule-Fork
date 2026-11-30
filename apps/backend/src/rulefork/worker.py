"""Durable RuleFork job worker.

Claims jobs with PostgreSQL fencing. Provider dispatch is deliberately fail-closed
until an approved model configuration is present; private jobs never receive a
seeded result as a substitute.
"""

from __future__ import annotations

import argparse
import hashlib
import time

from rulefork.infrastructure.repository import PersistenceError, configured_repository
from rulefork.infrastructure.settings import Settings


def run_once() -> bool:
    repository = configured_repository()
    if repository is None:
        return False
    job = repository.claim_next_job()
    if job is None:
        return False
    try:
        inputs = repository.load_job_inputs(job)
        actual_sha = hashlib.sha256(
            inputs["source"]["normalized_text"].encode("utf-8")
        ).hexdigest()
        if actual_sha != inputs["source"]["sha256"]:
            repository.fail_claimed_job(
                job["id"], job["lease_token"], "SOURCE_SNAPSHOT_HASH_MISMATCH"
            )
            return True
    except PersistenceError as exc:
        code = (
            str(exc)
            if str(exc) in {"SOURCE_SNAPSHOT_NOT_FOUND", "CASE_SET_SNAPSHOT_NOT_FOUND"}
            else "INPUT_SNAPSHOT_LOAD_FAILED"
        )
        repository.fail_claimed_job(job["id"], job["lease_token"], code)
        return True
    settings = Settings()
    blocked = (
        "MODEL_PROVIDER_NOT_CONFIGURED"
        if not settings.is_live_configured()
        else "ANALYSIS_DISPATCH_NOT_IMPLEMENTED"
    )
    repository.fail_claimed_job(job["id"], job["lease_token"], blocked, retryable=False)
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    if args.once:
        run_once()
        return
    while True:
        run_once()
        time.sleep(2)


if __name__ == "__main__":
    main()
