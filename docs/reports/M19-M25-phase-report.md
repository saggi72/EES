# M19–M25 + CR-001 Sub-phase Report — Industrial, Revision, Release, CR-001 Features

| Trường | Giá trị |
|---|---|
| Phase | M19, M20–M24, M25, M08.S, M09.1.DXF, M15.JIG, M24.FILE (CR-001) |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — M20–M24 + CR-001 sub-phase PASSED; M19 NOT_STARTED; M23.2 GLB PASSED, STEP/IGES NOT_VERIFIED; M25 PARTIAL |
| Căn cứ | Plan §18; CR-001 (ACCEPTED); FEG-5 |

## 1. Deliverable

| Phase | Deliverable | Trạng thái | Đường dẫn |
|---|---|---|---|
| M19 | Machine & CAD Adapters | **NOT_STARTED** | OD-006 open — không có định dạng máy (remark) |
| M20 | Industrial Schematic v1 | DONE | `src/msees/industrial/models.py`, `service.py` |
| M21 | PLC & Terminal Engineering v1 | DONE | `models.py`, `service.py` |
| M22 | Cabinet 2D v1 (placement, clearance) | DONE | `models.py`, `service.py` |
| M23.1 | Cabinet 3D v1 (3D placement, collision) | DONE (pure Python) | `service.py` |
| M23.2 | GLB export (glTF 2.0 binary) | **PASSED (L2)** | `src/msees/shared/cad_export/glb_adapter.py` |
| M23.2 | STEP/IGES export | **NOT_VERIFIED** | OCC wheel bị proxy chặn (OD-015) |
| M23.3 | Cabinet Manufacturing v1 | DONE | `service.py` |
| M24 | Revision Engine v1 + RTM | DONE | `src/msees/shared/bom_revision/rtm.py` |
| M25 | QA & Release | **PARTIAL** | E2E + checklist PASSED; installer probe PASSED (SPK-006); GUI packaging NOT_VERIFIED |
| M08.S | Schematic Editor (CR-001 R1) | DONE | `src/msees/shared/drawing/schematic.py` |
| M09.1.DXF | DXF Import (CR-001 R3) | DONE | `src/msees/shared/exchange/dxf_import.py` |
| M15.JIG | JIG Manager (CR-001 R4) | DONE | `src/msees/automotive/jig/` |
| M24.FILE | File Registry (CR-001 R5) | DONE | `src/msees/shared/files/` |
| Migration | 0012 (jig + file registry) | DONE | `alembic/versions/0012_jig_files.py` |

## 2. Acceptance Criteria

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| REQ-FR-011/012, REQ-MFG-004/005 (industrial) | PASSED | `test_industrial.py` |
| REQ-REV-001..005 (revision, diff, RTM) | PASSED | `test_integration.py` |
| REQ-CAD-010 GLB L2 | PASSED | `test_glb_export.py` |
| REQ-CADIMP-001..003 (DXF import + report + unsupported) | PASSED | `test_cr001_features.py` |
| REQ-JIG-001..005 (JIG view, power, external nets, conflict rule) | PASSED | `test_cr001_features.py` |
| REQ-FILE-001..002 (file records, logs) | PASSED | `test_cr001_features.py` |
| REQ-SCH-001..004 (drop symbols, wire, cross-ref, layout) | PASSED | `test_cr001_features.py` |
| STEP/IGES L2–L4 | **NOT_VERIFIED** | OCC chưa cài (OD-015) |
| GUI installer | **NOT_VERIFIED** | SPK-006 probe PASSED; GUI build chưa thử |

## 3. Spike đã chạy trong phiên

| Spike | Kết quả | Báo cáo |
|---|---|---|
| SPK-001 (VTK+Qt) | **PASSED** (VTK+Qt); OCC NOT_VERIFIED | `docs/spikes/spk-001-report.md` |
| SPK-006 (packaging) | **PASSED (probe)** — exe 8MB chạy độc lập | `docs/spikes/spk-006-report.md` |
| SPK-009 (schematic perf) | **PASSED** — 2000 symbol/952ms | `docs/spikes/spk-009-report.md` |

## 4. Known Issues

- KI-035 (High): M19 machine adapters chưa làm — chờ OD-006.
- KI-036 (High): STEP/IGES chưa làm — OCC wheel bị proxy chặn (OD-015).
- KI-037 (Medium): GUI installer chưa build — probe PASSED.
- KI-038 (Low): soak 8h chưa chạy.
- KI-039 (Low): JIG chuyển sang automotive domain (dependency rule R2) — khác đề xuất SC-15 trong CR-001, ghi decision-log.
