# MS EES — BÁO CÁO TỔNG HỢP (file duy nhất)

| Trường | Giá trị |
|---|---|
| Ngày cập nhật | 2026-12-20 21:55 (UTC+7) |
| Dự án | MS Electrical Engineering Studio (MS EES) — desktop Engineering CAD |
| Phạm vi báo cáo | Toàn bộ: M00–M25 (nền tảng) + UI-1 (topology/schematic editor) + JIG + DB + DXF/Excel |
| Trạng thái kiểm thử | **213 test PASSED · coverage 85% · mypy 138 file sạch · ruff sạch · dependency rules OK** |
| Máy | VF-SANGNM5-L · Windows 11 Pro 26200 · Python 3.12.3 |

---

## 1. Tổng quan

MS EES là nền tảng thiết kế điện desktop (Automotive harness trước, tủ điện công nghiệp sau), Python 3.12 + PyQt6, Engineering DB là nguồn dữ liệu gốc. Hiện tại dự án có hai phần:

1. **Nền tảng M00–M25** — đã thực thi M00–M24 (schema, connectivity, wire, drawing, export, automotive, industrial, revision), M25 PARTIAL; 3 mục NOT_STARTED có lý do (DWG spike, machine adapters, STEP/IGES do proxy chặn OCC).
2. **UI-1 prototype** — trình soạn sơ đồ topology kéo thả hoàn chỉnh (10 loại nút, nối dây, JIG, nhập/xuất DXF/Excel/DB/PDF/Netlist/BOM), làm theo 5 mockup người dùng gửi.

---

## 2. Chức năng UI-1 (phần đang dùng hằng ngày)

### 2.1 Khởi động

```bash
.venv\Scripts\python.exe main.py            # editor trống
.venv\Scripts\python.exe main.py --demo     # editor với dữ liệu mẫu
```

### 2.2 Biên tập

| Chức năng | Ghi chú |
|---|---|
| Thư viện 10 loại nút | ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF, BREAKOUT, LOAD, BATTERY, GROUND |
| Kéo thả | Tự tìm chỗ trống (không chồng), snap lưới 5mm |
| Nối dây | Wire mode: click pin → click pin **hoặc** kéo pin → pin (preview nét đứt) |
| Di chuyển / xoá / nhân đôi | Kéo nút (dây đi theo, kết nối không đổi), Delete, Ctrl+D |
| Copy / Paste | Ctrl+C / Ctrl+V — nút + dây giữa chúng, UUID mới |
| Undo / Redo | QUndoStack cho mọi thao tác |
| Panel thuộc tính | Số đoạn, tiết diện, màu, loại dây, điểm uốn, tên nút |
| Bảng pin 7 cột | Connector, Pin, Tín hiệu, Dây, Màu, Loại dây, Dài (mm) |
| Đánh số dây tự động | `912/1, 912/2...` kiểu EPLAN |
| Tìm nút / Tìm & thay thế tín hiệu | Toolbar / menu Sơ đồ |

### 2.3 Hiển thị & điều hướng

| Chức năng | Ghi chú |
|---|---|
| Màu dây theo thuộc tính | B/BK=đen, R=đỏ, W=trắng, G=xanh lá, Y=vàng, BL=xanh dương, BR=nâu, GR=xám, O=cam, P=tím |
| Nhãn dây | `<số đoạn>_<tiết diện> <màu> <loại dây>` — một hàm duy nhất |
| Ký hiệu | Battery (+), Ground (⏚), badge rating đỏ cho Fuse (3A/1A) |
| Pan | Space + kéo trái (chuẩn CAD), kéo nền, chuột giữa |
| Chọn khung | Ctrl + kéo |
| Zoom | Lăn chuột, Fit, Zoom chọn, hiển thị % |
| Status bar | Toạ độ mm, thống kê (nút · dây · mm), zoom % |

### 2.4 Kiểm tra dữ liệu (F5)

| Mã | Mức | Nội dung |
|---|---|---|
| VAL-001 | ERROR | Trùng kết nối giữa hai endpoint |
| VAL-002 | WARNING | Pin chưa nối |
| VAL-003 | WARNING | Dây thiếu số dây |

### 2.5 JIG mode

