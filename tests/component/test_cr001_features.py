"""CR-001 tests: DXF import, JIG, File Registry, Schematic Editor.

Covers REQ-CADIMP-001..003 (DXF import + report + UNKNOWN), REQ-JIG-001..005
(JIG derivation, external nets, trace, pin conflict), REQ-FILE-001..002
(file records + logs) and REQ-SCH-001..004 (drop symbols, wire, cross-ref,
layout does not change connectivity).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest

from msees.automotive.jig.service import JigError, JigModel, JigPinConflictRule, JigService
from msees.automotive.service import EcuService, PowerService
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.devices.service import DeviceService
from msees.shared.drawing.schematic import (
    SchematicEditorService,
    SchematicError,
    instance_layout,
    schematic_symbol_types,
)
from msees.shared.drawing.service import DrawingService
from msees.shared.endpoints.service import EndpointService
from msees.shared.exchange.dxf_import import import_dxf
from msees.shared.files.service import FileRegistryError, FileRegistryService
from msees.shared.project.service import ProjectHandle, ProjectService
from msees.shared.validation.engine import RuleRegistry


@pytest.fixture()
def project(tmp_path: Path) -> Iterator[ProjectHandle]:
    service = ProjectService()
    handle = service.create(tmp_path / "cr001.msees", "CR001")
    yield handle
    service.close()


def _dxf_file(tmp_path: Path) -> Path:
    import ezdxf

    document = ezdxf.new("R2010")  # type: ignore[attr-defined]
    modelspace = document.modelspace()
    modelspace.add_line((0, 0), (100, 0), dxfattribs={"layer": "WIRES"})
    modelspace.add_circle((50, 50), 10, dxfattribs={"layer": "SYMBOLS"})
    modelspace.add_line((0, 10), (10, 10), dxfattribs={"layer": "OTHER"})
    path = tmp_path / "import.dxf"
    document.saveas(path)
    return path


def test_dxf_import_with_mapping(project: ProjectHandle, tmp_path: Path) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    report = import_dxf(
        session, sheet, _dxf_file(tmp_path), layer_map={"WIRES": "WIRES", "SYMBOLS": "SYMBOLS"}
    )
    session.commit()
    assert report.total == 3
    assert report.success == 2
    assert report.skipped == 1
    assert any("OTHER" in item for item in report.unsupported)


def test_dxf_import_creates_entities(project: ProjectHandle, tmp_path: Path) -> None:
    session = project.session
    drawing = DrawingService()
    sheet = drawing.create_sheet(session, project.project_id, "S1")
    import_dxf(session, sheet, _dxf_file(tmp_path), layer_map={"WIRES": "WIRES"})
    session.commit()
    entities = drawing.list_entities(session, sheet)
    assert [entity.entity_type for entity in entities] == ["LINE"]
    assert entities[0].engineering_ref is not None


def test_jig_view_derivation(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    ecu_service = EcuService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    endpoints.add_pin(session, connector, "1", position=1)
    endpoints.add_pin(session, connector, "2", position=2)
    ecu = ecu_service.create_ecu(session, project.project_id, "ECU-A", device_id=device.id)
    jig = JigService()
    view = jig.derive_jig_view(session, project.project_id, "JIG-1", [ecu.id])
    session.commit()
    assert len(view.entries) == 2
    assert {entry.connector_ref for entry in view.entries} == {"ECU-A.X1"}


def test_jig_requires_ecu(project: ProjectHandle) -> None:
    session = project.session
    with pytest.raises(JigError):
        JigService().derive_jig_view(session, project.project_id, "JIG-1", [])


def test_jig_power_entries(project: ProjectHandle) -> None:
    session = project.session
    power = PowerService()
    power.create_power_source(session, project.project_id, "KL30")
    power.create_power_source(session, project.project_id, "KL15")
    power.create_fuse(session, project.project_id, "F1", rating_a=10.0)
    devices = DeviceService()
    endpoints = EndpointService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    endpoints.add_pin(session, connector, "1", position=1)
    ecu = EcuService().create_ecu(session, project.project_id, "ECU-A", device_id=device.id)
    jig = JigService()
    view = jig.derive_jig_view(session, project.project_id, "JIG-1", [ecu.id])
    entries = jig.add_power_entries(session, view, project.project_id)
    session.commit()
    assert {entry.connector_ref for entry in entries} == {"KL30", "KL15", "F1"}


def test_jig_external_nets(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    device_a = devices.create_device(session, project.project_id, "ECU-A")
    device_b = devices.create_device(session, project.project_id, "ECU-B")
    connector_a = endpoints.add_connector(session, device_a, "X1")
    connector_b = endpoints.add_connector(session, device_b, "X1")
    pin_a = endpoints.add_pin(session, connector_a, "1", position=1)
    pin_b = endpoints.add_pin(session, connector_b, "1", position=1)
    assert pin_a.endpoint is not None
    assert pin_b.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-EXT")
    connectivity.connect(session, net, pin_a.endpoint, pin_b.endpoint)
    ecu_a = EcuService().create_ecu(session, project.project_id, "ECU-A", device_id=device_a.id)
    jig = JigService()
    view = jig.derive_jig_view(session, project.project_id, "JIG-1", [ecu_a.id])
    external = jig.handle_external_nets(session, view, project.project_id, [ecu_a.id])
    session.commit()
    assert [record.net_ref for record in external] == ["N-EXT"]
    assert external[0].handling == "BREAKOUT"


def test_jig_pin_conflict_rule(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    endpoints.add_pin(session, connector, "1", position=1)
    ecu = EcuService().create_ecu(session, project.project_id, "ECU-A", device_id=device.id)
    jig = JigService()
    view = jig.derive_jig_view(session, project.project_id, "JIG-1", [ecu.id])
    from msees.automotive.jig.models import JigEntry

    session.add(
        JigEntry(jig_view_id=view.id, ecu_ref="ECU-A", connector_ref="ECU-A.X1", pin_ref="1")
    )
    session.flush()
    registry = RuleRegistry()
    registry.register(JigPinConflictRule())
    report = registry.run(JigModel(session=session, project_id=project.project_id), "default")
    assert report.error_count == 1


def test_file_registry(project: ProjectHandle) -> None:
    session = project.session
    service = FileRegistryService()
    service.register_file(
        session, project.project_id, "SCHEMATIC", "msees", "sheets/S1", revision_id=None
    )
    service.log_operation(session, project.project_id, "EXPORT", "S1.dxf", "PASSED")
    session.commit()
    assert len(service.list_files(session, project.project_id)) == 1
    assert len(service.list_files(session, project.project_id, role="SCHEMATIC")) == 1
    logs = service.list_logs(session, project.project_id)
    assert logs[0].operation == "EXPORT"
    assert logs[0].result == "PASSED"
    with pytest.raises(FileRegistryError):
        service.register_file(session, project.project_id, "UNKNOWN", "x", "y")


def test_schematic_drop_symbols(project: ProjectHandle) -> None:
    session = project.session
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    editor = SchematicEditorService()
    for index, symbol_name in enumerate(schematic_symbol_types()):
        editor.drop_symbol(session, sheet, symbol_name, index * 20.0, 10.0)
    session.commit()
    from msees.shared.drawing.symbol_service import SymbolService

    instances = SymbolService().list_instances(session, sheet)
    assert len(instances) == 6
    with pytest.raises(SchematicError):
        editor.drop_symbol(session, sheet, "UNKNOWN", 0, 0)


def test_schematic_wire_and_cross_reference(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    editor = SchematicEditorService()
    connection_id = editor.draw_wire(
        session, project.project_id, "N-1", pin1.endpoint, pin2.endpoint
    )
    reference = editor.add_cross_reference(session, sheet, 10, 10, "ECU-B.X1.1")
    session.commit()
    assert connection_id is not None
    assert reference.device_ref == "ECU-B.X1.1"


def test_schematic_layout_does_not_change_connectivity(project: ProjectHandle) -> None:
    session = project.session
    devices = DeviceService()
    endpoints = EndpointService()
    connectivity = ConnectivityService()
    device = devices.create_device(session, project.project_id, "ECU-A")
    connector = endpoints.add_connector(session, device, "X1")
    pin1 = endpoints.add_pin(session, connector, "1", position=1)
    pin2 = endpoints.add_pin(session, connector, "2", position=2)
    assert pin1.endpoint is not None
    assert pin2.endpoint is not None
    net = connectivity.create_net(session, project.project_id, "N-1")
    connectivity.connect(session, net, pin1.endpoint, pin2.endpoint)
    sheet = DrawingService().create_sheet(session, project.project_id, "S1")
    editor = SchematicEditorService()
    instance = editor.drop_symbol(session, sheet, "ECU", 0, 0)
    session.commit()
    before = [endpoint.id for endpoint in connectivity.trace_net(session, net)]
    editor.move_instance(session, instance, 100, 100)
    session.commit()
    after = [endpoint.id for endpoint in connectivity.trace_net(session, net)]
    assert before == after
    assert instance_layout([instance])[0]["x"] == 100
