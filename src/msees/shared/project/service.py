"""SC-01 Project Manager (M02 · WP2.1).

Project lifecycle: create, open, save, close, backup, integrity check,
recovery, and automatic backup before schema migration (REQ-SEC-002).
"""

from __future__ import annotations

import shutil
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from msees.persistence.base import create_project_engine, create_session_factory
from msees.persistence.models import Project

PROJECT_EXTENSION = ".msees"  # PROPOSAL pending OD-013


class ProjectError(Exception):
    """Base error for project operations."""


class ProjectCorruptError(ProjectError):
    """Project file failed the integrity check or is not a valid project."""


class ProjectVersionError(ProjectError):
    """Project schema version cannot be migrated to the supported version."""


@dataclass
class ProjectHandle:
    """An open project: file path, engine, session and project row id."""

    path: Path
    engine: Engine
    session: Session
    project_id: int


def _find_alembic_ini() -> Path:
    candidate = Path(__file__).resolve().parents[4] / "alembic.ini"
    if candidate.is_file():
        return candidate
    cwd_candidate = Path.cwd() / "alembic.ini"
    if cwd_candidate.is_file():
        return cwd_candidate
    raise ProjectError("alembic.ini not found; run from the repository root")


def build_alembic_config() -> Config:
    """Build an Alembic config pointing at the repository migration scripts."""
    ini = _find_alembic_ini()
    config = Config(str(ini))
    config.set_main_option("script_location", str(ini.parent / "alembic"))
    return config


class ProjectService:
    """Manages the lifecycle of one open project at a time."""

    def __init__(self) -> None:
        self._handle: ProjectHandle | None = None

    @property
    def handle(self) -> ProjectHandle:
        """Return the open project handle or raise if none is open."""
        if self._handle is None:
            raise ProjectError("No project is open")
        return self._handle

    def create(self, path: Path, name: str) -> ProjectHandle:
        """Create a new project file at *path* and open it."""
        path = Path(path)
        if path.exists():
            raise ProjectError(f"Project file already exists: {path}")
        engine = create_project_engine(path)
        try:
            self._run_migrations(engine)
        except Exception:
            engine.dispose()
            path.unlink(missing_ok=True)
            raise
        session = create_session_factory(engine)()
        project = Project(name=name)
        session.add(project)
        session.commit()
        self._handle = ProjectHandle(
            path=path, engine=engine, session=session, project_id=project.id
        )
        return self._handle

    def open(self, path: Path) -> ProjectHandle:
        """Open an existing project file, migrating it if needed."""
        path = Path(path)
        if not path.exists():
            raise ProjectError(f"Project file not found: {path}")
        engine = create_project_engine(path)
        try:
            self._check_integrity(engine)
            current = self._schema_version(engine)
            if current is None:
                raise ProjectCorruptError(
                    f"Not a valid MS EES project (missing schema version): {path}"
                )
            head = self._head_version()
            if current != head:
                backup_path = self._backup_file(path)
                try:
                    self._run_migrations(engine)
                except Exception as exc:
                    raise ProjectVersionError(
                        f"Cannot migrate project schema {current!r} to {head!r}; "
                        f"backup kept at {backup_path}"
                    ) from exc
                if self._schema_version(engine) != head:
                    raise ProjectVersionError(
                        f"Migration did not reach schema {head!r}; backup at {backup_path}"
                    )
        except ProjectError:
            engine.dispose()
            raise
        except Exception as exc:
            engine.dispose()
            raise ProjectCorruptError(
                f"Project file is corrupt or unreadable: {path}. "
                "Restore from a backup if available."
            ) from exc
        session = create_session_factory(engine)()
        project = session.query(Project).first()
        if project is None:
            session.close()
            engine.dispose()
            raise ProjectCorruptError(f"Project file has no project record: {path}")
        self._handle = ProjectHandle(
            path=path, engine=engine, session=session, project_id=project.id
        )
        return self._handle

    def save(self) -> None:
        """Commit pending changes of the open project."""
        self.handle.session.commit()

    def close(self) -> None:
        """Close the open project, if any."""
        if self._handle is not None:
            self._handle.session.close()
            self._handle.engine.dispose()
            self._handle = None

    def backup(self, dest: Path) -> Path:
        """Write a consistent copy of the open project to *dest*."""
        handle = self.handle
        handle.session.commit()
        dest = Path(dest)
        with sqlite3.connect(handle.path) as source, sqlite3.connect(dest) as target:
            source.backup(target)
        return dest

    def recover_from_backup(self, backup_path: Path, target_path: Path) -> None:
        """Restore *target_path* from *backup_path* (project must be closed)."""
        if self._handle is not None:
            raise ProjectError("Close the current project before recovery")
        shutil.copy2(backup_path, target_path)

    def _check_integrity(self, engine: Engine) -> None:
        with engine.connect() as connection:
            result = connection.execute(text("PRAGMA integrity_check")).scalar()
        if result != "ok":
            raise ProjectCorruptError(f"Integrity check failed: {result}")

    def _schema_version(self, engine: Engine) -> str | None:
        with engine.connect() as connection:
            try:
                return connection.execute(text("SELECT version_num FROM alembic_version")).scalar()
            except OperationalError:
                return None

    def _head_version(self) -> str:
        script = ScriptDirectory.from_config(build_alembic_config())
        head = script.get_current_head()
        if head is None:
            raise ProjectError("No migration scripts found")
        return head

    def _run_migrations(self, engine: Engine) -> None:
        config = build_alembic_config()
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, "head")

    def _backup_file(self, path: Path) -> Path:
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        backup_path = path.with_name(f"{path.stem}.backup-{stamp}{path.suffix}")
        shutil.copy2(path, backup_path)
        return backup_path
