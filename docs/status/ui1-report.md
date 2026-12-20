# UI-1 Report — Topology / Schematic Editor (PyQt6)

| Trường | Giá trị |
|---|---|
| Ngày | 2026-12-20 |
| Bắt đầu | 20:36 (UTC+7) |
| Kết thúc | 20:42 (UTC+7) — bổ sung tính năng chuyên nghiệp 20:52 |
| Căn cứ | Master Prompt UI-1 v1.0 + yêu cầu "tự đề xuất và improve" |
| Trạng thái | Prototype giao diện — ngoài M00–M25, chưa có CR (D-044) |

## 1. Kết luận

**UI-1 `COMPLETE`** — toàn bộ F1–F10 và A1–A9 đạt, **86 test UI-1 PASSED** (tổng suite 213 PASSED, coverage 85%), ảnh xác minh `docs/reports/ui1-demo.png`. (Cập nhật 2026-12-20 22:25 theo self-audit F-A.)

## 1b. Tính năng chuyên nghiệp bổ sung (D-047, D-048)

| Tính năng | Trạng thái | Bằng chứng |
|---|---|---|
| Màu dây theo thuộc tính (B/BK/R/W/G/Y/BL/BR/GR/O/P) | PASSED | `test_wire_item_colour_follows_attribute`, ảnh |
| Hover pin phóng to (feedback wire mode) | NOT_VERIFIED | chỉ code + ảnh, không có test (self-audit F-A) |
| Space-pan (chuẩn CAD: giữ Space + kéo trái) | PASSED | `test_space_pan` |
| Copy/Paste nút + dây (UUID mới, undoable) | PASSED | `test_copy_paste_nodes_and_wires` |
| Zoom to selection | PASSED | `test_zoom_to_selection` |
| Grid toggle (bật/tắt lưới) | PASSED | `test_grid_toggle` |
| Validation panel: VAL-001 trùng kết nối (ERROR), VAL-002 pin chưa nối (WARNING) | PASSED | `test_validation_duplicate_connection`, `test_validation_unconnected_pins`, `test_validation_panel_fills` |
| Căn chỉnh trái/trên (undoable) | PASSED | `test_align_left`, `test_align_top` |
| Auto-layout 4 cột (undoable) | PASSED | `test_auto_layout` |
| Export PNG toàn sơ đồ | PASSED | `test_export_png` |
| Pan bằng chuột trái kéo nền (Ctrl+kéo = chọn khung) | PASSED | `test_pan_with_left_drag_on_empty_space` |
| **Độ dài dây + thống kê status bar** (nút · dây · mm) | PASSED | `test_wire_length_orthogonal`, `test_stats_label_updates` |
| **Menu chuột phải** (sao chép/dán/nhân đôi/xoá/zoom/kiểm tra) | PASSED | `test_context_menu_build` |
| **Kéo dây pin→pin có preview nét đứt** (giữ cả click-click) | PASSED | `test_drag_wire_pin_to_pin` |
| **Tìm nút** theo tên | PASSED | `test_find_node`, `test_find_node_not_found` |
| **Xuất CSV** danh sách dây (UTF-8 BOM cho Excel) | PASSED | `test_export_csv` |
| **Trợ giúp phím tắt (F1)** | NOT_VERIFIED | chỉ code, không có test (self-audit F-A) |
| **Hiển thị zoom %** trên status bar | PASSED | `test_zoom_label_updates` |
| **Hover dây** phóng to nét | NOT_VERIFIED | chỉ code, không có test (self-audit F-A) |
| **Cột "Dài (mm)"** trong bảng dây | PASSED | `test_wire_table_length_column` |
| **Xuất DXF** (ezdxf, layer NODES/WIRES/TEXT, INSUNITS mm, audit L2 sạch) | PASSED | `test_dxf_export_l2`, `test_dxf_export_entity_counts` |
| **Nhập DXF** (snap endpoint vào pin gần nhất, entity khác báo unsupported, undoable) | PASSED | `test_dxf_roundtrip_recreates_wire`, `test_dxf_import_reports_unsupported` |
| **Xuất Excel** (2 sheet Pins + Wires, đủ cột kỹ thuật + độ dài) | PASSED | `test_excel_export_sheets` |
| **Nhập Excel** (resolve "Node.Pin", rebuild project + layout) | PASSED | `test_excel_roundtrip`, `test_window_import_excel_replaces_project` |
| **Menu DXF/Excel trên toolbar** (Xuất/Nhập DXF, Xuất/Nhập Excel) | NOT_VERIFIED | chỉ code + ảnh, không có test riêng (self-audit F-A); nhập/xuất DXF/Excel có test riêng |
| **Template mẫu Excel/DXF** (`tools/templates/`: pins_wires_template.xlsx, schematic_template.dxf, README) | PASSED | `test_templates.py`, `templates-verify.log` |

