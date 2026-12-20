# MS EES — Tóm tắt chức năng hiện tại

| Trường | Giá trị |
|---|---|
| Ngày cập nhật | 2026-12-20 21:53 (UTC+7) |
| Phạm vi | Prototype UI-1 (topology/schematic editor) + JIG + DB + DXF/Excel |
| Trạng thái kiểm thử | **213 test PASSED · coverage 85% · mypy 138 file sạch · ruff sạch · dependency rules OK** |
| Căn cứ | `docs/status/ui1-report.md`, `docs/status/decision-log.md` (D-044..D-056) |

## 1. Khởi động

```bash
.venv\Scripts\python.exe main.py            # editor trống
.venv\Scripts\python.exe main.py --demo     # editor với dữ liệu mẫu
.venv\Scripts\python.exe main.py --demo --screenshot out.png
```

## 2. Editor — biên tập

| Chức năng | Ghi chú |
|---|---|
| Thư viện 10 loại nút | ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF, BREAKOUT, LOAD, BATTERY, GROUND |
| Kéo thả từ palette | Tự tìm chỗ trống gần nhất (không chồng), snap lưới 5mm |
| Nối dây | Wire mode: click pin → click pin **hoặc** kéo pin → pin (có preview nét đứt) |
| Di chuyển / xoá / nhân đôi | Kéo nút (dây đi theo, kết nối không đổi), Delete, Ctrl+D |
| Copy / Paste | Ctrl+C / Ctrl+V — nút + dây giữa chúng, UUID mới |
| Undo / Redo | QUndoStack cho mọi thao tác (thả, kéo, nối, xoá, sửa thuộc tính) |
| Panel thuộc tính | Sửa số đoạn, tiết diện, màu, loại dây, điểm uốn, tên nút |
| Bảng pin (7 cột) | Connector, Pin, Tín hiệu, Dây, Màu, Loại dây, Dài (mm) — đồng bộ chọn với canvas |
| Bảng dây | Nhãn, Từ, Tới, Dài (mm) |
| Tìm nút | Ô tìm kiếm trên toolbar |
| Tìm & thay thế tín hiệu | Menu Sơ đồ |
| Đánh số dây tự động | `912/1, 912/2...` (kiểu EPLAN), bỏ qua dây đã có số |

## 3. Editor — hiển thị & điều hướng

| Chức năng | Ghi chú |
|---|---|
| Màu dây theo thuộc tính | B/BK=đen, R=đỏ, W=trắng, G=xanh lá, Y=vàng, BL=xanh dương, BR=nâu, GR=xám, O=cam, P=tím |
| Nhãn dây tự dựng | `<số đoạn>_<tiết diện> <màu> <loại dây>` — một hàm duy nhất (`format_wire_label`) |
| Ký hiệu đặc biệt | Battery (+), Ground (⏚), badge rating đỏ cho Fuse (3A/1A...) |
| Hover | Pin phóng to, dây phóng to nét |
| Lưới mm | Bật/tắt (nút Lưới) |
| Pan | Space + kéo trái (chuẩn CAD), kéo nền trái, chuột giữa |
| Chọn khung | Ctrl + kéo |
| Zoom | Lăn chuột, Fit, Zoom chọn; hiển thị % trên status bar |
| Status bar | Toạ độ mm, thống kê (nút · dây · mm), zoom % |

## 4. Kiểm tra dữ liệu (Validation)

| Mã | Mức | Nội dung |
|---|---|---|
| VAL-001 | ERROR | Trùng kết nối giữa hai endpoint |
| VAL-002 | WARNING | Pin chưa nối |
| VAL-003 | WARNING | Dây thiếu số dây |

Tab "Kiểm tra" — click dòng nhảy tới đối tượng. Phím tắt **F5**.

## 5. JIG mode (CR-001 R4)

| Chức năng | Ghi chú |
|---|---|
| Dialog "Chọn ECU cho JIG" | Checkbox ECU, bảng xử lý net nối ngoài (Cổng breakout / Thêm tải giả / Thiết bị mô phỏng), ghi chú nguồn KL30/KL15/ACC/KL31, cảnh báo pin gán trùng |
| Dẫn xuất JIG | Giữ ECU chọn + FUSE/MASS/SPLICE; net ra ngoài → node **BREAKOUT** tự động |
| Cửa sổ JIG layout | Header (tên \| ngày \| kiểm tra), toolbar (Tạo layout / Chọn ECU / Kiểm tra lại / Xuất JIG), legend Nguồn/Tín hiệu/CAN/LIN/Tải giả |
| Demo tham chiếu | `tools/jig_reference_demo.py` — tái tạo sơ đồ SGC/MHU/USB/ETH/SVM/anten với dây đỏ-đen-xanh |

