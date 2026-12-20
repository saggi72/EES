"""SC-11 SVG and PDF export adapters (M09.3 · WP9.3.1-WP9.3.3).

SVG via svgwrite (layer -> <g> groups); PDF via ReportLab (one page per
sheet with a title block). L2 validation: SVG XML well-formed, PDF header.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import svgwrite
from reportlab.lib.pagesizes import A3
from reportlab.pdfgen import canvas as pdf_canvas
from sqlalchemy.orm import Session

from msees.shared.drawing.models import DrawingEntity, Layer, Sheet


def export_svg(session: Session, sheet: Sheet, path: Path) -> Path:
    """Export *sheet* to SVG (mm units, layer groups)."""
    drawing = svgwrite.Drawing(
        str(path),
        size=(f"{sheet.width_mm}mm", f"{sheet.height_mm}mm"),
        viewBox=f"0 0 {sheet.width_mm} {sheet.height_mm}",
    )
    layers = session.query(Layer).filter(Layer.sheet_id == sheet.id).all()
    groups: dict[int, Any] = {}
    for layer in layers:
        group = drawing.g(id=f"layer-{layer.name}", stroke=layer.color)
        drawing.add(group)
        groups[layer.id] = group
    entities = (
        session.query(DrawingEntity)
        .filter(DrawingEntity.sheet_id == sheet.id)
        .order_by(DrawingEntity.id)
        .all()
    )
    for entity in entities:
        geometry: dict[str, Any] = json.loads(entity.geometry)
        group = groups.get(entity.layer_id, drawing)
        if entity.entity_type == "LINE":
            group.add(
                drawing.line(
                    start=(geometry["x1"], geometry["y1"]),
                    end=(geometry["x2"], geometry["y2"]),
                    stroke="black",
                )
            )
        elif entity.entity_type == "POLYLINE":
            points = " ".join(f"{x},{y}" for x, y in geometry["points"])
            group.add(drawing.polyline(points=points, fill="none", stroke="black"))
        elif entity.entity_type == "CIRCLE":
            group.add(
                drawing.circle(
                    center=(geometry["cx"], geometry["cy"]),
                    r=geometry["radius"],
                    fill="none",
                    stroke="black",
                )
            )
        elif entity.entity_type == "TEXT":
            group.add(
                drawing.text(
                    str(geometry["text"]),
                    insert=(geometry["x"], geometry["y"]),
                    font_size=f"{geometry.get('height', 2.5)}mm",
                )
            )
    drawing.save()
    return path


def validate_svg_l2(path: Path) -> bool:
    """L2: SVG must be well-formed XML."""
    ET.parse(path)
    return True


def export_pdf(session: Session, sheet: Sheet, path: Path) -> Path:
    """Export *sheet* to PDF (A3 page, title block, vector lines)."""
    page = pdf_canvas.Canvas(str(path), pagesize=A3)
    width, height = A3
    page.setFont("Helvetica", 10)
    page.drawString(20, height - 20, f"MS EES — {sheet.name}")
    page.drawString(20, height - 34, f"Sheet: {sheet.width_mm}x{sheet.height_mm} mm")
    entities = (
        session.query(DrawingEntity)
        .filter(DrawingEntity.sheet_id == sheet.id)
        .order_by(DrawingEntity.id)
        .all()
    )
    for entity in entities:
        geometry: dict[str, Any] = json.loads(entity.geometry)
        if entity.entity_type == "LINE":
            page.line(
                geometry["x1"],
                geometry["y1"],
                geometry["x2"],
                geometry["y2"],
            )
        elif entity.entity_type == "POLYLINE":
            points = geometry["points"]
            for start, end in zip(points, points[1:], strict=False):
                page.line(start[0], start[1], end[0], end[1])
        elif entity.entity_type == "CIRCLE":
            page.circle(geometry["cx"], geometry["cy"], geometry["radius"])
        elif entity.entity_type == "TEXT":
            page.drawString(geometry["x"], geometry["y"], str(geometry["text"]))
    page.showPage()
    page.save()
    return path


def validate_pdf_l2(path: Path) -> bool:
    """L2: PDF must start with the %PDF header and be non-empty."""
    with path.open("rb") as handle:
        header = handle.read(5)
    return header == b"%PDF-" and path.stat().st_size > 0
