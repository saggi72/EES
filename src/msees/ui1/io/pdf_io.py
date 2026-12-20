"""UI-1 PDF export (AutoCAD Electrical-style) — schematic with title block.

Draws wires, node rectangles and labels scaled to fit an A4 landscape page,
plus a title block (project name, date, counts). Uses a Vietnamese-capable
TTF font when available (Arial/Segoe UI/Tahoma), else Helvetica.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdf_canvas

from msees.ui1.domain.model import Endpoint, Project
from msees.ui1.io.dxf_io import _endpoint_pos
from msees.ui1.scene.geometry import node_size
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.routes import route_points

FONT_CANDIDATES = (
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/tahoma.ttf",
)


def _register_font() -> str:
    """Register a Vietnamese-capable TTF font (fallback: Helvetica)."""
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            try:
                pdfmetrics.registerFont(TTFont("MSEES", candidate))
                return "MSEES"
            except Exception:  # noqa: BLE001 - reportlab raises various errors
                continue
    return "Helvetica"


def export_pdf(
    project: Project,
    layout: LayoutModel,
    wire_bends: dict[str, float],
    path: Path,
    project_name: str = "Project_Moi",
) -> Path:
    """Write the schematic to a PDF with a title block."""
    font = _register_font()
    page = landscape(A4)
    page_w, page_h = page
    pdf = pdf_canvas.Canvas(str(path), pagesize=page)
    pdf.setFont(font, 14)
    pdf.drawString(30, page_h - 30, f"MS EES — {project_name}")
    pdf.setFont(font, 9)
    pdf.drawString(30, page_h - 45, f"Sơ đồ nguyên lý — {date.today().isoformat()}")
    pdf.drawString(
        30,
        page_h - 58,
        f"{len(project.nodes)} nút · {len(project.wires)} dây",
    )
    margin = 30.0
    top = page_h - 80.0
    bottom = margin + 40.0
    xs: list[float] = []
    ys: list[float] = []
    for node in project.nodes.values():
        x, y = layout.get(node.id)
        width, height = node_size(node)
        xs.extend([x, x + width])
        ys.extend([y, y + height])
    if not xs:
        pdf.save()
        return path
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(max_x - min_x, 1.0)
    span_y = max(max_y - min_y, 1.0)
    scale = min((page_w - 2 * margin) / span_x, (top - bottom) / span_y, 3.0)

    def tx(x: float) -> float:
        return float(margin + (x - min_x) * scale)

    def ty(y: float) -> float:
        return float(top - (y - min_y) * scale)

    pdf.setStrokeColorRGB(0.18, 0.49, 0.20)
    pdf.setLineWidth(0.8)
    for wire in project.wires.values():
        start = _endpoint_pos(project, layout, wire.endpoint_a)
        end = _endpoint_pos(project, layout, wire.endpoint_b)
        if start is None or end is None:
            continue
        points = route_points(start, end, wire_bends.get(wire.id))
        wire_path = pdf.beginPath()
        wire_path.moveTo(tx(points[0][0]), ty(points[0][1]))
        for px, py in points[1:]:
            wire_path.lineTo(tx(px), ty(py))
        pdf.drawPath(wire_path)
    pdf.setStrokeColorRGB(0.22, 0.27, 0.31)
    pdf.setFillColorRGB(1.0, 1.0, 1.0)
    for node in project.nodes.values():
        x, y = layout.get(node.id)
        width, height = node_size(node)
        pdf.rect(tx(x), ty(y + height), width * scale, height * scale, stroke=1, fill=1)
        pdf.setFillColorRGB(0.0, 0.0, 0.0)
        pdf.setFont(font, 7)
        pdf.drawString(
            tx(x) + 2.0,
            ty(y + height) + height * scale - 8.0,
            f"{node.kind} {node.name}",
        )
    pdf.save()
    return path


def endpoint_label(project: Project, endpoint: Endpoint) -> str:
    """Return the label of an endpoint (helper for callers)."""
    return project.endpoint_label(endpoint)
