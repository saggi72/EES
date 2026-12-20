# Self-Audit — Phiên đêm 2026-12-20 (F-A)

| Trường | Giá trị |
|---|---|
| Thời điểm chạy | 2026-12-20 22:08–22:11 (UTC+7) |
| Căn cứ | Master Prompt đêm v1.0, mục F-A |
| Phạm vi | Chỉ kiểm tra + sửa tài liệu trạng thái; **không sửa mã nghiệp vụ, không sửa test** |
| Kết luận | Baseline xanh (213 passed); 4 mục PASSED thiếu test bị hạ `NOT_VERIFIED`; 5 mâu thuẫn tài liệu đã sửa |

## 1. Chạy lại bộ kiểm tra (bằng chứng thật)

| Bước | Lệnh | Kết quả | Log |
|---|---|---|---|
| pytest | `.venv\Scripts\python.exe -m pytest -q --cov=msees --cov-report=term` | **213 passed**, 11 warnings, 28.54s, coverage **85%** | `docs/status/logs/night-fa-pytest.log` |
| ruff | `.venv\Scripts\python.exe -m ruff check .` | **All checks passed** | `docs/status/logs/night-fa-ruff.log` |
| mypy | `.venv\Scripts\python.exe -m mypy` | **Success: no issues found in 138 source files** | `docs/status/logs/night-fa-mypy.log` |
| dependency | `.venv\Scripts\python.exe tools/check_dependencies.py` | **OK: no dependency rule violations (R1–R4)** | `docs/status/logs/night-fa-deps.log` |

Khớp với báo cáo 21:55 (`docs/BAO-CAO.md` dòng 8): 213 test · coverage 85% · mypy 138 file · ruff sạch · dependency OK.

## 2. Số test theo nhóm module

| Nhóm | Số test | File (số test) |
|---|---|---|
| `tests/ui1` (UI-1) | **86** | test_professional 13, test_ui 12, test_similar_apps 11, test_mockup_screens 11, test_professional2 10, test_layout 8, test_dxf_excel 8, test_domain 7, test_templates 3, test_io 3 |
| `tests/component` (M02–M25 + CR-001) | **113** | test_device_model 11, test_cr001_features 11, test_connectivity 11, test_wire_engine 8, test_schematic_editor_ui 7, test_project_service 7, test_drawing_engine 7, test_cad_export 7, test_data_exchange 6, test_symbol_annotation 5, test_manufacturing 5, test_integration 5, test_industrial 5, test_harness 5, test_drawing_editing 5, test_automotive_core 4, test_revision_prototype 2, test_glb_export 2 |
| `tests/unit` | **13** | test_connectivity_graph 5, test_validation_skeleton 4, test_dependency_rules 4 |
| `tests/test_smoke.py` | **1** | smoke |
| **Tổng** | **213** | |

## 3. Mục trong báo cáo 21:55 thiếu bằng chứng test/log

| Mục | Nơi ghi | Vấn đề | Xử lý |
|---|---|---|---|
| Hover pin phóng to | `ui1-report.md` §1b | Chỉ ghi "code + ảnh"; grep `tests/` không có test hover | Hạ **NOT_VERIFIED** |
| Hover dây phóng to nét | `ui1-report.md` §1b | Chỉ ghi "code" | Hạ **NOT_VERIFIED** |
| Trợ giúp phím tắt F1 | `ui1-report.md` §1b | Ghi "show_help" nhưng không có test nào gọi `show_help` | Hạ **NOT_VERIFIED** |
| Menu DXF/Excel trên toolbar | `ui1-report.md` §1b | "window.py + ảnh" — không có test riêng cho menu | Hạ **NOT_VERIFIED** (nhập/xuất DXF/Excel có test riêng, vẫn PASSED) |
| F10/A9 status bar 1100×750 | `ui1-report.md` §2 | Ảnh `ui1-demo.png` đúng **1100×750** (kiểm bằng đọc header PNG) | Giữ PASSED (có ảnh) |

## 4. Mâu thuẫn phát hiện và đã sửa

| # | Mâu thuẫn | Nơi ghi | Sửa thành |
|---|---|---|---|
| 1 | "M20–M23.3 PASSED" nhưng dòng dưới "M23.2 NOT_VERIFIED" | `BAO-CAO.md` §3 | "M20–M23.1, M23.3 PASSED"; M23.2 giữ NOT_VERIFIED |
| 2 | CR-001 ghi ACCEPTED, người dùng nói chưa duyệt | `BAO-CAO.md` §3, `CR-001.md` dòng 9 | **PROPOSED — chờ người dùng duyệt** (chỉ thị 22:08) |
| 3 | "43 test UI-1 / tổng 170" (số cũ) | `ui1-report.md` §1 | 86 test UI-1 / tổng 213, coverage 85% |
| 4 | "Chưa làm nhập DXF/Excel, JIG, DB" nhưng §1b/1c ghi đã làm | `ui1-report.md` cuối | "Đã làm nhập DXF/Excel, JIG, DB (xem §1b/1c)" |
| 5 | "test_cr001_features.py (12 test PASSED)" — thực tế 11 test | `pending-items.md` P-16 | 11 test |
| 6 | pytest-qt ghi CHỜ DUYỆT nhưng đã cài 4.5.0 và dùng trong dev | `requests.md` REQ-DEP-002 | ĐÃ CÀI (dev-only) |
| 7 | P-07 "commit git đầu tiên CHƯA LÀM" | `pending-items.md` P-07 | DONE — commit `5d7d082` + nhánh `night-2026-12-20` |

## 5. Ghi chú về trạng thái người dùng quyết

- ADR-001..011 ACCEPTED trong `adr-log.md` là **kế thừa từ Plan §11**, không phải do phiên này đặt; không thay đổi.
- FEG-0 mục 2–6 vẫn `UNCONFIRMED` — chờ người dùng.
- CR-001 chuyển `PROPOSED` theo chỉ thị 22:08; không tự đặt `ACCEPTED`.

## 6. Kết luận F-A

- Baseline xanh và tái lập được: 213 passed, coverage 85%, ruff/mypy/dependency sạch.
- 4 mục PASSED thiếu test đã hạ `NOT_VERIFIED` trong `ui1-report.md`.
- 7 mâu thuẫn tài liệu đã sửa; không sửa test hiện có.
- Sẵn sàng sang **F-B**.
