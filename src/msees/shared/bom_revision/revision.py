"""SC-09 BOM/Revision Engine — revision snapshot/diff prototype (M02 · WP2.5)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.orm import Session

from msees.persistence.dump import canonical_dump
from msees.persistence.models import Revision


@dataclass
class TableDiff:
    """Per-table difference between two revisions."""

    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)


@dataclass
class RevisionDiff:
    """Difference between two revision snapshots, grouped by table."""

    tables: dict[str, TableDiff] = field(default_factory=dict)

    @property
    def is_empty(self) -> bool:
        """True when no table has any difference."""
        return all(
            not (diff.added or diff.removed or diff.changed) for diff in self.tables.values()
        )


def _row_key(row: dict[str, Any]) -> str:
    return str(row.get("id"))


def _row_signature(row: dict[str, Any]) -> str:
    return json.dumps(row, sort_keys=True, default=str)


class RevisionService:
    """Creates revision snapshots and diffs them (prototype level)."""

    def create_revision(
        self, session: Session, project_id: int, author: str, note: str = ""
    ) -> Revision:
        """Snapshot the current project state into a new revision row."""
        snapshot = canonical_dump(session.get_bind())
        revision = Revision(
            project_id=project_id,
            author=author,
            note=note,
            snapshot_json=json.dumps(snapshot, sort_keys=True, default=str),
        )
        session.add(revision)
        session.commit()
        return revision

    def diff(self, session: Session, revision_a_id: int, revision_b_id: int) -> RevisionDiff:
        """Compare two revisions and return added/removed/changed rows per table."""
        revision_a = session.get(Revision, revision_a_id)
        revision_b = session.get(Revision, revision_b_id)
        if revision_a is None or revision_b is None:
            raise ValueError("Revision not found")
        snapshot_a: dict[str, list[dict[str, Any]]] = json.loads(revision_a.snapshot_json)
        snapshot_b: dict[str, list[dict[str, Any]]] = json.loads(revision_b.snapshot_json)
        result = RevisionDiff()
        for table_name in sorted(set(snapshot_a) | set(snapshot_b)):
            rows_a = {_row_key(row): row for row in snapshot_a.get(table_name, [])}
            rows_b = {_row_key(row): row for row in snapshot_b.get(table_name, [])}
            table_diff = TableDiff(
                added=sorted(set(rows_b) - set(rows_a)),
                removed=sorted(set(rows_a) - set(rows_b)),
                changed=sorted(
                    key
                    for key in set(rows_a) & set(rows_b)
                    if _row_signature(rows_a[key]) != _row_signature(rows_b[key])
                ),
            )
            if table_diff.added or table_diff.removed or table_diff.changed:
                result.tables[table_name] = table_diff
        return result
