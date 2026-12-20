"""M02 · WP2.1/WP2.3: Project Manager component tests.

Covers REQ-FR-001 (create/save/open roundtrip), REQ-SEC-001 (foreign keys,
transaction integrity), REQ-SEC-002 (backup before migration, restorable
backup) and REQ-SEC-003 (corrupt file detection and recovery).
"""

from pathlib import Path

import pytest
from alembic import command
from sqlalchemy.exc import IntegrityError

from msees.persistence.base import create_project_engine
from msees.persistence.dump import dump_checksum
from msees.persistence.models import Setting
from msees.shared.project.service import (
    ProjectCorruptError,
    ProjectError,
    ProjectService,
    build_alembic_config,
)


def test_create_save_open_roundtrip(tmp_path: Path) -> None:
    service = ProjectService()
    path = tmp_path / "demo.msees"
    handle = service.create(path, "Demo")
    handle.session.add(Setting(project_id=handle.project_id, key="unit", value="mm"))
    service.save()
    checksum_before = dump_checksum(handle.engine)
    service.close()

    reopened = ProjectService()
    handle2 = reopened.open(path)
    assert dump_checksum(handle2.engine) == checksum_before
    assert handle2.session.query(Setting).count() == 1
    reopened.close()


def test_create_refuses_existing_file(tmp_path: Path) -> None:
    service = ProjectService()
    path = tmp_path / "exists.msees"
    service.create(path, "First")
    service.close()
    with pytest.raises(ProjectError):
        ProjectService().create(path, "Second")


def test_foreign_keys_enforced(tmp_path: Path) -> None:
    service = ProjectService()
    handle = service.create(tmp_path / "fk.msees", "FK")
    handle.session.add(Setting(project_id=9999, key="x", value="y"))
    with pytest.raises(IntegrityError):
        handle.session.commit()
    handle.session.rollback()
    service.close()


def test_failed_transaction_leaves_no_partial_data(tmp_path: Path) -> None:
    service = ProjectService()
    handle = service.create(tmp_path / "tx.msees", "TX")
    handle.session.add(Setting(project_id=handle.project_id, key="ok", value="1"))
    handle.session.add(Setting(project_id=9999, key="bad", value="2"))
    with pytest.raises(IntegrityError):
        handle.session.commit()
    handle.session.rollback()
    assert handle.session.query(Setting).count() == 0
    service.close()


def test_corrupt_file_detected(tmp_path: Path) -> None:
    path = tmp_path / "corrupt.msees"
    path.write_bytes(b"this is not a sqlite database" * 100)
    with pytest.raises(ProjectCorruptError):
        ProjectService().open(path)


def test_backup_before_migration_and_upgrade(tmp_path: Path) -> None:
    service = ProjectService()
    path = tmp_path / "old.msees"
    handle = service.create(path, "Old")
    handle.session.add(Setting(project_id=handle.project_id, key="unit", value="mm"))
    service.save()
    service.close()

    # Simulate an old project file by downgrading the schema to revision 0001.
    engine = create_project_engine(path)
    config = build_alembic_config()
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "0001")
    engine.dispose()

    reopened = ProjectService()
    handle2 = reopened.open(path)
    backups = list(tmp_path.glob("old.backup-*.msees"))
    assert len(backups) == 1
    assert handle2.session.query(Setting).count() == 1
    assert reopened._schema_version(handle2.engine) == reopened._head_version()
    reopened.close()


def test_backup_and_recover(tmp_path: Path) -> None:
    service = ProjectService()
    path = tmp_path / "recover.msees"
    handle = service.create(path, "Recover")
    handle.session.add(Setting(project_id=handle.project_id, key="unit", value="mm"))
    service.save()
    backup_path = service.backup(tmp_path / "recover-backup.msees")
    service.close()

    path.write_bytes(b"corrupted after backup")
    with pytest.raises(ProjectCorruptError):
        ProjectService().open(path)

    ProjectService().recover_from_backup(backup_path, path)
    reopened = ProjectService()
    handle2 = reopened.open(path)
    assert handle2.session.query(Setting).count() == 1
    reopened.close()
