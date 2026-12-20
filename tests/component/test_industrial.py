"""M20-M23: industrial tests (schematic, PLC/terminal, cabinet 2D/3D, manufacturing).

Covers REQ-FR-011 (IO channel), REQ-FR-012 (clearance/collision),
REQ-MFG-004/005 (terminal plan, drilling/cut/label lists) and the IO-001 rule.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.industrial.service import (
    CabinetService,
    IndustrialError,
    IndustrialModel,
    IoChannelConflictRule,
    PlcService,
    SchematicService,
)
from msees.shared.drawing.service import DrawingService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m20.msees", "M20")
    yield handle
    service.close()


def test_schematic_and_cross_reference(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    service = SchematicService()
    sheet = drawing.create_sheet(session, project.project_id, "SCH-1")
    schematic = service.create_sheet(session, project.project_id, sheet.id, "Power circuit")
    reference = service.add_cross_reference(session, project.project_id, "SCH-1/K1", "SCH-2/K1")
    session.commit()
    assert schematic.name == "Power circuit"
    assert reference.to_ref == "SCH-2/K1"


def test_plc_io_and_terminal_plan(project: ProjectHandle) -> None:
    session = project.session
    service = PlcService()
    module = service.create_module(session, project.project_id, "PLC-1")
    service.add_channel(session, module, "DI0", field_device_ref="FD-1", terminal_ref="X1.1")
    with pytest.raises(IndustrialError):
        service.add_channel(session, module, "DI0")
    service.create_field_device(session, project.project_id, "FD-1")
    service.create_terminal_strip(session, project.project_id, "X1")
    service.add_jumper(session, project.project_id, "X1.1", "X1.2")
    service.add_terminal_plan_item(session, project.project_id, "X1", "1", wire_ref="wire:1")
    with pytest.raises(IndustrialError):
        service.add_terminal_plan_item(session, project.project_id, "X1", "1")
    session.commit()


def test_io_channel_rule(project: ProjectHandle) -> None:
    session = project.session
    service = PlcService()
    module = service.create_module(session, project.project_id, "PLC-1")
    service.add_channel(session, module, "DI0")
    session.commit()
    registry = RuleRegistry()
    registry.register(IoChannelConflictRule())
    report = registry.run(
        IndustrialModel(session=session, project_id=project.project_id), "default"
    )
    assert report.warning_count == 1


def test_cabinet_placement_and_clearance(project: ProjectHandle) -> None:
    session = project.session
    service = CabinetService()
    cabinet = service.create_cabinet(session, project.project_id, "CAB-1")
    service.add_rail(session, cabinet, "R-1", length_mm=500.0, y_mm=100.0)
    service.add_duct(session, cabinet, "D-1", length_mm=600.0)
    service.place_device(session, cabinet, "DEV-A", 0, 0, 100, 100)
    service.place_device(session, cabinet, "DEV-B", 50, 50, 100, 100)
    results = service.check_clearance(session, cabinet, min_clearance_mm=10.0)
    session.commit()
    assert len(results) == 1
    assert results[0].status == "COLLISION"


def test_cabinet_manufacturing_lists(project: ProjectHandle) -> None:
    session = project.session
    service = CabinetService()
    service.add_drilling_item(session, project.project_id, "DEV-A", 10.0, 20.0, 5.0)
    service.add_cut_item(session, project.project_id, "RAIL", "R-1", 500.0)
    service.add_label_item(session, project.project_id, "DEV-A", "M1")
    session.commit()
