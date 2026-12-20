"""UI-1 label convention dialog (F-C) — edit the wire-label template.

The template uses ``{segment}``, ``{cross_section}``, ``{color}``,
``{wire_type}`` and ``{number}``; a live preview shows the result for a
sample wire. Saving writes ``label_format.json``.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.domain.label import DEFAULT_TEMPLATE, PLACEHOLDERS
from msees.ui1.domain.model import Endpoint, Wire


class LabelFormatDialog(QDialog):
    """Edit and preview the wire-label template."""

    def __init__(self, template: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Quy ước nhãn dây")
        self.resize(520, 220)
        root = QVBoxLayout(self)
        root.addWidget(
            QLabel(
                "Mẫu nhãn dây. Dùng các trường: "
                + ", ".join("{" + name + "}" for name in PLACEHOLDERS)
            )
        )
        self._edit = QLineEdit(template)
        root.addWidget(self._edit)
        self._preview = QLabel("")
        self._preview.setStyleSheet("font-family: Consolas; font-size: 13px;")
        root.addWidget(self._preview)
        reset = QLabel(f"Mặc định: {DEFAULT_TEMPLATE}")
        reset.setStyleSheet("color: #757575;")
        root.addWidget(reset)
        buttons = QDialogButtonBox()
        cancel_button = buttons.addButton("Hủy", QDialogButtonBox.ButtonRole.RejectRole)
        save_button = buttons.addButton("Lưu", QDialogButtonBox.ButtonRole.AcceptRole)
        if cancel_button is not None:
            cancel_button.clicked.connect(self.reject)
        if save_button is not None:
            save_button.clicked.connect(self.accept)
        root.addWidget(buttons)
        self._edit.textChanged.connect(self._refresh_preview)
        self._refresh_preview()

    def template(self) -> str:
        """Return the edited template (default when empty)."""
        text = self._edit.text().strip()
        return text or DEFAULT_TEMPLATE

    def _refresh_preview(self) -> None:
        """Render a sample wire with the current template."""
        from msees.ui1.domain.label import format_wire_label

        sample = Wire(
            id="sample",
            endpoint_a=Endpoint("a", "1"),
            endpoint_b=Endpoint("b", "2"),
            wire_number="912/5",
            segment_ref="912/5",
            cross_section="0.35",
            color="B",
            wire_type="FLRY-A",
        )
        self._preview.setText(f"Xem trước: {format_wire_label(sample, self.template())}")