## 6. Nhập / Xuất

| Định dạng | Nhập | Xuất | Ghi chú |
|---|---|---|---|
| **JSON project** | ✓ | ✓ | `format_version 1`, tách engineering/layout |
| **DXF** | ✓ | ✓ | Layer NODES/WIRES/TEXT, INSUNITS mm; nhập snap endpoint vào pin gần nhất (15mm), entity khác báo unsupported |
| **Excel** | ✓ | ✓ | Sheet Pins + Wires; nhập resolve nhãn `Nút.Pin` |
| **CSV** | — | ✓ | Danh sách dây UTF-8 BOM (mở Excel) |
| **Netlist JSON** | — | ✓ | Gộp dây chung endpoint thành net (union-find, kiểu KiCad) |
| **BOM XLSX** | — | ✓ | 3 sheet: Connectors, Wires, Summary |
| **PDF** | — | ✓ | Sơ đồ + khung tên, font tiếng Việt |
| **PNG** | — | ✓ | Ảnh toàn sơ đồ |
| **SQLite DB** | ✓ | ✓ | SQLAlchemy, Base riêng `ui1_*`, UUID keys |

Menu **Dữ liệu** chứa toàn bộ nhập/xuất; nút **Nhập/Xuất** trên toolbar.

## 7. Template mẫu (`tools/templates/`)

| File | Nội dung |
|---|---|
| `pins_wires_template.xlsx` | 2 sheet Pins (12 dòng mẫu) + Wires (3 dây mẫu) |
| `schematic_template.dxf` | 3 nút + 2 dây, layer chuẩn, mm |
| `README.md` | Hướng dẫn dùng |

Sinh lại: `tools/make_templates.py` · Kiểm chứng: `tools/verify_templates.py`.

## 8. Quản lý dự án và tệp (CR-001 R5)

- **FileRegistry:** mọi nhập/xuất tự ghi record (tên, vai trò, định dạng, bản, trạng thái `NOT_VERIFIED`, thời điểm, nguồn).
- **FilesWindow:** danh sách dự án, bộ lọc (Dữ liệu nhập/xuất/Sơ đồ), bảng tệp, ghi chú bằng chứng.
- **NewProjectDialog:** loại dự án (Harness/Tủ điện/JIG), tên, nguồn dữ liệu, layout Tự động/Thủ công.

## 9. Kiến trúc UI-1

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

Ranh giới được kiểm tra tự động (`tools/check_dependencies.py`, quy tắc R1–R4, 0 vi phạm).

## 10. Hẹn lịch đêm

| Hạng mục | Giá trị |
|---|---|
| Task Scheduler | `MSEES-Nightly` — mỗi 30 phút, 21:45 → 06:15 |
| Nội dung | ruff check + ruff format + mypy + dependency rules + pytest |
| Log | `docs/status/logs/nightly/nightly.log` |
| Gỡ task | `Unregister-ScheduledTask -TaskName "MSEES-Nightly"` |

## 11. Phím tắt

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

## 12. Tồn đọng (đã remark)

| # | Hạng mục | Trạng thái | Cần gì |
|---|---|---|---|
| P-13 | STEP/IGES export | NOT_VERIFIED | OCC wheel bị proxy chặn — cần mirror nội bộ |
| P-14 | DXF L3/L4 trên AutoCAD | NOT_VERIFIED | AutoCAD chưa tải được trên máy này |
| P-12 | M19 Machine adapters | NOT_STARTED | Máy đích + định dạng (OD-006) |
| P-15 | GUI installer + soak | NOT_VERIFIED | Build GUI full-stack + máy sạch |
| — | Nhập PDF | Chưa làm | PDF không có text layer — cần OCR (kém tin cậy) |
| — | 3D | Chưa làm | OCC/VTK — VTK đã PASSED spike, OCC chờ mirror |

## 13. Bằng chứng chính

| Hạng mục | Đường dẫn |
|---|---|
| Báo cáo UI-1 | `docs/status/ui1-report.md` |
| Ảnh 5 màn hình mockup | `docs/reports/ui1-screen-*.png` |
| Ảnh JIG tham chiếu | `docs/reports/jig-reference-demo.png` |
| Log chất lượng | `docs/status/logs/*-final-quality.log` |
| Gói giao nhận | `docs/reports/ui1-package.zip` (52 file) |
| Nhật ký quyết định | `docs/status/decision-log.md` (D-001..D-056) |
