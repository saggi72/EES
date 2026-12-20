"""RS-WIRE v1 rules (M05 · WP5.3-WP5.4; REQ-FR-004, REQ-ENG-005).

WIRE-001: wire missing required attributes (cross-section, color, wire type)
          -> ERROR (REQ-FR-004: no guessing, validation blocks).
WIRE-002: wire with UNKNOWN fields recorded at import -> WARNING (REQ-ENG-005).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from msees.shared.validation.engine import Finding, Severity
from msees.shared.wires.service import WireService


@dataclass
class WireModel:
    """Model wrapper passed to wire rules."""

    session: Session
    project_id: int


class WireRequiredAttributesRule:
    """WIRE-001: wire missing required attributes (ERROR)."""

    rule_id = "WIRE-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to WireModel only."""
        return model_type is WireModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one ERROR per wire with missing required attributes."""
        wire_model: WireModel = model
        findings: list[Finding] = []
        for wire in WireService().list_wires(wire_model.session, wire_model.project_id):
            missing: list[str] = []
            if wire.cross_section_mm2 is None:
                missing.append("cross_section_mm2")
            if wire.color is None:
                missing.append("color")
            if wire.wire_type_id is None:
                missing.append("wire_type")
            if missing:
                findings.append(
                    Finding(
                        Severity.ERROR,
                        self.rule_id,
                        f"Wire {wire.wire_number} missing required attributes: "
                        f"{', '.join(missing)}",
                        self.rule_id,
                        object_ref=f"wire:{wire.id}",
                    )
                )
        return findings


class WireUnknownFieldsRule:
    """WIRE-002: wire with UNKNOWN fields (WARNING)."""

    rule_id = "WIRE-002"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to WireModel only."""
        return model_type is WireModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one WARNING per wire with recorded UNKNOWN fields."""
        wire_model: WireModel = model
        findings: list[Finding] = []
        for wire in WireService().list_wires(wire_model.session, wire_model.project_id):
            if not wire.unknown_fields:
                continue
            fields = json.loads(wire.unknown_fields)
            findings.append(
                Finding(
                    Severity.WARNING,
                    self.rule_id,
                    f"Wire {wire.wire_number} has UNKNOWN fields: {', '.join(fields)}",
                    self.rule_id,
                    object_ref=f"wire:{wire.id}",
                )
            )
        return findings
