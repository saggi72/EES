"""Harness services and rules (M13-M15 · AU-06..AU-08).

Topology (harness/branch/clip/fixing), wire-to-branch assignment, route
length calculation (polyline, pure Python; OCC integration NOT_VERIFIED —
OD-015 open) and harness drawing tables.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.automotive.harness_models import (
    Branch,
    Clip,
    FixingPoint,
    Harness,
    HarnessDrawing,
    HarnessTable,
    Route,
    WireBranchAssignment,
)
from msees.shared.validation.engine import Finding, Severity
from msees.shared.wires.models import Wire


class HarnessError(Exception):
    """Raised when a harness operation violates a rule."""


def polyline_length_mm(points: list[list[float]]) -> float:
    """Return the 3D polyline length in millimetres."""
    total = 0.0
    for start, end in zip(points, points[1:], strict=False):
        total += math.dist(start, end)
    return total


class HarnessService:
    """Harness topology, geometry and drawing operations."""

    def create_harness(self, session: Session, project_id: int, name: str) -> Harness:
        """Create a harness."""
        harness = Harness(project_id=project_id, name=name)
        session.add(harness)
        session.flush()
        return harness

    def add_branch(self, session: Session, harness: Harness, name: str) -> Branch:
        """Add a branch to a harness."""
        branch = Branch(harness=harness, name=name)
        session.add(branch)
        session.flush()
        return branch

    def add_clip(self, session: Session, branch: Branch, name: str) -> Clip:
        """Add a clip to a branch."""
        clip = Clip(branch=branch, name=name)
        session.add(clip)
        session.flush()
        return clip

    def add_fixing_point(self, session: Session, branch: Branch, name: str) -> FixingPoint:
        """Add a fixing point to a branch."""
        fixing = FixingPoint(branch=branch, name=name)
        session.add(fixing)
        session.flush()
        return fixing

    def assign_wire_to_branch(
        self, session: Session, wire: Wire, branch: Branch
    ) -> WireBranchAssignment:
        """Assign a wire to a branch (REQ-FR-009)."""
        if wire.id is None or branch.id is None:
            raise HarnessError("Wire and branch must be persisted")
        existing = session.scalar(
            select(WireBranchAssignment).where(
                WireBranchAssignment.wire_id == wire.id,
                WireBranchAssignment.branch_id == branch.id,
            )
        )
        if existing is not None:
            raise HarnessError(f"Wire {wire.id} already assigned to branch {branch.id}")
        assignment = WireBranchAssignment(wire_id=wire.id, branch_id=branch.id)
        session.add(assignment)
        session.flush()
        return assignment

    def set_route(self, session: Session, branch: Branch, points: list[list[float]]) -> Route:
        """Set the route polyline of a branch and compute its length (M14)."""
        if len(points) < 2:
            raise HarnessError("Route requires at least two points")
        route = Route(
            branch=branch,
            points=json.dumps(points),
            length_mm=polyline_length_mm(points),
        )
        session.add(route)
        session.flush()
        return route

    def create_harness_drawing(
        self, session: Session, harness: Harness, sheet_id: int, name: str
    ) -> HarnessDrawing:
        """Create a harness drawing on a sheet (M15)."""
        drawing = HarnessDrawing(harness_id=harness.id, sheet_id=sheet_id, name=name)
        session.add(drawing)
        session.flush()
        return drawing

    def add_table(
        self,
        session: Session,
        drawing: HarnessDrawing,
        table_type: str,
        content: list[dict[str, Any]],
    ) -> HarnessTable:
        """Add a connector or length table to a harness drawing."""
        table = HarnessTable(
            harness_drawing_id=drawing.id,
            table_type=table_type,
            content=json.dumps(content),
        )
        session.add(table)
        session.flush()
        return table


@dataclass
class HarnessModel:
    """Model wrapper passed to harness rules."""

    session: Session
    project_id: int


class WireWithoutBranchRule:
    """HAR-001: wire not assigned to any branch (WARNING, REQ-FR-009)."""

    rule_id = "HAR-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to HarnessModel only."""
        return model_type is HarnessModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one WARNING per wire without a branch assignment."""
        harness_model: HarnessModel = model
        assigned = {
            assignment.wire_id
            for assignment in harness_model.session.scalars(select(WireBranchAssignment)).all()
        }
        findings: list[Finding] = []
        for wire in harness_model.session.scalars(select(Wire)).all():
            if wire.id not in assigned:
                findings.append(
                    Finding(
                        Severity.WARNING,
                        self.rule_id,
                        f"Wire {wire.wire_number} has no branch assignment",
                        self.rule_id,
                        object_ref=f"wire:{wire.id}",
                    )
                )
        return findings
