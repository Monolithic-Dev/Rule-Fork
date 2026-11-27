"""Phase 10 submission manifest validator (RF-IMP-010 §3.2).

Usage::

    uv run --project apps/backend python scripts/validate-submission.py \\
        --manifest docs/07-submission/SUBMISSION_MANIFEST.json --mode draft
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

MAX_TEXT_LEN = 1024


def validate_submission_manifest(manifest: dict[str, Any], *, mode: str = "draft") -> list[str]:
    """Validate submission manifest; return list of errors (empty = valid)."""
    errors: list[str] = []

    if not isinstance(manifest, dict):
        return ["MANIFEST_NOT_OBJECT"]

    if mode not in {"draft", "release"}:
        return [f"INVALID_MODE:{mode}"]

    for field in ("prototype_brief", "technology_stack"):
        val = manifest.get(field)
        if val is not None and not isinstance(val, str):
            errors.append(f"INVALID_FIELD_TYPE:{field}:string")
        elif isinstance(val, str) and len(val) > MAX_TEXT_LEN:
            errors.append(f"EXCEEDS_1024_CHARS:{field}:{len(val)}")

    if mode == "release":
        for req in ("release_sha", "challenge_label", "prototype_brief", "technology_stack", "repository_url", "demo_video_url"):
            if not manifest.get(req):
                errors.append(f"MISSING_RELEASE_FIELD:{req}")
        if manifest.get("verification_status") != "PASS":
            errors.append(f"VERIFICATION_NOT_PASS:{manifest.get('verification_status')}")

    return errors


def main() -> int:
    p = argparse.ArgumentParser(description="Validate Phase 10 submission manifest")
    p.add_argument("--manifest", type=Path, required=True, help="Path to SUBMISSION_MANIFEST.json")
    p.add_argument("--mode", choices=["draft", "release"], default="draft")
    args = p.parse_args()

    if not args.manifest.exists():
        sys.stderr.write(f"Manifest not found: {args.manifest}\n")
        return 1

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    errors = validate_submission_manifest(manifest, mode=args.mode)
    if errors:
        for err in errors:
            sys.stderr.write(f"ERROR: {err}\n")
        return 1

    sys.stdout.write(f"PASS ({args.mode}): Submission manifest valid.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
