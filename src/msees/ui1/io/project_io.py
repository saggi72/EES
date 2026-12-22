"""UI-1 project file (F9/F-F) — JSON with format_version, multi-sheet book.

Format v3 stores a list of sheets, each with its title block, engineering
model and layout. v1/v2 files (single project) still load and become a
one-sheet book. Pure Python, no Qt.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from msees.ui1.domain.book import ProjectBook, Sheet, TitleBlock
from msees.ui1.domain.model import (
    ConnectorPair,
    Endpoint,
    Layer,
    Node,
    Pin,
    PinLink,
    Project,
    Wire,
)
from msees.ui1.scene.layout import LayoutModel

FORMAT_VERSION = 3
SUPPORTED_VERSIONS = (1, 2, 3)


def _node_to_dict(node: Node) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": node.id,
        "kind": node.kind,
        "name": node.name,
        "pins": [
            {"id": pin.id, "code": pin.code, "signal_name": pin.signal_name}
            for pin in node.pins
        ],
    }
    if node.rating:
        data["rating"] = node.rating
    if node.target_sheet_id:
        data["target_sheet_id"] = node.target_sheet_id
    if node.target_node_id:
        data["target_node_id"] = node.target_node_id
    if node.locked:
        data["locked"] = True
    if node.layer != "Schematic":
        data["layer"] = node.layer
    return data


def _node_from_dict(node_data: dict[str, Any]) -> Node:
    return Node(
        id=node_data["id"],
        kind=node_data["kind"],
        name=node_data["name"],
        pins=[
            Pin(id=pin["id"], code=pin["code"], signal_name=pin["signal_name"])
            for pin in node_data["pins"]
        ],
        rating=node_data.get("rating", ""),
        target_sheet_id=node_data.get("target_sheet_id", ""),
        target_node_id=node_data.get("target_node_id", ""),
        locked=bool(node_data.get("locked", False)),
        layer=str(node_data.get("layer", "Schematic")),
    )


def _engineering_to_dict(project: Project) -> dict[str, Any]:
    return {
        "nodes": [_node_to_dict(node) for node in project.nodes.values()],
        "wires": [
            {
                "id": wire.id,
                "endpoint_a": {
                    "node_id": wire.endpoint_a.node_id,
                    "pin_id": wire.endpoint_a.pin_id,
                },
                "endpoint_b": {
                    "node_id": wire.endpoint_b.node_id,
                    "pin_id": wire.endpoint_b.pin_id,
                },
                "wire_number": wire.wire_number,
                "segment_ref": wire.segment_ref,
                "cross_section": wire.cross_section,
                "color": wire.color,
                "wire_type": wire.wire_type,
            }
            for wire in project.wires.values()
        ],
        "connector_pairs": [
            {
                "id": pair.id,
                "name": pair.name,
                "node_a_id": pair.node_a_id,
                "node_b_id": pair.node_b_id,
                "links": [
                    {"pin_a_id": link.pin_a_id, "pin_b_id": link.pin_b_id}
                    for link in pair.links
                ],
            }
            for pair in project.connector_pairs.values()
        ],
        "layers": [
            {"name": layer.name, "visible": layer.visible, "locked": layer.locked}
            for layer in project.layers.values()
        ],
    }


def _engineering_from_dict(data: dict[str, Any]) -> Project:
    project = Project()
    for node_data in data["nodes"]:
        node = _node_from_dict(node_data)
        project.nodes[node.id] = node
    for wire_data in data["wires"]:
        wire = Wire(
            id=wire_data["id"],
            endpoint_a=Endpoint(
                node_id=wire_data["endpoint_a"]["node_id"],
                pin_id=wire_data["endpoint_a"]["pin_id"],
            ),
            endpoint_b=Endpoint(
                node_id=wire_data["endpoint_b"]["node_id"],
                pin_id=wire_data["endpoint_b"]["pin_id"],
            ),
            wire_number=wire_data.get("wire_number", ""),
            segment_ref=wire_data.get("segment_ref", ""),
            cross_section=wire_data.get("cross_section", ""),
            color=wire_data.get("color", ""),
            wire_type=wire_data.get("wire_type", ""),
        )
        project.wires[wire.id] = wire
    for pair_data in data.get("connector_pairs", []):
        pair = ConnectorPair(
            id=pair_data["id"],
            name=pair_data["name"],
            node_a_id=pair_data["node_a_id"],
            node_b_id=pair_data["node_b_id"],
            links=[
                PinLink(pin_a_id=link["pin_a_id"], pin_b_id=link["pin_b_id"])
                for link in pair_data.get("links", [])
            ],
        )
        project.connector_pairs[pair.id] = pair
    for layer_data in data.get("layers", []):
        name = str(layer_data.get("name", "Schematic"))
        project.layers[name] = Layer(
            name=name,
            visible=bool(layer_data.get("visible", True)),
            locked=bool(layer_data.get("locked", False)),
        )
    return project


def _layout_to_dict(layout: LayoutModel, wire_bends: dict[str, float]) -> dict[str, Any]:
    return {
        "positions": {node_id: [x, y] for node_id, (x, y) in layout.positions.items()},
        "wire_bends": dict(wire_bends),
    }


def _layout_from_dict(data: dict[str, Any]) -> tuple[LayoutModel, dict[str, float]]:
    layout = LayoutModel()
    for node_id, position in data["positions"].items():
        layout.set(node_id, float(position[0]), float(position[1]))
    wire_bends = {wire_id: float(mid_x) for wire_id, mid_x in data["wire_bends"].items()}
    return layout, wire_bends


def _title_block_to_dict(title_block: TitleBlock) -> dict[str, str]:
    return {
        "title": title_block.title,
        "drawing_no": title_block.drawing_no,
        "revision": title_block.revision,
        "author": title_block.author,
        "date": title_block.date,
    }


def _title_block_from_dict(data: dict[str, Any]) -> TitleBlock:
    return TitleBlock(
        title=str(data.get("title", "")),
        drawing_no=str(data.get("drawing_no", "")),
        revision=str(data.get("revision", "")),
        author=str(data.get("author", "")),
        date=str(data.get("date", "")),
    )


def book_to_dict(book: ProjectBook) -> dict[str, Any]:
    """Serialise the whole book into a JSON-ready dict."""
    return {
        "format_version": FORMAT_VERSION,
        "active_sheet": book.active_index,
        "sheets": [
            {
                "id": sheet.id,
                "name": sheet.name,
                "page_size": sheet.page_size,
                "title_block": _title_block_to_dict(sheet.title_block),
                "engineering": _engineering_to_dict(sheet.project),
                "layout": _layout_to_dict(sheet.layout, sheet.wire_bends),
            }
            for sheet in book.sheets
        ],
    }


def dict_to_book(data: dict[str, Any]) -> ProjectBook:
    """Rebuild a book from a JSON-ready dict (v1/v2 become one sheet)."""
    version = data.get("format_version")
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"Unsupported format_version: {version!r}")
    book = ProjectBook()
    if version in (1, 2):
        project = _engineering_from_dict(data["engineering"])
        layout, wire_bends = _layout_from_dict(data["layout"])
        sheet = Sheet(
            id="sheet-1",
            name="Sheet-01",
            project=project,
            layout=layout,
            wire_bends=wire_bends,
        )
        book.sheets.append(sheet)
        return book
    for sheet_data in data["sheets"]:
        project = _engineering_from_dict(sheet_data["engineering"])
        layout, wire_bends = _layout_from_dict(sheet_data["layout"])
        sheet = Sheet(
            id=sheet_data["id"],
            name=sheet_data["name"],
            project=project,
            layout=layout,
            wire_bends=wire_bends,
            title_block=_title_block_from_dict(sheet_data.get("title_block", {})),
            page_size=str(sheet_data.get("page_size", "A3")),
        )
        book.sheets.append(sheet)
    book.active_index = min(int(data.get("active_sheet", 0)), len(book.sheets) - 1)
    return book


def save_book(book: ProjectBook, path: Path) -> Path:
    """Write the whole book to *path* as JSON."""
    path.write_text(
        json.dumps(book_to_dict(book), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return path


def load_book(path: Path) -> ProjectBook:
    """Read a book from *path* (v1/v2 files load as a one-sheet book)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return dict_to_book(data)


def project_to_dict(
    project: Project, layout: LayoutModel, wire_bends: dict[str, float]
) -> dict[str, Any]:
    """Serialise a single project as a one-sheet v3 book (compat helper)."""
    book = ProjectBook()
    book.sheets.append(
        Sheet(id="sheet-1", name="Sheet-01", project=project, layout=layout, wire_bends=wire_bends)
    )
    return book_to_dict(book)


def dict_to_project(
    data: dict[str, Any],
) -> tuple[Project, LayoutModel, dict[str, float]]:
    """Rebuild (project, layout, wire_bends) from a single-sheet dict."""
    book = dict_to_book(data)
    sheet = book.sheets[0]
    return sheet.project, sheet.layout, sheet.wire_bends


def save_project(
    project: Project,
    layout: LayoutModel,
    wire_bends: dict[str, float],
    path: Path,
) -> Path:
    """Write a single project to *path* as JSON (one-sheet book)."""
    data = project_to_dict(project, layout, wire_bends)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_project(path: Path) -> tuple[Project, LayoutModel, dict[str, float]]:
    """Read a single project from *path* (first sheet of the book)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return dict_to_project(data)
