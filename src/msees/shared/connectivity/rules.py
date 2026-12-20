"""RS-CORE v1 basic connectivity rules (M04 · WP4.4).

Rules implement the SC-08 Rule protocol and evaluate a ``ConnectivityModel``
(session + project scope). "Missing endpoint" is enforced at service level
(REQ-FR-003: connection with empty endpoint is rejected) plus DB NOT NULL/FK.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.connectivity.models import Connection
from msees.shared.connectivity.service import ConnectivityService
from msees.shared.validation.engine import Finding, Severity


@dataclass
class ConnectivityModel:
    """Model wrapper passed to connectivity rules."""

    session: Session
    project_id: int


class DanglingEndpointRule:
    """CONN-001: endpoint with no connection (WARNING)."""

    rule_id = "CONN-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to ConnectivityModel only."""
        return model_type is ConnectivityModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one WARNING per dangling endpoint."""
        connectivity_model: ConnectivityModel = model
        service = ConnectivityService()
        return [
            Finding(
                Severity.WARNING,
                self.rule_id,
                f"Dangling endpoint: {endpoint.display_name}",
                self.rule_id,
                object_ref=f"endpoint:{endpoint.id}",
            )
            for endpoint in service.list_dangling(
                connectivity_model.session, connectivity_model.project_id
            )
        ]


class DuplicateEndpointUsageRule:
    """CONN-002: an endpoint used in more than one connection (ERROR)."""

    rule_id = "CONN-002"

    def applies_to(self, model_type: type[Any]) -> bool:
        """Apply to ConnectivityModel only."""
        return model_type is ConnectivityModel

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Return one ERROR per endpoint used in multiple connections."""
        connectivity_model: ConnectivityModel = model
        counts: dict[int, int] = {}
        for endpoint_a_id, endpoint_b_id in connectivity_model.session.execute(
            select(Connection.endpoint_a_id, Connection.endpoint_b_id)
        ).all():
            counts[endpoint_a_id] = counts.get(endpoint_a_id, 0) + 1
            counts[endpoint_b_id] = counts.get(endpoint_b_id, 0) + 1
        return [
            Finding(
                Severity.ERROR,
                self.rule_id,
                f"Endpoint {endpoint_id} used in {count} connections",
                self.rule_id,
                object_ref=f"endpoint:{endpoint_id}",
            )
            for endpoint_id, count in sorted(counts.items())
            if count > 1
        ]