- Dialog **"Chọn ECU cho JIG"**: checkbox ECU, bảng xử lý net nối ngoài (Cổng breakout / Thêm tải giả / Thiết bị mô phỏng), ghi chú nguồn KL30/KL15/ACC/KL31, cảnh báo pin gán trùng.
- Dẫn xuất JIG: giữ ECU chọn + FUSE/MASS/SPLICE; net ra ngoài → node **BREAKOUT** tự động.
- Cửa sổ **JIG layout**: header (tên | ngày | kiểm tra), toolbar (Tạo layout / Chọn ECU / Kiểm tra lại / Xuất JIG), legend Nguồn/Tín hiệu/CAN/LIN/Tải giả.
- Demo tham chiếu: `tools/jig_reference_demo.py` — tái tạo sơ đồ SGC/MHU/USB/ETH/SVM/anten với dây đỏ-đen-xanh.

### 2.6 Nhập / Xuất

| Định dạng | Nhập | Xuất | Ghi chú |
|---|---|---|---|
| JSON project | ✓ | ✓ | format_version 1, tách engineering/layout |
| DXF | ✓ | ✓ | Layer NODES/WIRES/TEXT, mm; nhập snap pin gần nhất (15mm), entity khác báo unsupported |
| Excel | ✓ | ✓ | Sheet Pins + Wires; nhập resolve nhãn `Nút.Pin` |
| CSV | — | ✓ | Danh sách dây UTF-8 BOM |
| Netlist JSON | — | ✓ | Gộp dây chung endpoint thành net (union-find) |
| BOM XLSX | — | ✓ | 3 sheet: Connectors, Wires, Summary |
| PDF | — | ✓ | Sơ đồ + khung tên, font tiếng Việt |
| PNG | — | ✓ | Ảnh toàn sơ đồ |
| SQLite DB | ✓ | ✓ | SQLAlchemy, Base riêng `ui1_*`, UUID keys |

### 2.7 Quản lý dự án và tệp

- **FileRegistry:** mọi nhập/xuất tự ghi record (tên, vai trò, định dạng, bản, trạng thái NOT_VERIFIED, thời điểm, nguồn).
- **FilesWindow:** danh sách dự án, bộ lọc, bảng tệp, ghi chú bằng chứng.
- **NewProjectDialog:** loại dự án (Harness/Tủ điện/JIG), tên, nguồn dữ liệu, layout Tự động/Thủ công.

### 2.8 Template mẫu (`tools/templates/`)

| File | Nội dung |
|---|---|
| `pins_wires_template.xlsx` | 2 sheet Pins (12 dòng mẫu) + Wires (3 dây mẫu) |
| `schematic_template.dxf` | 3 nút + 2 dây, layer chuẩn, mm |
| `README.md` | Hướng dẫn dùng |

### 2.9 Phím tắt

| Phím | Chức năng |
|---|---|
| Space + kéo trái | Pan (chuẩn CAD) |
| Ctrl + kéo | Chọn khung |
| Ctrl+C / Ctrl+V | Sao chép / Dán |
| Ctrl+D | Nhân đôi |
| Delete | Xoá |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| F5 | Kiểm tra dữ liệu |
| F1 | Trợ giúp |
| Ctrl+S / Ctrl+O | Lưu / Mở JSON |

---

## 3. Nền tảng M00–M25 (tóm tắt)

| Phase | Nội dung | Trạng thái |
|---|---|---|
| M00 | Repo & environment baseline | PARTIAL (máy sạch, CI remote NOT_VERIFIED) |
| M01 | Software architecture (contract catalog, dependency checker) | PARTIAL (chờ review) |
| M02 | Project & DB engine (SQLite, Alembic, backup/recovery) | PASSED |
| M03 | Device model (Device/Connector/Pin/Endpoint) | PASSED |
| M04 | Connectivity engine (NetX graph, splice, RS-CORE) | PASSED |
| M05 | Wire engine (912/5, FLRY-A, RS-WIRE) | PASSED |
| M06–M08 | 2D CAD, symbol, editing, routing, undo/redo | PASSED |
| M09.1–M09.4 | Data exchange, DXF/SVG/PDF export, Export Engine | PASSED (DXF L2) |
| M09.5 | DWG spike | NOT_STARTED (ADR-010 DEFERRED) |
| M10–M18 | Automotive: ECU, power, network, harness, manufacturing | PASSED |
| M19 | Machine adapters | NOT_STARTED (OD-006 open) |
| M20–M23.1, M23.3 | Industrial: schematic, PLC, cabinet 2D/3D, manufacturing | PASSED |
| M23.2 | STEP/IGES | NOT_VERIFIED (OCC bị proxy chặn) |
| M24 | Revision & integration | PASSED |
| M25 | QA & release | PARTIAL (installer probe PASSED, GUI build chưa) |

