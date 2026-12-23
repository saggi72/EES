# Progress — MS EES (M00 → M25 + CR-001)

**Trạng thái hiện tại:** M00–M24 + CR-001 sub-phase + M08.S UI (topology kéo thả) đã thực thi; M09.5/M19 NOT_STARTED; CAD export nâng cao (DXF L3/L4, DWG, STEP/IGES) **hoãn theo chỉ thị** (D-043); M25 PARTIAL. **127 test PASSED, coverage 89%**, mypy 97 file sạch, dependency rules OK, 12 migration.
**Spike đã chạy:** SPK-001 (VTK+Qt PASSED), SPK-006 (packaging probe PASSED), SPK-009 (schematic perf PASSED).
**Việc kế tiếp:** Người dùng review + trả lời OD-001/002/006/015/019–025; cung cấp AutoCAD + OCC mirror + máy đích khi muốn làm CAD export; commit git khi sẵn sàng.

## Nhật ký

| Giờ (UTC+7) | Việc vừa xong | Trạng thái | Bằng chứng |
|---|---|---|---|
| 18:14 | Bắt đầu phiên: đọc Plan (chat), kiểm tra workspace | DONE | — |
| 18:15 | Tạo cấu trúc repo `src/msees/` (36 package theo Plan §12) | DONE | `docs/architecture/repo-structure.md` |
| 18:20 | Cài dev tools vào `.venv` (ruff 0.17.8, pytest 9.2.0, pytest-cov 7.1.0) | DONE | `docs/status/logs/tool-versions.log` |
| 18:22 | mypy 2.5.0 cài từ sdist (wheel bị proxy 403) | DONE | KI-001 |
| 18:30 | File cấu hình: pyproject.toml, .gitignore, .editorconfig, README, CI workflow | DONE | repo root |
| 18:35 | 7 template quản trị | DONE | `docs/templates/` |
| 18:40 | Environment Report (số đo thật) | DONE | `docs/environment/environment-report.md` |
| 18:42 | Chuẩn bị SPK-001/SPK-006 (WP0.5) | DONE (prep) | `docs/spikes/` |
| 18:44 | Quality baseline chạy thật: ruff/mypy/pytest đều PASSED | PASSED | log phiên trước |
| 18:45 | Phase Report M00 | DONE | `docs/reports/M00-phase-report.md` |
| 18:47 | Nhận Phụ lục A autorun; ghi giờ bắt đầu 18:47 (UTC+7) | DONE | mục này |
| 18:48 | Xác minh Plan trong `docs/baseline/` khớp (mục M00 dòng 1082) | DONE | grep log |
| 18:48 | Lưu log bằng chứng vào `docs/status/logs/` (5 file, ExitCode 0) | PASSED | `docs/status/logs/*.log` |
| 18:49 | Ghi FEG-0, m00-scope, decision-log, requests | DONE | `docs/status/` |
| 18:49 | Tự rà soát checklist §8: 0 file code nghiệp vụ trong src, runtime deps rỗng, 7 template đủ, log đủ | PASSED | mục 2–7 của lần chạy rà soát |
| 18:49 | Viết báo cáo cuối `docs/status/m00-report.md`; cập nhật Phase Report trỏ về bản cuối | DONE | `docs/status/m00-report.md` |
| 18:49 | Dừng ở gate M00 — không bắt đầu M01 | DONE | báo cáo cuối |
| 18:52 | Nhận chỉ thị mới: chạy phần kiểm chứng được, remark phần tồn đọng | DONE | mục này |
| 18:52 | Editable install `pip install -e ".[dev]"` trong `.venv` | PASSED | `docs/status/logs/editable-install.log` |
| 18:53 | CI local smoke run (4 bước như `ci.yml`) | PASSED | `docs/status/logs/ci-local-run.log` |
| 18:54 | Rebuild test attempt 1 (quy trình tài liệu, PyPI trực tiếp) | FAILED (mypy 403) | `docs/status/logs/rebuild-test.log` |
| 18:55 | Rebuild test attempt 2 (`--no-binary mypy`) | FAILED (ruff 403) | `docs/status/logs/rebuild-test.log` |
| 18:58 | Rebuild test attempt 3 (wheelhouse offline) — install + 4/4 checks | PASSED | `docs/status/logs/rebuild-test.log` |
| 18:56 | Tạo `pending-items.md` (remark tồn đọng) | DONE | `docs/status/pending-items.md` |
| 18:57 | Cập nhật decision-log, environment report, m00-report, phase report, README | DONE | các file tương ứng |
| 19:02 | Soạn prompt M01 đề xuất theo yêu cầu người dùng (chưa thực thi M01) | DONE | `docs/prompts/M01-master-prompt-draft.md` |
| 19:03 | Người dùng phê duyệt gate M00; ghi nhận vào feg0, m00-report, pending-items | DONE | `docs/status/feg0.md` mục "Phê duyệt gate M00" |
| 19:04 | Người dùng lệnh "giao prompt M01" — bắt đầu M01 theo prompt | DONE | mục này |
| 19:06 | Ghi FEG-1 (mục 2/4 = ASSUMED_BY_DELEGATION); xác minh Plan §10/11/12/M01/24/26/27 | DONE | `docs/status/feg1.md` |
| 19:06 | Architecture Spec v1, Contract Catalog (30 module), ADR Log | DONE | `docs/architecture/` |
| 19:06 | Công cụ kiểm tra phụ thuộc + 3 test; cập nhật pyproject/CI/README | DONE | `tools/check_dependencies.py` |
| 19:06 | Chạy kiểm tra thật: dependency check OK, ruff/mypy/pytest PASSED | PASSED | `docs/status/logs/m01-*.log` |
| 19:07 | Phase Report M01 | DONE | `docs/reports/M01-phase-report.md` |
| 19:08 | Người dùng lệnh "bất đầu m02" — bắt đầu M02 theo Plan §18 | DONE | mục này |
| 19:09 | Ghi FEG-2; cài SQLAlchemy 2.1.10 + Alembic 1.20.1 | PASSED | `docs/status/feg2.md`, `docs/status/logs/m02-install-deps.log` |
| 19:09 | Persistence layer (base, models, dump) + Project Manager + Validation skeleton + Revision prototype | DONE | `src/msees/persistence/`, `src/msees/shared/` |
| 19:09 | Alembic setup + 2 migration (0001, 0002) | DONE | `alembic/`, `alembic.ini` |
| 19:10 | Test M02: 8 test mới; sửa 2 lỗi (env.py connection, mypy dump) | PASSED | `docs/status/logs/m02-quality.log` |
| 19:11 | Benchmark DB (SPK-002 DB part) — đo thật 3 lần | PASSED | `docs/status/logs/m02-benchmark.log`, `docs/reports/m02-db-benchmark.md` |
| 19:12 | Project File Spec, Phase Report M02, cập nhật requests/decision-log | DONE | `docs/architecture/project-file-spec.md`, `docs/reports/M02-phase-report.md` |
| 19:26 | Người dùng lệnh "bắt đầu M03" — bắt đầu M03 theo Plan §18 | DONE | mục này |
| 19:27 | Ghi FEG-3; models + services SC-02/SC-03/SC-13; registry; migration 0003 | DONE | `docs/status/feg3.md`, `src/msees/shared/` |
| 19:28 | Sửa checker bỏ qua TYPE_CHECKING; fixtures FX-DEV-01/02; 12 test mới | DONE | `tools/check_dependencies.py`, `tests/fixtures/fx_dev.py` |
| 19:28 | Chạy kiểm tra thật: 29 passed, coverage 91%, mypy 51 file, dependency OK | PASSED | `docs/status/logs/m03-quality.log` |
| 19:30 | Phase Report M03, cập nhật progress | DONE | `docs/reports/M03-phase-report.md` |
| 19:33 | Người dùng lệnh "oke m04 ko hỏi lại cần phê duyệt chạy thử lấy UI" — bắt đầu M04 | DONE | mục này |
| 19:33 | Ghi FEG-4; cài networkx 3.7 + PyQt6 6.12.1 (pyqt6-sip 13.13.1 từ cache) | PASSED | `docs/status/feg4.md`, `docs/status/logs/m04-install-deps.log` |
| 19:35 | M04: models (net/connection/splice/splice_port), migration 0004, service, graph, rules RS-CORE v1, panel, FX-CONN-01 | DONE | `src/msees/shared/connectivity/`, `alembic/versions/0004_connectivity.py` |
| 19:37 | Sửa 3 lỗi: batch mode naming convention (raw SQL recreate), graph splice edge dùng Endpoint.id, golden ordering | PASSED | `docs/status/logs/m04-quality.log` |
| 19:40 | M04: 45 passed, coverage 93%, mypy 57 file, dependency OK | PASSED | `docs/status/logs/m04-quality.log` |
| 19:39 | UI trial: PyQt6 demo + screenshot (attempt 1 offscreen không font, attempt 2 PASSED) | PASSED | `docs/reports/m04-ui-demo.png`, `m04-ui-demo.log` |
| 19:40 | Phase Report M04, cập nhật progress/decision-log/requests | DONE | `docs/reports/M04-phase-report.md` |
| 19:43 | Nhận Master Prompt CR-001 — lập CR-001 + Plan v1.1 redline + impact matrix + review (không viết code) | DONE | `docs/cr/` (4 file) |
| 19:47 | Người dùng chấp nhận CR-001 + lệnh "chạy hết" — bắt đầu M05 | DONE | `docs/cr/CR-001.md` (ACCEPTED) |
| 19:47 | M05 Wire Engine: models, service, units, rules RS-WIRE v1, migration 0005, 8 test | PASSED | `docs/status/logs/m05-quality.log` (53 passed, 93%) |
| 19:49 | M06 2D CAD Engine: drawing models, service, canvas QGraphicsView, migration 0006, 7 test | PASSED | `docs/status/logs/m06-quality.log` (60 passed, 89%) |
| 19:52 | M07 Symbol & Annotation: symbols, symbol_service, migration 0007, 5 test | PASSED | 65 passed |
| 19:54 | M08 Drawing Editing: commands (undo/redo 100), routing, sync, 6 test | PASSED | 70 passed |
| 19:56 | M09.1 Data Exchange: formats, export_data (XLSX/CSV/JSON/YAML), import_pipeline, 6 test | PASSED | `docs/status/logs/m091-quality.log` (76 passed, 88%) |
| 19:58 | M09.2-M09.4: DXF adapter (ezdxf), SVG/PDF adapter, export engine (manifest+checksum), 7 test | PASSED | `docs/status/logs/m092-094-quality.log` (83 passed) |
| 20:00 | M10-M12 Automotive core: ECU, power/protection, network, migration 0008, 4 test | PASSED | 87 passed |
| 20:02 | M13-M15 Harness: topology, route length, drawing tables, migration 0009, 5 test | PASSED | 92 passed |
| 20:04 | M16-M18 Manufacturing: items, cut/processing, BOM, instructions, migration 0010, 5 test | PASSED | 97 passed |
| 20:06 | M20-M23 Industrial: schematic, PLC/IO, cabinet 2D/3D, manufacturing, migration 0011, 5 test | PASSED | 102 passed |
| 20:08 | M24-M25: RTM, integration cross-domain, export package + revision, 6 test | PASSED | `docs/status/logs/m24-m25-quality.log` (107 passed, 91%) |
| 20:10 | Báo cáo M07-M25 (4 file nhóm) + cập nhật progress/pending | DONE | `docs/reports/M07-M08`, `M09`, `M10-M18`, `M19-M25` |
| 20:17 | Người dùng lệnh "cho phép chạy tất cả" — cài VTK 9.7.2 (PASSED), OCP bị proxy chặn (403) | PASSED/NOT_VERIFIED | `docs/status/logs/m23-install-3d.log` |
| 20:19 | SPK-001: VTK+Qt render cone trong cùng process (attempt 1 offscreen segfault, attempt 4 PASSED 62.5ms) | PASSED | `docs/spikes/spk-001-report.md`, `spk001-vtk-qt.png` |
| 20:21 | CR-001: DXF import, JIG Manager, File Registry, Schematic Editor + migration 0012 + 12 test | PASSED | `tests/component/test_cr001_features.py` |
| 20:22 | Sửa vi phạm kiến trúc: JIG chuyển shared → automotive (R2) | PASSED | `tools/check_dependencies.py` OK |
| 20:23 | M23.2 GLB export (glTF 2.0 thuần Python) + 2 test; SPK-009 benchmark 2000 symbol/952ms | PASSED | `test_glb_export.py`, `spk009-benchmark.log` |
| 20:25 | SPK-006: PyInstaller 6.22.3 build exe probe 8MB chạy độc lập | PASSED | `docs/spikes/spk-006-report.md` |
| 20:26 | Báo cáo SPK-001/006/009 + cập nhật M19-M25 report, pending-items, progress | DONE | `docs/spikes/`, `docs/reports/` |
| 20:30 | Chỉ thị: AutoCAD chưa tải được → topology kéo thả trước, CAD export sau (D-043) | DONE | `docs/status/decision-log.md` |
| 20:31 | M08.S UI: SymbolPalette + TopologyCanvas + TopologyEditorWindow + MoveSymbolCommand + 7 UI test | PASSED | `src/msees/presentation/schematic_editor.py`, `test_schematic_editor_ui.py` |
| 20:33 | Demo editor + ảnh xác minh (toolbar, palette, 2 ECU trên canvas) | PASSED | `docs/reports/topology-editor-demo.png`, `topology-editor-demo.log` |
| 20:34 | Kiểm tra cuối: 127 passed, coverage 89%, mypy 97 file, dependency OK | PASSED | `docs/status/logs/final-topology-quality.log` |
| 20:36 | Nhận Master Prompt UI-1 — viết ui1-plan.md, ghi D-044..D-046 | DONE | `docs/status/ui1-plan.md` |
| 20:37 | UI-1: constants, domain (UUID, label), scene (geometry F7, routes F2) | DONE | `src/msees/ui1/` |
| 20:38 | UI-1: commands (8 QUndoCommand), io (JSON format_version 1) | DONE | `src/msees/ui1/commands/`, `io/` |
| 20:39 | UI-1: items (NodeItem pin, WireItem nhãn), canvas (lưới/zoom/pan/fit), panels, window | DONE | `src/msees/ui1/ui/` |
| 20:40 | UI-1: 29 test (domain, layout, io, ui A1–A8) — sửa 3 nhóm lỗi (layout attr, statusBar None, undo chain) | PASSED | `tests/ui1/` |
| 20:41 | Demo + ảnh xác minh (6 nút, 3 dây có nhãn, panel, bảng, status bar); sửa header lặp kind | PASSED | `docs/reports/ui1-demo.png` |
| 20:42 | Kiểm tra cuối: 156 passed, coverage 86%, mypy 116 file, ruff sạch, dependency OK; zip 24 file | PASSED | `docs/status/logs/ui1-final-quality.log`, `ui1-package.zip` |
| 2026-12-20 20:46:45 | UI-1: thêm pan bằng chuột trái kéo nền (Ctrl+kéo = chọn khung), test mới, 157 passed | PASSED | `tests/ui1/test_ui.py::test_pan_with_left_drag_on_empty_space` |
| 2026-12-20 20:53:59 | UI-1 pro: màu dây theo thuộc tính, hover pin, Space-pan, Copy/Paste, Zoom chọn, Grid toggle, Validation panel, Căn chỉnh, Auto-layout, Export PNG — 43 UI-1 test, 170 tổng | PASSED | `tests/ui1/test_professional.py`, `docs/reports/ui1-demo.png` |
| 2026-12-20 21:00:31 | UI-1 pro2: độ dài dây + thống kê status bar, menu chuột phải, kéo dây pin→pin có preview, tìm nút, xuất CSV, trợ giúp F1, hiển thị zoom %, hover dây — 53 UI-1 test, 180 tổng | PASSED | `tests/ui1/test_professional2.py`, `docs/reports/ui1-demo.png` |
| 2026-12-20 21:03:09 | main.py: entry point chính thức khởi động UI-1 (--demo, --screenshot), bỏ exclusion ruff, thêm vào mypy scope | PASSED | `main.py`, `docs/reports/main-entry-demo.png`, `main-entry.log` |
| 2026-12-20 21:07:14 | UI-1 DXF/Excel: xuất/nhập DXF (ezdxf, L2 audit sạch, snap pin), xuất/nhập Excel (Pins+Wires sheets), menu DXF/Excel trên toolbar — 8 test mới, 188 tổng | PASSED | `tests/ui1/test_dxf_excel.py`, `docs/reports/ui1-dxf-excel-demo.png` |
| 2026-12-20 21:12:37 | Template mẫu Excel/DXF trong tools/templates/ (pins_wires_template.xlsx, schematic_template.dxf, README) + script sinh + verify — 3 test mới, 191 tổng | PASSED | `tools/templates/`, `tools/make_templates.py`, `templates-verify.log` |
| 2026-12-20 21:21:47 | Làm lại giao diện theo 5 mockup: Tạo dự án mới, Chọn ECU cho JIG, JIG layout, Editor (menu bar + bảng pin 7 cột + thư viện 8 loại), Quản lý dự án và tệp; JIG/DB hoàn tất — 202 test, coverage 85% | PASSED | `docs/reports/ui1-screen-*.png`, `tests/ui1/test_mockup_screens.py` |
| 2026-12-20 21:41:14 | Tính năng học từ ứng dụng tương tự: đánh số dây tự động (EPLAN), netlist JSON (KiCad), BOM 3 sheet, PDF có khung tên, tìm & thay thế tín hiệu, dock lịch sử undo, VAL-003 dây thiếu số — 213 test | PASSED | `tests/ui1/test_similar_apps.py` |
| 2026-12-20 21:41:14 | Hẹn lịch đêm: Windows Task "MSEES-Nightly" chạy tools/nightly_runner.py mỗi 30 phút 21:45→06:15, log docs/status/logs/nightly/nightly.log; chạy thử PASSED 5/5 | PASSED | `schtasks`, `nightly.log` |
| 2026-12-20 21:44:27 | JIG reference renderer: BATTERY/GROUND kinds, fuse rating badge, demo tái tạo sơ đồ tham chiếu (SGC/MHU/USB/ETH/SVM/anten, dây đỏ-đen-xanh) — 86 UI-1 test | PASSED | `docs/reports/jig-reference-demo.png`, `tools/jig_reference_demo.py` |
| 2026-12-20 21:53:29 | Viết file tóm tắt chức năng hiện tại: docs/status/feature-summary.md | DONE | `docs/status/feature-summary.md` |
| 2026-12-20 21:55:42 | Gộp toàn bộ báo cáo vào 1 file duy nhất: docs/BAO-CAO.md | DONE | `docs/BAO-CAO.md` |
| 2026-12-20 22:10 | Phiên đêm: ghi giờ bắt đầu 22:08, backup commit `5d7d082` + nhánh `night-2026-12-20` | DONE | `git log`, `docs/status/night-plan.md` |
| 2026-12-20 22:11 | F-A self-audit: pytest 213 passed/85%, ruff sạch, mypy 138 file, dependency OK; hạ 4 mục thiếu test về NOT_VERIFIED; sửa 7 mâu thuẫn tài liệu | PASSED | `docs/status/self-audit.md`, `docs/status/logs/night-fa-*.log` |
| 2026-12-20 22:17 | F-B connector nối giữa chừng: domain ConnectorPair + nets.py union-find, net/JIG lần xuyên qua cặp, JSON format_version 2 (nhập được v1), dialog + lệnh undo, 14 test mới (227 tổng); thử tắt tính năng → 2 test FAIL đúng | PASSED | `tests/ui1/test_connector_pairs.py`, `docs/reports/night-fb-connector-pair.png` |
| 2026-12-20 22:23 | F-C ánh xạ cột Excel/CSV + quy ước nhãn dây cấu hình: column_mapping.py (nhận diện, xem trước 10 dòng, báo dòng lỗi), ColumnMappingDialog, LabelFormatDialog + label_format.json, nhập CSV; 13 test mới (240 tổng); tắt tính năng → 4 test FAIL đúng | PASSED | `tests/ui1/test_column_mapping.py`, `docs/reports/night-fc-column-mapping.png`, `night-fc-label-format.png` |
| 2026-12-20 22:26 | F-D luật kiểm tra VAL-004..VAL-010 (số dây trùng khác net, đầu hở, tiết diện vượt ngưỡng cấu hình, splice <2 dây, fuse không cổng ra, pin gán trùng, mass không nối); mỗi luật 1 test dương + 1 âm; 18 test mới (258 tổng); tắt VAL-007 → 2 test FAIL đúng | PASSED | `tests/ui1/test_validation_rules.py`, `docs/reports/night-fd-validation.png` |
| 2026-12-20 22:29 | F-E tự động sắp xếp xác định: layout_engine.py (nguồn/mass trái, ECU giữa, connector dưới, thứ tự barycenter), ghim vị trí nút, 1 bước Undo; 3 sơ đồ mẫu 3/8/17 nút không chồng, 2 lần chạy giống nhau; 10 test mới (268 tổng); tắt ghim → 1 test FAIL đúng | PASSED | `tests/ui1/test_auto_layout.py`, `docs/reports/night-fe-auto-layout.png` |
| 2026-12-20 22:37 | F-F nhiều sheet + khung tên + tham chiếu vùng: domain/book.py (ProjectBook, Sheet, TitleBlock), JSON format_version 3 (v1/v2 vẫn nhập được), tab sheet, khung tên trên canvas, lưới tham chiếu A/B/C + 1/2/3, CROSS_REF nhảy sang sheet khác (double-click), PDF mỗi sheet 1 trang có khung tên + thước vùng; 8 test mới (276 tổng); tắt nhảy CROSS_REF → 1 test FAIL đúng; PDF kiểm bằng pdftotext (2 trang, EES-001, revision A) | PASSED | `tests/ui1/test_sheets.py`, `docs/reports/night-ff-sheet1.png`, `night-ff-sheet2.png`, `night-ff-schematic.pdf` |
| 2026-12-20 22:40 | F-G hoàn thiện giao diện: menu Hiển thị ẩn/hiện panel, F1 help đối chiếu QAction thật, thanh trạng thái vừa 1100×750, chữ tiếng Việt OK; 6 test mới (282 tổng); tắt tính năng → 2 test FAIL đúng; 6 ảnh cửa sổ chính | PASSED | `tests/ui1/test_ui_polish.py`, `docs/reports/night-fg-*.png` |
| 2026-12-20 22:45 | Kiểm tra cuối: pytest 282 passed/82%, ruff sạch, mypy 152 file, dependency OK, `main.py --demo` chạy được; viết night-report | DONE | `docs/status/logs/night-final-*.log`, `docs/status/night-report.md` |
| 2026-12-22 23:08 | Đêm 2 T1: command line alias (M/CO/RO/MI/W/E/U/F/GR/OR/SN/AL/DI/VA/HE), Enter lặp lệnh, Esc huỷ, lịch sử Up/Down, con trỏ chữ thập, nhập toạ độ tuyệt đối/tương đối, ORTHO, nút SNAP/GRID/ORTHO trên status bar, lệnh move/copy/rotate/mirror/distribute; 34 test mới (316 tổng), coverage 86% | PASSED | `d302247`, `tests/ui1/test_command_line.py`, `docs/reports/night2-t1-command-line.png` |
| 2026-12-22 23:13 | Đêm 2 T2: object snap pin/đầu dây/trung điểm/giao điểm/tâm nút, ký hiệu vuông-tròn-tam giác-X-thoi, snap cho chọn điểm lệnh, tắt bằng SNAP/F3; 12 test mới (328 tổng), coverage 86% | PASSED | `tests/ui1/test_object_snap.py`, `docs/reports/night2-t2-snap.png` |
| 2026-12-22 23:17 | Đêm 2 T3: chọn window trái→phải (nằm trọn trong khung, viền xanh liền) và crossing phải→trái (chạm là chọn, viền xanh lá nét đứt), hộp chọn hiện khi kéo; 5 test mới (333 tổng), coverage 86% | PASSED | `tests/ui1/test_selection.py`, `docs/reports/night2-t3-selection.png` |
| 2026-12-22 23:23 | Đêm 2 T4: kéo điểm uốn dây bằng chuột (handle cam hiện khi chọn dây, cập nhật route trực tiếp, 1 bước Undo, không di chuyển thì không tạo lệnh); 4 test mới với QTest chuột thật (337 tổng), coverage 86% | PASSED | `tests/ui1/test_bend_drag.py`, `docs/reports/night2-t4-bend.png` |
| 2026-12-22 23:35 | Đêm 2 T5: bộ 34 icon SVG tự vẽ + LICENSE MIT, toolbar nhóm theo việc có icon+tooltip+phím tắt, palette 10 loại nút có icon riêng, trạng thái khoá (padlock, không di chuyển/xoá được, Ctrl+L, lưu vào JSON) và trạng thái lỗi (viền/nét đỏ sau kiểm tra); 13 test mới (350 tổng), coverage 86%; sửa endpoint_label không crash với pin hỏng | PASSED | `4957532`, `tests/ui1/test_icons_states.py`, `docs/reports/night2-t5-icons.png` |
| 2026-12-22 23:44 | Đêm 2 T6: theme sáng/tối (QSS + palette canvas + icon đổi màu theo theme), dock nhớ bố cục qua QSettings (geometry/state/visibility), khôi phục bố cục mặc định, render đúng ở 100/125/150%; 12 test mới (362 tổng), coverage 86% | PASSED | `tests/ui1/test_theme_layout.py`, `docs/reports/night2-t6-dark.png` |
| 2026-12-22 23:56 | Đêm 2 T7: tab Schematic/Topology trên cùng dữ liệu (topology: hộp nút + số nhánh + chiều dài mm), phân biệt điểm nối (chấm đặc) và dây cắt nhau (khe hở), nhãn dây không chồng (đã kiểm feature-off: tắt tính năng thì test FAIL); 11 test mới (373 tổng), coverage 86% | PASSED | `tests/ui1/test_topology_junctions.py`, `docs/reports/night2-t7-topology.png` |
| 2026-12-23 00:04 | Đêm 2 T8: khung bản vẽ A3/A4 có vùng A–E/1–3, khung tên góc phải-dưới (co theo khổ giấy), khổ giấy lưu theo từng sheet trong JSON (v1/v2/v3 vẫn mở được); 10 test mới (383 tổng), coverage 86% | PASSED | `tests/ui1/test_page_frame.py`, `docs/reports/night2-t8-frame-a4.png` |
| 2026-12-23 00:12 | Đêm 2 T9: thêm rule VAL-011 trùng tên thiết bị (ERROR), VAL-012 ngắn mạch nguồn–mass (ERROR); tự đánh số tên nút khi thả (ECU-1, ECU-2); click panel lỗi nhảy tới đối tượng; 9 test mới (392 tổng), coverage 86% | PASSED | `tests/ui1/test_validation_new_rules.py` |
| 2026-12-23 00:30 | Đêm 2 T10: layer bật/tắt/khoá (dock Layer với checkbox Hiện/Khoá), gán nút đang chọn sang layer (undoable), khoá layer chặn di chuyển/xoá mà không ghi đè cờ khoá nút, layer lưu trong JSON; 15 test mới (407 tổng), coverage 87%, feature-off đã kiểm | PASSED | `tests/ui1/test_layers.py`, `docs/reports/night2-t10-layers.png` |
| 2026-12-23 00:22 | Đêm 2 T11: test E2E kịch bản người dùng thật (thả nút→nối dây→sửa thuộc tính→lưu→mở lại→undo/redo→kiểm tra); sửa 2 lỗi thật: khung tên/khung bản vẽ chặn click vào pin (giờ là trang trí, _pin_at bỏ qua), thêm zoom_in/zoom_out; 7 test mới (414 tổng), coverage 87% | PASSED | `tests/ui1/test_e2e_session.py` |
| 2026-12-23 00:26 | Đêm 2 T12: test edge case thao tác thật — undo xoá nút phục hồi dây, copy/paste nhóm giữ dây nội bộ trên bản sao, lệnh không chọn báo lỗi, đổi tên trùng bị bắt, điểm uốn giữ khi di chuyển nút, tên nhân đôi duy nhất, zoom tới vùng chọn; 9 test mới (423 tổng), coverage 87% | PASSED | `tests/ui1/test_edge_cases.py` |
| 2026-12-23 00:34 | Đêm 2 T13: kéo tay đoạn dây (click chọn rồi kéo thân dây để chỉnh điểm uốn, 1 bước Undo), ảnh trạng thái lệnh MOVE (prompt + crosshair + snap); 3 test mới (426 tổng), coverage 87% | PASSED | `tests/ui1/test_segment_drag.py`, `docs/reports/night2-t13-move.png` |
| 2026-12-23 00:52 | Đêm 2 T14: cây dự án ở panel trái (sheet → nút kèm icon loại, click chọn nút trên canvas), splitter dọc palette/cây, palette đủ 10 loại nút; 6 test mới (432 tổng), coverage 87% | PASSED | `tests/ui1/test_project_tree.py`, `docs/reports/night2-after-main.png` |
| 2026-12-23 00:58 | Đêm 2 T15: test thao tác chuột/phím thật — kéo chọn window/crossing, ORTHO ràng buộc điểm chọn, lịch sử lệnh Up/Down, Enter lặp lệnh, Esc huỷ; 6 test mới (438 tổng), coverage 87% | PASSED | `tests/ui1/test_real_interactions.py` |
| 2026-12-23 01:05 | Đêm 2 T16: trạng thái hover cho nút (viền xanh nhạt, khác rõ với thường/chọn/khoá/lỗi); 5 test mới (443 tổng), coverage 87% | PASSED | `tests/ui1/test_hover_state.py` |
| 2026-12-23 01:12 | Đêm 2 T17: test đường thả nút từ palette (QDropEvent thật), chặn loại nút lạ (trước đây crash KeyError), dữ liệu tách biệt giữa các sheet, MOVE/ROTATE bằng click chuột thật; ROTATE kết thúc đúng sau khi áp dụng; 5 test mới (448 tổng), coverage 87% | PASSED | `tests/ui1/test_drop_and_sheets.py` |
| 2026-12-23 01:20 | Đêm 2 T18: tab Topology tự fit đồ thị khi hiện/làm mới, ảnh topology theme tối; 448 test, coverage 87% | PASSED | `docs/reports/night2-t18-topology-dark.png` |
| 2026-12-23 01:30 | Đêm 2 T19: test phím tắt thật — Ctrl+Z/Y, Ctrl+C/V, Ctrl+D, Delete, F3/F7/F8; 7 test mới (455 tổng), coverage 87% | PASSED | `tests/ui1/test_keyboard_shortcuts.py` |
| 2026-12-23 01:40 | Đêm 2 T20: sửa lỗi undo — xoá nút có connector pair giờ phục hồi pair khi Undo (DeleteSelectionCommand mang theo pairs); 3 test hồi quy (458 tổng), coverage 87% | PASSED | `tests/ui1/test_delete_pair_undo.py` |
| 2026-12-23 01:50 | Đêm 2 T20b: undo xoá dây phục hồi cả điểm uốn; 1 test hồi quy thêm (459 tổng), coverage 88% | PASSED | `tests/ui1/test_delete_pair_undo.py` |
| 2026-12-23 02:00 | Đêm 2 T21: mở/lưu file lỗi (thiếu file, JSON hỏng, version lạ, đường dẫn lưu sai) báo trên status bar thay vì crash; 5 test mới (464 tổng), coverage 88% | PASSED | `tests/ui1/test_file_robustness.py` |
| 2026-12-23 02:10 | Đêm 2 T22: dialog sửa khung tên (tên sheet, tên bản vẽ, số bản vẽ, phiên bản, người vẽ, ngày), menu Sơ đồ → Thông tin khung tên, canvas + tab sheet cập nhật theo; 5 test mới (469 tổng), coverage 87% | PASSED | `tests/ui1/test_title_block_dialog.py` |
| 2026-12-23 02:25 | Đêm 2 T24: giới hạn zoom 0.05x–50x (lăn chuột và nút dùng chung _apply_zoom); 4 test mới (473 tổng), coverage 88% | PASSED | `tests/ui1/test_zoom_limits.py` |
| 2026-12-23 02:35 | Đêm 2 T25: tối ưu bảng pin dùng index endpoint→wire (O(pins+wires)), chặn updates/signals khi fill; 473 test, coverage 88%; giới hạn đã biết: 500 nút thả liên tiếp vẫn O(n²) do rebuild bảng (ghi báo cáo) | PASSED | `src/msees/ui1/ui/panels.py` |
| 2026-12-23 03:10 | Bảng dữ liệu thành dock đáy pop up/kéo về/đóng được (Movable+Floatable+Closable), thanh Lệnh thành dock cố định dưới cùng (NoDockWidgetFeatures, ẩn title bar), menu Hiển thị dùng toggleViewAction đồng bộ nút X, nhớ visibility qua dock_tables_visible + layout_version (state cũ không đè bố cục mới), vùng vẽ rộng hơn (splitter 190/600/260), dung sai bắt điểm dây WIRE_HIT_MM=2.5mm cho dây mảnh ở zoom nhỏ; 8 test mới (480 tổng), feature-off đã kiểm | PASSED | `tests/ui1/test_dock_layout.py`, `docs/reports/dock-tables.png` |
