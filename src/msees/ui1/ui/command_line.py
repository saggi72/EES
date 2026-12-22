"""UI-1 command line (AutoCAD-style) — aliases, history, point input.

The command line is a plain QLineEdit with an alias table and a history.
Parsing helpers are pure functions so they can be tested without Qt:

- ``parse_command("m")`` -> ``("MOVE", [])``
- ``parse_point("100,50")`` -> ``(100.0, 50.0, False)``
- ``parse_point("@50,0")`` -> ``(50.0, 0.0, True)`` (relative to the last point)
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import QLineEdit, QWidget

#: Command aliases (AutoCAD-style) -> canonical command name.
ALIASES: dict[str, str] = {
    "M": "MOVE",
    "MOVE": "MOVE",
    "CO": "COPY",
    "CP": "COPY",
    "COPY": "COPY",
    "RO": "ROTATE",
    "ROTATE": "ROTATE",
    "MI": "MIRROR",
    "MIRROR": "MIRROR",
    "W": "WIRE",
    "WIRE": "WIRE",
    "L": "WIRE",
    "E": "ERASE",
    "ERASE": "ERASE",
    "DEL": "ERASE",
    "U": "UNDO",
    "UNDO": "UNDO",
    "RE": "REDO",
    "REDO": "REDO",
    "F": "FIT",
    "FIT": "FIT",
    "Z": "FIT",
    "ZOOM": "FIT",
    "GR": "GRID",
    "GRID": "GRID",
    "OR": "ORTHO",
    "ORTHO": "ORTHO",
    "SN": "SNAP",
    "SNAP": "SNAP",
    "OS": "SNAP",
    "AL": "ALIGN",
    "ALIGN": "ALIGN",
    "DI": "DISTRIBUTE",
    "DISTRIBUTE": "DISTRIBUTE",
    "VA": "VALIDATE",
    "VALIDATE": "VALIDATE",
    "CHECK": "VALIDATE",
    "HE": "HELP",
    "HELP": "HELP",
    "?": "HELP",
}

#: One-line description per command (shown by the HELP command and F1).
COMMAND_HELP: dict[str, str] = {
    "MOVE": "M — di chuyển đối tượng theo điểm gốc",
    "COPY": "CO — sao chép đối tượng theo điểm gốc",
    "ROTATE": "RO — xoay nhóm nút quanh điểm gốc (nhập góc độ)",
    "MIRROR": "MI — lật nhóm nút qua trục 2 điểm",
    "WIRE": "W — bật/tắt chế độ nối dây",
    "ERASE": "E — xoá đối tượng đang chọn",
    "UNDO": "U — hoàn tác",
    "REDO": "RE — làm lại",
    "FIT": "F — thu toàn bộ sơ đồ vào màn hình",
    "GRID": "GR — bật/tắt lưới",
    "ORTHO": "OR — bật/tắt ràng buộc trực giao",
    "SNAP": "SN — bật/tắt bắt điểm đối tượng",
    "ALIGN": "AL — căn trái các nút đang chọn",
    "DISTRIBUTE": "DI — dàn đều các nút đang chọn theo trục X",
    "VALIDATE": "VA — kiểm tra dữ liệu",
    "HELP": "HE — trợ giúp phím tắt",
}


def resolve_alias(token: str) -> str | None:
    """Return the canonical command name for *token* (None when unknown)."""
    return ALIASES.get(token.strip().upper())


def parse_command(text: str) -> tuple[str, list[str]] | None:
    """Split *text* into (command, arguments); None when empty or unknown."""
    tokens = text.strip().split()
    if not tokens:
        return None
    name = resolve_alias(tokens[0])
    if name is None:
        return None
    return name, tokens[1:]


def parse_point(text: str) -> tuple[float, float, bool] | None:
    """Parse ``100,50`` / ``100 50`` / ``@50,0`` into (x, y, relative)."""
    raw = text.strip()
    if not raw:
        return None
    relative = raw.startswith("@")
    if relative:
        raw = raw[1:].strip()
    parts = [part for part in raw.replace(";", ",").split(",") if part.strip()]
    if len(parts) == 1:
        parts = raw.split()
    if len(parts) != 2:
        return None
    try:
        return float(parts[0]), float(parts[1]), relative
    except ValueError:
        return None


def parse_number(text: str) -> float | None:
    """Parse a plain number (angle input); None when not numeric."""
    try:
        return float(text.strip().replace(",", "."))
    except ValueError:
        return None


class CommandLine(QLineEdit):
    """The bottom command line: history with Up/Down, Enter emits the text."""

    command_entered = pyqtSignal(str, arguments=["text"])

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._history: list[str] = []
        self._history_index = 0
        self.setPlaceholderText(
            "Nhập lệnh: M, CO, RO, MI, W, E, U, F, GR, OR, SN… "
            "(Enter lặp lệnh, Esc huỷ, toạ độ dạng 100,50 hoặc @50,0)"
        )
        self.returnPressed.connect(self._on_return)

    def _on_return(self) -> None:
        text = self.text()
        if text.strip():
            self._history.append(text)
            self._history_index = len(self._history)
        self.command_entered.emit(text)
        self.clear()

    def keyPressEvent(self, event: QKeyEvent | None) -> None:
        """Up/Down walk the history; everything else is normal editing."""
        if event is None:
            return
        if event.key() == Qt.Key.Key_Up and self._history:
            self._history_index = max(0, self._history_index - 1)
            self.setText(self._history[self._history_index])
            return
        if event.key() == Qt.Key.Key_Down and self._history:
            self._history_index = min(len(self._history), self._history_index + 1)
            self.setText(
                self._history[self._history_index]
                if self._history_index < len(self._history)
                else ""
            )
            return
        super().keyPressEvent(event)

    def history(self) -> list[str]:
        """Return the entered commands (oldest first)."""
        return list(self._history)