## 1c. Làm lại giao diện theo 5 mockup (D-052, D-053)

| Màn hình mockup | Triển khai | Bằng chứng |
|---|---|---|
| **Tạo dự án mới** | `NewProjectDialog` — loại dự án (Harness/Tủ điện/JIG), tên, nguồn dữ liệu, bảng ECU mẫu, layout Tự động/Thủ công | `ui1-screen-newproject.png`, `test_new_project_dialog_settings` |
| **Chọn ECU cho JIG** | `JigDialog` — ECU checkboxes, bảng xử lý net nối ngoài (combo Cổng breakout/Tải giả/Mô phỏng), ghi chú nguồn, cảnh báo pin trùng | `ui1-screen-jigdialog.png`, `test_jig_dialog_*` |
| **JIG layout** | `JigWindow` — header (tên | ngày | kiểm tra), toolbar (Tạo layout/Chọn ECU/Kiểm tra lại/Xuất JIG), legend, 2 ghi chú, breakout tự động | `ui1-screen-jig.png`, `test_jig_window_*` |
| **Editor** | Menu bar (MS EES | project | Sơ đồ | Dữ liệu | Kiểm tra | Cài đặt), toolbar gọn (Nhập/Xuất, Lưu, Xuất DXF), bảng pin 7 cột (Connector/Pin/Tín hiệu/Dây/Màu/Loại dây/Dài), thư viện 8 loại (+BREAKOUT, LOAD) | `ui1-screen-editor.png`, `test_editor_menu_bar`, `test_editor_pin_table_columns` |
| **Quản lý dự án và tệp** | `FilesWindow` + `FileRegistry` — danh sách dự án, bộ lọc, bảng tệp (Tệp/Vai trò/Định dạng/Bản/Trạng thái), ghi chú bằng chứng; mọi nhập/xuất tự ghi record | `ui1-screen-files.png`, `test_file_registry_filters`, `test_files_window_table` |

**JIG + DB hoàn tất:** `derive_jig` (giữ ECU + FUSE/MASS/SPLICE, breakout cho net ra ngoài, cảnh báo pin trùng), `db_io` (SQLite + SQLAlchemy, Base riêng `ui1_*`), menu Nhập/Xuất có Lưu DB/Mở DB.

**Sửa kiến trúc:** `LayoutModel` chuyển vào `domain/layout.py` (scene re-export) để phá vỡ import cycle `domain -> scene -> domain` mà dependency checker phát hiện (D-053).

## 2. Bảng F1–F10 và A1–A9

### Tính năng

| # | Tính năng | Trạng thái | Bằng chứng |
|---|---|---|---|
| F1 | Nút có pin, tự giãn theo nhãn/số pin | **PASSED** | `test_node_size_fits_longest_text`, `test_node_height_grows_with_pins`, ảnh |
| F2 | Wire mode pin→pin, dây orthogonal, đi theo nút | **PASSED** | `test_wire_mode_creates_wire`, `test_move_keeps_connections`, ảnh |
| F3 | Nhãn dây từ một hàm (`format_wire_label`) | **PASSED** | `test_wire_label_convention` (`912/5_0.35 B FLRY-A`), `test_edit_property_updates_label` |
| F4 | Chọn/kéo/xoá/nhân đôi + panel thuộc tính | **PASSED** | `test_duplicate_selection`, `test_undo_redo_chain`, panel trong ảnh |
| F5 | Bảng pin/dây + đồng bộ chọn hai chiều | **PASSED** | `test_table_selection_sync` |
| F6 | Lưới, snap, zoom, pan, fit, toạ độ mm | **PASSED** | `test_zoom_fit_coords`, `test_pan_with_middle_button`, ảnh |
| F7 | Thả không chồng (tìm chỗ trống gần nhất) | **PASSED** | `test_drop_six_nodes_no_overlap`, `test_find_free_position_six_nodes_same_point` |
| F8 | Undo/Redo mọi thao tác (QUndoStack) | **PASSED** | `test_undo_redo_chain` (thả, nối, kéo, sửa, xoá) |
| F9 | Lưu/mở JSON có format_version | **PASSED** | `test_save_load_roundtrip`, `test_save_open_roundtrip_window`, `test_format_version_written` |
| F10 | Chủ đề sáng nhất quán, tiếng Việt, status bar đầy đủ | **PASSED** | ảnh `ui1-demo.png` (1100×750) |

### Tiêu chí nghiệm thu

