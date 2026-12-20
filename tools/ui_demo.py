"""M04 trial UI demo — read-only PyQt6 view of connectivity data.

Trial/demo per user request; NOT the product UI (product UI starts in M06+).
Run interactively:

    .venv\\Scripts\\python.exe tools\\ui_demo.py

Render a screenshot (offscreen):

    set QT_QPA_PLATFORM=offscreen
    .venv\\Scripts\\python.exe tools\\ui_demo.py --screenshot docs\\reports\\m04-ui-demo.png
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from PyQt6.QtCore import Qt  # noqa: E402
from PyQt6.QtWidgets import (  # noqa: E402
    QApplication,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
)
from sqlalchemy import select  # noqa: E402
from tests.fixtures.fx_conn import build_fx_conn_01  # noqa: E402

from msees.shared.connectivity.models import Net, Splice  # noqa: E402
from msees.shared.connectivity.panel import build_panel_rows  # noqa: E402
from msees.shared.connectivity.rules import (  # noqa: E402
    ConnectivityModel,
    DanglingEndpointRule,
    DuplicateEndpointUsageRule,
)
from msees.shared.devices.service import DeviceService  # noqa: E402
from msees.shared.project.service import ProjectHandle, ProjectService  # noqa: E402
from msees.shared.validation.engine import RuleRegistry  # noqa: E402


def build_demo_project() -> tuple[ProjectService, ProjectHandle]:
    """Create a temporary project loaded with FX-CONN-01."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="msees-ui-demo-"))
    service = ProjectService()
    handle = service.create(tmp_dir / "demo.msees", "M04 UI Demo")
    build_fx_conn_01(handle.session, handle.project_id)
    handle.session.commit()
    return service, handle


class DemoWindow(QMainWindow):
    """Read-only demo window: project tree, nets table, validation panel."""

    def __init__(self, handle: ProjectHandle) -> None:
        super().__init__()
        self.setWindowTitle("MS EES — M04 Connectivity Trial UI (demo, read-only)")
        self.resize(1100, 720)
        session = handle.session

        tree = QTreeWidget()
        tree.setHeaderLabels(["Project tree", "Type"])
        project_item = QTreeWidgetItem(["M04 UI Demo", "Project"])
        for device in DeviceService().list_devices(session, handle.project_id):
            device_item = QTreeWidgetItem([device.name, "Device"])
            for connector in device.connectors:
                connector_item = QTreeWidgetItem([connector.name, "Connector"])
                for pin in connector.pins:
                    connector_item.addChild(QTreeWidgetItem([pin.name, "Pin"]))
                for terminal in connector.terminals:
                    connector_item.addChild(QTreeWidgetItem([terminal.name, "Terminal"]))
                device_item.addChild(connector_item)
            project_item.addChild(device_item)
        splice_root = QTreeWidgetItem(["Splices", "Group"])
        for splice in session.scalars(
            select(Splice).where(Splice.project_id == handle.project_id)
        ).all():
            splice_item = QTreeWidgetItem([splice.name, "Splice"])
            for port in splice.ports:
                splice_item.addChild(QTreeWidgetItem([port.name, "SplicePort"]))
            splice_root.addChild(splice_item)
        project_item.addChild(splice_root)
        tree.addTopLevelItem(project_item)
        tree.expandAll()

        table = QTableWidget()
        nets = session.scalars(select(Net).where(Net.project_id == handle.project_id)).all()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Net", "Signal", "Endpoint A", "Endpoint B"])
        table.setRowCount(sum(len(net.connections) for net in nets))
        row = 0
        for net in nets:
            for connection in net.connections:
                table.setItem(row, 0, QTableWidgetItem(net.name))
                table.setItem(row, 1, QTableWidgetItem(net.signal_name or ""))
                table.setItem(row, 2, QTableWidgetItem(connection.endpoint_a.display_name))
                table.setItem(row, 3, QTableWidgetItem(connection.endpoint_b.display_name))
                row += 1

        registry = RuleRegistry()
        registry.register(DanglingEndpointRule())
        registry.register(DuplicateEndpointUsageRule())
        report = registry.run(
            ConnectivityModel(session=session, project_id=handle.project_id), "default"
        )
        panel = QListWidget()
        for panel_row in build_panel_rows(report):
            panel.addItem(
                QListWidgetItem(f"[{panel_row.severity}] {panel_row.code} — {panel_row.message}")
            )

        right = QSplitter(Qt.Orientation.Vertical)
        right.addWidget(table)
        right.addWidget(panel)
        main = QSplitter(Qt.Orientation.Horizontal)
        main.addWidget(tree)
        main.addWidget(right)
        self.setCentralWidget(main)


def main(argv: list[str]) -> int:
    """Run the demo; with --screenshot <path>, render offscreen and exit."""
    app = QApplication(argv)
    service, handle = build_demo_project()
    window = DemoWindow(handle)
    window.show()
    if "--screenshot" in argv:
        index = argv.index("--screenshot")
        out = Path(argv[index + 1])
        app.processEvents()
        saved = window.grab().save(str(out))
        print(f"screenshot saved: {out} (ok={saved})")
        service.close()
        return 0 if saved else 1
    code = app.exec()
    service.close()
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
