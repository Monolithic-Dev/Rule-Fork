#!/usr/bin/env python3
"""Offline release artifact verifier (RF-IMP-004 §3.5).

Usage:
    uv run --project apps/backend python scripts/verify-release.py <path-to-json-or-zip>

Exit codes:
    0 = all integrity and independent fixture checks pass
    1 = fixture outcome or manifest hash mismatch
    2 = invalid or unsupported artifact
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "backend" / "src"))

from rulefork.core import decide
from rulefork.reference import reference_decide


def verify_artifact(artifact: dict) -> int:
    if artifact.get("artifact_schema") != "rulefork-release/v1":
        print("INVALID: unsupported artifact_schema", file=sys.stderr)
        return 2

    candidate = artifact.get("contract", {}).get("candidate")
    fixtures = artifact.get("fixtures", [])
    if not candidate or not fixtures:
        print("INVALID: missing candidate or fixtures", file=sys.stderr)
        return 2

    for fix in fixtures:
        cid = fix["case_id"]
        facts = fix["facts"]
        expected = fix["expected_outcome"]
        primary = decide(candidate, facts)
        ref = reference_decide(candidate, facts)
        if primary != expected or ref != expected:
            print(
                f"MISMATCH on {cid}: expected={expected} primary={primary} ref={ref}",
                file=sys.stderr,
            )
            return 1

    print(f"PASS: {len(fixtures)} fixtures verified independently (status={artifact.get('status')})")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: verify-release.py <path-to-json-or-zip>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2

    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path, "r") as zf:
            names = set(zf.namelist())
            if "manifest.json" not in names or "release.json" not in names:
                print("INVALID: missing manifest.json or release.json in zip", file=sys.stderr)
                return 2
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            for fname, meta in manifest.get("files", {}).items():
                if fname not in names:
                    print(f"MISMATCH: missing file {fname}", file=sys.stderr)
                    return 1
                actual_sha = hashlib.sha256(zf.read(fname)).hexdigest()
                if actual_sha != meta["sha256"]:
                    print(f"MISMATCH: sha256 mismatch for {fname}", file=sys.stderr)
                    return 1
            artifact = json.loads(zf.read("release.json").decode("utf-8"))
    else:
        artifact = json.loads(path.read_text(encoding="utf-8"))

    return verify_artifact(artifact)


if __name__ == "__main__":
    sys.exit(main())