**Spike đã chạy:** SPK-001 (VTK+Qt PASSED), SPK-006 (packaging probe PASSED, exe 8MB), SPK-009 (schematic perf PASSED, 2000 symbol/952ms).

**CR-001:** PROPOSED — chờ người dùng duyệt (chỉ thị 2026-12-20 22:08); mở rộng phạm vi (Schematic Editor, JIG, File Registry, DXF/Excel import); sub-phase đã triển khai trong UI-1.

---

## 4. Kiến trúc UI-1

```text
src/msees/ui1/
├── constants.py     # mọi hằng số (lưới, snap, màu, kích thước)
├── domain/          # KHÔNG import PyQt — model UUID, label, layout, jig, validation, files
├── scene/           # KHÔNG import PyQt — geometry (chống chồng), routes (orthogonal), colors
├── commands/        # 10 QUndoCommand
├── io/              # project_io, dxf_io, excel_io, db_io, netlist_io, bom_io, pdf_io
└── ui/              # window, canvas, items, panels, jig_dialog, jig_window, files_window,
                     # new_project_dialog, find_replace_dialog
```

Ranh giới kiểm tra tự động: `tools/check_dependencies.py` (R1–R4, 0 vi phạm).

---

## 5. Hẹn lịch đêm

| Hạng mục | Giá trị |
|---|---|
| Task Scheduler | `MSEES-Nightly` — mỗi 30 phút, 21:45 → 06:15 |
| Nội dung | ruff check + ruff format + mypy + dependency rules + pytest |
| Log | `docs/status/logs/nightly/nightly.log` |
| Gỡ task | `Unregister-ScheduledTask -TaskName "MSEES-Nightly"` |

---

## 6. Tồn đọng (đã remark)

| # | Hạng mục | Trạng thái | Cần gì |
|---|---|---|---|
| P-13 | STEP/IGES export | NOT_VERIFIED | OCC wheel bị proxy chặn — cần mirror nội bộ |
| P-14 | DXF L3/L4 trên AutoCAD | NOT_VERIFIED | AutoCAD chưa tải được trên máy này |
| P-12 | M19 Machine adapters | NOT_STARTED | Máy đích + định dạng (OD-006) |
| P-15 | GUI installer + soak | NOT_VERIFIED | Build GUI full-stack + máy sạch |
| — | Nhập PDF | Chưa làm | PDF không có text layer — cần OCR (kém tin cậy) |
| — | 3D | Chưa làm | OCC chờ mirror (VTK đã PASSED spike) |
| P-04 | FEG-0 mục 2–6 | UNCONFIRMED | Người dùng xác nhận (OD-010/011/016, vai trò, fixture, DoD) |

---

## 7. Bằng chứng chính

| Hạng mục | Đường dẫn |
|---|---|
| Ảnh 5 màn hình mockup | `docs/reports/ui1-screen-*.png` |
| Ảnh JIG tham chiếu | `docs/reports/jig-reference-demo.png` |
| Log chất lượng cuối | `docs/status/logs/*-final-quality.log` |
| Log chạy đêm | `docs/status/logs/nightly/nightly.log` |
| Gói giao nhận | `docs/reports/ui1-package.zip` (52 file) |
| Nhật ký quyết định | `docs/status/decision-log.md` (D-001..D-056) |
| Nhật ký tiến độ | `docs/status/progress.md` |
| Báo cáo UI-1 chi tiết | `docs/status/ui1-report.md` |
| Báo cáo phase M00–M25 | `docs/reports/M*-phase-report.md` |
| Báo cáo spike | `docs/spikes/spk-*-report.md` |
| CR-001 | `docs/cr/CR-001.md` |

---

## 8. Kết luận

- **Đã có:** editor topology kéo thả hoàn chỉnh với JIG, DB, DXF/Excel/PDF/Netlist/BOM, validation, undo/redo, template mẫu, hẹn lịch kiểm tra đêm.
- **Chất lượng:** 213 test PASSED, coverage 85%, mypy strict sạch, dependency rules 0 vi phạm.
- **Chờ người dùng:** duyệt giao diện; cung cấp OCC mirror + AutoCAD + máy đích để đóng các mục NOT_VERIFIED; xác nhận FEG-0.

**Chưa làm nhập PDF, 3D. Chờ người dùng duyệt giao diện.**
