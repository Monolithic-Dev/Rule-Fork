"""Phase 09 release manifest generator and verifier (RF-IMP-009 §3.2).

Usage::

    uv run --project apps/backend python scripts/release-manifest.py --write
    uv run --project apps/backend python scripts/release-manifest.py --verify
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).parent.parent
MANIFEST_PATH = REPO_ROOT / "docs" / "06-validation" / "phase09" / "RELEASE_MANIFEST.json"


def _sha256_file(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_sha() -> str:
    res = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        timeout=5,
    )
    return res.stdout.strip() if res.returncode == 0 else "UNKNOWN"


def build_manifest() -> dict[str, Any]:
    """Build a non-secret release manifest from current repo state."""
    payload: dict[str, Any] = {
        "schema_version": "rf-release-manifest/1",
        "git_sha": _git_sha(),
        "lock_hashes": {
            "uv_lock": _sha256_file(REPO_ROOT / "apps" / "backend" / "uv.lock"),
        },
        "openapi_hash": _sha256_file(REPO_ROOT / "contracts" / "dev-slice.openapi.json"),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload["manifest_hash"] = hashlib.sha256(canonical).hexdigest()
    return payload


def verify_manifest(manifest: dict[str, Any]) -> list[str]:
    """Verify manifest_hash against canonical payload."""
    expected = manifest.get("manifest_hash")
    if not isinstance(expected, str) or not expected:
        return ["MISSING_MANIFEST_HASH"]
    body = {k: v for k, v in manifest.items() if k != "manifest_hash"}
    actual = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if actual != expected:
        return [f"MANIFEST_HASH_MISMATCH:{actual[:8]}!={expected[:8]}"]
    return []


def main() -> int:
    p = argparse.ArgumentParser(description="Generate or verify Phase 09 release manifest")
    p.add_argument("--write", action="store_true", help="Write RELEASE_MANIFEST.json")
    p.add_argument("--verify", action="store_true", help="Verify RELEASE_MANIFEST.json")
    args = p.parse_args()

    if args.write:
        manifest = build_manifest()
        MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        sys.stdout.write(f"Wrote {MANIFEST_PATH} (hash={manifest['manifest_hash'][:12]})\n")
        return 0

    if args.verify:
        if not MANIFEST_PATH.exists():
            sys.stderr.write(f"Manifest not found: {MANIFEST_PATH}\n")
            return 1
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        errors = verify_manifest(manifest)
        if errors:
            for err in errors:
                sys.stderr.write(f"ERROR: {err}\n")
            return 1
        sys.stdout.write("PASS: Release manifest hash verified.\n")
        return 0

    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
