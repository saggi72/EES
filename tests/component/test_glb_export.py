"""M23.2 GLB export tests (REQ-CAD-010) — pure Python, no OCC needed."""

from pathlib import Path

from msees.shared.cad_export.glb_adapter import Box, export_glb, validate_glb_l2


def test_glb_export_l2(tmp_path: Path) -> None:
    boxes = [
        Box("DEV-A", 0, 0, 0, 100, 100, 50),
        Box("RAIL-1", 0, 100, 0, 500, 35, 15),
    ]
    path = export_glb(boxes, tmp_path / "cabinet.glb")
    result = validate_glb_l2(path)
    assert result["valid"] is True
    assert result["meshes"] == 2
    assert result["nodes"] == 2
    assert result["asset_version"] == "2.0"


def test_glb_units_metres(tmp_path: Path) -> None:
    import json
    import struct

    path = export_glb([Box("BOX", 0, 0, 0, 1000, 1000, 1000)], tmp_path / "box.glb")
    data = path.read_bytes()
    json_length = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20 : 20 + json_length].decode("utf-8"))
    accessor = gltf["accessors"][0]
    assert accessor["max"] == [1.0, 1.0, 1.0]  # 1000 mm -> 1 m
