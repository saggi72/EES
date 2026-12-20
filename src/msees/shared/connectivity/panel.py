"""Validation Panel data model (M04 · data level, no UI).

Converts a ValidationReport into rows that a future Validation Panel (M06+)
will display. Data level only — no Qt imports here.
"""

from __future__ import annotations

from dataclasses import dataclass

from msees.shared.validation.engine import ValidationReport


@dataclass(frozen=True)
class PanelRow:
    """One row of the (future) Validation Panel."""

    severity: str
    code: str
    message: str
    object_ref: str | None


def build_panel_rows(report: ValidationReport) -> list[PanelRow]:
    """Convert a ValidationReport into panel rows."""
    return [
        PanelRow(finding.severity.value, finding.code, finding.message, finding.object_ref)
        for finding in report.items
    ]
