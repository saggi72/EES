# UI-1 Plan — Topology / Schematic Editor (PyQt6)

| Trường | Giá trị |
|---|---|
| Ngày | 2026-12-20 |
| Bắt đầu | 20:36 (UTC+7) |
| Căn cứ | Master Prompt UI-1 v1.0 |
| Trạng thái | Prototype giao diện — **ngoài thứ tự M00–M25, chưa có CR** |

## 1. Mã hiện có (đã đọc)

| File | Vai trò | Giữ / Viết lại |
|---|---|---|
| `src/msees/presentation/schematic_editor.py` (336 dòng) | Editor DB-backed: palette, canvas, window | **Không sửa** — giữ làm bản M08.S; UI-1 là prototype riêng (JSON, không DB) |
| `src/msees/presentation/canvas.py` (111 dòng) | Canvas 2D read-only | Không dùng cho UI-1 |
| `src/msees/shared/drawing/*` | Drawing Model + services (DB) | Không dùng cho UI-1 (ràng buộc: không SQLite) |
| `tools/topology_editor_demo.py` | Demo cũ | Giữ; UI-1 có demo riêng `tools/ui1_demo.py` |

**Quyết định:** UI-1 xây mới trong `src/msees/ui1/` theo cây đề xuất của prompt (domain/scene/ui/commands/io), tách hoàn toàn khỏi DB. Lý do: prompt yêu cầu mô hình UUID + JSON, không SQLite; giữ bản cũ tránh phá vỡ 127 test hiện có.

## 2. Nhận xét bản hiện có (mục 2 prompt) + bổ sung

Đồng ý với 7 điểm prompt nêu. Bổ sung:

8. **Không có mô hình domain tách biệt** — dữ liệu nằm trong DB + item; UI-1 cần domain thuần Python (UUID) để sau cắm SQLite không viết lại UI.
9. **Không có lưu/mở tệp** — bản cũ dùng project DB tạm; UI-1 cần JSON có format_version.
10. **Không có bảng pin/dây** — không đối chiếu được dữ liệu với canvas.
11. **Không có panel thuộc tính** — không sửa được tiết diện/màu/loại dây.
12. **Undo/Redo chỉ cho move** — UI-1 cần QUndoStack cho mọi thao tác.
13. **Chủ đề tối không nhất quán** (canvas tối, panel sáng) — UI-1 dùng một chủ đề sáng.

## 3. Cấu trúc đích

```text
src/msees/ui1/
├── constants.py        # mọi hằng số: lưới, snap, kích thước, màu
├── domain/             # mô hình kỹ thuật — KHÔNG import PyQt
│   ├── model.py        # Node, Pin, Wire, Endpoint, Project (UUID)
│   └── label.py        # format_wire_label() — quy ước TBD, một hàm duy nhất
├── scene/              # mô hình hiển thị — KHÔNG import PyQt
│   ├── layout.py       # vị trí node (mm)
│   ├── geometry.py     # kích thước node theo nhãn/pin, tìm chỗ trống (F7)
│   └── routes.py       # dây orthogonal + điểm uốn
├── commands/           # QUndoCommand: thả, kéo, nối, xoá, nhân đôi, sửa
├── io/                 # lưu/mở JSON (format_version 1, tách engineering/layout)
└── ui/                 # items, canvas, panels, window (PyQt6)
tests/ui1/              # pytest + pytest-qt (offscreen)
tools/ui1_demo.py       # demo + chụp ảnh
```

## 4. Thứ tự thực hiện (theo §7)

1. **F7 + F1** — chống chồng khi thả, nút có pin tự giãn theo nhãn.
2. **F2 + F3** — Wire mode pin→pin, dây orthogonal, nhãn dây từ một hàm.
3. **F4 + F5** — chọn/kéo/xoá/nhân đôi, panel thuộc tính, bảng pin/dây + đồng bộ chọn.
4. **F6** — lưới, snap, zoom, pan, fit, toạ độ mm.
5. **F8 + F9** — QUndoStack đầy đủ, lưu/mở JSON.
6. **F10** — chủ đề sáng nhất quán, thanh trạng thái đầy đủ.

## 5. Ánh xạ tiêu chí nghiệm thu → kiểm thử

| # | Kiểm thử |
|---|---|
| A1 | `test_ui.py::test_drop_six_nodes_no_overlap` + ảnh |
| A2 | `test_ui.py::test_wire_mode_creates_wire` + ảnh |
| A3 | `test_ui.py::test_move_keeps_connections` |
| A4 | `test_ui.py::test_edit_property_updates_label` |
| A5 | `test_ui.py::test_undo_redo_chain` |
| A6 | `test_io.py::test_save_load_roundtrip` |
| A7 | `test_ui.py::test_table_selection_sync` |
| A8 | `test_ui.py::test_zoom_fit_coords` + ảnh |
| A9 | Ảnh `docs/reports/ui1-demo.png` (1100×750) |

## 6. Ràng buộc đã tuân thủ

- Không dependency mới (PyQt6 + pytest + pytest-qt đã có).
- domain/ và scene/ không import PyQt (có test kiểm tra).
- UUID ổn định, không dùng chỉ số danh sách.
- Hằng số tập trung ở `constants.py`.
- Không làm: DXF/Excel/PDF, JIG, auto-layout, 3D, CAD export, SQLite.
