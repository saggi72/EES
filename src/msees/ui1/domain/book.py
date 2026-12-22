"""UI-1 multi-sheet project book (F-F) — sheets, title blocks, no Qt.

A project file holds several sheets; each sheet has its own engineering
model, layout and title block. CROSS_REF nodes can point at a node on
another sheet (``target_sheet_id`` + ``target_node_id``).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from msees.ui1.domain.layout import LayoutModel
from msees.ui1.domain.model import Project, new_id


@dataclass
class TitleBlock:
    """Title block fields drawn on the sheet and in the PDF."""

    title: str = ""
    drawing_no: str = ""
    revision: str = ""
    author: str = ""
    date: str = ""


#: Drawing sheet sizes in millimetres (landscape width x height).
PAGE_SIZES: dict[str, tuple[float, float]] = {
    "A3": (420.0, 297.0),
    "A4": (297.0, 210.0),
}


@dataclass
class Sheet:
    """One schematic sheet: engineering model + layout + title block."""

    id: str
    name: str
    project: Project = field(default_factory=Project)
    layout: LayoutModel = field(default_factory=LayoutModel)
    wire_bends: dict[str, float] = field(default_factory=dict)
    title_block: TitleBlock = field(default_factory=TitleBlock)
    page_size: str = "A3"

    def page_dimensions(self) -> tuple[float, float]:
        """Return the (width, height) of the sheet frame in millimetres."""
        return PAGE_SIZES.get(self.page_size, PAGE_SIZES["A3"])


class ProjectBook:
    """Ordered collection of sheets with one active sheet."""

    def __init__(self) -> None:
        self.sheets: list[Sheet] = []
        self.active_index = 0

    def add_sheet(self, name: str | None = None) -> Sheet:
        """Append a new empty sheet and return it."""
        sheet = Sheet(id=new_id(), name=name or f"Sheet-{len(self.sheets) + 1:02d}")
        self.sheets.append(sheet)
        return sheet

    def remove_sheet(self, sheet_id: str) -> None:
        """Remove a sheet; the last sheet cannot be removed."""
        if len(self.sheets) <= 1:
            raise ValueError("A project needs at least one sheet")
        for index, sheet in enumerate(self.sheets):
            if sheet.id == sheet_id:
                self.sheets.pop(index)
                self.active_index = min(self.active_index, len(self.sheets) - 1)
                return
        raise KeyError(f"Sheet {sheet_id} not found")

    def sheet(self, sheet_id: str) -> Sheet:
        """Return the sheet with *sheet_id*."""
        for sheet in self.sheets:
            if sheet.id == sheet_id:
                return sheet
        raise KeyError(f"Sheet {sheet_id} not found")

    def active(self) -> Sheet:
        """Return the active sheet."""
        return self.sheets[self.active_index]

    def set_active(self, sheet_id: str) -> Sheet:
        """Make *sheet_id* the active sheet and return it."""
        for index, sheet in enumerate(self.sheets):
            if sheet.id == sheet_id:
                self.active_index = index
                return sheet
        raise KeyError(f"Sheet {sheet_id} not found")

    def sheet_name(self, sheet_id: str) -> str:
        """Return the name of *sheet_id* (empty when unknown)."""
        for sheet in self.sheets:
            if sheet.id == sheet_id:
                return sheet.name
        return ""
