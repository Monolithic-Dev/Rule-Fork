"""Phase 08 deletion and tombstone lifecycle (RF-IMP-008 §3.3).

Implements immediate tombstone revocation (404 on read/export/job) and
idempotent purge of expired/tombstoned projects.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field


class ResourceTombstonedError(Exception):
    """Raised when accessing a tombstoned or expired project."""

    def __init__(self, project_id: str) -> None:
        super().__init__("RESOURCE_NOT_FOUND")
        self.project_id = project_id


@dataclass
class DeletionLedger:
    """External deletion ledger ensuring tombstoned projects stay revoked."""

    _tombstones: dict[str, str] = field(
        default_factory=dict
    )  # project_id -> deletion_id
    _purged: set[str] = field(default_factory=set)

    def tombstone(self, project_id: str) -> str:
        """Immediately mark a project tombstoned; returns deletion_id."""
        if project_id in self._tombstones:
            return self._tombstones[project_id]
        deletion_id = str(uuid.uuid4())
        self._tombstones[project_id] = deletion_id
        return deletion_id

    def assert_accessible(self, project_id: str) -> None:
        """Raise ResourceTombstonedError if project is tombstoned or purged."""
        if project_id in self._tombstones or project_id in self._purged:
            raise ResourceTombstonedError(project_id)

    def purge_tombstoned(self) -> int:
        """Idempotently purge all tombstoned projects; returns count purged."""
        to_purge = [pid for pid in self._tombstones if pid not in self._purged]
        for pid in to_purge:
            self._purged.add(pid)
        return len(to_purge)
