"""M02 · WP2.5: revision snapshot/diff prototype tests (REQ-REV-001 prototype)."""

from pathlib import Path

from msees.persistence.models import Setting
from msees.shared.bom_revision.revision import RevisionService
from msees.shared.project.service import ProjectService


def test_create_revision_and_diff(tmp_path: Path) -> None:
    service = ProjectService()
    handle = service.create(tmp_path / "rev.msees", "Rev")
    revisions = RevisionService()

    rev1 = revisions.create_revision(handle.session, handle.project_id, "tester", "initial")
    handle.session.add(Setting(project_id=handle.project_id, key="unit", value="mm"))
    service.save()
    rev2 = revisions.create_revision(handle.session, handle.project_id, "tester", "add setting")

    diff = revisions.diff(handle.session, rev1.id, rev2.id)
    assert not diff.is_empty
    assert "setting" in diff.tables
    assert len(diff.tables["setting"].added) == 1
    assert diff.tables["setting"].removed == []
    service.close()


def test_diff_same_revision_is_empty(tmp_path: Path) -> None:
    service = ProjectService()
    handle = service.create(tmp_path / "rev2.msees", "Rev2")
    revisions = RevisionService()
    rev = revisions.create_revision(handle.session, handle.project_id, "tester")
    diff = revisions.diff(handle.session, rev.id, rev.id)
    assert diff.is_empty
    service.close()
