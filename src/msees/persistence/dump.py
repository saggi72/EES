"""Canonical table dump and checksum for project files (M02 · REQ-FR-001)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from sqlalchemy.engine import Connection, Engine

from msees.persistence.base import Base


def canonical_dump(engine: Engine | Connection) -> dict[str, list[dict[str, Any]]]:
    """Dump every MS EES table to a canonical, order-independent structure."""
    if isinstance(engine, Engine):
        with engine.connect() as connection:
            return _dump_tables(connection)
    return _dump_tables(engine)


def _dump_tables(connection: Connection) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    for table in Base.metadata.sorted_tables:
        rows = connection.execute(table.select()).mappings().all()
        result[table.name] = sorted(
            (dict(row) for row in rows),
            key=lambda row: json.dumps(row, sort_keys=True, default=str),
        )
    return result


def dump_checksum(engine: Engine | Connection) -> str:
    """Return a SHA-256 checksum of the canonical dump of *engine*."""
    payload = json.dumps(canonical_dump(engine), sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