| # | Tiêu chí | Trạng thái | Bằng chứng |
|---|---|---|---|
| A1 | Thả 6 nút cùng điểm không chồng, nhãn không cắt | **PASSED** | `test_drop_six_nodes_no_overlap` + ảnh |
| A2 | Nối pin ECU↔CONNECTOR bằng Wire mode, dây hiển thị | **PASSED** | `test_wire_mode_creates_wire` + ảnh |
| A3 | Kéo nút dây đi theo, kết nối không đổi | **PASSED** | `test_move_keeps_connections` |
| A4 | Đổi tiết diện/màu → nhãn dây đổi | **PASSED** | `test_edit_property_updates_label` |
| A5 | Undo/Redo chuỗi thả→nối→kéo→xoá→sửa | **PASSED** | `test_undo_redo_chain` |
| A6 | Lưu/mở lại giống hệt | **PASSED** | `test_save_load_roundtrip`, `test_save_open_roundtrip_window` |
| A7 | Chọn bảng ↔ canvas đồng bộ | **PASSED** | `test_table_selection_sync` |
| A8 | Zoom, pan, fit; toạ độ mm đúng tỉ lệ | **PASSED** | `test_zoom_fit_coords`, `test_pan_with_middle_button` + ảnh |
| A9 | Một chủ đề, status bar không cắt ở 1100×750 | **PASSED** | ảnh `ui1-demo.png` |

## 3. Cây thư mục đã tạo

```text
src/msees/ui1/
├── __init__.py
├── constants.py          # mọi hằng số (lưới, snap, màu, kích thước)
├── domain/               # KHÔNG import PyQt (có test kiểm tra)
│   ├── model.py          # Node, Pin, Wire, Endpoint, Project (UUID)
│   └── label.py          # format_wire_label() — quy ước TBD, một hàm
├── scene/                # KHÔNG import PyQt
│   ├── layout.py         # vị trí node (mm)
│   ├── geometry.py       # kích thước theo nhãn + tìm chỗ trống (F7)
│   └── routes.py         # dây orthogonal + điểm uốn
├── commands/commands.py  # 8 QUndoCommand
├── io/project_io.py      # JSON format_version 1, tách engineering/layout
└── ui/
    ├── items.py          # NodeItem (pin), WireItem (nhãn)
    ├── canvas.py         # lưới, zoom, pan, fit, wire mode, drop
    ├── panels.py         # palette, thuộc tính, bảng pin/dây
    └── window.py         # MainWindow + model ops + undo stack
tests/ui1/                # 29 test (domain, layout, io, ui)
tools/ui1_demo.py         # demo + chụp ảnh
```

**Gói giao nhận:** `docs/reports/ui1-package.zip` (24 file, giữ cấu trúc thư mục).

## 4. Quyết định tự đưa ra, Known Issues, dependency

**Quyết định** (chi tiết `docs/status/decision-log.md` D-044..D-046):
- D-044: UI-1 ngoài M00–M25, chưa có CR — theo chỉ thị người dùng.
- D-045: Adapt cây `ms_ees/` vào `src/msees/ui1/` — nhất quán repo.
- D-046: Giữ nguyên editor DB cũ (M08.S), UI-1 là prototype riêng.

**Known Issues:**
- KI-043 (Low): quy ước nhãn dây `912/5_0.35 B FLRY-A` là TBD — đổi bằng một hàm `format_wire_label`.
- KI-044 (Low): chọn nhiều bằng khung (rubber band) có sẵn nhưng chưa có test tự động riêng.
- KI-045 (Low): chưa có snap-to-pin khi kéo dây (wire nối bằng click pin, không kéo thả).
- KI-046 (Low): chưa có xoá dây riêng lẻ bằng phím Delete khi chỉ chọn dây — có hỗ trợ qua `delete_selection` (đã test gián tiếp).

**Dependency chờ duyệt:** không có — chỉ dùng PyQt6 + pytest + pytest-qt đã có.

## 5. Điểm lệch so với Project Plan (để đưa vào CR sau)

1. **UI trước M00** — người dùng chọn làm giao diện trước, ngoài thứ tự roadmap.
2. **Không có DB** — UI-1 dùng JSON + UUID; Plan dùng SQLite + SQLAlchemy (BD-14). UUID giữ khả năng cắm DB sau.
3. **Quy ước nhãn dây TBD** — Plan chưa định nghĩa định dạng nhãn; CR-001 REQ-WIRE-004 mới có.
4. **Prototype không thuộc phase nào** — cần CR để đưa vào roadmap chính thức (đề xuất gắn vào M08.S).

## 6. Cách chạy

```bash
# Tương tác:
.venv\Scripts\python.exe tools\ui1_demo.py

# Chụp ảnh:
.venv\Scripts\python.exe tools\ui1_demo.py --screenshot out.png
```

**Đã làm nhập DXF/Excel, JIG, DB (xem §1b/1c). Chờ người dùng duyệt giao diện.**
