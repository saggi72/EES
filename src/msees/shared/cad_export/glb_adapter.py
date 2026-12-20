"""SC-11 GLB export adapter (M23.2 · REQ-CAD-010).

Exports tessellated boxes (device envelopes, rails, ducts) to GLB (glTF 2.0
binary) with pure Python — no OCC needed. STEP/IGES remain NOT_VERIFIED
(OCC wheel blocked by proxy, OD-015 open).
"""

from __future__ import annotations

import json
import struct
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Box:
    """An axis-aligned box in millimetres (converted to metres in glTF)."""

    name: str
    x: float
    y: float
    z: float
    width: float
    height: float
    depth: float


def _box_mesh(box: Box) -> tuple[list[float], list[int]]:
    """Return (positions, indices) for a box, in metres (glTF spec)."""
    x0, y0, z0 = box.x / 1000, box.y / 1000, box.z / 1000
    x1, y1, z1 = x0 + box.width / 1000, y0 + box.height / 1000, z0 + box.depth / 1000
    positions = [
        x0,
        y0,
        z0,
        x1,
        y0,
        z0,
        x1,
        y1,
        z0,
        x0,
        y1,
        z0,
        x0,
        y0,
        z1,
        x1,
        y0,
        z1,
        x1,
        y1,
        z1,
        x0,
        y1,
        z1,
    ]
    indices = [
        0,
        1,
        2,
        0,
        2,
        3,
        4,
        6,
        5,
        4,
        7,
        6,
        0,
        4,
        5,
        0,
        5,
        1,
        1,
        5,
        6,
        1,
        6,
        2,
        2,
        6,
        7,
        2,
        7,
        3,
        3,
        7,
        4,
        3,
        4,
        0,
    ]
    return positions, indices


def export_glb(boxes: list[Box], path: Path) -> Path:
    """Write *boxes* as a GLB file (one mesh node per box)."""
    binary = bytearray()
    buffer_views: list[dict[str, object]] = []
    accessors: list[dict[str, object]] = []
    meshes: list[dict[str, object]] = []
    nodes: list[dict[str, object]] = []
    for box in boxes:
        positions, indices = _box_mesh(box)
        position_offset = len(binary)
        for value in positions:
            binary += struct.pack("<f", value)
        index_offset = len(binary)
        for value in indices:
            binary += struct.pack("<H", value)
        buffer_views.append(
            {"buffer": 0, "byteOffset": position_offset, "byteLength": len(positions) * 4}
        )
        buffer_views.append(
            {"buffer": 0, "byteOffset": index_offset, "byteLength": len(indices) * 2}
        )
        accessors.append(
            {
                "bufferView": len(buffer_views) - 2,
                "componentType": 5126,
                "count": len(positions) // 3,
                "type": "VEC3",
                "min": [min(positions[0::3]), min(positions[1::3]), min(positions[2::3])],
                "max": [max(positions[0::3]), max(positions[1::3]), max(positions[2::3])],
            }
        )
        accessors.append(
            {
                "bufferView": len(buffer_views) - 1,
                "componentType": 5123,
                "count": len(indices),
                "type": "SCALAR",
            }
        )
        meshes.append(
            {
                "name": box.name,
                "primitives": [
                    {
                        "attributes": {"POSITION": len(accessors) - 2},
                        "indices": len(accessors) - 1,
                    }
                ],
            }
        )
        nodes.append({"name": box.name, "mesh": len(meshes) - 1})
    while len(binary) % 4:
        binary += b"\x00"
    gltf = {
        "asset": {"version": "2.0", "generator": "MS EES GLB Adapter"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(binary)}],
    }
    json_chunk = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_chunk) % 4:
        json_chunk += b" "
    total = 12 + 8 + len(json_chunk) + 8 + len(binary)
    with path.open("wb") as handle:
        handle.write(struct.pack("<III", 0x46546C67, 2, total))
        handle.write(struct.pack("<II", len(json_chunk), 0x4E4F534A))
        handle.write(json_chunk)
        handle.write(struct.pack("<II", len(binary), 0x004E4942))
        handle.write(binary)
    return path


def validate_glb_l2(path: Path) -> dict[str, object]:
    """L2: check GLB magic, version, chunk structure and JSON parse."""
    data = path.read_bytes()
    magic, version, total = struct.unpack("<III", data[:12])
    if magic != 0x46546C67 or version != 2 or total != len(data):
        raise ValueError("Invalid GLB header")
    json_length, json_type = struct.unpack("<II", data[12:20])
    if json_type != 0x4E4F534A:
        raise ValueError("First chunk is not JSON")
    gltf = json.loads(data[20 : 20 + json_length].decode("utf-8"))
    return {
        "valid": True,
        "meshes": len(gltf.get("meshes", [])),
        "nodes": len(gltf.get("nodes", [])),
        "asset_version": gltf["asset"]["version"],
    }
