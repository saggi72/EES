"""M07 · WP7.1-WP7.5: symbol & annotation tests.

Covers REQ-FR-014 (symbol change updates every instance; layer hide/lock)
and REQ-FR-018 (unverified symbols flagged).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.shared.drawing.service import DrawingService
from msees.shared.drawing.symbol_service import SymbolService
from msees.shared.project.service import ProjectHandle, ProjectService


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "m07.msees", "M07")
    yield handle
    service.close()


def test_symbol_change_updates_instances(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    symbols = SymbolService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    symbol_def = symbols.create_symbol_def(session, "ECU", category="ecu")
    instance_a = symbols.place_instance(session, sheet, symbol_def, 10, 10)
    instance_b = symbols.place_instance(session, sheet, symbol_def, 50, 10)
    symbols.update_symbol_def(session, symbol_def, '{"rect": [0, 0, 20, 10]}')
    session.commit()
    assert instance_a.symbol_def.geometry == '{"rect": [0, 0, 20, 10]}'
    assert instance_b.symbol_def.geometry == '{"rect": [0, 0, 20, 10]}'


def test_unverified_symbols_flagged(project: ProjectHandle) -> None:
    session = project.session
    symbols = SymbolService()
    symbols.create_symbol_def(session, "FUSE")
    symbols.create_symbol_def(session, "RELAY", verification_status="VERIFIED")
    session.commit()
    unverified = symbols.unverified_symbols(session)
    assert [symbol.name for symbol in unverified] == ["FUSE"]


def test_layer_manager_hide_lock(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    symbols = SymbolService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    layer = drawing.add_layer(session, sheet, "WIRES")
    symbols.set_layer_state(session, layer, visible=False, locked=True)
    session.commit()
    assert layer.visible is False
    assert layer.locked is True


def test_text_style_and_dimension(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    symbols = SymbolService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    style = symbols.create_text_style(session, project.project_id, "STD", height_mm=3.5)
    dimension = symbols.add_dimension(session, sheet, 0, 0, 100, 0, text="100")
    session.commit()
    assert style.height_mm == 3.5
    assert dimension.text == "100"


def test_instances_linked_to_device(project: ProjectHandle) -> None:
    session = project.session
    drawing = DrawingService()
    symbols = SymbolService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    symbol_def = symbols.create_symbol_def(session, "CONNECTOR")
    instance = symbols.place_instance(session, sheet, symbol_def, 0, 0, device_ref="device:1")
    session.commit()
    assert instance.device_ref == "device:1"
    assert [item.id for item in symbols.list_instances(session, sheet)] == [instance.id]
