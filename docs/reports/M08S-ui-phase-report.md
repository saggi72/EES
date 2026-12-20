# M08.S UI Phase Report — Interactive Drag-and-Drop Topology Editor

| Trường | Giá trị |
|---|---|
| Phase | M08.S (CR-001 R1 UI layer) |
| Ngày | 2026-12-20 |
| Trạng thái | **PASSED** — editor tương tác hoạt động, 7 UI test PASSED, ảnh xác minh |
| Căn cứ | CR-001 REQ-SCH-001..004; chỉ thị người dùng (D-043: topology trước, CAD export sau) |

## 1. Deliverable

| Deliverable | Trạng thái | Đường dẫn |
|---|---|---|
| SymbolPalette (drag source, 6 loại symbol) | DONE | `src/msees/presentation/schematic_editor.py` |
| TopologyCanvas (drop target, grid snap 10mm, wire mode, move detection) | DONE | như trên |
| TopologyEditorWindow (palette + canvas + toolbar Undo/Redo/Wire mode) | DONE | như trên |
| MoveSymbolCommand (undo/redo cho symbol) | DONE | `src/msees/shared/drawing/commands.py` |
| Demo tool + ảnh | DONE | `tools/topology_editor_demo.py`, `docs/reports/topology-editor-demo.png` |

## 2. Chức năng đã kiểm chứng (7 UI test PASSED)

| Chức năng | Bằng chứng |
|---|---|
| Palette hiển thị đúng 6 symbol (ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF) | `test_palette_lists_six_symbols` |
| Drop symbol → tạo instance trong DB + render | `test_window_drop_creates_instance` |
| Grid snap 10mm khi kéo | `test_canvas_add_and_snap` |
| Wire mode: click 2 symbol → tạo connection endpoint-based | `test_canvas_wire_mode_emits_request`, `test_window_wire_creates_connection` |
| Kéo symbol → lưu vị trí vào DB qua CommandStack | `test_window_move_persists_and_undo` |
| Undo/Redo symbol move | `test_move_symbol_command_undo_redo` |

## 3. Ảnh xác minh

`docs/reports/topology-editor-demo.png` — toolbar (Undo/Redo/Wire mode), palette 6 symbol, canvas với 2 ECU đã đặt.

## 4. Cách chạy

```bash
# Tương tác:
.venv\Scripts\python.exe tools\topology_editor_demo.py

# Chụp ảnh:
.venv\Scripts\python.exe tools\topology_editor_demo.py --screenshot out.png
```

## 5. Quyết định D-043

AutoCAD chưa tải được → **topology kéo thả ưu tiên trước** (đã xong), **CAD export phát triển sau** (DXF L3/L4, DWG, STEP/IGES hoãn — P-14, P-17).

## 6. Known Issues

- KI-040 (Low): wire mode yêu cầu symbol có `device_ref` trỏ tới device có pin — symbol chưa liên kết sẽ báo lỗi rõ ràng.
- KI-041 (Low): chưa có snap-to-pin (wire nối theo symbol, không theo pin cụ thể) — nâng cấp khi cần.
- KI-042 (Low): chưa có zoom/pan trong topology canvas — thêm sau nếu cần.
