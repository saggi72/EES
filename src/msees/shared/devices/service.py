"""SC-02 Device/Component DB service (M03 · WP3.1)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.devices.models import Device, Part


class DeviceService:
    """Create, delete and list devices."""

    def create_device(
        self, session: Session, project_id: int, name: str, part: Part | None = None
    ) -> Device:
        """Create a device in *project_id*, optionally linked to a library part."""
        device = Device(project_id=project_id, name=name, part=part)
        session.add(device)
        session.flush()
        return device

    def delete_device(self, session: Session, device: Device) -> None:
        """Delete a device; connectors, pins, terminals and endpoints cascade."""
        session.delete(device)
        session.flush()

    def list_devices(self, session: Session, project_id: int) -> list[Device]:
        """Return all devices of a project ordered by id."""
        stmt = select(Device).where(Device.project_id == project_id).order_by(Device.id)
        return list(session.scalars(stmt))
