"""Topology editor demo — seeds a project and renders a screenshot.

Run interactively:

    .venv\\Scripts\\python.exe tools\\topology_editor_demo.py

Render a screenshot (real Windows platform for fonts):

    .venv\\Scripts\\python.exe tools\\topology_editor_demo.py ^
        --screenshot docs\\reports\\topology-editor-demo.png
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.presentation.schematic_editor import TopologyEditorWindow  # noqa: E402
from msees.shared.devices.service import DeviceService  # noqa: E402
from msees.shared.drawing.service import DrawingService  # noqa: E402
from msees.shared.drawing.symbol_service import SymbolService  # noqa: E402
from msees.shared.endpoints.service import EndpointService  # noqa: E402
from msees.shared.project.service import ProjectHandle, ProjectService  # noqa: E402


def build_demo(service: ProjectService) -> tuple[ProjectHandle, object]:
    """Create a project with two ECUs and a sheet for the demo."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="msees-topology-demo-"))
    handle = service.create(tmp_dir / "demo.msees", "Topology Demo")
    session = handle.session
    devices = DeviceService()
    endpoints = EndpointService()
    device_a = devices.create_device(session, handle.project_id, "ECU-A")
    device_b = devices.create_device(session, handle.project_id, "ECU-B")
    connector_a = endpoints.add_connector(session, device_a, "X1")
    connector_b = endpoints.add_connector(session, device_b, "X1")
    endpoints.add_pin(session, connector_a, "1", position=1)
    endpoints.add_pin(session, connector_b, "1", position=1)
    sheet = DrawingService().create_sheet(session, handle.project_id, "Topology")
    symbols = SymbolService()
    symbol_def = symbols.create_symbol_def(session, "ECU")
    symbols.place_instance(
        session, sheet, symbol_def, 80.0, 120.0, device_ref=f"device:{device_a.id}"
    )
    symbols.place_instance(
        session, sheet, symbol_def, 320.0, 120.0, device_ref=f"device:{device_b.id}"
    )
    session.commit()
    return handle, sheet


def main(argv: list[str]) -> int:
    """Open the editor; with --screenshot <path>, render and exit."""
    app = QApplication(argv)
    service = ProjectService()
    handle, sheet = build_demo(service)
    window = TopologyEditorWindow(handle, sheet)  # type: ignore[arg-type]
    window.show()
    app.processEvents()
    if "--screenshot" in argv:
        index = argv.index("--screenshot")
        out = Path(argv[index + 1])
        saved = window.grab().save(str(out))
        print(f"screenshot saved: {out} (ok={saved})")
        service.close()
        return 0 if saved else 1
    code = app.exec()
    service.close()
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
