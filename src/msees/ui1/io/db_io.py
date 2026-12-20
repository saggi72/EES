"""UI-1 SQLite persistence (DB) — SQLAlchemy with a separate declarative Base.

The UI-1 prototype keeps UUID keys; this module plugs SQLite in without
changing the UI or the domain model (see ui1-plan.md). Tables live on their
own Base so they never mix with the main application schema.
"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

from msees.ui1.domain.model import Endpoint, Node, Pin, Project, Wire
from msees.ui1.scene.layout import LayoutModel


class Ui1Base(DeclarativeBase):
    """Separate declarative base for the UI-1 prototype tables."""


class DbNode(Ui1Base):
    """A schematic node row."""

    __tablename__ = "ui1_node"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))
    name: Mapped[str] = mapped_column(String(120))
    x: Mapped[float]
    y: Mapped[float]
    pins: Mapped[list[DbPin]] = relationship(back_populates="node", cascade="all, delete-orphan")


class DbPin(Ui1Base):
    """A pin row belonging to a node."""

    __tablename__ = "ui1_pin"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    node_id: Mapped[str] = mapped_column(ForeignKey("ui1_node.id", ondelete="CASCADE"))
    code: Mapped[str] = mapped_column(String(40))
    signal_name: Mapped[str] = mapped_column(String(120), default="")
    node: Mapped[DbNode] = relationship(back_populates="pins")


class DbWire(Ui1Base):
    """A wire row between two endpoints."""

    __tablename__ = "ui1_wire"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    node_a: Mapped[str] = mapped_column(String(36))
    pin_a: Mapped[str] = mapped_column(String(36))
    node_b: Mapped[str] = mapped_column(String(36))
    pin_b: Mapped[str] = mapped_column(String(36))
    wire_number: Mapped[str] = mapped_column(String(40), default="")
    segment_ref: Mapped[str] = mapped_column(String(40), default="")
    cross_section: Mapped[str] = mapped_column(String(20), default="")
    color: Mapped[str] = mapped_column(String(20), default="")
    wire_type: Mapped[str] = mapped_column(String(40), default="")
    bend: Mapped[float | None] = mapped_column(default=None)


def _engine(path: Path) -> object:
    """Return a SQLite engine for *path* (forward slashes for Windows)."""
    return create_engine(f"sqlite:///{path.as_posix()}")


def save_project_db(
    project: Project,
    layout: LayoutModel,
    wire_bends: dict[str, float],
    path: Path,
) -> Path:
    """Write the project to a SQLite file at *path* (replaces existing content)."""
    engine = _engine(path)
    Ui1Base.metadata.drop_all(engine)  # type: ignore[arg-type]
    Ui1Base.metadata.create_all(engine)  # type: ignore[arg-type]
    with Session(engine) as session:  # type: ignore[arg-type]
        for node in project.nodes.values():
            x, y = layout.get(node.id)
            db_node = DbNode(id=node.id, kind=node.kind, name=node.name, x=x, y=y)
            db_node.pins = [
                DbPin(id=pin.id, code=pin.code, signal_name=pin.signal_name) for pin in node.pins
            ]
            session.add(db_node)
        for wire in project.wires.values():
            session.add(
                DbWire(
                    id=wire.id,
                    node_a=wire.endpoint_a.node_id,
                    pin_a=wire.endpoint_a.pin_id,
                    node_b=wire.endpoint_b.node_id,
                    pin_b=wire.endpoint_b.pin_id,
                    wire_number=wire.wire_number,
                    segment_ref=wire.segment_ref,
                    cross_section=wire.cross_section,
                    color=wire.color,
                    wire_type=wire.wire_type,
                    bend=wire_bends.get(wire.id),
                )
            )
        session.commit()
    engine.dispose()  # type: ignore[attr-defined]
    return path


def load_project_db(path: Path) -> tuple[Project, LayoutModel, dict[str, float]]:
    """Read a project from a SQLite file at *path*."""
    engine = _engine(path)
    project = Project()
    layout = LayoutModel()
    wire_bends: dict[str, float] = {}
    with Session(engine) as session:  # type: ignore[arg-type]
        for db_node in session.scalars(select(DbNode)).all():
            node = Node(
                id=db_node.id,
                kind=db_node.kind,
                name=db_node.name,
                pins=[
                    Pin(id=pin.id, code=pin.code, signal_name=pin.signal_name)
                    for pin in db_node.pins
                ],
            )
            project.nodes[node.id] = node
            layout.set(node.id, db_node.x, db_node.y)
        for db_wire in session.scalars(select(DbWire)).all():
            wire = Wire(
                id=db_wire.id,
                endpoint_a=Endpoint(db_wire.node_a, db_wire.pin_a),
                endpoint_b=Endpoint(db_wire.node_b, db_wire.pin_b),
                wire_number=db_wire.wire_number,
                segment_ref=db_wire.segment_ref,
                cross_section=db_wire.cross_section,
                color=db_wire.color,
                wire_type=db_wire.wire_type,
            )
            project.wires[wire.id] = wire
            if db_wire.bend is not None:
                wire_bends[wire.id] = db_wire.bend
    engine.dispose()  # type: ignore[attr-defined]
    return project, layout, wire_bends
