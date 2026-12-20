"""Night session F-C evidence — render the column-mapping dialog to PNG."""

from __future__ import annotations

import os
import sys
from pathlib import Path

pass  # real Windows platform for fonts
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.column_mapping_dialog import ColumnMappingDialog  # noqa: E402


def main(argv: list[str]) -> int:
    """Open the mapping dialog for the template and save a screenshot."""
    app = QApplication(argv)
    template = REPO_ROOT / "tools" / "templates" / "pins_wires_template.xlsx"
    dialog = ColumnMappingDialog(template)
    dialog.check()
    dialog.show()
    app.processEvents()
    out = REPO_ROOT / "docs" / "reports" / "night-fc-column-mapping.png"
    saved = dialog.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
