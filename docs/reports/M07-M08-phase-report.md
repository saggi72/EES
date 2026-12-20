# M07–M08 Phase Report — Symbol & Annotation, Drawing Editing & Routing

| Trường | Giá trị |
|---|---|
| Phase | M07, M08 |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — deliverable đầy đủ, test PASSED; chờ review + duyệt gate |
| Căn cứ | Plan §18 (M07, M08); FEG-5 |

## 1. Deliverable

| Deliverable | Trạng thái | Đường dẫn |
|---|---|---|
| Symbol Engine v1 (M07) | DONE | `src/msees/shared/drawing/symbols.py`, `symbol_service.py` |
| Layer Manager (M07) | DONE | `set_layer_state` (hide/lock) |
| Symbol library v0 (UNVERIFIED) (M07) | DONE | `SymbolDef.verification_status` mặc định UNVERIFIED |
| Drawing Editor v1 (M08) | DONE | `commands.py` — CommandStack undo/redo |
| Routing v1 (M08) | DONE | `routing.py` — route_orthogonal |
| Controlled update (M08) | DONE | `sync.py` — PendingChange + approve |
| Migration 0007 | DONE | `alembic/versions/0007_symbol_annotation.py` |

## 2. Acceptance Criteria — tất cả PASSED

| Tiêu chí | Bằng chứng |
|---|---|
| REQ-FR-014: symbol đổi → mọi instance cập nhật | `test_symbol_change_updates_instances` |
| REQ-FR-018: symbol chưa xác minh mang nhãn UNVERIFIED | `test_unverified_symbols_flagged` |
| REQ-FR-013: undo/redo ≥100 bước | `test_undo_redo_100_steps` |
| REQ-FR-015: đổi connectivity sinh danh sách chờ duyệt | `test_controlled_update_pending_changes` |
| REQ-ENG-002: di chuyển layout không đổi graph | `test_layout_change_does_not_change_connectivity` |

## 3. Known Issues

- KI-026 (Low): ARC render chưa cắt cung (ellipse đầy đủ) — hoàn thiện khi cần.
- KI-027 (Medium): đánh giá khả dụng (WP8.6) chưa làm — cần người dùng thật.
