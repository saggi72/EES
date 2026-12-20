# M10–M18 Phase Report — Automotive (ECU, Power, Network, Harness, Manufacturing)

| Trường | Giá trị |
|---|---|
| Phase | M10, M11, M12, M13, M14, M15, M16, M17, M18 |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — deliverable đầy đủ, test PASSED; OCC/3D NOT_VERIFIED |
| Căn cứ | Plan §18 (M10–M18); FEG-5 |

## 1. Deliverable

| Phase | Deliverable | Trạng thái | Đường dẫn |
|---|---|---|---|
| M10 | ECU Manager v1, pin assignment + conflict rule | DONE | `src/msees/automotive/models.py`, `service.py` |
| M11 | Power & Protection v1 (KL30/KL15/ACC/KL31, fuse, relay, LV/HV) | DONE | `models.py`, `service.py` |
| M12 | Network Architecture v1 (CAN/LIN/ETH, gateway, node rule) | DONE | `models.py`, `service.py` |
| M13 | Harness Topology v1 (branch, clip, fixing, wire assignment) | DONE | `harness_models.py`, `harness_service.py` |
| M14 | Harness Geometry v1 (route polyline, length) | DONE (pure Python) | `harness_service.py` — OCC NOT_VERIFIED |
| M15 | Harness Drawing v1 (drawing, tables) | DONE | `harness_models.py` |
| M16 | Manufacturing Data Model v1 (item, traceability, VerificationRecord) | DONE | `manufacturing_models.py` |
| M17 | Wire Processing Data v1 (cut, strip, crimp) | DONE | `manufacturing_service.py` |
| M18 | Harness BOM & Instructions v1 (BOM, instruction, inspection) | DONE | `manufacturing_service.py` |
| Migrations | 0008, 0009, 0010 | DONE | `alembic/versions/` |

## 2. Acceptance Criteria — PASSED (trừ 3D)

| Tiêu chí | Bằng chứng |
|---|---|
| REQ-FR-007: pin gán trùng bị cảnh báo | `test_ecu_pin_assignment_conflict`, `test_ecu_pin_conflict_rule` |
| REQ-FR-006: fuse có terminal in/out | `test_power_and_protection` |
| REQ-FR-008: bus CAN ≥3 node rule | `test_network_topology_and_rule` |
| REQ-FR-009: wire không có branch bị báo | `test_wire_without_branch_rule` |
| REQ-FR-010: chiều dài route khớp | `test_route_length` (200 mm, 5 mm) |
| REQ-MFG-001/002/003/006: cut list, BOM, NOT_VERIFIED | `test_manufacturing.py` |
| REQ-FR-017: BOM gom theo part number | `test_bom_grouped_by_part_number` |
| REQ-NFR-002 (3D fps) | **NOT_VERIFIED** — OCC/VTK chưa cài (OD-015) |

## 3. Known Issues

- KI-032 (Medium): M14 dùng hình học polyline thuần Python — tích hợp OCC NOT_VERIFIED (OD-015).
- KI-033 (Medium): SPK-005/SPK-007 chưa chạy — cần OCC và dữ liệu mẫu.
- KI-034 (Low): fixture synthetic — thay khi có dữ liệu thật (AS-04).
