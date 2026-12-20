# M09.1–M09.5 Phase Report — Data Exchange, DXF/SVG/PDF Export, Export Engine, DWG Spike

| Trường | Giá trị |
|---|---|
| Phase | M09.1, M09.2, M09.3, M09.4, M09.5 |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — M09.1–M09.4 PASSED; M09.5 NOT_STARTED (ADR-010 DEFERRED) |
| Căn cứ | Plan §18 (M09.x), §9.7; CR-001; FEG-5 |

## 1. Deliverable

| Deliverable | Trạng thái | Đường dẫn |
|---|---|---|
| Import Framework v1 (M09.1) | DONE | `src/msees/shared/exchange/import_pipeline.py` |
| Data Adapters v1 — XLSX/CSV/JSON/YAML (M09.1) | DONE | `export_data.py` |
| DXF Adapter v1 (M09.2) | DONE (L2) | `src/msees/shared/cad_export/dxf_adapter.py` |
| SVG/PDF Adapter v1 (M09.3) | DONE (L2) | `svg_pdf_adapter.py` |
| Export Engine v1 — profile, registry, orchestrator, package, manifest (M09.4) | DONE | `engine.py` |
| SPK-004 Report / DWG (M09.5) | **NOT_STARTED** | ADR-010 DEFERRED — không chọn SDK (remark) |

## 2. Acceptance Criteria

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| REQ-IMP-001..005/007 (detection, preview, validation, transaction, duplicates, report) | PASSED | `test_data_exchange.py` |
| REQ-CAD-001..005 DXF L2 (layer, units mm, entity counts) | PASSED | `test_dxf_export_l2`, `test_dxf_layer_mapping` |
| DXF L3/L4 (AutoCAD) | **NOT_VERIFIED** | Không có AutoCAD trên máy này (OD-001) |
| SVG/PDF L2 | PASSED | `test_svg_export_l2`, `test_pdf_export_l2` |
| REQ-EXP-001..010 (profile, package, manifest, checksum, export không đổi DB) | PASSED | `test_export_engine_package_and_manifest`, `test_manifest_detects_tampering`, `test_export_does_not_change_engineering` |

## 3. Dependency đã cài

openpyxl 3.1.5, PyYAML 6.0.5, ezdxf 0.18.1 (sdist — wheel bị proxy chặn), svgwrite 1.4.3, reportlab 4.5.1, pytest-qt 4.5.0, types-openpyxl, types-PyYAML. Log: `m09-install-deps.log`.

## 4. Known Issues

- KI-028 (Medium): ezdxf 0.18.1 (bản cũ hơn latest) do proxy chặn wheel — nâng cấp khi proxy mở.
- KI-029 (Medium): DXF L3/L4 chưa kiểm chứng — cần AutoCAD mục tiêu (OD-001).
- KI-030 (Low): PDF L2 chỉ kiểm header — cần bộ đọc PDF độc lập cho L2 đầy đủ.
- KI-031 (Medium): M09.5 DWG spike chưa chạy — ADR-010 DEFERRED, không chọn SDK.
