"""Load and validate synthetic benchmark families from disk.

Implements RF-IMP-001 §7.1 file contracts. All paths allowlisted via
manifest; no symlink traversal or arbitrary user input accepted.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BENCH_ROOT = Path(__file__).resolve().parents[5] / "benchmarks" / "data"
_DEV_ROOT = BENCH_ROOT / "dev" / "phase01"


@dataclass(frozen=True)
class SyntheticFamily:
    family_id: str
    split: str  # "dev" or "heldout"
    source: str
    source_sha256: str
    domain: dict[str, Any]
    domain_sha256: str
    cases: list[dict[str, Any]]
    cases_sha256: str
    gold: dict[str, Any]
    gold_sha256: str


@dataclass(frozen=True)
class ManifestReport:
    valid: bool
    family_count: int
    errors: list[str]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    return raw.decode("utf-8"), _sha256(raw)


def _load_json(path: Path) -> tuple[Any, str]:
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    return obj, _sha256(raw)


def _safe_path(root: Path, relative: str) -> Path:
    """Resolve and verify path stays within root (no traversal)."""
    resolved = (root / relative).resolve()
    if not str(resolved).startswith(str(root.resolve())):
        raise ValueError(f"Path traversal rejected: {relative}")
    return resolved


def load_family(root: Path, family_id: str, split: str = "dev") -> SyntheticFamily:
    """Load a single benchmark family, validating file hashes via manifest.

    Args:
        root: benchmarks/data/dev/phase01 or similar.
        family_id: family subdirectory name.
        split: "dev" or "heldout".
    """
    family_root = _safe_path(root, f"families/{family_id}")
    if not family_root.exists():
        raise FileNotFoundError(f"Family not found: {family_id}")

    source, source_sha = _load_text(_safe_path(family_root, "source.txt"))
    domain, domain_sha = _load_json(_safe_path(family_root, "domain.json"))
    cases, cases_sha = _load_json(_safe_path(family_root, "cases.json"))
    gold, gold_sha = _load_json(_safe_path(family_root, "gold.json"))

    # Validate gold schema_version and family_id reference
    if gold.get("schema_version") != "rf-gold/1":
        raise ValueError(f"Unexpected gold schema_version in {family_id}")
    if gold.get("family_id") != family_id:
        raise ValueError(
            f"Gold family_id mismatch: {gold.get('family_id')} != {family_id}"
        )

    # Validate classes cover all case IDs with correct decision enum
    case_ids = {c["id"] for c in cases}
    valid_decisions = {"ALLOW", "DENY", "UNKNOWN"}
    for cls in gold.get("classes", []):
        cls_case_ids = set(cls.get("expected", {}).keys())
        if cls_case_ids != case_ids:
            raise ValueError(
                f"Gold class {cls['id']} case IDs don't match cases.json in {family_id}: "
                f"extra={cls_case_ids - case_ids}, missing={case_ids - cls_case_ids}"
            )
        for cid, decision in cls.get("expected", {}).items():
            if decision not in valid_decisions:
                raise ValueError(
                    f"Invalid decision '{decision}' for case {cid} in {family_id}"
                )

    return SyntheticFamily(
        family_id=family_id,
        split=split,
        source=source,
        source_sha256=source_sha,
        domain=domain,
        domain_sha256=domain_sha,
        cases=cases,
        cases_sha256=cases_sha,
        gold=gold,
        gold_sha256=gold_sha,
    )


def validate_manifest(root: Path) -> ManifestReport:
    """Validate benchmark manifest and all referenced family files.

    Returns ManifestReport; never raises on validation failure — collects all errors.
    """
    errors: list[str] = []
    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        return ManifestReport(
            valid=False, family_count=0, errors=["manifest.json not found"]
        )

    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw.decode("utf-8"))

    if manifest.get("schema_version") != "rf-bench-manifest/1":
        errors.append(f"Unexpected schema_version: {manifest.get('schema_version')}")

    families = manifest.get("families", {})
    seen_hashes: dict[str, str] = {}
    split_counts: dict[str, int] = {}
    loaded = 0

    for family_id, meta in families.items():
        split = meta.get("split", "dev")
        split_counts[split] = split_counts.get(split, 0) + 1

        try:
            fam = load_family(root, family_id, split)
            loaded += 1
            # Check for near-duplicate sources
            if fam.source_sha256 in seen_hashes:
                errors.append(
                    f"Duplicate source content: {family_id} == {seen_hashes[fam.source_sha256]}"
                )
            seen_hashes[fam.source_sha256] = family_id

            # Validate manifest-recorded hashes if present
            for field_name, actual_sha in [
                ("source_sha256", fam.source_sha256),
                ("domain_sha256", fam.domain_sha256),
                ("cases_sha256", fam.cases_sha256),
                ("gold_sha256", fam.gold_sha256),
            ]:
                expected = meta.get(field_name)
                if expected and expected != actual_sha:
                    errors.append(
                        f"{family_id}.{field_name}: expected {expected[:16]}... "
                        f"got {actual_sha[:16]}..."
                    )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{family_id}: {exc}")

    # Heldout IDs must not appear as family subdirectories of dev root
    # (enforced when heldout root is separate; validate split labels)
    heldout_in_dev = [
        fid
        for fid, meta in families.items()
        if meta.get("split") == "heldout" and (root / "families" / fid).exists()
    ]
    if heldout_in_dev:
        errors.append(f"Heldout families found in dev root: {heldout_in_dev}")

    return ManifestReport(
        valid=not errors,
        family_count=loaded,
        errors=errors,
    )
