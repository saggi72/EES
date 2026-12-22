"""Capture the title-block editor dialog."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.title_block_dialog import TitleBlockDialog  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    window = MainWindow()
    sheet = window.book.active()
    sheet.title_block.title = "Sơ đồ điện xe"
    sheet.title_block.drawing_no = "MS-001"
    sheet.title_block.revision = "A"
    sheet.title_block.author = "NV A"
    dialog = TitleBlockDialog(sheet, window)
    dialog.show()
    app.processEvents()
    out = Path(argv[1])
    saved = dialog.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
